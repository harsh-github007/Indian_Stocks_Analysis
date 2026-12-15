import {masthead,spark} from './graphics.mjs'
masthead()
import {panels} from './panels.mjs'
let research,tools
import {replay,yearly} from './model.mjs'
const el=id=>document.getElementById(id)
const pct=x=>(100*x).toFixed(2)+'%'
const pp=x=>(x>=0?'+':'')+(100*x).toFixed(2)+' pp'
const rupees=x=>'₹'+Math.round(x*100000).toLocaleString('en-IN')
const month=s=>new Date(s+'T00:00:00Z').toLocaleString('en-GB',{month:'short',year:'numeric',timeZone:'UTC'})
const slider=el('month'),skip=el('skip'),strategy=el('strategy')
let data,stocks,a,b,draw=false,page,download
function table(id,head,rows){
  const tr=(row,t)=>'<tr>'+row.map(x=>'<'+t+'>'+x+'</'+t+'>').join('')+'</tr>'
  el(id).innerHTML='<table><thead>'+tr(head,'th')+'</thead><tbody>'+rows.map(row=>tr(row,'td')).join('')+'</tbody></table>'
}
function stats(id,pairs){
  el(id).innerHTML=pairs.map(([k,v])=>'<span>'+k+'<b>'+v+'</b></span>').join('')
}
function inspect(){
  const index=+slider.value,r=a.rows[index],n=b.rows[index]
  el('date').textContent=month(r.date)
  stats('detail',[['Strategy',rupees(r.wealth)],['Nifty 50',rupees(n.wealth)],['Month return',pct(r.ret)],['Nifty return',pct(n.ret)],['Strategy drawdown',pct(r.drawdown)]])
  el('difference').textContent=rupees(Math.abs(r.wealth-n.wealth))+(r.wealth>=n.wealth?' ahead of':' behind')+' Nifty at this point.'
  el('cursor').setAttribute('transform','translate('+el('pt'+index).dataset.x+',0)')
  for(const k of [0,1])el('dot'+k).setAttribute('cy',el('pt'+index).getAttribute('data-y'+k))
}
function plot(animate){
  const box=el('plot'),w=Math.max(300,box.clientWidth),h=w<520?235:295
  const series=[a,b].map(s=>[draw?0:1,...s.rows.map(r=>draw?r.drawdown:r.wealth)])
  const lo=draw?Math.min(-.01,...series.flat()):0,hi=draw?0:Math.max(...series.flat())
  const x=i=>55+(w-83)*i/a.rows.length,y=v=>13+(h-48)*(hi-v)/(hi-lo)
  let s='<svg role="img" aria-label="Strategy and Nifty 50 monthly comparison" viewBox="0 0 '+w+' '+h+'">'
  for(let i=0;i<=4;i++){
    const v=lo+i*(hi-lo)/4
    s+='<line x1="55" x2="'+(w-28)+'" y1="'+y(v)+'" y2="'+y(v)+'"/><text x="49" text-anchor="end" y="'+(y(v)+4)+'">'+(draw?(100*v).toFixed(1)+'%':'₹'+v.toFixed(2)+'L')+'</text>'
  }
  const ticks=w<520?2:4
  for(let i=0;i<=ticks;i++){
    const j=Math.round((a.rows.length-1)*i/ticks)
    s+='<text x="'+x(j+1)+'" text-anchor="middle" y="'+(h-9)+'">'+month(a.rows[j].date)+'</text>'
  }
  s+='<defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="#ff945c" stop-opacity=".23"/><stop offset="1" stop-color="#ff945c" stop-opacity="0"/></linearGradient></defs>'
  s+='<path fill="url(#wash)" d="M'+series[0].map((v,i)=>x(i)+','+y(v)).join(' L')+'L'+x(a.rows.length)+','+y(0)+'L55,'+y(0)+'Z"/>'
  series.forEach((arr,k)=>{
    s+='<path class="curve '+(animate?'draw':'')+'" pathLength="1" stroke="var(--'+(k?'b':'a')+')" d="M'+arr.map((v,i)=>x(i)+','+y(v)).join(' L')+'"/>'
  })
  a.rows.forEach((r,i)=>{s+='<g id="pt'+i+'" data-x="'+x(i+1)+'" data-y0="'+y(series[0][i+1])+'" data-y1="'+y(series[1][i+1])+'"/>'})
  box.innerHTML=s+'<g id="cursor"><path stroke="#69685e" stroke-dasharray="3 4" d="M0 10V'+(h-32)+'"/><circle id="dot0" r="5" fill="var(--a)"/><circle id="dot1" r="5" fill="var(--b)"/></g></svg>'
  box.onpointermove=box.onclick=e=>{
    slider.value=Math.round((e.clientX-box.getBoundingClientRect().left-55)*a.rows.length/(w-83))-1
    inspect()
  }
  inspect()
}
function screen(){
  const field=el('sort').value
  const rows=stocks.list.filter(r=>r.sym.includes(el('search').value.trim().toUpperCase())).sort((l,r)=>(l[field]-r[field])*(['vol','rank'].includes(field)?1:-1))
  el('found').textContent=rows.length+' of '+stocks.list.length
  table('list',['Rank','Symbol','252 sessions','Price','Momentum','Volatility','From high','Turnover (₹ cr)'],rows.map(r=>[r.rank,'<button>'+r.sym+'</button>',spark(research.records[r.sym].closes),'₹'+r.price.toFixed(2),pct(r.m12),pct(r.vol),pct(r.off_high),r.turnover_cr.toFixed(1)]))
  el('list').querySelectorAll('button').forEach(b=>b.onclick=()=>{
    tools.company(b.textContent)
    el('company').scrollIntoView({block:'nearest'})
  })
  el('company').hidden=!rows.length
  if(rows.length)tools.company(rows[0].sym)
  const fields=['rank','sym','price','m12','vol','off_high','turnover_cr']
  download=[fields,...rows.map(r=>fields.map(f=>r[f]))]
}
function render(){
  if(page==='basket')return tools.portfolio()
  if(page==='ranks')return screen()
  if(page==='method')return
  const dates=data.labels,key=strategy.value
  const [start,end]=[['','z'],['','2021'],['2021','z'],[dates.at(-36),'z'],[dates.at(-12),'z']][el('period').selectedIndex]
  a=replay(data,key,start,end);b=replay(data,'NIFTY',start,end)
  if(page==='risk')return tools.risk(a,b)
  const s=page==='stress'?replay(data,key,start,end,+skip.value):a
  download=[['date','series','return','set_to_zero','growth','drawdown','nifty_growth','nifty_drawdown'],...s.rows.map((r,i)=>[r.date,key,r.ret,r.excluded,r.wealth,r.drawdown,b.rows[i].wealth,b.rows[i].drawdown])]
  if(page==='stress'){
    el('count').value=s.removed.length
    el('stressText').textContent='With '+s.removed.length+' positive months set to zero, annualized growth changes from '+pct(a.annual)+' to '+pct(s.annual)+'.'
    const tests=[...new Set([0,1,3,5,10,+skip.value])].sort((x,y)=>x-y).map(k=>[k,replay(data,key,start,end,k)])
    const scale=Math.max(.001,...tests.map(t=>Math.abs(t[1].annual)))
    el('bars').innerHTML=tests.map(([k,r])=>'<div class="'+(k===+skip.value?'selected':'')+'"><span>Remove '+r.removed.length+'</span><i class="'+(r.annual<0?'negative':'')+'" style="width:'+Math.abs(r.annual)*100/scale+'%"></i><b>'+pct(r.annual)+'</b></div>').join('')
    stats('impact',[['Final value',rupees(s.wealth)],['Worst drawdown',pct(s.worst)],['Nifty CAGR',pct(b.annual)]])
    table('excluded',['Month','Original return','Nifty return'],s.removed.map(r=>[month(r.date),pct(r.ret),pct(b.rows[s.rows.indexOf(r)].ret)]))
    return
  }
  slider.max=a.rows.length-1;slider.value=slider.max
  el('label').textContent=['Momentum','With fundamentals','Equal weight'][strategy.selectedIndex]
  el('title').textContent=draw?'Loss from prior peak':'Growth of ₹1 lakh'
  el('mode').textContent=draw?'Show growth':'Show drawdown'
  el('story').textContent=month(a.rows[0].date)+' – '+month(a.rows.at(-1).date)+' · '+a.rows.length+' monthly returns · ₹1 lakh starting capital'
  el('performance').querySelector('h1').textContent=key==='A'?'Momentum vs. Nifty 50':'Strategy comparison'
  stats('metrics',[['Strategy CAGR',pct(a.annual)],['Nifty CAGR',pct(b.annual)],['Annualized difference',pp(a.annual-b.annual)],['Worst drawdown',pct(a.worst)]])
  const u=yearly(a.rows),v=yearly(b.rows)
  table('years',['Year','Strategy','Nifty 50','Difference'],Object.keys(u).map(k=>[k,pct(u[k]-1),pct(v[k]-1),pp(u[k]-v[k])]))
  plot(true)
}
function route(){
  const pages=[...document.querySelectorAll('main section')]
  page=pages.find(p=>'#'+p.id===location.hash)?.id||'performance'
  pages.forEach(p=>p.hidden=p.id!==page)
  document.querySelectorAll('nav a').forEach(x=>x.setAttribute('aria-current',x.hash==='#'+page?'page':'false'))
  el('controls').hidden=['method','ranks','basket'].includes(page)
  el('export').disabled=page==='method'
  render();window.scrollTo(0,0)
}
try{
  [data,stocks,research]=await Promise.all(['curves','shortlist','research'].map(async name=>(await fetch(name+'.json')).json()))
  tools=panels({stocks,research,table,stats,save:rows=>download=rows})
  el('window').onchange=render
  document.querySelector('main').hidden=false
  el('status').hidden=true
  strategy.onchange=el('period').onchange=skip.oninput=render
  el('search').oninput=el('sort').onchange=screen
  slider.oninput=inspect
  el('mode').onclick=()=>{draw=!draw;render()}
  window.onhashchange=route
  window.onresize=()=>{if(page==='performance')plot(false);if(page==='risk')render()}
  el('export').onclick=()=>{
    const link=document.createElement('a')
    link.download='nse-'+page+'.csv'
    link.href=URL.createObjectURL(new Blob([download.map(row=>row.join(',')).join('\n')],{type:'text/csv'}))
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)
  }
  route()
}catch(error){
  el('status').hidden=false;el('status').textContent='Cannot load results. Check the three JSON files and reload.'
  console.error(error)
}
