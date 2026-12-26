// 每個案例保留原句與證據。當次選擇另外建立關係，不會覆蓋來源。
(() => {
  const emotions = ['喜悅','悲傷','生氣','擔憂','挫折','驚訝','中性']
  const preferences = {listen:'先聽我說',plan:'一起想辦法',space:'先停一下',check:'幫我確認',unknown:'還沒說明'}
  const strategies = {
    listen:['傾聽與陪伴','先聽完對方想說的事，暫時不提建議。'],
    plan:['拆出第一步','先接住感受，再提出一個能立刻開始的小步驟。'],
    space:['尊重暫停','等對方主動補充，不追問、不給建議。'],
    check:['核對原意','只核對收到的資訊，不補上原文沒有的細節。'],
    unknown:['先釐清需求','偏好還不清楚，先確認對方想怎麼聊。']
  }
  const tones = {喜悅:'開心',悲傷:'難過',生氣:'生氣',擔憂:'擔心',挫折:'挫折',驚訝:'意外',中性:''}
  function knowledge(c) {
    const edges = []
    const put = (from,link,to) => edges.push({from,link,to})
    put(c.id,'發生於',c.scene)
    put(c.id,'提到',c.event)
    c.candidates.forEach(k=>{
      put(c.id,k.source,k.emotion)
      put(k.emotion,'原句線索',k.quote)
    })
    Object.entries(preferences).forEach(([key,label])=>{
      put(label,'適合',strategies[key][0])
      put(strategies[key][0],'做法',strategies[key][1])
    })
    for(const [emotion,tone] of Object.entries(tones)) put(emotion,'用語',tone)
    return edges
  }
  function query(c, choices, pref) {
    const edges = knowledge(c)
    const get=(from,link)=>edges.find(e=>e.from===from && e.link===link).to
    const event=get(c.id,'提到')
    const place=get(c.id,'發生於')
    const feeling=choices.join('、') || '情緒未定'
    const selected=preferences[pref]
    const strategy=get(selected,'適合')
    const reason=get(strategy,'做法')
    const words=choices.map(e=>get(e,'用語')).filter(Boolean)
    const sentiment=words.map((w,i)=>i===0?'覺得'+w:'也有點'+w).join('，')
    const opening=words.length ? '聽起來你'+sentiment+'。' : ''
    const action=c.preference==='space'?'可以從你剛剛想補充的那件事開始。':c.nextStep
    const answers = {
      '傾聽與陪伴':opening+'我在聽，你照自己的步調慢慢說。',
      '拆出第一步':opening+'我們一起想辦法。'+action,
      '尊重暫停':'好，我們先停在這裡。',
      '核對原意':'收到，你提到的是「'+event+'」。',
      '先釐清需求':c.prompt || '你希望我怎麼陪你？'
    }
    return {place,event,feeling,selected,strategy,reason,reply:answers[strategy],
      source:choices.map(e=>({emotion:e,quote:edges.find(v=>v.from===e&&v.link==='原句線索')?.to || ''})),
      path:[[place,c.id],[event,'情境事件'],[feeling,'本次確認'],[selected,'回應偏好'],[strategy,'回應策略']]}
  }
  window.Graph={emotions,preferences,query}
})()
