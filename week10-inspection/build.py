"""重建交接教材的來源、引用與 HTML。教學文字由 AI 整理，程式負責檢查及排版。"""
import json,sys,re,hashlib
from pathlib import Path
from checks.compare import read,ingest,test
R=Path(__file__).resolve().parent
def load(name):
    return json.loads((R/name).read_text(encoding='utf-8'))
def fmt(data):return json.dumps(data,indent=2,ensure_ascii=False)+'\n'
def write(name,body):
    file=R/name
    if not isinstance(body,str): body=fmt(body)
    if '--check' in sys.argv:
        if not file.exists() or file.read_text(encoding='utf-8')!=body:raise ValueError('需重建 '+name)
    elif not file.exists() or file.read_text(encoding='utf-8')!=body:
        file.write_text(body,encoding='utf-8')
def need(cond,reason):
    if not cond: raise ValueError(reason)
def prepare(docs,topics,outline):
    src={};parts={};rows=[];logs=[];keys=['source','sample','context']
    for d in docs:
        k=d['id']
        need(k not in src and k in topics['summaries'],'來源編號重複或缺摘要')
        batch=ingest([d]);temp=rows+batch
        need(not test(temp,keys)['conflictCount'],'匯入停止，來源、編號與情境相同，但量測不同')
        need(len(temp)==test(temp,keys)['groups'],'同一情境重複，請先核對')
        for p in d['parts']:
            need(p['id'].startswith(k+'-') and p['id'] not in parts and p['text'].strip(),'段落重複或空白')
            parts[p['id']]=p
        rows=temp;src[k]=dict(**d,brief=topics['summaries'][k])
        logs.append(dict(source=k,parts=len(d['parts']),rows=len(batch),total=len(rows),status='通過'))
    need(len(src)>=5,'來源不足五篇')
    pages={p['id']:p for p in topics['pages']}
    need(len(pages)==len(topics['pages']),'Wiki 編號重複')
    for p in pages.values():
        need(all(a in pages and a!=p['id'] for a in p['related']),'相關連結錯誤')
        for section in p['sections']:
            need(section['refs'] and all(x in parts for x in section['refs']),'來源段落不存在')
    cards=[];used=set();usedpages=set()
    for i,(kind,goal,query) in enumerate(outline,1):
        ids=query.split();need(ids and all(k in pages for k in ids),'查詢沒有對應的 Wiki 頁')
        if kind=='takeaways':need('K03' in ids,'R04 回顧頁需直接引用 K03')
        refs=sorted({x for k in ids for s in pages[k]['sections'] for x in s['refs']})
        used.update(v.split('-')[0] for v in refs);usedpages.update(ids)
        cards.append(dict(page=i,kind=kind,goal=goal,entries=ids,passages=refs))
    need(set(src)==used and set(pages)==usedpages,'大綱未涵蓋全部主題或來源')
    return dict(sources=src,pages=pages,cards=cards,logs=logs)
def validate(pages,book):
    need(len(pages)==len(book['cards']) and 8<=len(pages)<=15,'頁數不符')
    entries=book['pages']
    for i,(page,card) in enumerate(zip(pages,book['cards']),1):
        need(page['kind']==card['kind'] and page['title'] and page['note'] and page['blocks'],'P%d 格式不完整'%i)
        need([r['id'] for r in page['refs']]==card['entries'] and all(r['url']=='index.html#'+r['id'] and r['title']==entries[r['id']]['title'] for r in page['refs']),'P%d 引用不符'%i)
        evidence=fmt([entries[k] for k in card['entries']])
        body=fmt({k:v for k,v in page.items() if k not in ['refs','kind']})
        for token in re.findall(r'(?<![\w.])\d+\.\d+|R[0-9]{2}|A[0-9]{2}',body,flags=re.ASCII):
            need(token in evidence,'P%d 數字或編號無依據 %s'%(i,token))
    q=pages[9]['quiz'];need([q['options'][i] for i in q['correct']]==['覆核尺寸','複判外觀'],'R07 答案不符')
    return True
def render(src,tags):
    s=(R/src).read_text(encoding='utf-8')
    for name,data in tags.items():
        token='__'+name+'__'
        need(s.count(token)==1,'模板缺少 '+token)
        s=s.replace(token,json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
    return s
def main():
    docs=read()
    book=prepare(docs,load('wiki/pages.json'),load('lesson/outline.json'))
    write('wiki/ingest.json',book['logs']);write('lesson/cards.json',book['cards'])
    sources=book['sources'];index=['# 小扣帶你交班｜LLM Wiki','', '[可查詢的 Wiki](https://i113154109.github.io/fastener-check/week10-inspection/) · [匯入紀錄](log.md)','']
    notes=['# 每篇匯入紀錄','', '先試 D04 和 D05，依序納入六份教材。測量比對只納入結構化原始紀錄、工具量測與對照樣本。段落和量測筆數分開計算。','','| 來源 | 段落 | 量測筆數 | 累計量測 | 檢查 |','|---|---:|---:|---:|---|']
    for log in book['logs']:
        k=log['source'];s=sources[k]
        index+=['## ['+k+'　'+s['title']+'](../raw/'+k+'.json)',s['brief'],'']
        notes.append('| {source} | {parts} | {rows} | {total} | {status} |'.format(**log))
    for k,p in book['pages'].items():
        index+=['## '+k+'　'+p['title'],p['brief'],'']
        for section in p['sections']:
            index+=['**'+section['title']+'**　'+section['text']+'　（'+'、'.join(section['refs'])+'）','']
        index+=['延伸閱讀　'+'、'.join(p['related']),'']
    write('wiki/index.md','\n'.join(index))
    write('wiki/log.md','\n'.join(notes)+'\n\n查詢方式修訂與執行明細請見 [檢查紀錄](../checks/run.json)。\n')
    print('Wiki',len(sources),'篇',sum(len(d['parts']) for d in docs),'段',len(book['pages']),'條目',len(book['cards']),'頁大綱')
    if '--wiki' in sys.argv:return
    pages=load('lesson/pages.json');validate(pages,book)
    content=render('lesson/layout.html',{'SLIDES':pages})
    write('deck.html',content)
    print('逐頁引用、數字、題號、答案通過',len(pages),'頁')
    if '--deck' in sys.argv:return
    write('index.html',render('wiki/layout.html',{'BOOK':book}))
    if '--site' in sys.argv:return
    report=load('checks/run.json')
    need(report['draft_sha']==hashlib.sha256((R/'lesson/pages.json').read_bytes()).hexdigest(),'逐頁稿已更新，請重跑測試')
    write('report.html',render('checks/layout.html',{'RESULT':report}))
if __name__=='__main__':main()

