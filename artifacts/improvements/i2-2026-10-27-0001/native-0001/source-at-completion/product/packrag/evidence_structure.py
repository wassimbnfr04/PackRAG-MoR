"""Authenticated generic source spans/companions; no domain rules execute here."""
from dataclasses import dataclass
import json
import re

from .config import RuntimeContractError,file_sha
from .evidence import own
from .json_bounds import bounded_structure
from kpack_builder.core import sha

PATH='sources/evidence-structure-v1.json'
ROLES={'context','rule','condition','exception','prerequisite','step','warning_stop','verification'}


@dataclass(frozen=True)
class EvidenceUnit:
    id: str
    chunk_id: str
    start: int
    end: int
    text_sha256: str
    text: str
    role: str
    group: str
    scope: str
    requires: tuple
    order: int
    expose: bool


@dataclass(frozen=True)
class EvidenceBundle:
    id: str
    unit_ids: tuple
    sources: tuple
    text: str
    scope: str=''
    unit_records: tuple=()


def load(pack):
    entry=next((f for f in pack.manifest['files'] if f['path']==PATH),None)
    if entry is None:return None
    path=pack.root/PATH
    if not entry['required'] or entry['bytes']>1024*1024 or file_sha(path)!=entry['sha256']:
        raise RuntimeContractError('ANNOTATION_AUTHENTICATION_FAILED')
    raw=path.read_bytes()
    try:
        bounded_structure(raw)
        from .structured_output import _pairs
        data=json.loads(raw,object_pairs_hook=_pairs)
        if set(data)!={'schema','offsets','review','units'} or data['schema']!='evidence-structure-v1' or data['offsets']!='unicode-scalar-v1':
            raise ValueError('schema')
        if data['review']!='DEVELOPMENT_ASSISTANT_NOT_INDEPENDENT' or type(data['units']) is not list or not 1<=len(data['units'])<=128:
            raise ValueError('review/units')
        result={};orders=set();ranges={}
        for u in data['units']:
            if type(u) is not dict or set(u)!={'id','chunk_id','chunk_sha256','start','end','text_sha256','role','group','scope','requires','order','expose'}:
                raise ValueError('unit fields')
            if type(u['id']) is not str or not re.fullmatch(r'[a-zA-Z0-9:._-]{1,80}',u['id']) or u['id'] in result:
                raise ValueError('unit id')
            row=pack.by_id[u['chunk_id']];text=row['canonical_text']
            start,end=u['start'],u['end']
            if type(start) is not int or type(end) is not int or not 0<=start<end<=len(text):raise ValueError('span')
            if row['text_sha256']!=u['chunk_sha256'] or sha(text[start:end].encode('utf8'))!=u['text_sha256']:
                raise ValueError('span hash')
            if u['role'] not in ROLES or type(u['group']) is not str or not u['group'] or len(u['group'])>120:
                raise ValueError('role/group')
            if type(u['scope']) is not str or len(u['scope'])>160 or u['scope'] not in text:
                raise ValueError('scope must be an actual source span')
            if type(u['requires']) is not list or len(u['requires'])>64 or len(set(u['requires']))!=len(u['requires']) or not all(type(r) is str for r in u['requires']):raise ValueError('requires')
            if type(u['order']) is not int or u['order']<0 or u['order'] in orders or type(u['expose']) is not bool:raise ValueError('order/expose')
            orders.add(u['order']);ranges.setdefault(u['chunk_id'],[]).append((start,end,u['order']))
            result[u['id']]=EvidenceUnit(u['id'],u['chunk_id'],start,end,u['text_sha256'],text[start:end],u['role'],u['group'],u['scope'],tuple(u['requires']),u['order'],u['expose'])
        for unit in result.values():
            if not set(unit.requires)<=set(result):raise ValueError('unknown required unit')
        if set(ranges)!=set(pack.by_id):raise ValueError('unannotated chunk')
        for key,spans in ranges.items():
            spans.sort();cursor=0;last_order=-1;text=pack.by_id[key]['canonical_text']
            for a,b,order in spans:
                if a<cursor or text[cursor:a].strip() or order<=last_order:raise ValueError('gap/overlap/order')
                cursor=b;last_order=order
            if text[cursor:].strip():raise ValueError('missing tail')
        return result
    except (ValueError,KeyError,TypeError,OverflowError) as error:
        raise RuntimeContractError('INVALID_EVIDENCE_STRUCTURE:'+str(error)) from error


