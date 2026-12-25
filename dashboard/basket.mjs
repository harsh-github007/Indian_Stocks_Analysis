import {basket as measure,holdout} from './analysis.mjs'
import {el,pct,num,points,day,count,ink,table,saveCSV} from './dom.mjs'

let picked=null
export const basketHas=sym=>picked.includes(sym)
export const basketFull=()=>picked.length>=10
export const addToBasket=sym=>{if(!basketHas(sym)&&!basketFull())picked.push(sym)}
export const startBasket=stocks=>{picked=stocks.list.slice(0,5).map(r=>r.sym)}

export function basket({stocks,research},save){
  const draw=()=>basket({stocks,research},save)
  const days=+el('horizon').value,equal=el('weight').value==='equal'
  const o=measure(research,picked,days,el('weight').value),n=picked.length
  const whole=v=>pct(v,0),split=o.assets.every(a=>a.contribution!=null)
  const top=split?o.assets.reduce((a,b)=>b.contribution>a.contribution?b:a):null

  el('basketHead').textContent=n===1?`${picked[0]} is the whole basket.`
    :top?`${top.symbol} is ${whole(top.weight)} of the money and ${whole(top.contribution)} of the risk.`:'These shares did not move.'
  el('basketStory').textContent=`${n===1?'':equal?'Equal money is not equal risk. ':'Calmer shares get more of the money here. '}Over ${o.returns.length} sessions to ${day(o.observations.at(-1).date)}, ${n===1?'it':`these ${count(n)} shares together`} swung ${pct(o.volatility)} a year. On ${n===1?'its':'the basket’s'} ${count(o.n)} worst days it lost at least ${pct(o.var)}, and ${pct(o.es)} on average.${days>o.returns.length?` Another ${days-o.returns.length} sessions had a missing price and are left out.`:''}`

  // Money against risk. Bars share one scale and grow left when a share offsets risk.
  const reach=Math.max(...o.assets.flatMap(a=>[a.weight,a.contribution??0])),dip=Math.min(0,...o.assets.map(a=>a.contribution??0))
  const at=v=>(100*(v-dip)/(reach-dip)).toFixed(2),bar=(v,cls)=>v==null?'':`<i class="${cls}${v<0?' behind':''}" style="left:${at(Math.min(0,v))}%;width:${(100*Math.abs(v)/(reach-dip)).toFixed(2)}%"></i>`
  table(el('holdings'),['Share','Money','Risk','<span class="pair-key"><i class="money"></i>money <i class="risk"></i>risk</span>','Volatility a year',''],o.assets.map(a=>[
    a.symbol,pct(a.weight),a===top&&n>1?`<mark>${pct(a.contribution)}</mark>`:ink(pct(a.contribution)),
    `<span class="pair">${bar(a.weight,'money')}${bar(a.contribution,'risk')}</span>`,pct(a.vol),
    n>1?`<button class="link" data-drop="${a.symbol}" aria-label="Remove ${a.symbol}">Remove</button>`:'']))
  el('holdings').onclick=e=>{
    const sym=e.target.dataset.drop
    if(sym){picked=picked.filter(s=>s!==sym);draw()}
  }
  const add=el('add')
  add.replaceChildren(new Option(basketFull()?'Ten shares is the most':'Add a share',''),...stocks.list.map(r=>r.sym).filter(s=>!basketHas(s)).map(s=>new Option(s,s)))
  add.disabled=basketFull()
  add.onchange=()=>{addToBasket(add.value);draw()}
  el('weight').onchange=el('horizon').onchange=draw
  el('restore').onclick=()=>{startBasket(stocks);el('weight').value='equal';el('horizon').value='252';el('shrink').value='.25';draw()}

  function later(){
    const {train,test,cap,models}=holdout(o.observations,+el('shrink').value)
    el('training').textContent=`Three ways to set the weights, each using only the first ${train.length} sessions, to ${day(train.at(-1).date)}. The next ${test.length} sessions show how they did. Minimum variance can put at most ${pct(cap,0)} in one share.`
    table(el('validation'),['Method',`Volatility, first ${train.length}`,`Volatility, last ${test.length}`,`Worst day, last ${test.length}`,'Effective holdings'],models.map(m=>[m.label,pct(m.fit),pct(m.observed),ink(pct(m.worst)),num(m.effective)]))
    const head=['Share',...models.map(m=>m.label)],rows=picked.map((s,i)=>[s,...models.map(m=>m.w[i])])
    table(el('weights'),head,rows.map(([s,...v])=>[s,...v.map(w=>pct(w))]))
    el('weightCSV').onclick=()=>saveCSV(`weights-${train.at(-1).date}.csv`,[head,...rows])
    const gap=models[2].observed-models[0].observed
    el('validationNote').textContent=`${Math.abs(gap)<5e-5?'Minimum variance swung as much as equal weight afterwards.':`Afterwards, minimum variance swung ${points(Math.abs(gap)).slice(1)} points a year ${gap<0?'less':'more'} than equal weight.`} The shares were picked at the end of the period, so this test has hindsight. It leaves out costs and taxes.`
  }
  el('shrink').onchange=later
  later()

  // Correlations are symmetric, so only the lower half is shown.
  el('together').hidden=n<2
  if(n>1){
    const grid=table(el('matrix'),['',...picked.slice(0,-1)],o.assets.slice(1).map((a,i)=>[a.symbol,...picked.slice(0,-1).map((_,j)=>j<=i?ink(num(a.correlations[j])):'')]))
    ;[...grid.tBodies[0].rows].forEach((row,i)=>{
      for(let j=0;j<=i;j++){const r=o.assets[i+1].correlations[j]??0;row.cells[j+1].style.backgroundColor=`rgb(${r<0?'196 22 28':'0 0 0'} / ${(Math.abs(r)*.55).toFixed(3)})`}
    })
  }
  const losses=o.observations.map((r,i)=>[r.date,o.returns[i]]).sort((a,b)=>a[1]-b[1]).slice(0,5)
  table(el('losses'),['Session','Basket',''],losses.map(([d,r])=>[day(d),ink(pct(r)),`<i class="depth" style="width:${(100*r/losses[0][1]).toFixed(1)}%"></i>`]))
  save([['date','basket_return',...o.assets.map(a=>a.symbol+'_weight_'+a.weight.toFixed(6))],...o.observations.map((r,i)=>[r.date,o.returns[i],...r.row])])
}
