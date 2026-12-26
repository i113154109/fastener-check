(function start(){
'use strict'
const $=sel=>document.querySelector(sel)
const {emotions,preferences,query}=window.Graph
const cases=window.CASES
const main=$('#main')
const safe=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const sessions=new Map()
let search='',scene='全部',emo='全部',current=''
const scenes=['全部','生活','學習','工作']
function face(c){
 const mood=c.candidates[0]?.emotion||'未定'
 const colors={喜悅:'#ffe581',驚訝:'#f4c2eb',挫折:'#afa6fb',擔憂:'#bdadfc',生氣:'#ffae89',悲傷:'#aecef7',中性:'#ace4d5',未定:'#e1d6bc'}
 const mouths={喜悅:'M15 26q7 10 14 0',驚訝:'M20 29a3 4 0 1 0 6 0a3 4 0 1 0-6 0',挫折:'M15 30q6-6 14 0M10 15l6-3M28 12l6 3',擔憂:'M16 29q6-4 12 0',生氣:'M16 30q6-5 12 0M9 12l8 3M27 15l8-3',悲傷:'M17 30q5-6 10 0M33 24v4',中性:'M17 28h10',未定:'M18 28h2M25 28h2'}
 return `<svg class="face" aria-hidden="true" viewBox="0 0 46 46" fill="none" stroke="#272545" stroke-linecap="round" stroke-width="2"><path d="M4 20Q4 3 23 3T42 21Q42 39 25 39L14 44L15 38Q4 34 4 20Z" fill="${colors[mood]}"/><path d="M14 19v3M30 19v3" stroke-width="3"/><path d="${mouths[mood]}"/></svg>`
}
const option=(key,label,now)=>`<option value="${safe(key)}" ${key===now?'selected':''}>${safe(label)}</option>`
function home(){
 document.title='句讀｜情緒感知與辨識及適當回應系統'
 main.innerHTML=$('#cover').innerHTML+`<div class="top"><h2>情緒案例庫 <span role="status" id="count"></span></h2>
 <div class="tools"><input type="search" id="key" value="${safe(search)}" placeholder="搜尋原句、標題或編號" aria-label="搜尋案例">
 <select aria-label="依情緒篩選" id="emotion">${['全部',...emotions,'情緒未定'].map(k=>option(k,k==='全部'?'全部情緒':k,emo)).join('')}</select></div></div>
 <div class="filters" role="group" aria-label="依情境篩選">${scenes.map(s=>`<button type="button" data-scene="${s}">${s}</button>`).join('')}</div>
 <div class="cards"></div><p class="help">所有情境均為自編案例。情緒標籤只代表這段對話的候選判讀，點進去就能核對或修正。</p>`
 $('#key').oninput=e=>{search=e.target.value;cards()}
 $('#emotion').onchange=e=>{emo=e.target.value;cards()}
 document.querySelectorAll('[data-scene]').forEach(el=>el.onclick=()=>{scene=el.dataset.scene;cards()})
 cards()
}
function cards(){
 const text=search.trim().toLowerCase()
 const matches=cases.filter(c=>(scene==='全部'||c.scene===scene)&&(emo==='全部'||(emo==='情緒未定'? !c.candidates.length : c.candidates.some(e=>e.emotion===emo)))&&[c.id,c.title,c.context,c.text,c.event].some(s=>s.toLowerCase().includes(text)))
 document.querySelectorAll('[data-scene]').forEach(el=>{
   el.classList.toggle('on',el.dataset.scene===scene)
   el.setAttribute('aria-pressed',el.dataset.scene===scene)
 })
 $('#count').textContent=`${matches.length} / ${cases.length} 則`
 $('.cards').innerHTML=matches.map(c=>`<a class="card" href="#case/${c.id}"><div class="line"><div class="meta"><span class="scene">${c.scene}</span><span class="num">${c.id}</span></div>${face(c)}</div>
 <h3>${safe(c.title)}</h3><p>「${safe(c.text)}」</p>
 <div class="line bottom"><div class="tags">${c.candidates.map(k=>`<span class="tag">${k.emotion}</span>`).join('')||'<span class="tag">情緒未定</span>'}${c.preference==='space'?'<span class="tag pause">暫停</span>':''}</div><span class="arrow" aria-hidden="true">↗</span></div></a>`).join('')||`<div class="empty"><h3>目前沒有符合的案例</h3><p>試試其他關鍵字，或清除篩選條件。</p><button id="reset">顯示全部案例</button></div>`
 if($('#reset'))$('#reset').onclick=()=>{search='';scene=emo='全部';home();$('#key').focus()}
}
function initial(c){
 return {chosen:c.candidates.map(x=>x.emotion), pref:c.preference, history:[], confirmed:false, resumed:false}
}
function proof(c){
 return c.candidates.map(k=>`<div class="proof"><span class="src ${k.source==='自述'?'':'inferred'}">${k.source}</span><b>${k.emotion}</b><span>「${safe(k.quote)}」</span></div>`).join('')||'<div class="help">情緒未定。原句提供的線索不足，先保留判斷。</div>'
}
function detail(c){
 const n=cases.indexOf(c)
 const state=sessions.has(c.id)?JSON.parse(JSON.stringify(sessions.get(c.id))):initial(c)
 document.title=c.title+'｜句讀'
 const link=(step,s)=>cases[n+step]?`<a href="#case/${cases[n+step].id}">${s}</a>`:''
 main.innerHTML=`<div class="crumb"><a href="#home">← 案例庫</a><span class="num">／　${c.id}</span><div class="end counter">${link(-1,'上一則')}<small>${n+1} / ${cases.length}</small>${link(1,'下一則')}</div></div>
 <div class="caseHead">${face(c)}<div><div class="over">${c.scene}　·　${c.id}</div><h1>${safe(c.title)}</h1></div></div>
 <div class="pair">
 <section class="box"><h2><span class="step">01</span>回到原句</h2><p class="sub">${safe(c.context)}</p>
 <blockquote class="quote">「${safe(c.text)}」</blockquote>
 <h3>判讀依據</h3>${proof(c)}
 <p class="evidence"><b>偏好線索　</b>${c.preferenceQuote?'「'+safe(c.preferenceQuote)+'」':'原句沒有交代想怎麼聊。'}</p></section>
 <section class="box"><h2><span class="step">02</span>確認這次的感受與偏好</h2><div id="edit"></div></section>
 </div><div id="result" class="result" aria-live="polite"></div><div id="history"></div>
 <p class="help">這是模擬練習。確認紀錄只留在本頁，重新整理後清空。原始案例不會被改寫。</p>`
 function history(){
  const rows=state.history.map((item,i)=>`<li>第 ${i+1} 次　${safe(item.feeling)} ／ ${safe(item.selected)}　${safe(item.reply)}</li>`).join('')
  $('#history').innerHTML=rows?`<details class="history" ${state.history.length>1?'open':''}><summary>確認與修正紀錄（${state.history.length}）</summary><ol>${rows}</ol></details>`:''
 }
 function result(){
  const target=$('#result')
  if(!state.confirmed){
   target.innerHTML='<div class="waiting"><b>03　圖譜與回應</b>　確認後，這裡會顯示查詢路徑與回覆範例。</div>'
  }else{
   const r=state.history.at(-1)
   target.innerHTML=`<section class="box"><div class="line"><h2><span class="step">03</span>圖譜查詢路徑</h2><span class="src">已確認 · 第 ${state.history.length} 次</span></div>
   <div class="nodes">${r.path.map(([v,k])=>`<div class="node"><small>${safe(k)}</small><b>${safe(v)}</b></div>`).join('')}</div>
   <p class="sub"><b>選擇依據　</b>${safe(r.reason)}${r.source.some(k=>!k.quote)?'　新增的感受來自本次修正，原句未提供直接證據。':''}</p>
   <div class="answer"><b>回覆範例</b><p id="reply">${safe(r.reply)}</p><button id="copy">複製回覆</button></div></section>`
   $('#copy').onclick=async function(){
    try{await navigator.clipboard.writeText(r.reply);this.textContent='已複製'}catch{
     const rg=document.createRange();rg.selectNodeContents($('#reply'));window.getSelection().removeAllRanges();window.getSelection().addRange(rg);this.textContent='已選取，請複製'
    }
   }
  }
  history()
 }
 function edit(){
  const fixed=c.preference==='space'&&!state.resumed
  $('#edit').innerHTML=fixed?`<div class="endmsg"><b>先停在這裡</b><p>對方想暫停談話。保留原句，不推測理由，也不追問。</p></div>
  <p>情緒　${state.chosen.join('、')||'未定'}<br>偏好　先停一下</p><div class="actions"><button class="primary" id="confirm">確認暫停</button></div>
  ${state.confirmed?'<div class="actions"><button id="resume">模擬對方主動補充</button></div><p class="help">只有收到新訊息時才繼續。這個按鈕只供示範。</p>':''}`:
  `<p class="sub">${state.resumed?'已模擬收到補充，請代入對方剛表達的感受與偏好。':'可複選或修正。沒有把握時可保留未定。'}</p>
  <div class="chips" role="group" aria-label="情緒選項">${[...emotions,'未定'].map(k=>`<button data-feel="${k}">${k}</button>`).join('')}</div>
  <label class="caption" for="pref">對方希望怎麼回應？</label>
  <select id="pref" class="wide">${Object.entries(preferences).map(([k,t])=>option(k,t,state.pref)).join('')}</select>
  <div id="note"></div>
  <div class="actions"><button class="primary" id="confirm">確認並查看回應</button><button id="restore">還原原句設定</button></div>
  <p class="help">可試著只換一項偏好，重新確認後比較回覆。</p>`
  if($('#resume'))$('#resume').onclick=()=>{
    state.resumed=true;state.pref='unknown';state.confirmed=false;edit();result()
  }
  const update=()=>{
   document.querySelectorAll('[data-feel]').forEach(el=>{
    const selected=el.dataset.feel==='未定'?!state.chosen.length:state.chosen.includes(el.dataset.feel)
    el.classList.toggle('sel',selected);el.setAttribute('aria-pressed',selected)
   })
   if($('#note'))$('#note').innerHTML=state.pref==='space'?'<p class="endmsg">已選擇暫停。確認後只簡短回應，不追問。</p>':state.pref==='unknown'?`<p class="warn"><b>偏好未定</b>　${safe(c.prompt||'你希望我怎麼陪你？')}</p>`:''
   $('#confirm').disabled=state.confirmed
   if(state.confirmed)$('#confirm').textContent='已確認'
   else $('#confirm').textContent=fixed?'確認暫停':'確認並查看回應'
  }
  update()
  document.querySelectorAll('[data-feel]').forEach(el=>el.onclick=()=>{
   const k=el.dataset.feel
   if(k==='未定')state.chosen=[]
   else if(state.chosen.includes(k))state.chosen=state.chosen.filter(t=>t!==k)
   else if(k==='中性')state.chosen=['中性']
   else state.chosen=state.chosen.filter(t=>t!=='中性').concat(k)
   state.confirmed=false;update();result()
  })
  if($('#pref'))$('#pref').onchange=e=>{state.pref=e.target.value;state.confirmed=false;update();result()}
  if($('#restore'))$('#restore').onclick=()=>{Object.assign(state,{...initial(c),history:state.history});edit();result()}
  $('#confirm').onclick=()=>{
   if(state.confirmed)return
   const r=query(c,state.chosen,state.pref)
   state.confirmed=true;state.history.push(r)
   sessions.set(c.id,JSON.parse(JSON.stringify(state)))
   edit();result()
   if($('#reply').getBoundingClientRect().bottom>innerHeight)$('#result').scrollIntoView({block:'center'})
  }
 }
 edit();result()
}
function about(){
 document.title='判讀方式｜句讀'
 main.innerHTML=`<div class="guide"><div class="crumb"><a href="#home">← 回案例庫</a></div>
 <div class="over">關於句讀</div><h1>感受是線索，怎麼回應要先聽對方。</h1>
 <section class="box"><h2>情緒和偏好分開看</h2><p>「我好挫折」是說話者的自述。「不知道來不來得及」可能是擔憂，也可能只在估時間。畫面會保留兩段原文，讓你選擇要不要採用這項推測。</p><a href="#case/E001">比較兩種線索 →</a></section>
 <section class="box"><h2>當對方想暫停</h2><p>只看到「算了，先這樣。」還不足以判斷對方是生氣或難過，但這段話已表達想先結束對話。此時不追問，等對方自己補充。</p><a href="#case/E006">看看沒有情緒標籤的案例 →</a></section>
 <section class="box"><h2>回覆是怎麼來的？</h2><p>這是期末系統的案例原型。範例由 AI 協助編寫並預先標出候選與證據。瀏覽時會在本頁查詢情境、事件、情緒與偏好的關係，依偏好找到策略，再套用相應的句型。沒有即時連線到大型語言模型，也不會分析私人對話。</p>
 <p>七類情緒為${emotions.join('、')}。線索不足時保留「未定」。確認一次後再改偏好，可以比較兩次的回覆。紀錄只存在這個分頁的記憶體，重新整理就會清除。</p>
 <a href="https://github.com/i113154109/fastener-check/tree/main/week09" target="_blank" rel="noopener">查看資料與開發規則 ↗</a></section></div>`
}
function render(){
 const route=location.hash.slice(1)||'home'
 if(route==='main'){main.focus();return}
 current=route
 $('#libraryLink').classList.toggle('active',route!=='about')
 $('#aboutLink').classList.toggle('active',route==='about')
 const record=cases.find(c=>route==='case/'+c.id)
 if(route==='home')home()
 else if(route==='about')about()
 else if(record)detail(record)
 else main.innerHTML='<div class="empty"><h2>找不到這則案例</h2><a href="#home">返回案例庫 →</a></div>'
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',render)
$('.skip').onclick=e=>{e.preventDefault();main.focus()}
render()
})()
