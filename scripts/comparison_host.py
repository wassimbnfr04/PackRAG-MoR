"""Pinned comparison-only host runtime. No application model policy is changed."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

from product.packrag.config import file_sha, verify_file
from transformers.utils.chat_template_utils import _compile_jinja_template


class ComparisonHTTP:
    def __init__(self,port,official_template,tokenizer_config,thinking=False):
        self.url=f'http://127.0.0.1:{port}'
        self.http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.official_template=_compile_jinja_template(official_template)
        self.tokenizer_config=tokenizer_config
        self.thinking=thinking

    def request(self,endpoint,body=None):
        if endpoint not in ('/health','/props','/apply-template','/tokenize','/completion'):
            raise ValueError('Unexpected comparison endpoint')
        data=None if body is None else json.dumps(body,ensure_ascii=False).encode('utf8')
        request=urllib.request.Request(self.url+endpoint,data=data,headers={'Content-Type':'application/json'})
        with self.http.open(request,timeout=300) as response:return json.load(response)

    def render(self,system,user):
        rendered=self.request('/apply-template',dict(messages=[dict(role='system',content=system),
            dict(role='user',content=user)],add_generation_prompt=True,
            chat_template_kwargs={'enable_thinking':self.thinking}))['prompt']
        if not isinstance(rendered,str) or rendered.rstrip().endswith('<think>')!=self.thinking:
            raise RuntimeError('Requested thinking mode was not applied')
        reference=self.official_template.render(messages=[dict(role='system',content=system),dict(role='user',content=user)],
            add_generation_prompt=True,enable_thinking=self.thinking,tools=None,
            bos_token=self.tokenizer_config.get('bos_token') or '',eos_token=self.tokenizer_config['eos_token'])
        if rendered!=reference:raise RuntimeError('Official/server non-thinking template parity failed')
        tokens=self.request('/tokenize',dict(content=rendered,add_special=True,parse_special=True))['tokens']
        if not tokens or any(type(t) is not int for t in tokens):raise RuntimeError('Invalid template token IDs')
        without_extra=self.request('/tokenize',dict(content=rendered,add_special=False,parse_special=True))['tokens']
        if tokens!=without_extra:raise RuntimeError('Unexpected BOS/EOS addition to the complete official prompt')
        return rendered,tokens


def inspect_model(root,model,source):
    expected=source['file']
    if model.stat().st_size!=expected['size']:raise RuntimeError('Comparison model length mismatch')
    verify_file(model,expected['lfs']['sha256'])
    sys.path.insert(0,str(root/'vendor/llama.cpp/gguf-py'))
    from gguf import GGUFReader
    reader=GGUFReader(str(model))
    names=('general.architecture','general.name','general.file_type','qwen35.context_length',
           'qwen35.block_count','qwen35.embedding_length','tokenizer.ggml.add_bos_token')
    metadata={name:reader.fields[name].contents() for name in names if name in reader.fields}
    if metadata.get('general.architecture')!='qwen35':raise RuntimeError('Unexpected comparison architecture')
    template=reader.fields['tokenizer.chat_template'].contents()
    if not isinstance(template,str) or not template:raise RuntimeError('Missing embedded official template')
    metadata.update(model_sha256=expected['lfs']['sha256'],model_bytes=expected['size'],
        template_sha256=hashlib.sha256(template.encode('utf8')).hexdigest(),
        artifact_repository=source['repository'],artifact_revision=source['revision'])
    return metadata,template


@contextmanager
def comparison_server(root,assets,run,source_file,thinking=False):
    source=json.loads(source_file.read_text(encoding='utf8'))
    model=root/'models/comparison/qwen35-2b'/source['file']['rfilename']
    metadata,template=inspect_model(root,model,source)
    official_files=source_file.parent/'official-base-files'
    official=(official_files/'chat_template.jinja').read_text(encoding='utf8')
    config=json.loads((official_files/'tokenizer_config.json').read_text(encoding='utf8'))
    official_identity=json.loads((source_file.parent/'official-base-source.json').read_text(encoding='utf8'))
    pin=json.loads((root/'product/config/m5-host-native-runtime.json').read_text(encoding='utf8'))
    binary=(assets/pin['original_build']).resolve();verify_file(binary,pin['binary_sha256'])
    metadata.update(runtime_sha256=pin['binary_sha256'],llama_cpp_commit=pin['llama_cpp_commit'],
        context_tokens=3072,threads=8,thinking=thinking,phone_performance_measured=False,
        official_base_revision=official_identity['revision'],official_template_sha256=hashlib.sha256(official.encode('utf8')).hexdigest(),
        embedded_template_exact_match=template==official)
    (run/'model-identity.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
    (run/'embedded-template.jinja').write_text(template,encoding='utf8')
    with socket.socket() as probe:probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
    command=[str(binary),'-m',str(model),'-c','3072','-t','8','-tb','8','-ngl','0','-np','1',
        '--host','127.0.0.1','--port',str(port),'--jinja','--reasoning','on' if thinking else 'off','--no-warmup','--perf','--log-disable']
    (run/'server-command.json').write_text(json.dumps(command,indent=2),encoding='utf8')
    with (run/'server-stdout.txt').open('wb') as stdout,(run/'server-stderr.txt').open('wb') as stderr:
        process=subprocess.Popen(command,cwd=binary.parent,stdout=stdout,stderr=stderr,
            creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            client=ComparisonHTTP(port,official,config,thinking);deadline=time.monotonic()+180
            while True:
                if process.poll() is not None:raise RuntimeError(f'Comparison server exited: {process.returncode}')
                try:
                    if client.request('/health').get('status')=='ok':break
                except OSError:pass
                if time.monotonic()>deadline:raise TimeoutError('Comparison model load did not finish')
                time.sleep(.25)
            yield client,metadata
        finally:
            if process.poll() is None:
                process.terminate()
                try:process.wait(timeout=15)
                except subprocess.TimeoutExpired:process.kill();process.wait(timeout=15)
