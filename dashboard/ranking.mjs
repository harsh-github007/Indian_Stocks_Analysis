import {el,pct,num,month,ink} from './dom.mjs'
import {spark} from './charts.mjs'
import {basketHas,basketFull,addToBasket} from './basket.mjs'

// key, heading, first direction when sorted (1 = smallest first), cell
const columns=[
  ['rank','Rank',1,r=>r.rank],
  ['sym','Share',1,r=>`<button class="link" aria-expanded="${r.sym===open}">${r.sym}</button>`],
  [null,'Last 252 sessions',0,(r,c)=>spark(c.records[r.sym].closes)],
  ['score','Score',-1,r=>num(r.score)],
  ['m12','Return',-1,r=>ink(pct(r.m12,1))],
  ['vol','Volatility',1,r=>pct(r.vol,1)],
  ['price','Price',-1,r=>'₹'+r.price.toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2})],
  ['off_high','From its high',-1,r=>ink(pct(r.off_high,1))],
  ['turnover_cr','Traded a day',-1,r=>'₹'+r.turnover_cr.toFixed(1)+' cr']
]
const amount=v=>v==null?'–':ink((v<0?'−':'')+Math.abs(v).toLocaleString('en-IN',{maximumFractionDigits:2}))
let by='rank',way=1,open=null

export function ranking({stocks,research},save){
  const all=stocks.list.map(r=>({...r,score:r.m12/r.vol}))
  function draw(){
    const wanted=el('search').value.trim().toUpperCase()
    const rows=all.filter(r=>r.sym.includes(wanted)).sort((a,b)=>(a[by]<b[by]?-1:a[by]>b[by]?1:0)*way)
    const ranked=by==='rank'&&way===1&&!wanted
    const head=columns.map(([key,label])=>key
      ?`<th scope="col" class="c-${key}" aria-sort="${key!==by?'none':way===1?'ascending':'descending'}"><button data-by="${key}">${label}</button></th>`
      :`<th scope="col" class="c-year">${label}</th>`).join('')
    const body=rows.map(r=>{
      const cells=columns.map(([key,,,cell])=>key==='sym'?`<th scope="row" class="c-sym">${cell(r)}</th>`:`<td class="c-${key??'year'}">${cell(r,research)}</td>`).join('')
      return `<tr>${cells}</tr>`+(r.sym===open?detail(r.sym):'')
        +(ranked&&r.rank===20?`<tr class="cut"><td colspan="${columns.length}">New buys come only from the 20 shares above.</td></tr>`:'')
    }).join('')
    el('list').innerHTML=`<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`
    el('found').textContent=rows.length===all.length?'':rows.length?`${rows.length} of ${all.length} shares`:'No share matches. Clear the search to see all 40.'
    const fields=['rank','sym','price','m12','vol','off_high','turnover_cr']
    save([fields,...rows.map(r=>fields.map(f=>r[f]))])
  }
  // Company figures for one share, under its row. Periods run across.
  function detail(sym){
    const {annual,owners}=research.records[sym]
    const grid=(periods,lines)=>`<table><thead><tr><th></th>${periods.map(p=>`<th scope="col">${month(p+'-01')}</th>`).join('')}</tr></thead><tbody>${lines.map(([h,cells])=>`<tr><th scope="row">${h}</th>${cells.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`
    const has=basketHas(sym),full=basketFull()
    return `<tr class="more"><td colspan="${columns.length}"><div>
      ${grid(annual.map(r=>r[0]),[['Sales, ₹ crore',annual.map(r=>amount(r[1]))],['Profit, ₹ crore',annual.map(r=>amount(r[2]))],['Return on capital, %',annual.map(r=>amount(r[3]))],['Borrowings, ₹ crore',annual.map(r=>amount(r[4]))]])}
      ${grid(owners.map(r=>r[0]),[['Promoters, %',owners.map(r=>amount(r[1]))],['Foreign institutions, %',owners.map(r=>amount(r[2]))],['Domestic institutions, %',owners.map(r=>amount(r[3]))]])}
      <p>${has?`${sym} is in <a href="#basket">your basket</a>.`:full?'<a href="#basket">Your basket</a> already has ten shares.':`<button class="solid" data-add="${sym}">Add ${sym} to the basket</button>`}</p></div></td></tr>`
  }
  el('list').onclick=e=>{
    const button=e.target.closest('button')
    if(!button)return
    if(button.dataset.by){
      const [key,,first]=columns.find(c=>c[0]===button.dataset.by)
      way=by===key?-way:first
      by=key;draw()
      el('list').querySelector(`[data-by="${key}"]`).focus()
    }else if(button.dataset.add){addToBasket(button.dataset.add);draw()}
    else{
      const sym=button.textContent
      open=open===sym?null:sym
      draw()
      ;[...el('list').querySelectorAll('.c-sym button')].find(b=>b.textContent===sym)?.focus()
    }
  }
  el('search').oninput=draw
  draw()
}
