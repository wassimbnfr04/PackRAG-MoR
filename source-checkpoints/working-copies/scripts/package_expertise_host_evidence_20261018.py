"""Package the completed pilot evidence; not a replacement full-project archive."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'artifacts/evaluations/expertise-host-2026-10-18-0002'
ARCHIVE = ROOT / 'PackRAG_HOST_EXPERTISE_EVIDENCE_2026-10-18.zip'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    assert not ARCHIVE.exists(), 'Preserve the existing delivery; choose a new version.'
    result = json.loads((RUN / 'scored-results.json').read_text(encoding='utf-8'))
    audit = json.loads((RUN / 'FINAL_INTEGRITY_AUDIT.json').read_text(encoding='utf-8'))
    assert audit['status'] == 'PASS' and len(result['rows']) == 56
    closeout = {
        'status': 'HOST_SYNTHETIC_PILOT_COMPLETED_AND_AGENT_REVIEWED',
        'scored_generations': 56, 'excluded_pilots': 3,
        'supported_complete_tasks': {a: result['groups']['supported_' + a]['complete_task_passes'] for a in 'ABC'},
        'review_status': result['status'],
        'original_execution_status_note': 'execution-summary.json intentionally retains its original pre-adjudication status; scored-results.json records the later semantic review.',
        'scope': 'Evaluation evidence and relevant research/dependency source; NOT the complete Android implementation or a replacement for the corrected 17 October full-project ZIP.',
        'android_revision_implemented': False,
        'raw_reasoning_stored': False,
        'integrity_audit_sha256': sha((RUN / 'FINAL_INTEGRITY_AUDIT.json').read_bytes()),
    }
    closeout_path = RUN / 'CLOSEOUT_MANIFEST.json'
    assert not closeout_path.exists()
    closeout_path.write_text(json.dumps(closeout, indent=2) + '\n', encoding='utf-8')

    files = set()
    # Explicit roots, without global filename pruning that could omit source.
    for name in ('expertise-host-2026-10-18-0001', 'expertise-host-2026-10-18-0002'):
        files.update(p for p in (ROOT / 'artifacts/evaluations' / name).rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts)
    for name in ('host-native-runtime-2026-10-18-0001', 'host-native-runtime-2026-10-18-0002'):
        for filename in ('configure-arguments.json', 'configure.log', 'build.log',
                         'CMakeCache.txt', 'compile_commands.json', 'evaluation-console.log'):
            p = ROOT / 'artifacts/evaluations' / name / filename
            if p.is_file():
                files.add(p)
    frozen = json.loads((RUN / 'freeze-manifest.json').read_text(encoding='utf-8'))
    files.update(ROOT / name for name in frozen['implementation'])
    files.update(ROOT / name for name in (
        'scripts/package_expertise_host_evidence_20261018.py',
        'STATUS.md', 'PLAN.md', 'DECISIONS.md',
        'docs/v1.3/FULL_DOCUMENTATION_WORKING.md',
        'docs/v1.3/OWNER_SCOPE_AND_MODEL_EVALUATION_2026-10-18.md',
        'docs/adr/ADR-009-pack-agnostic-assistant-and-optional-knowledge.md',
        '04_LFM25_26B_Candidate_Evidence/model/chat_template.jinja',
    ))
    assert all(p.is_file() for p in files)
    assert not any(p.suffix.lower() in ('.gguf', '.onnx', '.exe', '.dll') for p in files)
    readme = '''# PackRAG host expertise pilot — 18 October 2026

This is the EVALUATION EVIDENCE bundle, not the whole Android implementation.
The corrected full-project ZIP of 17 October remains a separate historical
delivery. This bundle includes the new research sources and relevant dependency
source, every scored final answer, contexts, signed synthetic packs, frozen
questions/manuals/rubrics, grades, metrics, build/failure logs and documentation.
Weights, toolchains, native executables, private keys and raw reasoning are absent.

Start at artifacts/evaluations/expertise-host-2026-10-18-0002/:
- RESULTS_SUMMARY.md: results and limitations.
- DECISION_INTERPRETATION.md: failures, grading sensitivities and next implications.
- ALL_ANSWERS_SIDE_BY_SIDE.md: questions, frozen criteria, final answers and grades.
- METHOD_AND_REPRODUCTION.md: exact workflow and reproduction boundaries.
- FINAL_INTEGRITY_AUDIT.json and CLOSEOUT_MANIFEST.json: completion/integrity.

Supported complete tasks: model alone 0/12; directly supplied labelled context
8/12; actual retrieval 7/12. Small synthetic, agent-reviewed pilot, not independent
real-world expert certification. The current Android policy remains unchanged.
PACKAGED_FILES.json lists every included payload byte count and SHA256. Future
reproduction requires external dependencies/model assets and a NEW run directory.
'''
    entries = {'README_FIRST.md': readme.encode('utf-8')}
    entries.update((p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in sorted(files))
    manifest = {n: {'bytes': len(b), 'sha256': sha(b)} for n, b in entries.items()}
    entries['PACKAGED_FILES.json'] = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n, b in entries.items():
            z.writestr(n, b)
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(entries)
        for n, b in entries.items():
            assert z.read(n) == b, n
    assert ARCHIVE.stat().st_size < 500_000_000
    package = dict(path=str(ARCHIVE), bytes=ARCHIVE.stat().st_size,
                   sha256=sha(ARCHIVE.read_bytes()), members=len(entries),
                   all_payload_bytes_verified=True, scope=closeout['scope'])
    out = RUN / 'DELIVERY_PACKAGE.json'
    assert not out.exists()
    out.write_text(json.dumps(package, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(package, indent=2))


if __name__ == '__main__':
    main()
