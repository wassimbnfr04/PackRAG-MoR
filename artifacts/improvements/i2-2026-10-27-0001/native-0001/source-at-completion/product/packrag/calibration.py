"""Development relevance fitting; signed metadata is not independent judgement."""
import hashlib
import math
from itertools import product
from kpack_builder.core import canonical

METHOD = 'candidate-relevance-m5b-v1'
PARAMETER_FIELDS = {'min_dense_cosine','min_coverage','require_agreement','max_rank','method'}


def validate_parameters(params):
    if not isinstance(params, dict) or set(params) != PARAMETER_FIELDS:
        raise ValueError('INVALID_CALIBRATION_PARAMETERS')
    for field, lo in [('min_dense_cosine',-1),('min_coverage',0)]:
        if type(params[field]) not in (int,float) or not math.isfinite(params[field]) or not lo <= params[field] <= 1:
            raise ValueError('INVALID_CALIBRATION_PARAMETERS')
    if type(params['require_agreement']) is not bool or type(params['max_rank']) is not int or not 1 <= params['max_rank'] <= 24:
        raise ValueError('INVALID_CALIBRATION_PARAMETERS')
    if params['method'] not in ('sparse','dense','hybrid'):
        raise ValueError('INVALID_CALIBRATION_PARAMETERS')


def admits(row, params):
    validate_parameters(params)
    if row.get('exact',False):
        return True
    sr, dr = row.get('sparse_rank'), row.get('dense_rank')
    ranks = [v for v in (sr,dr) if v is not None]
    return bool(ranks and min(ranks) <= params['max_rank'] and
                row['dense_cosine'] >= params['min_dense_cosine'] and
                row['coverage'] >= params['min_coverage'] and
                (not params['require_agreement'] or sr is not None and dr is not None))


def metrics(rows, params):
    tp = fp = fn = tn = 0
    for row in rows:
        predicted = admits(row,params)
        gold = row['gold']
        if type(gold) is not bool:
            raise ValueError('RELEVANCE_LABEL_REQUIRED')
        tp += predicted and gold
        fp += predicted and not gold
        fn += not predicted and gold
        tn += not predicted and not gold
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None)


def wilson(successes, total):
    if not total:
        return [None,None]
    z = 1.959963984540054
    p = successes/total
    center = (p+z*z/(2*total))/(1+z*z/total)
    half = z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/(1+z*z/total)
    return [max(0,center-half),min(1,center+half)]


def validate_split(fit, validation):
    if fit.get('role') != 'DEVELOPMENT_FIT' or validation.get('role') not in ('DEVELOPMENT_VALIDATION','INDEPENDENT_HELDOUT'):
        raise ValueError('INVALID_CALIBRATION_SPLIT_ROLE')
    if not fit.get('author') or not validation.get('author') or not fit.get('cases') or not validation.get('cases'):
        raise ValueError('CALIBRATION_AUTHOR_AND_CASES_REQUIRED')
    for dataset in (fit,validation):
        for case in dataset['cases']:
            for row in case['candidates']:
                if type(row.get('gold')) is not bool:
                    raise ValueError('RELEVANCE_LABEL_REQUIRED')
                for field,lo in (('dense_cosine',-1),('coverage',0)):
                    v=row.get(field)
                    if type(v) not in (float,int) or not math.isfinite(v) or not lo<=v<=1:
                        raise ValueError('INVALID_RELEVANCE_FEATURE')
                for field in ('sparse_rank','dense_rank'):
                    v=row.get(field)
                    if v is not None and (type(v) is not int or not 1<=v<=24):
                        raise ValueError('INVALID_RELEVANCE_FEATURE')
    for key in ('group','question','id'):
        a = {str(c[key]).strip() for c in fit['cases']}
        b = {str(c[key]).strip() for c in validation['cases']}
        if a & b or '' in a or '' in b:
            raise ValueError('CALIBRATION_SPLIT_LEAKAGE:'+key)


def fit(fit_data, validation_data, *, method='hybrid', target_precision=.9):
    validate_split(fit_data,validation_data)
    rows = [r for c in fit_data['cases'] for r in c['candidates']]
    valid_rows = [r for c in validation_data['cases'] for r in c['candidates']]
    if not rows or not valid_rows or not any(r['gold'] for r in rows):
        raise ValueError('INSUFFICIENT_DEVELOPMENT_LABELS')
    thresholds = sorted({-1.,1.,*(r['dense_cosine'] for r in rows)})
    best = None
    for cosine,coverage,agreement,rank in product(thresholds,(0.,.05,.1,.2,.3,.5),(False,True),(1,3,5,10,24)):
        params = dict(min_dense_cosine=cosine,min_coverage=coverage,require_agreement=agreement,max_rank=rank,method=method)
        m = metrics(rows,params)
        if m['precision'] is None or m['precision'] < target_precision:
            continue
        # Predeclared: recall, precision, fewer false positives, stricter cosine.
        key = (m['recall'],m['precision'],-m['fp'],cosine,coverage,agreement,-rank)
        if best is None or key > best[0]:
            best = key,params,m
    if best is None:
        return dict(status='FIT_OBJECTIVE_UNMET',target_precision=target_precision,parameters=None)
    _,params,training = best
    validation = metrics(valid_rows,params)
    for report in (training,validation):
        report['precision_wilson95_candidate_descriptive'] = wilson(report['tp'],report['tp']+report['fp'])
        report['recall_wilson95_candidate_descriptive'] = wilson(report['tp'],report['tp']+report['fn'])
    return dict(status='DEVELOPMENT_CALIBRATED',parameters=params,target_precision=target_precision,
                fit=training,validation=validation,fit_dataset_sha256=hashlib.sha256(canonical(fit_data)).hexdigest(),
                validation_dataset_sha256=hashlib.sha256(canonical(validation_data)).hexdigest(),
                independent_validation=False,judgements='DEVELOPER_AUTHORED_NOT_LEGAL_GOLD')
