"""比較以編號查詢、以來源及情境查詢的實際結果。僅用 Python 3 標準函式庫。"""
import json,sys
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
def read():
    return [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'raw').glob('D*.json'))]
def ingest(docs):
    rows=[]
    for d in docs:
        for r in d['measurements']:
            unit=r['unit'] or '未提供'
            raw=next(p['text'] for p in d['parts'] if p['id']==r['part'])
            assert r['sample'] in raw and r['length'] in raw and unit in raw
            rows.append(dict(source=d['id'],**r))
    return rows
def test(rows,keys):
    lookup=defaultdict(list)
    for r in rows:
        lookup[' · '.join(r[k] for k in keys)].append(r)
    conflicts={}
    for key,hits in lookup.items():
        if len({(x['length'],x['unit']) for x in hits})>1:
            conflicts[key]=[dict(part=x['part'],context=x['context'],length=x['length'],unit=x['unit']) for x in hits]
    return dict(keys=keys,rows=len(rows),groups=len(lookup),conflictCount=len(conflicts),conflicts=conflicts)
if __name__=='__main__':
    docs=read()
    keys=['sample'] if 'pilot' in sys.argv or 'v1' in sys.argv else ['source','sample','context']
    out=test(ingest(docs[:2] if 'pilot' in sys.argv else docs),keys)
    print(json.dumps(out,indent=2,ensure_ascii=False))
    if out['conflicts']:sys.exit(1)