def closure(key,units):
    pending=[key];seen=set()
    while pending:
        k=pending.pop()
        if k in seen:continue
        if k not in units:raise RuntimeContractError('UNKNOWN_REQUIRED_UNIT')
        seen.add(k);pending.extend(units[k].requires)
        if len(seen)>128:raise RuntimeContractError('COMPANION_CLOSURE_CAP')
    return tuple(sorted((units[k] for k in seen),key=lambda u:u.order))


def compile_bundles(packs,evidence,*,whole=False):
    selected={(tuple(e.pack.identity),e.chunk['chunk_id']):(f'S{i}',e) for i,e in enumerate(evidence,1)}
    result=[];catalog=[];root_index=1
    for pack_index,pack in enumerate(packs,1):
        prefix='P'+str(pack_index)+':'
        units=load(pack)
        own_rows=[(source,e) for (identity,_),(source,e) in selected.items() if identity==tuple(pack.identity)]
        if not own_rows:continue
        available={e.chunk['chunk_id']:source for source,e in own_rows}
        if units is not None and not whole:
            for unit in sorted(units.values(),key=lambda u:u.order):
                if unit.chunk_id not in available:continue
                catalog.append(dict(id=prefix+unit.id,text=unit.text,role=unit.role,scope=unit.scope,source=available[unit.chunk_id]))
            for unit in sorted(units.values(),key=lambda u:u.order):
                if not unit.expose or unit.chunk_id not in available:continue
                group=closure(unit.id,units)
                if any(u.chunk_id not in available for u in group):
                    raise RuntimeContractError('REQUIRED_COMPANION_NOT_ADMITTED_OR_SELECTED')
                sources=tuple(dict.fromkeys(available[u.chunk_id] for u in group))
                records=tuple(own(dict(id=u.id,chunk_id=u.chunk_id,start=u.start,end=u.end,text_sha256=u.text_sha256,
                    role=u.role,group=u.group,order=u.order,source=available[u.chunk_id],pack=list(pack.identity))) for u in group)
                result.append(EvidenceBundle('B'+str(root_index),tuple(prefix+u.id for u in group),sources,'\n'.join(u.text for u in group),unit.scope,records));root_index+=1
        else:
            # Do not drop declared companions during a compact whole-group
            # fallback; signed annotations remain authoritative about dependencies.
            if units is not None:
                for u in units.values():
                    if u.chunk_id in available and any(v.chunk_id not in available for v in closure(u.id,units)):
                        raise RuntimeContractError('REQUIRED_COMPANION_NOT_ADMITTED_OR_SELECTED')
            groups={}
            for source,e in own_rows:
                row=e.chunk;parent=row.get('article') or row.get('parent_section_id') or row['chunk_id']
                groups.setdefault((row['source_id'],parent),[]).append((source,e))
            for (source_id,parent),members in groups.items():
                expected={r['chunk_id'] for r in pack.chunks if r['source_id']==source_id and (r.get('article') or r.get('parent_section_id') or r['chunk_id'])==parent}
                if not expected<=set(available):raise RuntimeContractError('INCOMPLETE_DECLARED_SOURCE_GROUP')
                if len(members)>1 and any(e.chunk.get('character_start') is None for _,e in members):
                    raise RuntimeContractError('UNKNOWN_DECLARED_GROUP_ORDER')
                members.sort(key=lambda p:(p[1].chunk.get('character_start') if p[1].chunk.get('character_start') is not None else 0,p[1].chunk['chunk_id']))
                ids=tuple(e.chunk['chunk_id'] for _,e in members)
                result.append(EvidenceBundle('B'+str(root_index),ids,tuple(s for s,_ in members),
                    '\n'.join(e.chunk['canonical_text'] for _,e in members),'complete declared source group',
                    tuple(own(dict(chunk_id=e.chunk['chunk_id'],start=0,end=len(e.chunk['canonical_text']),text_sha256=e.chunk['text_sha256'],pack=list(pack.identity),source=s)) for s,e in members)))
                root_index+=1
    if not result or len(result)>64:raise RuntimeContractError('EVIDENCE_BUNDLE_CAP_OR_EMPTY')
    return tuple(result),tuple(catalog)
