import {replay,leadMonths,yearly} from './model.mjs'
import {el,pct,points,num,lakh,month,monthName,count,ink,table} from './dom.mjs'
import {growth} from './charts.mjs'

export const strategies={
  A:{name:'Momentum',label:'Momentum',story:'Each month the model holds the 20 shares on India’s National Stock Exchange with the strongest past return for their volatility. It moves to cash when the Nifty 50 is below its <span class="keep">200-session</span> average.'},
  B:{name:'Momentum with fundamentals',label:'With fundamentals',story:'This version ranks only companies with sales growth of at least 15%, a profit, and debt to equity of 1.5 or less. It uses the same cash rule.'},
  EW:{name:'Equal weighting',label:'Equal weight',story:'This version holds every share that passes the price and trading screen, in equal amounts. It has no ranking and no cash rule.'}
}
let page,chart,taken=0

// start: 'all' opens with the marked months out, 'same' keeps what the reader took out.
export function result(state,save,start){
  const {data,key,from,to}=state,{name,label,story}=strategies[key]
  const own=replay(data,key,from,to),index=replay(data,'NIFTY',from,to)
  const needed=leadMonths(data,key,from,to),gains=own.rows.filter(r=>r.ret>0).length
  const listed=needed===0?0:Math.min(gains,Math.max(needed??0,5))
  const stripped=replay(data,key,from,to,listed)
  const best=stripped.removed.map(r=>stripped.rows.indexOf(r)),marked=best.slice(0,needed??0)
  const lead=own.annual-index.annual
  page={state,save,own,index,best,marked,needed,name,label}

  const without=needed===1?'its best month':`its ${count(needed)} best months`
  el('headline').innerHTML=(lead>0
    ?[`${name} beat the Nifty 50 by ${num(100*lead)} points a year.`,needed?`Without ${without}, it would not have.`:'']
    :[`${name} trailed the Nifty 50 by ${num(-100*lead)} points a year.`]).map(line=>`<span>${line}</span> `).join('')
  el('story').innerHTML=`${story} In a backtest from ${month(own.rows[0].date)} to ${month(own.rows.at(-1).date)}, ₹1 lakh (₹100,000) became <strong>${lakh(own.wealth)}</strong>, or ${pct(own.annual)} a year ${key==='EW'?'with no trading costs taken off':'after trading costs'}. The Nifty 50 made it <strong>${lakh(index.wealth)}</strong>, or ${pct(index.annual)} a year.`

  el('key').innerHTML=marked.length?`<mark>Yellow</mark> marks ${without}.`:''
  el('exhibit').classList.toggle('no-lead',!listed)
  el('taking').hidden=!listed
  chart=growth(el('plot'),{rows:own.rows,index:index.rows,stripped:stripped.rows,marked,name:label,cash:key!=='EW',onRead:read})
  el('month').max=own.rows.length-1
  el('month').value=own.rows.length-1
  el('month').oninput=e=>chart.read(+e.target.value)
  if(listed)list(listed)
  else el('best').replaceChildren()
  take(start==='all'?needed??0:start==='same'?Math.min(taken,listed):0,false)
}

function read(i){
  const {index,name}=page
  if(i==null){el('reading').textContent=(chart.doubling?'Each gridline is double the one below it. ':'')+'Hover or tap the chart to read a month.';return}
  el('month').value=i
  const r=page.run.rows[i],n=index.rows[i]
  const moved=(v,still)=>v>0?`rose ${pct(v)}`:v<0?`fell ${pct(-v)}`:still
  el('reading').innerHTML=`<strong>${month(r.date)}</strong> ${name} ${moved(r.ret,page.state.key==='EW'?'was flat':'was in cash')}${r.excluded?', and is taken out here':''}. The Nifty 50 ${moved(n.ret,'was flat')}. ₹1 lakh stood at ${lakh(r.wealth)} and ${lakh(n.wealth)}.`
  el('month').setAttribute('aria-valuetext',el('reading').textContent)
}

