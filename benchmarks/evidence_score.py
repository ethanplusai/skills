"""Replay the recorded visibility experiment against the pinned SEO calculator."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile

from evidence_panel import DIR, HERE, MODELS, PREFIX, REV, cases, git, jobs, present
from model_panel import OPTIONS
from single_advice import jobs as single_jobs
from model_score import unique


def decisions(raw, schema, arm, group):
    ids = set(schema['properties'])
    try:
        values = json.loads(raw, object_pairs_hook=unique)
        if type(values) is not dict or set(values) != ids:
            raise ValueError('Incorrect IDs')
    except ValueError:
        return [None]*len(group)
    out = []
    for key, (_, answer, _, _) in group.items():
        if key not in ids:
            out.append(False)
            continue
        value = values[key]
        if arm == 'evidence':
            if type(value) is not dict or set(value) != {'quote','pick'}:
                return [None]*len(group)
            quote = value['quote']
            value = value['pick']
            if type(quote) is not str or not quote.strip() or quote not in answer:
                out.append(None)
                continue
        if type(value) is not bool:
            return [None]*len(group)
        out.append(value)
    return out


def triple(case, pick, score):
    if pick is None:
        return '???'
    name, answer, urls, _ = case
    row = dict(id='1', panel='test', engine='fixture', mode='offline', locale='en-US',
               segment='discovery', status='ok', answer=answer, links=urls.split(),
               picks=[name] if pick else [])
    try:
        item, = score([json.dumps(row)], [name.lower()+'.example'], [name])
    except ValueError:
        return '???'
    return ''.join(str(item[key]['count']) for key in ('named','recommended','linked'))


def replay(folder, provider, score):
    bank = cases()
    if len(bank)!=24 or sum(c[3][1]=='1' for c in bank)!=12:
        raise ValueError('Wrong case bank')
    rows = [json.loads(line, object_pairs_hook=unique)
            for line in (folder/(provider+'.jsonl')).read_text().splitlines()]
    meta = rows[0]['meta']
    if meta['model'] != MODELS[provider] or (provider!='claude' and meta['options']!=OPTIONS):
        raise ValueError('Unexpected model or settings')
    results = {}
    for row, (key, _, schema) in zip(rows, jobs(), strict=True):
        if row['meta']!=meta or any(row[k]!=v for k,v in key.items()):
            raise ValueError('Trial mismatch')
        arm, start = key['arm'], key['start']
        record = results.setdefault(arm,dict(ms=0, outcomes=[]))
        record['ms'] += row['elapsed_ms']
        group = {str(i):bank[i-1] for i in range(start,start+4)}
        picks = decisions(row['raw'], schema, arm, group)
        for case,pick in zip(group.values(),picks,strict=True):
            record['outcomes'].append(triple(case,pick,score))
    single = results['single'] = dict(ms=0, outcomes=[])
    trials = (folder/'single'/(provider+'.jsonl')).read_text().splitlines()
    values = {}
    for line,(key,_,_) in zip(trials,single_jobs(),strict=True):
        row = json.loads(line,object_pairs_hook=unique)
        if row['meta']!=meta or any(row[k]!=v for k,v in key.items()):
            raise ValueError('Single trial mismatch')
        single['ms'] += row['elapsed_ms']
        values[key['start']] = {'true':True,'false':False}.get(row['raw'].strip())
    for i,case in enumerate(bank,1):
        decision = values[i] if present(*case[:2]) else False
        single['outcomes'].append(triple(case,decision,score))
    for record in results.values():
        errors, invalid, false_picks, misses = [], [], [], []
        named_correct = 0
        for i,(case,outcome) in enumerate(zip(bank,record['outcomes'],strict=True),1):
            if outcome == case[3]:
                named_correct += int(present(*case[:2]))
                continue
            errors.append(i)
            if outcome == '???':
                invalid.append(i)
            elif outcome[1] != case[3][1]:
                (false_picks if outcome[1]=='1' else misses).append(i)
        record.update(exact=len(bank)-len(errors),named_correct=named_correct,
                      errors=errors,invalid=invalid,false_picks=false_picks,misses=misses)
    return results


def compute(folder):
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp)/'calculator.py'
        script.write_text(git(HERE,REV,PREFIX+'scripts/score_visibility.py'))
        score = runpy.run_path(str(script))['score']
        return {provider:replay(folder,provider,score) for provider in MODELS}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path,nargs='?',default=DIR)
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    rendered=json.dumps(compute(args.folder),indent=2)+'\n'
    report=args.folder/'scores.json'
    if args.verify:
        if rendered!=report.read_text():
            raise ValueError('Stale report')
    else:
        report.write_text(rendered)
