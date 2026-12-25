import {replay} from './model.mjs'
import {diagnostics,rolling,uncertainty,episodes,mean,marketModel} from './analysis.mjs'
import {el,pct,points,num,month,count,ink,table} from './dom.mjs'
import {gaps} from './charts.mjs'
import {strategies} from './result.mjs'

const stretch={6:'six-month',12:'twelve-month',36:'three-year',60:'five-year'}

// One estimate per row with its 95% range, all on one scale around zero.
function ranges(host,first,rows,format){
  const lo=Math.min(0,...rows.map(r=>r.low)),hi=Math.max(0,...rows.map(r=>r.high)),pad=(hi-lo)*.03
  const at=v=>(100*(v-lo+pad)/(hi-lo+2*pad)).toFixed(2)
  host.style.setProperty('--zero',at(0)+'%')
  table(host,[first,'Low','<span class="zero">zero</span>','High'],rows.map(r=>[r.label,
    r.low<=0&&r.high>=0?`<mark>${format(r.low)}</mark>`:format(r.low),
    `<span class="range"><i style="left:${at(r.low)}%;width:${(at(r.high)-at(r.low)).toFixed(2)}%"></i><b style="left:${at(r.mid)}%"></b></span>`,
    format(r.high)]))
  return rows.filter(r=>r.low<=0&&r.high>=0).length
}
const verdict=(open,total)=>open===0?`None of the ${count(total)} ranges includes zero.`:open===total?`All ${count(total)} ranges include zero (marked).`:`${count(open)[0].toUpperCase()+count(open).slice(1)} of the ${count(total)} ranges include${open===1?'s':''} zero (marked).`

export function risk({data,key,from,to},save){
  const own=replay(data,key,from,to),index=replay(data,'NIFTY',from,to),{name}=strategies[key]
  const x=own.rows.map(r=>r.ret),y=index.rows.map(r=>r.ret),n=x.length
  const pick=el('window')
  for(const o of pick.options)o.disabled=+o.value>n
  if(+pick.value>n)pick.value='12'
  pick.onchange=windows
  function windows(){
    const size=+pick.value,rows=rolling(own,index,size),spread=rows.map(r=>r.spread),ahead=spread.filter(v=>v>0).length
    const one=rows.length===1
    el('riskHead').textContent=one
      ?`${name} was ${ahead?'ahead of':'behind'} the Nifty 50 in the only ${stretch[size]} stretch.`
      :`${name} was ahead of the Nifty 50 in ${ahead} of ${rows.length} ${stretch[size]} stretches.`
    const best=Math.max(...spread),worst=Math.min(...spread),side=v=>`${num(100*Math.abs(v))} points a year ${v<0?'behind':'ahead'}`
    el('riskStory').textContent=one?`It finished ${side(best)}.`:`A new stretch starts every month, so they overlap and are not independent. The best one finished ${side(best)} and the worst ${side(worst)}. On average the strategy was ${side(mean(spread))}.`
    const tell=i=>{
      const r=rows[i??n]
      el('gapReading').innerHTML=r?`<strong>${size} months to ${month(r.date)}</strong> ${name} ${pct(r.strategy)} a year, the Nifty 50 ${pct(r.index)}. A gap of ${points(r.spread)} points.`:'Hover or tap a bar to read a stretch.'
      if(r)el('windowEnd').value=i
    }
    const chart=gaps(el('rolling'),rows,tell)
    const slider=el('windowEnd')
    slider.max=rows.length-1;slider.value=slider.max
    slider.oninput=()=>{chart.read(+slider.value);slider.setAttribute('aria-valuetext',el('gapReading').textContent)}
    tell(null)
    save([['window_end','months','strategy_cagr','nifty_cagr','gap'],...rows.map(r=>[r.date,size,r.strategy,r.index,r.spread])])
  }
  windows()

  function ratios(){
    const cash=Math.min(25,Math.max(0,+el('rf').value))/100
    const s=diagnostics(x,y,cash),m=diagnostics(y,y,cash),worst=s.n===1?'worst month':`${count(s.n)} worst months`
    const loss=v=>ink(pct(-v))
    table(el('ratios'),['','Strategy','Nifty 50','What it tells you'],[
      ['Volatility a year','risk',pct,'How far monthly returns swing around their average'],
      ['Sharpe ratio','sharpe',num,'Return above cash for each unit of volatility'],
      ['Sortino ratio','sortino',num,'The same, counting only months below cash'],
      ['Beta','beta',num,'Average move for a 1% move in the index'],
      ['Correlation','correlation',num,'How closely it moves with the index, from −1 to 1'],
      ['Tracking error a year','tracking',pct,'How far the gap to the index swings'],
      ['Information ratio','ir',num,'Average gap for each unit of tracking error'],
      ['Value at risk, 95%','var',loss,`The mildest of the ${worst}`],
      ['Expected shortfall, 95%','es',loss,`The average of the ${worst}`]
    ].map(([label,k,show,note])=>[label,ink(show(s[k])),ink(show(m[k])),note]))
    luck(cash)
  }
  function luck(cash){
    const enough=n>=36
    el('luckTables').hidden=!enough
    el('tooShort').hidden=enough
    if(!enough)return
    const draws=[1,3,6,12].map(b=>{const [low,mid,high]=uncertainty(x,y,b);return {label:b===1?'Single months':`${b}-month blocks`,low,mid,high}})
    const open=ranges(el('draws'),'Drawn as',draws,v=>points(v))
    el('drawsNote').textContent=`${verdict(open,4)} ${open?'These months alone do not prove a lasting lead.':'That describes these months, not future ones.'}`
    const fits=[0,3,6,12].map(l=>[l,marketModel(x,y,cash,l)]),fit=fits[1][1]
    const openAlpha=ranges(el('alpha'),'Error lags',fits.map(([l,f])=>({label:l?`${l} months`:'None',low:f.low,mid:f.alpha,high:f.high})),v=>ink(pct(v)))
    el('alphaStory').textContent=`The index explains ${pct(fit.r2)} of the monthly variation, with a beta of ${num(fit.beta)}. The part it does not explain is worth ${pct(fit.alpha)} a month.`
    el('alphaNote').textContent=`${verdict(openAlpha,4)} This removes the market only, not company size or value.`
  }
  el('rf').onchange=()=>{el('rf').value=Math.min(25,Math.max(0,+el('rf').value));ratios()}
  ratios()

  const falls=episodes(own.rows).slice(0,6),deepest=falls[0]?.depth??-1
  table(el('declines'),['From','Low point','Fall','','Back at the peak','Months below it'],falls.map(r=>[
    r.peak==='Start'?'The start':month(r.peak),month(r.trough),ink(pct(r.depth)),`<i class="depth" style="width:${(100*r.depth/deepest).toFixed(1)}%"></i>`,r.recovered?month(r.recovered):'Not yet',r.months]))
}
