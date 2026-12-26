"""以 Python 3 標準函式庫從巡檢紀錄建立靜態網站。"""
from pathlib import Path
import re, sys, json
from decimal import Decimal
from datetime import date
from html import escape

ROOT = Path(__file__).resolve().parent
FIELDS = set('id date time model length unit aoi visual question'.split())
def check(r, stem):
    def need(ok, why):
        if not ok:
            raise ValueError(f'{stem}  {why}')
    need(isinstance(r,dict) and set(r)==FIELDS, '欄位有缺少或多出')
    need(r['id']==stem and re.fullmatch(r'R(?!00)[0-9]{2}',stem),'編號與檔名不符')
    for k in FIELDS:
        if k in {'time','model','unit'} and r[k] is None: continue
        need(isinstance(r[k],str) and r[k].strip()==r[k] and bool(r[k]), k+' 格式錯誤')
    need(date.fromisoformat(r['date']).isoformat()==r['date'],'日期錯誤')
    need(r['time'] is None or re.fullmatch(r'(?:[01][0-9]|2[0-3]):[0-5][0-9]',r['time']),'時間錯誤')
    need(r['model'] in (None,'A01','A02'),'未知型號')
    need(re.fullmatch(r'[0-9]{1,3}\.[0-9]{2}',r['length']), '長度保留兩位小數')
    need(r['unit'] in ('mm',None),'單位限 mm 或 null')
    need(r['aoi'] in ('警示','未警示'),'AOI 欄不符')
    need(r['visual'] in ('頭緣未見缺角','待複判','未提供'),'人工外觀欄不符')
    need(len(r['question'])<=32 and r['question'].endswith('？') and not re.search(r'[<>\r\n]',r['question']), '題目要簡短，並用全形問號')
def judge(r):
    n=Decimal(r['length'])
    jobs=[]
    if r['unit'] is None:
        verdict='暫不判定'
        gap='先向紀錄人員確認量測單位。'
        jobs.append('確認單位')
    elif n>Decimal('20.10'):
        verdict='高於上限'
        gap=f"高於上限 {n-Decimal('20.10'):.2f} mm，請通知品檢人員。"
        jobs.append('覆核尺寸')
    elif n<Decimal('19.90'):
        verdict='低於下限'
        gap=f"低於下限 {Decimal('19.90')-n:.2f} mm，請通知品檢人員。"
        jobs.append('覆核尺寸')
    else:
        verdict='符合規格'
        gap=('剛好等於上限' if n==Decimal('20.10') else '剛好等於下限' if n==Decimal('19.90') else '位於上下限之間')+'，尺寸符合規格。'
    if r['visual']=='待複判': jobs.append('複判外觀')
    if not r['time']: jobs.append('補登時間')
    if not r['model']: jobs.append('補登型號')
    return dict(r,verdict=verdict,gap=gap,jobs=jobs)
def order(r):
    return (r['date'], r['model'] or '~',r['time'] or '~',r['id'])
def page(r):
    return f'''<!doctype html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{r["id"]} · {escape(r["question"])}｜交班之前</title>
<link rel="stylesheet" href="../assets/style.css">
</head><body data-case="{r["id"]}">
<main id="app"></main><noscript>請開啟 JavaScript 以練習判讀。</noscript>
<script src="../assets/catalog.js"></script><script src="../assets/app.js"></script>
</body></html>
'''
def generate(folder=ROOT):
    rows=[]
    for p in sorted((folder/'raw').glob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8'))
        check(data,p.stem)
        rows.append(judge(data))
    if not rows or not any(r['id']=='R02' for r in rows): raise ValueError('缺少 R02 對照案例')
    if len({r['question'] for r in rows})!=len(rows): raise ValueError('題目重複')
    pages={f"cases/{r['id']}.html":page(r) for r in rows}
    pages['assets/catalog.js']='const CASES = '+json.dumps(sorted(rows,key=order),ensure_ascii=False,indent=2)+';\n'
    return pages
def run(folder=ROOT, verify=False):
    result=generate(folder)
    old={str(f.relative_to(folder).as_posix()) for f in (folder/'cases').glob('R*.html')}
    if old-result.keys(): raise ValueError('舊案例失去原文，請先確認 '+str(old-result.keys()))
    dif=[]
    for name,content in result.items():
        f=folder/name
        if not f.exists() or f.read_text(encoding='utf-8')!=content:
            dif.append(name)
            if not verify:
                f.parent.mkdir(exist_ok=True)
                f.write_text(content,encoding='utf-8')
    if verify and dif: raise ValueError('尚未重建 '+str(dif))
    return len(result)-1,dif
if __name__=='__main__':
    count,changes=run(verify='--check' in sys.argv)
    print(f'{count} 則案例。',('已更新 '+'、'.join(changes)) if changes else '案例頁和索引一致。')
