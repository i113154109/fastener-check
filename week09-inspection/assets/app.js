'use strict';
const $=id=>document.getElementById(id), clip=txt=>String(txt).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const current=document.body.dataset.case, base=current?'../':'', url=id=>base+'cases/'+id+'.html';
const by=id=>CASES.find(c=>c.id===id);
const home=base+'index.html', catalog=home+'#catalog';
const mm=r=>r.length+(r.unit?' mm':'（未寫單位）');
const labels=['時間','編號','頭下長度','尺寸判定','AOI','人工外觀','交接待辦'];
const jobs=['覆核尺寸','複判外觀','補登時間','補登型號','確認單位'];
const none='沒有列管待辦';
const chip=(s,cls='')=>`<span class="pill ${cls}">${s}</span>`;
const items=r=>r.jobs.length?r.jobs.map(x=>chip(x,'warm')).join(''):chip(none,'gray');
const header=`<header><a class="brand" href="${home}"><i></i>交班之前</a><nav><a href="${catalog}">案例目錄</a><a href="${base}index.html#rules">判讀規則</a></nav></header>`;
const footer=`<div class="foot"><span>扣件巡檢案例簿　／　自編模擬資料，僅供交接練習。</span><a href="${base}AGENTS.md">閱讀專案手冊 ↗</a></div>`;
function screw(r){
 return `<svg viewBox="0 0 490 245" role="img" aria-label="頭下長度 ${mm(r)}，從頭部下方量到螺絲尾端">
 <defs><linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#b7e2dc"/><stop offset=".2" stop-color="#598696"/><stop offset=".48" stop-color="#345767"/><stop offset=".85" stop-color="#274454"/><stop offset="1" stop-color="#618c97"/></linearGradient></defs>
 <g stroke="#b5d8df" stroke-width="1.6" stroke-linejoin="round" fill="url(#metal)">
 <path d="M80 69 L117 69 121 73V175L117 179H80L69 168V80Z"/>
 <path d="M69 95L121 90V158L69 152Z" fill="#467486"/><path d="M69 95L121 90H69M69 152L121 158" fill="none"/>
 <path d="M121 95H417L430 108V140L417 153H121Z"/>
 <path d="M121 88H132V160H121Z"/>
 ${Array.from({length:16},(_,i)=>`<path d="M${214+i*12} 95l16 58 6 -1 -16 -57Z" stroke="#bddedc" fill="#618892"/>`).join('')}
 <path d="M44 124H452" stroke-dasharray="14 5 2 5" opacity=".58"/></g>
 <g stroke="#9ae1c9" stroke-width="1.3" fill="#9ae1c9"><path d="M121 31V64M430 31V99M121 47H430"/><path d="M121 47l10 4v-8ZM430 47l-10 4v-8Z"/></g>
 <g fill="#a6ead3" font-size="16" font-weight="650" text-anchor="middle"><text x="275" y="34">頭下長度　${mm(r)}</text></g>
 <g fill="#cfdee2" font-size="14"><text x="69" y="212">${r.id}　示意圖</text><text x="430" y="212" text-anchor="end">規格 19.90 – 20.10 mm</text></g>
 </svg>`;
}
const rules=`<section id="rules" class="panel"><h2>交接時，分三件事看</h2>
<details><summary>S01　頭下長度怎麼判定？</summary><p>練習規格為 19.90～20.10 mm。兩端都算符合。超過上限或低於下限，才需要覆核尺寸。單位沒寫，先確認，暫不判定。</p></details>
<details><summary>S02　AOI 警示等於外觀有問題嗎？</summary><p>AOI 是自動光學檢測。警示和人工判讀分開記錄。只有人工欄寫「待複判」時，才要保留原始影像與編號，交由人工複判。「未提供」也不能當成外觀合格。</p></details>
<details><summary>S03　交接時要留幾項待辦？</summary><p>每件都要分別看尺寸、外觀和資料是否完整。缺時間或型號要各自補登。兩項都需要處理，就一起交代，不能只留其中一項。</p></details>
<a class="small" href="docs/rules.md">查看三項規則原文 ↗</a></section>`;
function index(){
 const a=by('R02'),other=CASES.find(r=>r.id!==a.id&&r.unit===a.unit&&r.model===a.model&&r.aoi===a.aoi&&r.visual===a.visual&&r.length==='20.11');
 $('app').innerHTML=header+`<section class="hero"><div class="intro"><div class="kicker">扣件巡檢案例簿　 /　快速練習</div><h1>尺寸剛好 20.10 mm，<br>就能放心交班嗎？</h1><p>試著當一次接班工程師。看完巡檢紀錄，<br>挑出還要處理的事，再回頭核對依據。</p><div class="actions"><a class="btn" href="${url('R02')}">從 R02 開始　→</a><a class="btn alt" href="#catalog">全部 ${CASES.length} 則</a></div></div><div class="technical">${screw(a)}</div></section>
${other?`<div class="compare">${[a,other].map((r,i)=>`<a href="${url(r.id)}"><div><span class="mono">${r.id}　${i?'對照案例':'原始案例'}</span><strong>${mm(r)}</strong></div><b>${i?'多了 0.01 mm，待辦也會變嗎？':'外觀待複判，先看這一件。'}</b><span class="arrow">→</span></a>`).join('')}</div>`:''}
<section id="catalog" class="section line"><div><h2>巡檢案例目錄</h2><p class="small">依生產日期及型號分組。點選任一筆，練習交接。</p></div><span aria-live="polite" id="count" class="kicker"></span></section>
<div class="filters"><input id="q" type="search" placeholder="搜尋編號、日期、型號或關鍵字" aria-label="搜尋案例">
<select id="model" aria-label="產品型號"><option value="">所有型號</option>${[...new Set(CASES.map(r=>r.model||'未提供'))].sort().map(m=>`<option>${m}</option>`).join('')}</select>
<select id="job" aria-label="待辦類型"><option value="">全部待辦狀態</option><option value="many">兩項以上待辦</option>${jobs.concat(none).map(j=>`<option>${j}</option>`).join('')}</select><button class="alt" id="clear">清除篩選</button></div>
<div id="list"></div><div class="section"></div>`+rules+footer;
 function render(){
  const q=$('q').value.trim().toLowerCase(),m=$('model').value,j=$('job').value;
  const rows=CASES.filter(r=>(!m||m===(r.model||'未提供'))&&(!j||(j==='many'?r.jobs.length>1:j===none?!r.jobs.length:r.jobs.includes(j)))&&[r.id,r.question,r.date,r.model||'未提供',r.time||'未提供',r.length,r.visual,r.verdict].join(' ').toLowerCase().includes(q));
  $('count').textContent=`${rows.length} 件　/　${rows.reduce((s,r)=>s+r.jobs.length,0)} 項待辦`;
  const groups=new Map();
  for(const r of rows){const key=r.date+'|'+(r.model||'未提供');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(r)}
  $('list').innerHTML=[...groups.values()].map(g=>`<div class="group"><div class="ghead"><h3>${g[0].date.replaceAll('-','/')}<span>型號 ${g[0].model||'未提供'}</span></h3><span class="small">${g.length} 件</span></div><div class="row headrow">${labels.map(l=>'<span>'+l+'</span>').join('')}</div>
  ${g.map(r=>`<a class="row" href="${url(r.id)}">${[r.time||'未提供','<b>'+r.id+'</b>',mm(r),r.verdict,r.aoi,r.visual,items(r)].map((v,i)=>`<span data-name="${labels[i]}">${v}</span>`).join('')}<span class="arrow">→</span></a>`).join('')}</div>`).join('')||'<div class="panel">找不到符合的案例。請試試其他關鍵字，或按「清除篩選」。</div>';
 }
 for(const id of ['q','model','job'])$(id).oninput=render;
 $('clear').onclick=()=>{for(const id of ['q','model','job'])$(id).value='';render();$('q').focus()};
 render();
}
function detail(){
 const r=by(current);
 if(!r){$('app').innerHTML=header+'查無此案例，請回到案例目錄。';return}
 const ordered=[...CASES].sort((a,b)=>a.id.localeCompare(b.id)),i=ordered.indexOf(r);
 const alt=CASES.find(x=>x.id!==r.id&&x.aoi===r.aoi&&x.visual===r.visual&&x.model===r.model&&x.unit===r.unit&&[x.length,r.length].sort().join(',')==='20.10,20.11');
 const look=r.visual==='待複判'?'保留原始影像及樣本編號，交由人工複判。':r.visual==='未提供'?'沒有人工外觀紀錄，不能推定外觀合格。':'已記錄人工結果，不再重複安排複判。';
 const miss=[!r.model&&'型號',!r.time&&'時間'].filter(Boolean);
 const msg=`${r.id}｜${r.date} ${r.time||'時間未提供'}，型號${r.model||'未提供'}。頭下長度 ${mm(r)}，${r.gap}AOI ${r.aoi}，人工外觀${r.visual}。${look}${miss.length?'請補登'+miss.join('及')+'。':''}`;
 $('app').innerHTML=header+`<section class="hero sub"><div class="intro"><div class="kicker">案例 ${r.id}　 /　型號 ${r.model||'未提供'}</div><h1>${clip(r.question)}</h1><p>生產日期　${r.date.replaceAll('-','/')}　・　時間　${r.time||'未提供'}</p></div><div class="technical">${screw(r)}</div></section>
 <div class="layout"><section class="panel"><h3>01　讀原始紀錄</h3><p class="small">上下限都算符合。尺寸和外觀要分開看。</p><dl>
 ${[['頭下長度',mm(r)],['練習規格','19.90～20.10 mm'],['AOI 自動光學檢測',r.aoi],['人工外觀',r.visual]].map(x=>`<div><dt>${x[0]}</dt><dd>${x[1]}</dd></div>`).join('')}</dl></section>
 <section class="panel"><h3>02　下一班要做什麼？</h3><p class="small">可複選。選擇後按「核對答案」。</p>
 <form id="quiz"><div class="choices">${jobs.concat(none).map(j=>`<label class="choice"><input type="checkbox" value="${j}">${j}</label>`).join('')}</div>
 <div class="actions"><button type="submit">核對答案　→</button><button type="reset" class="alt">重選</button></div></form><div id="feedback" role="status" hidden></div></section></div>
 <section class="panel" id="result" hidden><div class="line"><h3>03　這一件有 ${r.jobs.length} 項待辦</h3><div>${items(r)}</div></div>
 <details open><summary>S01　尺寸｜${r.verdict}</summary><p>${r.gap}</p></details>
 <details open><summary>S02　外觀｜${r.visual}</summary><p>AOI ${r.aoi}。${look}</p></details>
 <details open><summary>S03　交接｜${miss.length?'缺'+miss.join('和'):'時間與型號齊全'}</summary><p>${miss.length?'請補登'+miss.join('和')+'，其餘資料照原紀錄。':'保留日期、時間、型號及編號，逐項記下待辦。'}待辦只供交接練習，不代表可以放行。</p></details>
 <div class="copy"><h3>交接文字</h3><p id="text">${msg}</p><div class="actions"><button id="copy">複製交接文字</button><span id="copied" aria-live="polite"></span>${alt?`<a class="btn alt" href="${url(alt.id)}">對照 ${alt.id}　${mm(alt)} →</a>`:''}</div></div>
 <div class="links" style="margin-top:15px"><a href="../raw/${r.id}.json">查看本筆原文</a><a href="../docs/rules.md">S01～S03 規則原文</a></div></section>
 <div class="btm">${i?`<a href="${url(ordered[i-1].id)}">← ${ordered[i-1].id}</a>`:'<span></span>'}<a href="${catalog}">回案例目錄</a>${i<ordered.length-1?`<a href="${url(ordered[i+1].id)}">${ordered[i+1].id} →</a>`:'<span></span>'}</div>`+footer;
 const all=Array.from(document.querySelectorAll('#quiz input'));
 const reset=()=>{$('result').hidden=$('feedback').hidden=true;$('copied').textContent=''};
 $('quiz').onchange=e=>{if(e.target.checked)for(const item of all)if((item.value===none)!==(e.target.value===none))item.checked=false; reset()};
 $('quiz').onreset=reset;
 $('quiz').onsubmit=e=>{
  e.preventDefault();
  const picked=all.filter(a=>a.checked).map(a=>a.value),wanted=r.jobs.length?r.jobs:[none],missing=wanted.filter(x=>!picked.includes(x)),extra=picked.filter(x=>!wanted.includes(x)),ok=!missing.length&&!extra.length;
  const fb=$('feedback');fb.hidden=false;fb.className='note'+(ok?' ok':'');
  fb.textContent=!picked.length?'先選一項再核對。如果都不需要，請勾選「沒有列管待辦」。':ok?'答對了！可以往下核對每一項依據。':[missing.length?'漏選了「'+missing.join('、')+'」。':'',extra.length?'多選了「'+extra.join('、')+'」。':''].join('');
  if(!picked.length)return;
  $('result').hidden=false;fb.scrollIntoView({block:'nearest'});
 };
 $('copy').onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText(msg);ok=true}catch{const range=document.createRange();range.selectNodeContents($('text'));const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);try{ok=document.execCommand('copy')}catch{}}
 $('copied').textContent=ok?'已複製':'已選取文字，請手動複製'};
}
if(current)detail();else index();
// 線上版開啟 GitHub 預覽，離線版保留相對路徑。
if(location.hostname.endsWith('.github.io')){
 const docs='https://github.com/i113154109/fastener-check/blob/main/week09-inspection/';
 for(const link of document.querySelectorAll('a[href$=".md"], a[href$=".json"]')){
  link.href=docs+link.getAttribute('href').slice(base.length);
 }
}
if(location.hash==='#catalog'||location.hash==='#rules')requestAnimationFrame(()=>$(location.hash.slice(1))?.scrollIntoView());
