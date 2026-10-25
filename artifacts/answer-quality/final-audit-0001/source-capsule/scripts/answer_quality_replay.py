"""Replay only the demonstrated exact-echo contract defect; zero inference."""
import json
from pathlib import Path
from product.packrag.structured_output import QuestionPart,decode,validate_answer
from product.packrag.evidence_structure import EvidenceBundle
from product.packrag.config import RuntimeContractError,file_sha


def main():
    root=Path(__file__).resolve().parents[1]
    source=root/'artifacts/answer-quality/pilot-B-P04-0001/record.json'
    out=root/'artifacts/answer-quality/echo-replay-0001';out.mkdir(exist_ok=False)
    record=json.loads(source.read_text(encoding='utf8'));d=record['result']['structured']
    parts=[QuestionPart(**p) for p in d['parts']]
    bundles=[EvidenceBundle(b['id'],tuple(b['unit_ids']),tuple(b['sources']),b['text'],b['scope']) for b in d['bundles']]
    obj,_=decode('</think>'+record['final_only'],False)
    try:result=validate_answer(obj,record['question'],parts,bundles).state
    except RuntimeContractError as error:result=str(error)
    (out/'result.json').write_text(json.dumps(dict(source_sha256=file_sha(source),old_state=record['result']['state'],
        replay_state=result,new_inference_calls=0,scope='Exact-question-echo guard only; no semantic repair or claim rewriting'),indent=2)+'\n',encoding='utf8')
    assert result=='QUESTION_ECHO_NOT_ANSWER'
    print('Saved echo rejected,0new calls')


if __name__=='__main__':main()
