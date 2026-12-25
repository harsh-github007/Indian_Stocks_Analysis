import {el,saveCSV} from './dom.mjs'
import {result,months} from './result.mjs'
import {risk} from './risk.mjs'
import {ranking} from './ranking.mjs'
import {basket,startBasket} from './basket.mjs'

const draw={performance:result,risk,ranks:ranking,basket}
// The sections carry no matching ids, so the browser does not scroll to them by itself.
const sections=[...document.querySelectorAll('[data-page]')]
const state={}
let page,csv

function render(start){
  const dates=state.data.labels
  state.key=el('strategy').value
  ;[state.from,state.to]={full:['','z'],early:['','2021'],late:['2021','z'],three:[dates.at(-36),'z'],one:[dates.at(-12),'z']}[el('period').value]
  draw[page]?.(state,rows=>{csv=rows},start)
}
function route(){
  // Links to the earlier stress test open the result with the best months taken out.
  const asked=location.hash.slice(1),stress=asked==='stress'
  const section=sections.find(s=>s.dataset.page===asked)??sections[0]
  page=section.dataset.page
  sections.forEach(s=>{s.hidden=s!==section})
  document.querySelectorAll('nav a').forEach(a=>a.setAttribute('aria-current',a.hash==='#'+page?'page':'false'))
  const slot=section.querySelector('.slot')
  el('choose').hidden=!slot
  slot?.append(el('choose'))
  render(stress?'all':undefined)
  scrollTo(0,0)
}
try{
  [state.data,state.stocks,state.research]=await Promise.all(['curves','shortlist','research'].map(async name=>(await fetch(name+'.json')).json()))
  startBasket(state.stocks)
  document.querySelector('main').hidden=false
  el('status').hidden=true
  el('strategy').onchange=el('period').onchange=()=>render()
  el('view').onchange=months
  document.querySelectorAll('.csv').forEach(b=>{b.onclick=()=>saveCSV(`nse-${page}.csv`,csv)})
  let width=innerWidth
  addEventListener('resize',()=>{
    if(innerWidth===width||page==='method')return
    width=innerWidth
    render('same')
  })
  addEventListener('hashchange',route)
  route()
}catch(error){
  el('status').hidden=false
  el('status').textContent='The results did not load. Reload the page. If that fails, check that the three JSON files are next to it.'
  console.error(error)
}
