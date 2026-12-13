import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'benchmarks'))
from evidence_score import DIR, MODELS, cases, decisions, present


class Evidence(unittest.TestCase):
    def test_absent_and_malformed(self):
        group = {'1':('Oak','Use Oak.','','110'), '2':('Oak','Oakland','','000')}
        schema = {'properties':{'1':{}}}
        for raw in ('{}','[]','{"1":true,"1":false}','{"1":"true"}'):
            self.assertEqual(decisions(raw,schema,'current',group),[None,None])
        for quote,expected in [('Oak',True),('oak',None),(' ',None),('Oakland',None)]:
            raw=json.dumps({'1':{'quote':quote,'pick':True}})
            self.assertEqual(decisions(raw,schema,'evidence',group),[expected,False])

    def test_recorded_counts(self):
        bank = cases()
        self.assertEqual(len(bank),24)
        self.assertEqual(sum(present(*c[:2]) for c in bank),20)
        for c in bank:
            self.assertEqual(present(*c[:2]),c[3][0]=='1')
        data=json.loads((DIR/'scores.json').read_text())
        self.assertEqual(set(data),set(MODELS))
        for provider,arms in data.items():
            self.assertEqual(set(arms),{'current','evidence','single'})
            for folder,n in [(DIR,12),(DIR/'single',20)]:
                self.assertEqual(len((folder/(provider+'.jsonl')).read_text().splitlines()),n)
            for arm in arms.values():
                self.assertEqual(len(arm['outcomes']),24)
                errors=[i for i,(c,out) in enumerate(zip(bank,arm['outcomes']),1) if c[3]!=out]
                self.assertEqual(arm['errors'],errors)
                self.assertEqual(arm['exact'],24-len(errors))
