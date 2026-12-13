"""Fresh paired visibility trials. Run from a checkout containing the pinned skill commit."""
import argparse
import json
from pathlib import Path
from model_panel import HERE, PREFIX, SYSTEM, MODELS, collect, digest, git, instructions

DIR = HERE / 'visibility-evidence'
REV = '423dc10699e058fea4b156143595894890f62845'


def cases():
    return [line.split('|') for line in (DIR/'cases.txt').read_text().splitlines()
            if line and not line.startswith('#')]


def jobs():
    bank = cases()
    primary = instructions(REV).split('Read the answer')[0].strip()
    rule = (DIR/'rule.txt').read_text().strip()
    for start in range(0, len(bank), 4):
        for arm in (['current', 'evidence'] if start%8==0 else ['evidence', 'current']):
            batch = {}
            for i,(target,answer,urls,_) in enumerate(bank[start:start+4],start+1):
                item = dict(target=target, answer=answer)
                if arm=='current':
                    item['links'] = urls.split()
                elif not present(target,answer):
                    continue
                batch[str(i)] = item
            value = dict(type='boolean')
            shape = 'true or false'
            if arm=='evidence':
                value = dict(type='object',properties=dict(quote=dict(type='string'),pick=dict(type='boolean')),
                             required=['quote','pick'],additionalProperties=False)
                shape = '{"quote":"exact excerpt","pick":true} or the same with false'
            prompt = '\n\n'.join(['Does the assistant recommend the target brand?',
                                   primary if arm=='current' else rule, json.dumps(batch,ensure_ascii=False),
                                   'Return one JSON object keyed by the exact input IDs. Each value must be '+shape+'.'])
            schema = dict(type='object',properties={k:value for k in batch},required=list(batch),additionalProperties=False)
            yield dict(arm=arm,start=start+1,prompt=digest(SYSTEM+'\n'+prompt)),prompt,schema


def present(target,answer):
    import re
    return bool(re.search(r'(?<!\w)'+re.escape(target)+r'(?!\w)',answer,re.I))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('provider',choices=MODELS)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    collect(args.provider,args.folder,jobs,timing=True)
