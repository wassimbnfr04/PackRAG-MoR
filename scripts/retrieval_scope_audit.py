"""Retrieval/admission audit only; no generator, tokenizer, product or pack edits.

Development labels are source-based judgments, not independent relevance gold.
Admission-context coverage is measured BEFORE final prompt token selection.
"""
import json
import argparse
from pathlib import Path
import shutil
import time
import tempfile

from product.packrag.admission import development_context, focused_candidates
from product.packrag.config import file_sha, RuntimeContractError
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query, retrieve
from product.packrag.retrieval_m5b import dense_text, retrieve as ar_retrieve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/improvements/retrieval-scope-2026-10-28-0001'
FR = ROOT / 'artifacts/improvements/french-retrieval-2026-10-27-0001/records.json'
AR = ROOT / 'artifacts/improvements/i2-natural-2026-10-27-0001/run-0001/records.json'
REPAIR = ROOT / 'artifacts/v1.3/m4/chat-and-repair-0001'
PACKS = {
    'fr': (ROOT / 'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack/development-only.kpack', ROOT / 'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack/public-key.raw'),
    'ar': (ROOT / 'artifacts/answer-quality/inputs-0003/annotated.kpack', ROOT / 'artifacts/answer-quality/inputs-0003/public-key.raw'),
    'repair': (ROOT / 'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack', ROOT / 'artifacts/v1.3/m4/repair-skills-prepared-0001/public-key.raw'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def cases():
    result = []
    for dataset, path in [('fr', FR), ('ar', AR)]:
        for row in read(path):
            required = row['required_articles'] if dataset == 'fr' else row['required_chunks']
            result.append(dict(id=row['id'], dataset=dataset, cohort='existing', question=row['question'], required=required,
                context=row['context_articles'] if dataset == 'fr' else None,
                as_of='2011-10-26' if dataset == 'fr' else '2021-02-09', split=row.get('split'), historical=row))
    repair_documents = read(REPAIR / 'repair-documents-frozen-0001.json')['documents']
    for row in read(REPAIR / 'repair-cases-frozen-0001.json')['cases']:
        supported = row['expected_state'] == 'ANSWER_ACCEPTED'
        source = repair_documents[0 if row['id'].startswith('FAN') else 1]['source']
        context = [source] if row['id'].startswith(('FAN', 'TUBE')) else []
        result.append(dict(id=row['id'], dataset='repair', cohort='existing', question=row['question'],
            required=[source] if supported else [], context=context, as_of=row['as_of']))
    extra = [
        ('FX01', 'fr', "Comparez les heures annuelles normales de travail agricole et non agricole, puis indiquez la durée minimale du repos hebdomadaire.", ['184', '205']),
        ('FX02', 'fr', "Quelle est la durée du congé de maternité et quelles pauses rémunérées pour allaiter sont prévues après la reprise du travail ?", ['152', '161']),
        ('FX03', 'fr', "Quelles sont les durées et possibilités de renouvellement de la période d'essai en CDI, et quel préavis faut-il après une semaine de travail pour rompre l'essai d'un salarié payé au mois sans faute grave ?", ['14', '13']),
        ('FX04', 'fr', "Comment le congé annuel payé est-il calculé selon l'âge, après combien de service continu est-il acquis, et quelle majoration pour ancienneté et quel plafond s'appliquent ?", ['231', '232']),
        ('RX01', 'repair', 'According to the portable-computer cooling-fan procedure, how should I prepare the machine, remove dust, and put the fan and cover back?', ['framework-fan-digest']),
        ('RX02', 'repair', 'How should I remove and replace a punctured inner tube from a cycle tyre with a quick-release wheel and caliper brake, including inspecting the tyre and seating the replacement?', ['bicycle-tube-digest']),
        ('RX03', 'repair', 'Give two separate ordered maintenance guides: clean the cooling fan of the portable computer, and replace the punctured inner tube of the cycle tyre. Include the documented preparation, removal, cleaning or replacement, and reassembly for each.', ['framework-fan-digest', 'bicycle-tube-digest']),
        ('RX04', 'repair', 'What tools and handling precautions do the portable-computer fan procedure and the cycle tyre and inner-tube procedure specify? Keep the two sets separate.', ['framework-fan-digest', 'bicycle-tube-digest']),
        ('RX05', 'repair', 'What tools and handling precautions are documented for cleaning the Framework Laptop 12 fan and replacing a bicycle inner tube? Keep the two sets separate.', ['framework-fan-digest', 'bicycle-tube-digest']),
    ]
    for ident, dataset, question, required in extra:
        result.append(dict(id=ident, dataset=dataset, cohort='new-development-probe', question=question,
            required=required, context=required, as_of='2011-10-26' if dataset == 'fr' else '2026-10-12'))
    return result


def identity(item, dataset):
    return item.chunk['article'] if dataset == 'fr' else item.chunk['source_id'] if dataset == 'repair' else item.chunk['chunk_id']


def coverage(selected, required, dataset):
    return set(required) <= {identity(c, dataset) for c in selected} if required else None


def summarize(rows):
    supported = [r for r in rows if r['required']]
    negative = [r for r in rows if not r['required']]
    names = ('candidate-wise-v2', 'ranked-three', 'focused-margin-0.025')
    return dict(questions=len(rows), supported=len(supported), unsupported=len(negative),
        all_required_at_k={str(k): sum(r['all_required_at_k'][str(k)] for r in supported) for k in (1, 3, 5, 32)},
        macro_required_recall_at_k={str(k): sum(r['required_recall_at_k'][str(k)] for r in supported)/len(supported) if supported else None for k in (1, 3, 5, 32)},
        admission={name: dict(complete_required=sum(r['profiles'][name]['complete_required'] is True for r in supported),
            errors=sum(r['profiles'][name].get('error') is not None for r in rows),
            unsupported_with_context=sum(bool(r['profiles'][name]['selected']) for r in negative),
            supported_omissions=[r['id'] for r in supported if r['profiles'][name]['complete_required'] is not True]) for name in names})


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=OUT)
    OUT = parser.parse_args().out.resolve()
    if not OUT.is_relative_to(ROOT / 'artifacts/improvements'):
        raise ValueError('OUTPUT_OUTSIDE_AUDIT_WORKSPACE')
    OUT.mkdir(parents=True, exist_ok=False)
    temporary = OUT / 'runtime-temp'
    temporary.mkdir()
    tempfile.tempdir = str(temporary)
    frozen = cases()
    files = [Path(__file__), FR, AR, REPAIR / 'repair-cases-frozen-0001.json', REPAIR / 'repair-documents-frozen-0001.json']
    files += [p for pair in PACKS.values() for p in pair]
    files += list((ROOT / 'product/packrag').rglob('*.py')) + list((ROOT / 'product/config').glob('*.json'))
    protected = {}
    for path in files:
        name = path.relative_to(ROOT)
        target = OUT / 'source-capsule' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        protected[name.as_posix()] = file_sha(path)
    write('frozen-before-retrieval.json', dict(cases=frozen, protected=protected, generator_calls=0,
        labels='Existing assistant-labeled cases plus nine source-based developer probes, frozen before scores; no independent gold or held-out accuracy.',
        stage='actual candidate retrieval and pre-token admission-context only',
        unchanged=['model', 'pack text', 'embeddings', 'thresholds', 'production code', 'phone']))
    encoder = GraniteEncoder(ROOT.parent / 'models/v1.3/granite')
    records = []
    for dataset, (path, key) in PACKS.items():
        with VerifiedPack(path, [key.read_bytes()], developer_mode=True) as pack:
            for case in [r for r in frozen if r['dataset'] == dataset]:
                query = Query(case['question'], case['as_of'], 'MA' if dataset in ('fr', 'ar') else None)
                started = time.perf_counter()
                vector = encoder.encode(dense_text(query.raw) if dataset == 'ar' else query.normalized)
                embedding_ms = (time.perf_counter() - started) * 1000
                started = time.perf_counter()
                pool, ambiguous = ar_retrieve((pack,), query, vector) if dataset == 'ar' else retrieve((pack,), query, vector, candidate_wise=True)
                retrieval_ms = (time.perf_counter() - started) * 1000
                if ambiguous:
                    raise RuntimeError('UNEXPECTED_AMBIGUITY:' + case['id'])
                historical = case.get('historical')
                if historical:
                    old = historical['candidates']
                    if [c.chunk['chunk_id'] for c in pool] != [c['chunk_id'] for c in old]:
                        raise RuntimeError('HISTORICAL_RANKING_CHANGED:' + case['id'])
                    if any(abs(c.dense_cosine - o['dense_cosine']) > 1e-5 for c, o in zip(pool, old, strict=True)):
                        raise RuntimeError('HISTORICAL_SCORES_CHANGED:' + case['id'])
                profiles = {}
                for name, margin in [('candidate-wise-v2', 'original'), ('ranked-three', None), ('focused-margin-0.025', .025)]:
                    try:
                        if margin == 'original':
                            selected = focused_candidates(pool); diagnostic = None
                        else:
                            selected, _, diagnostic = development_context(pool, query, dense_margin=margin)
                        ids = [identity(c, dataset) for c in selected]
                        profiles[name] = dict(selected=ids, selected_chunks=[c.chunk['chunk_id'] for c in selected],
                            complete_required=coverage(selected, case['required'], dataset),
                            missing=sorted(set(case['required'])-set(ids)), diagnostics=diagnostic)
                    except RuntimeContractError as error:
                        profiles[name] = dict(selected=[], selected_chunks=[], complete_required=False if case['required'] else None,
                            missing=case['required'], error=str(error))
                row = {k:v for k,v in case.items() if k != 'historical'}
                ranked = [identity(c, dataset) for c in pool]
                row.update(pack_identity=pack.identity, pack_chunk_count=len(pack.chunks), embedding_ms=embedding_ms, retrieval_ms=retrieval_ms,
                    historical_ranking_and_scores_verified=bool(historical),
                    candidates=[dict(id=identity(c, dataset), chunk_id=c.chunk['chunk_id'], source_id=c.chunk['source_id'],
                        text=c.chunk['canonical_text'], text_sha256=c.chunk['text_sha256'], exact=c.exact, relevant=c.relevant,
                        sparse_rank=c.sparse_rank, dense_rank=c.dense_rank, fused_rank=c.final_rank, dense_cosine=c.dense_cosine) for c in pool],
                    all_required_at_k={str(k):set(case['required'])<=set(ranked[:k]) if case['required'] else None for k in (1,3,5,32)},
                    required_recall_at_k={str(k):len(set(case['required']) & set(ranked[:k]))/len(case['required']) if case['required'] else None for k in (1,3,5,32)},
                    profiles=profiles)
                records.append(row)
                print(case['id'], 'required', case['required'], 'ranked', ranked[:3], 'focused', profiles['focused-margin-0.025']['selected'], flush=True)
    if len(records) != 57 or len({r['id'] for r in records}) != 57:
        raise RuntimeError('SCOPE_CHANGED')
    for name, digest in protected.items():
        if file_sha(ROOT / name) != digest:
            raise RuntimeError('FROZEN_FILE_CHANGED:' + name)
    write('records.json', records)
    groups = {}
    for dataset in PACKS:
        for cohort in ('existing', 'new-development-probe'):
            rows = [r for r in records if r['dataset'] == dataset and r['cohort'] == cohort]
            if rows:
                groups[dataset + '/' + cohort] = summarize(rows)
    write('summary.json', dict(status='MEASURED_NOT_PROMOTED', questions=57, generator_calls=0,
        historical_rank_and_score_reproductions=sum(r['historical_ranking_and_scores_verified'] for r in records),
        groups=groups, final_prompt_token_selection_measured=False,
        limitations=['Nine-article law packs and two whole-guide repair chunks; not scale or fragmented-procedure validation.',
            'No independent relevance labels, no generator answer assessment, no production/default changes.',
            'Context admission on an unsupported question is not automatically a wrong accepted answer.',
            'Known missing dependencies fail closed; undeclared dependencies cannot be measured by these labels.',
            'Ranked-three and focused closure are pre-token contexts, not guaranteed final prompts.']))
    print('COMPLETE:57 retrieval questions;0 generator calls;production unchanged', flush=True)


if __name__ == '__main__':
    main()
