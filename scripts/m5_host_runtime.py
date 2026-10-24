"""Own one isolated, separately pinned research Windows server. No device use."""
from contextlib import contextmanager
import json
from pathlib import Path
import socket
import subprocess
import threading
import time
import urllib.request
from transformers.utils.chat_template_utils import _compile_jinja_template
from product.packrag.config import ROOT, LOCK, file_sha, verify_file
from product.packrag.generator import LlamaBackend
from product.packrag.grounded_policy import GROUNDED

PIN = json.loads((ROOT / 'config/m5-host-native-runtime.json').read_text(encoding='utf8'))


class HostBackend(LlamaBackend):
    """Explicit research identity; never substitutes for the production Linux pin."""
    def __init__(self, port, assets, binary, policy):
        model = assets / 'LFM2.5-2.6B-QAD-Q4_0.gguf'
        template = assets / '04_LFM25_26B_Candidate_Evidence/model/chat_template.jinja'
        verify_file(model, LOCK['generator']['sha256'])
        verify_file(template, LOCK['generator']['chat_template_sha256'])
        verify_file(binary, PIN['binary_sha256'])
        if PIN['llama_cpp_commit'] != LOCK['generator']['llama_cpp_commit']:
            raise ValueError('Research runtime commit mismatch')
        self.url = f'http://127.0.0.1:{port}'
        self.http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self._mutex = threading.Lock()
        self.generation_policy = policy
        self.template = _compile_jinja_template(template.read_text(encoding='utf8'))
        self.metadata = dict(model_sha256=file_sha(model), template_sha256=file_sha(template),
            runtime_binary_sha256=file_sha(binary), llama_cpp_commit=PIN['llama_cpp_commit'],
            backend='llama.cpp-windows-cpu-research', quantization='QAD-Q4_0',
            generation_profile_id=policy.profile_id, research_only=True,
            reasoning_budget_tokens=getattr(policy,'reasoning_budget_tokens',None))
        self.last_final = None
        self.last_prompt = None

    def generate(self, prompt):
        self.last_prompt = prompt
        out = super().generate(prompt)
        # Never save reasoning, even for malformed or truncated generations.
        self.last_final = (out.buffer.split('</think>', 1)[1].strip()
                           if out.buffer.count('</think>') == 1 else None)
        return out


@contextmanager
def host_server(assets: Path, run: Path, policy=GROUNDED, binary=None):
    binary = binary or assets / PIN['original_build']
    binary = binary.resolve()
    verify_file(binary, PIN['binary_sha256'])
    model = assets / 'LFM2.5-2.6B-QAD-Q4_0.gguf'
    template = assets / '04_LFM25_26B_Candidate_Evidence/model/chat_template.jinja'
    verify_file(model, LOCK['generator']['sha256'])
    verify_file(template, LOCK['generator']['chat_template_sha256'])
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0)); port = probe.getsockname()[1]
    command = [str(binary), '-m', str(model), '-c', '3072', '-t', '8', '-tb', '8',
        '-ngl', '0', '-np', '1', '--host', '127.0.0.1', '--port', str(port),
        '--jinja', '--chat-template-file', str(template), '--no-warmup', '--perf', '--log-disable']
    (run / 'server-command.json').write_text(json.dumps(command, indent=2) + '\n', encoding='utf8')
    with (run / 'server-stdout.txt').open('wb') as stdout, (run / 'server-stderr.txt').open('wb') as stderr:
        process = subprocess.Popen(command, cwd=binary.parent, stdout=stdout, stderr=stderr,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            backend = HostBackend(port, assets, binary, policy)
            deadline = time.monotonic() + 180
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f'Owned server exited with {process.returncode}')
                try:
                    if backend.request('/health').get('status') == 'ok':
                        break
                except OSError:
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError('Owned server startup')
                time.sleep(.25)
            yield backend
        finally:
            # This context owns this exact Popen handle only, no global kill.
            if process.poll() is None:
                process.terminate()
                try: process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill(); process.wait(timeout=15)
