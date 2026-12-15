import {allocation} from './graphics.mjs'
import {diagnostics,rolling,uncertainty,episodes,basket,mean,marketModel,holdout} from './analysis.mjs'
const el=id=>document.getElementById(id)
const pct=v=>v==null?'—':(v*100).toFixed(2)+'%'
const num=v=>v==null?'—':v.toFixed(2)
const points=v=>(100*v).toFixed(2)+' pp'
const stamp=s=>s==='Start'?s:s.slice(0,7)
const cell=v=>v==null?'—':v.toLocaleString('en-IN',{maximumFractionDigits:2})
function spreadChart(rows){
  const box=el('rolling'),width=Math.max(290,box.clientWidth),n=rows.length
  const step=(width-62)/n,mid=123,h=Math.max(.001,...rows.map(r=>Math.abs(r.spread)))
  const x=i=>49+step*(i+.5)
  let svg='<svg viewBox="0 0 '+width+' 275" role="img" aria-label="Rolling annualized difference against Nifty">'
  for(const k of [-1,-.5,0,.5,1]){
    const y=mid-k*100
    svg+='<path d="M47 '+y+'H'+(width-12)+'" stroke="'+(k?'#dedbd2':'#73736d')+'"/><text x="42" text-anchor="end" y="'+(y+4)+'">'+(k*h*100).toFixed(1)+'</text>'
  }
  rows.forEach((r,i)=>{
    const height=100*Math.abs(r.spread)/h
    svg+='<rect x="'+(x(i)-Math.min(13,step*.42))+'" y="'+(mid-(r.spread>0?height:0))+'" width="'+Math.min(26,step*.84)+'" height="'+height+'" fill="'+(r.spread>=0?'var(--a)':'var(--b)')+'"/>'
  })
  const indices=n===1?[0]:n<5?[0,n-1]:[0,Math.floor(n/2),n-1]
  for(const i of indices)svg+='<text x="'+Math.min(width-29,x(i))+'" y="254" text-anchor="middle">'+stamp(rows[i].date)+'</text>'
  box.innerHTML=svg+'<path id="guide" d="M0 13V233" stroke="#25252b" stroke-dasharray="3 4"/></svg>'
  const slider=el('windowEnd')
  slider.max=n-1;slider.value=n-1;slider.disabled=n===1
  slider.oninput=()=>{
    const i=+slider.value,r=rows[i]
    el('guide').setAttribute('transform','translate('+x(i)+',0)')
    el('readout').textContent='Through '+stamp(r.date)+' · Strategy '+pct(r.strategy)+' · Nifty '+pct(r.index)+' · Gap '+points(r.spread)
  }
  box.onclick=box.onpointermove=e=>{
    slider.value=Math.floor((e.clientX-box.getBoundingClientRect().left-49)/step)
    slider.oninput()
  }
  slider.oninput()
}
export function panels({stocks,research,table,stats,save}){
  const names=stocks.list.map(r=>r.sym)
  let selected=names.slice(0,5),focus=names[0]
  function risk(a,b){
    const x=a.rows.map(r=>r.ret),y=b.rows.map(r=>r.ret)
    const win=el('window')
    for(const o of win.options)o.disabled=+o.value>x.length
    if(+win.value>x.length)win.value='12'
    const rows=rolling(a,b,+win.value),gaps=rows.map(r=>r.spread)
    const wins=gaps.filter(v=>v>0).length
    el('riskStory').textContent='The strategy beat Nifty in '+wins+' of '+rows.length+' overlapping '+win.value+'-month windows. The full selected period spans '+x.length+' months.'
    stats('ranges',[['Win rate',pct(wins/rows.length)],['Best gap',points(Math.max(...gaps))],['Mean gap',points(mean(gaps))],['Worst gap',points(Math.min(...gaps))]])
    spreadChart(rows)
    save([['window_end','months','strategy_cagr','nifty_cagr','gap'],...rows.map(r=>[r.date,win.value,r.strategy,r.index,r.spread])])
    function ratios(){
      const cash=Math.min(25,Math.max(0,+el('rf').value))/100
      const s=diagnostics(x,y,cash),n=diagnostics(y,y,cash)
      table('ratios',['Metric','Strategy','Nifty 50'],[
        ['Annual volatility','risk',pct],['Sharpe ratio','sharpe',num],['Sortino ratio','sortino',num],
        ['Beta to Nifty','beta',num],['Correlation','correlation',num],['Annual tracking error','tracking',pct],
        ['Information ratio','ir',num],['Monthly VaR · 95%','var',pct],['Monthly ES · 95%','es',pct]
      ].map(([label,k,fmt])=>[label,fmt(s[k]),fmt(n[k])]))
      const fit=marketModel(x,y,cash,+el('lags').value)
      const show=fit&&x.length>=36
      el('factor').hidden=!show
      el('lags').disabled=!show
      el('robust').hidden=!show
      if(show){
        const precise=v=>(v*100).toFixed(3)+'%'
        const sensitivity=[0,3,6,12].map(l=>[l,marketModel(x,y,cash,l)])
        const includes=r=>r.low<=0&&r.high>=0
        const changes=sensitivity.some(([,r])=>includes(r)!==includes(fit))
        table('robustTable',['Lags','Robust SE','t-statistic','Lower 95%','Upper 95%'],sensitivity.map(([l,r])=>[l,precise(r.se),num(r.t),precise(r.low),precise(r.high)]))
        stats('factor',[['Monthly alpha',pct(fit.alpha)],['Robust standard error',pct(fit.se)],['Alpha t-statistic',num(fit.t)],['R²',pct(fit.r2)]])
        el('inference').textContent='Approximate 95% interval for monthly alpha: '+precise(fit.low)+' to '+precise(fit.high)+'. '+(fit.low<=0&&fit.high>=0?'The range includes zero. ':'The range excludes zero. ')+(changes?'Whether the interval includes zero depends on the lag setting. ':'')+'The regression adjusts for Nifty exposure only.'
      }else el('inference').textContent='Select at least 36 months for the market regression.'
      el('tailNote').textContent='Tail estimates use the worst '+s.n+' of '+x.length+' months. '+(s.n<5?'The sample is small. ':'')+'The cash rate affects Sharpe and Sortino only.'
    }
    el('lags').onchange=ratios
    el('rf').onchange=()=>{el('rf').value=Math.min(25,Math.max(0,+el('rf').value));ratios()}
    ratios()
    function bounds(){
      const eligible=x.length>=36
      el('block').disabled=!eligible
      el('interval').hidden=!eligible
      if(!eligible){el('confidence').textContent='Select at least 36 months to see the resampling analysis.';return}
      const [low,median,high]=uncertainty(x,y,+el('block').value)
      stats('interval',[['Observed gap',points(a.annual-b.annual)],['2.5th percentile',points(low)],['Median',points(median)],['97.5th percentile',points(high)]])
      el('confidence').textContent=(low<=0&&high>=0?'The central 95% range includes zero. The historical lead can reverse in resampled periods.':'The central 95% range excludes zero.')+' Based on 2,000 paired resamples. This range describes the sample, not future returns.'
    }
    el('block').onchange=bounds;bounds()
    const falls=episodes(a.rows).slice(0,6)
    table('declines',['Peak','Trough','Loss','Recovery','Months below peak'],falls.map(r=>[stamp(r.peak),stamp(r.trough),pct(r.depth),r.recovered?stamp(r.recovered):'Open',r.months]))
  }
  function portfolio(){
    const add=el('add')
    add.replaceChildren(new Option(selected.length===10?'10 shares selected':'Add share…',''))
    for(const s of names)if(!selected.includes(s))add.add(new Option(s,s))
    add.disabled=selected.length>=10
    add.onchange=()=>{if(add.value){selected.push(add.value);portfolio()}}
    el('holdings').replaceChildren(...selected.map(s=>{
      const b=document.createElement('button')
      b.textContent=s+' ×';b.disabled=selected.length===1;b.setAttribute('aria-label','Remove '+s)
      b.onclick=()=>{selected=selected.filter(v=>v!==s);portfolio()}
      return b
    }))
    const days=+el('horizon').value,o=basket(research,selected,days,el('weight').value)
    stats('portfolio',[['Annual volatility',pct(o.volatility)],['Daily VaR · 95%',pct(o.var)],['Daily ES · 95%',pct(o.es)],['Aligned sessions',o.returns.length+' / '+days]])
    el('sample').textContent='Returns from '+o.observations[0].date+' to '+o.observations.at(-1).date+'. '+(days-o.returns.length)+' sessions excluded for missing prices. Tail estimates use '+o.n+' sessions.'
    table('drivers',['Share','Weight','Annual volatility','Variance share'],o.assets.map(r=>[r.symbol,pct(r.weight),pct(r.vol),pct(r.contribution)]))
    allocation(o.assets)
    function validate(){
      const {train,test,cap,models}=holdout(o.observations,+el('shrink').value)
      el('training').textContent='Weights use '+train.length+' sessions ending '+train.at(-1).date+'. The test covers the next '+test.length+' sessions. Minimum variance limits each position to '+pct(cap)+'.'
      table('validation',['Method','Training vol.','Test vol.','Worst test day','Effective holdings'],models.map(m=>[m.label,pct(m.fit),pct(m.observed),pct(m.worst),num(m.effective)]))
      const head=['Symbol',...models.map(m=>m.label)]
      const rows=selected.map((s,i)=>[s,...models.map(m=>m.w[i])])
      table('weights',head,rows.map(([s,...v])=>[s,...v.map(pct)]))
      el('weightCSV').onclick=()=>{
        const link=document.createElement('a')
        link.download='weights-'+train.at(-1).date+'.csv'
        link.href=URL.createObjectURL(new Blob([[head,...rows].map(r=>r.join(',')).join('\n')],{type:'text/csv'}))
        link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)
      }
      const diff=models[2].observed-models[0].observed
      el('validationNote').textContent='Minimum variance minus equal weight in the test period: '+points(diff)+' annualized volatility. The stock list uses end-of-period rankings, so selection hindsight remains.'
    }
    el('shrink').onchange=validate;validate()
    table('matrix',['Share',...selected],o.assets.map(r=>[r.symbol,...r.correlations.map(num)]))
    el('matrix').querySelectorAll('tbody tr').forEach((tr,i)=>o.assets[i].correlations.forEach((r,j)=>{
      tr.cells[j+1].style.backgroundColor='rgba('+(r>=0?'50,188,164':'240,110,70')+','+Math.abs(r)*.45+')'
    }))
    const losses=o.observations.map((r,i)=>[r.date,o.returns[i]]).sort((l,r)=>l[1]-r[1]).slice(0,5)
    table('losses',['Session','Basket return'],losses.map(([d,r])=>[d,pct(r)]))
    save([['date','basket_return',...o.assets.map(a=>a.symbol+'_weight_'+a.weight.toFixed(6))],...o.observations.map((r,i)=>[r.date,o.returns[i],...r.row])])
  }
  el('weight').onchange=el('horizon').onchange=portfolio
  el('restore').onclick=()=>{selected=names.slice(0,5);el('weight').value='equal';el('horizon').value='252';el('shrink').value='.25';portfolio()}
  function company(symbol=focus){
    focus=symbol
    const record=research.records[symbol]
    const member=selected.includes(symbol)
    el('company').innerHTML='<div class="row"><h2>'+symbol+'</h2><button id="include"></button><a href="#basket">View basket ↗</a></div><div id="facts" class="statline"></div><details><summary>Financial history and ownership</summary><div class="scroll" id="income"></div><div class="scroll" id="ownership"></div><small>Company statements may include revisions. Holdings use quarter-end labels.</small></details>'
    const add=el('include')
    add.textContent=member?'In basket ✓':selected.length===10?'Basket full':'Add to basket +'
    add.disabled=member||selected.length===10
    add.onclick=()=>{selected.push(symbol);company(symbol)}
    const last=record.annual.at(-1)
    stats('facts',[['Period',last?.[0]||'—'],['Sales · ₹ cr',cell(last?.[1])],['Profit · ₹ cr',cell(last?.[2])],['ROCE',last?.[3]==null?'—':cell(last[3])+'%']])
    table('income',['Period','Sales (₹ cr)','Profit (₹ cr)','ROCE (%)','Borrowings (₹ cr)'],record.annual.map(r=>r.map(cell)))
    table('ownership',['Quarter','Promoters (%)','FII (%)','DII (%)'],record.owners.map(r=>r.map(cell)))
  }
  return {risk,portfolio,company}
}
