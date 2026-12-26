"""重現工作流程的問題與修正。瀏覽器測試另見 web_test.py。"""
from build import *
from copy import deepcopy
from decimal import Decimal
def run():
    docs=read();topics=load('wiki/pages.json');o=load('lesson/outline.json');draft=load('lesson/pages.json')
    book=prepare(docs,topics,o)
    before=test(ingest(docs),['sample'])
    mid=test(ingest(docs),['source','sample'])
    final=test(ingest(docs),['source','sample','context'])
    pilot=test(ingest(docs[:2]),['sample'])
    for k,v in [('pilot',pilot),('first',before),('second',final)]:
        need(v==load('checks/'+k+'.json'),'結果與封存檔不同，請另存新版本 '+k)
    need(list(before['conflicts'])==['R02','R04'] and list(mid['conflicts'])==['D08 · R02'] and not final['conflicts'],'混用檢查失敗')
    need(validate(draft,book),'草稿有誤')
    for a,b,gap in [('20.11','20.10','0.01'),('20.14','20.10','0.04')]:
        need(Decimal(a)-Decimal(b)==Decimal(gap),'差值錯誤')
    ids={p['id'] for d in docs for p in d['parts']}
    hits=set(r for card in book['cards'] for r in card['passages'])
    need(ids==hits,'有來源段落尚無回查路徑')
    old=load('checks/first-citation.json')
    def has_case(keys):return old['required'] in keys
    after=book['cards'][11]['entries']
    need(not has_case(old['before']) and has_case(after),'P12 缺少 R04 的直接對照案例')
    # 以下為刻意改壞的副本，不能加到原始資料的衝突數。
    neg=[]
    def should_stop(name,fn):
        try:fn()
        except ValueError as e:neg.append(dict(item=name,reason=str(e)));return
        raise RuntimeError('未擋下 '+name)
    should_stop('只提供四篇',lambda:prepare(docs[:4],topics,o))
    mismatch=deepcopy(docs);row=deepcopy(mismatch[4]['measurements'][0])
    row['context']='原始';mismatch[4]['measurements'].append(row)
    should_stop('將複量另複製為同來源原始值',lambda:prepare(mismatch,topics,o))
    missing=deepcopy(topics);missing['pages'][0]['sections'][0]['refs']=['D07-99']
    should_stop('引用不存在的段落',lambda:prepare(docs,missing,o))
    pg=deepcopy(draft);pg[5]['refs']=[]
    should_stop('移除第六頁引用',lambda:validate(pg,book))
    pg=deepcopy(draft);pg[8]['lead']='R03 高於上限 0.40 mm。'
    should_stop('輸入錯誤差值',lambda:validate(pg,book))
    pg=deepcopy(draft);pg[9]['quiz']['correct']=[0]
    should_stop('測驗少一道必要待辦',lambda:validate(pg,book))
    result=dict(pilot=pilot,first=before,middle=mid,second=final,records=ingest(docs),
        citations=dict(**old,after=after),negative=neg,source_count=len(docs),parts=len(hits),entries=len(topics['pages']),
        slides=len(draft),links=sum(len(p['refs']) for p in draft),draft_sha=hashlib.sha256((R/'lesson/pages.json').read_bytes()).hexdigest(),
        deck_sha=hashlib.sha256((R/'deck.html').read_bytes()).hexdigest())
    write('checks/run.json',result)
    print('量測混用組數',before['conflictCount'],mid['conflictCount'],final['conflictCount'],'簡報引用',result['links'],'刻意改壞的副本',len(neg),'項都攔下')
    print('P12',old['before'],'→',after)
if __name__=='__main__':run()
