const palette=['#ff945c','#91a4ff','#53d9bb','#eac96c','#cf91e5','#7fd0fe','#ee809d','#addd76','#c6cbd5','#daaa73']
const byId=id=>document.getElementById(id)
const fmt=n=>(n*100).toFixed(1)+'%'
const svg=(view,body)=>'<svg aria-hidden="true" viewBox="'+view+'">'+body+'</svg>'

// A contour drawing across the page header. Only the data panels encode values.
export function masthead(){
  let strokes=''
  for(let i=0;i<33;i++){
    const points=Array.from({length:121},(_,j)=>{
      const t=j/120
      const y=95+i*1.6-78*Math.exp(-(((t-.44-i*.006)/.21)**2))-47*Math.exp(-(((t-.9+i*.004)/.145)**2))+7*Math.sin(i*.11+t*10)
      return (t*540).toFixed(1)+','+y.toFixed(1)
    })
    strokes+='<path d="M'+points.join(' L')+'" stroke="url(#mesh)" fill="none" stroke-width=".8"/>'
  }
  const art=document.createElement('div')
  art.className='terrain'
  art.innerHTML=svg('0 0 540 140','<defs><linearGradient id="mesh"><stop stop-color="#ff995f" stop-opacity="0"/><stop offset=".44" stop-color="#ff995f"/><stop offset=".8" stop-color="#a0a8ff"/><stop offset="1" stop-color="#a0a8ff" stop-opacity="0"/></linearGradient></defs>'+strokes)
  document.querySelector('main').prepend(art)
}
export function spark(values){
  const clean=values.filter(Number.isFinite)
  if(clean.length<2)return ''
  const lo=Math.min(...clean),span=Math.max(...clean)-lo||1
  let d='',gap=true
  values.forEach((v,i)=>{
    if(v==null){gap=true;return}
    d+=(gap?'M':'L')+(i*124/(values.length-1)).toFixed(1)+' '+(31-28*(v-lo)/span).toFixed(1)
    gap=false
  })
  return svg('0 0 124 34','<path d="'+d+'" fill="none" stroke="'+(clean.at(-1)>=clean[0]?'#53d9bb':'#ff9387')+'" stroke-width="1.45"/>')
}
export function allocation(assets){
  const host=byId('allocation'),table=byId('drivers')
  const rows=[...table.querySelectorAll('tbody tr')]
  const mode=byId('lens')
  const variance=mode.options[1]
  variance.disabled=assets.some(a=>a.contribution==null||a.contribution<0)
  if(variance.disabled)mode.value='weight'
  byId('signed').hidden=!variance.disabled
  const key=mode.value
  const primary=assets.reduce((best,a,i)=>a[key]>assets[best][key]?i:best,0)
  const perimeter=2*Math.PI*99
  let offset=0,rings=''
  assets.forEach((a,i)=>{
    const color=palette[i],arc=a[key]*perimeter
    const gap=assets.length===1?0:Math.min(4,arc*.15)
    rings+='<circle data-part="'+i+'" cx="138" cy="138" r="99" stroke="'+color+'" stroke-width="26" fill="none" stroke-dasharray="'+(arc-gap)+' '+(perimeter-arc+gap)+'" stroke-dashoffset="'+(-offset)+'" transform="rotate(-90 138 138)"/>'
    offset+=arc
    const tr=rows[i]
    tr.cells[0].dataset.summary='Wt '+fmt(a.weight)+' · Vol '+fmt(a.vol)
    tr.style.setProperty('--asset',color)
    byId('holdings').children[i].style.setProperty('--asset',color)
    tr.cells[0].innerHTML='<button>'+a.symbol+'</button>'
    tr.cells[3].innerHTML='<div class="share"><i style="width:'+Math.min(100,Math.abs(a.contribution)*100)+'%"></i><span>'+tr.cells[3].textContent+'</span></div>'
  })
  const ticks=Array.from({length:100},(_,i)=>'<path transform="rotate('+i*3.6+' 138 138)" d="M138 17 V'+(i%5?21:25)+'" stroke="#62718b" stroke-width="1"/>').join('')
  host.innerHTML=svg('0 0 276 276',ticks+rings)+'<div class="center"></div>'
  const marks=host.querySelectorAll('circle')
  function select(i){
    const a=assets[i]
    host.querySelector('.center').innerHTML='<span>'+a.symbol+'</span><b>'+fmt(a[key])+'</b><small>'+(key==='weight'?'Capital weight':'Variance share')+'</small>'
    rows.forEach((r,j)=>r.classList.toggle('active',i===j))
    marks.forEach((r,j)=>r.classList.toggle('active',i===j))
  }
  marks.forEach((r,i)=>{
    r.onpointerenter=rows[i].onpointerenter=rows[i].onfocusin=rows[i].onclick=()=>select(i)
  })
  select(primary)
  mode.onchange=()=>allocation(assets)
}
