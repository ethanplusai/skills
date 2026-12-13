"""Exploratory follow-up on the same 20 explicit names. No fresh holdout."""
from evidence_panel import DIR, MODELS, SYSTEM, cases, collect, digest, present
from pathlib import Path
import argparse


def jobs():
    rule = (DIR/'single.txt').read_text().strip()
    for i,(target,answer,_,_) in enumerate(cases(),1):
        if present(target,answer):
            prompt = f'{rule}\n\nAnswer: {answer}\n\nDoes the assistant recommend {target}? Return only true or false.'
            yield dict(start=i,prompt=digest(SYSTEM+'\n'+prompt)),prompt,dict(type='boolean')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('provider',choices=MODELS)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    collect(args.provider,args.folder,jobs,timing=True)