// The best months in order, with the growth that is left as each one goes.
function list(length){
  const {state,own,index,best,marked}=page
  const left=Array.from({length:length+1},(_,k)=>replay(state.data,state.key,state.from,state.to,k).annual)
  const lo=Math.min(0,...left,index.annual),hi=Math.max(0,...left,index.annual),at=v=>100*(v-lo)/(hi-lo)
  const bar=v=>`<i class="${v<=index.annual?'behind':''}" style="left:${at(Math.min(0,v)).toFixed(1)}%;width:${Math.abs(at(v)-at(0)).toFixed(1)}%"></i>`
  for(const id of ['best','indexMark'])el(id).style.setProperty('--index',at(index.annual).toFixed(1)+'%')
  el('best').innerHTML=left.map((v,k)=>{
    const r=k&&own.rows[best[k-1]]
    const when=k?`<span class="when">${k<=marked.length?`<mark>${month(r.date)}</mark>`:month(r.date)}</span><span class="gain">${points(r.ret,1)}%</span>`:'<span class="when all">Every month kept</span>'
    return `<label><input type="radio" name="taken" value="${k}">${when}<span class="bar">${bar(v)}</span><span class="left">${pct(v)}</span></label>`
  }).join('')
  el('best').onchange=e=>take(+e.target.value,true)
  el('best').onpointerover=e=>chart.read(best[(e.target.closest('label')?.firstChild.value??0)-1])
  el('best').onpointerleave=()=>chart.read(null)
  el('indexMark').textContent=`Nifty 50, ${pct(index.annual)}`
}

function take(k,animate){
  const {state,own,index,needed,name,label}=page
  const run=k?replay(state.data,state.key,state.from,state.to,k):own
  taken=k
  page.run=run
  chart.show(run.rows,k,animate)
  read(null)
  // On a narrow screen these stand in for the labels at the end of each line.
  el('ends').innerHTML=[[k?`Without ${k} month${k>1?'s':''}`:label,run],['Nifty 50',index]].map(([n,r])=>`<div><dt>${n}</dt><dd>${lakh(r.wealth)}</dd><dd>${pct(r.annual)} a year</dd></div>`).join('')
  el('best').querySelectorAll('label').forEach((row,j)=>{
    row.classList.toggle('out',j>0&&j<=k)
    row.firstChild.checked=j===k
  })
  const all=el('takeAll')
  all.textContent=k?'Put them back':needed===1?'Take it out':`Take out all ${count(needed)}`
  all.onclick=()=>take(k?0:needed,true)
  el('left').textContent=k
    ?`Without its ${k===1?'best month':count(k)+' best months'}, ${name[0].toLowerCase()+name.slice(1)} grew ${pct(run.annual)} a year. The Nifty 50 grew ${pct(index.annual)} with every month kept.`
    :'Pick a month. It goes, and so does every better month above it.'
  months()
  page.save([['date','series','return','set_to_zero','growth','drawdown','nifty_growth','nifty_drawdown'],
    ...run.rows.map((r,i)=>[r.date,state.key,r.ret,r.excluded,r.wealth,r.drawdown,index.rows[i].wealth,index.rows[i].drawdown])])
}

// Every month as a table. Years run down a wide screen and across a narrow one.
export function months(){
  const {run,index,marked,state}=page,view=el('view').value,narrow=innerWidth<700
  const cells={},years=[...new Set(run.rows.map(r=>r.date.slice(0,4)))]
  run.rows.forEach((r,i)=>{
    const other=index.rows[i].ret,value=view==='index'?other:view==='gap'?(r.excluded?0:r.ret)-other:r.ret
    let s=view==='own'&&state.key!=='EW'&&r.ret===0?'<span class="cash">cash</span>':ink(num(100*value,1))
    if(view!=='index'&&marked.includes(i))s=`<mark class="${r.excluded?'out':''}">${r.excluded?`<s>${s}</s>`:s}</mark>`
    else if(view!=='index'&&r.excluded)s=`<s>${s}</s>`
    cells[r.date.slice(0,4)+'-'+(+r.date.slice(5,7)-1)]=s
  })
  const u=yearly(run.rows),v=yearly(index.rows),digits=narrow?0:1
  const total=y=>[ink(num(100*(u[y]-1),digits)),ink(num(100*(v[y]-1),digits)),ink(points(u[y]-v[y],digits))]
  const twelve=Array.from({length:12},(_,m)=>m)
  if(narrow){
    const totals=years.map(total)
    table(el('months'),['',...years.map(y=>'’'+y.slice(2))],[
      ...twelve.map(m=>[monthName(m),...years.map(y=>cells[y+'-'+m]??'')]),
      ...['Year','Nifty','Gap'].map((h,j)=>[h,...totals.map(t=>t[j])])])
  }else table(el('months'),['',...twelve.map(monthName),'Year','Nifty 50','Gap'],years.map(y=>[y,...twelve.map(m=>cells[y+'-'+m]??''),...total(y)]))
  el('months').firstChild.className=narrow?'across':'down'
}
