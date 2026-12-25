import {pct,lakh,month} from './dom.mjs'

const path=(values,x,y)=>'M'+values.map((v,i)=>x(i).toFixed(1)+' '+y(v).toFixed(1)).join('L')
const text=(x,y,s,attrs='')=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" ${attrs}>${s}</text>`
const rule=(x0,x1,y,cls='')=>`<path class="${cls}" d="M${x0.toFixed(1)} ${y.toFixed(1)}H${x1.toFixed(1)}"/>`

// Highlighter strokes behind the marked months. Months in a row share one stroke,
// with ends a little out of true, but each keeps its own piece so it can be taken out.
function strokes(marked,x,y,h){
  const pieces=[],order=[...marked].sort((a,b)=>a-b)
  for(let i=0,group=0;i<order.length;group++){
    let j=i
    while(order[j+1]===order[j]+1)j++
    const wide=Math.max(7,x(order[j]+1)-x(order[i])),mid=(x(order[j]+1)+x(order[i]))/2
    const left=mid-wide/2,step=wide/(j-i+1),top=[4,3,4.5,3.5][group%4],foot=[3,4.5,3.5,4][group%4]
    const at=(t,slant)=>slant*(1-2*t)
    for(let k=i;k<=j;k++){
      const a=(k-i)/(j-i+1),b=(k-i+1)/(j-i+1),x0=left+step*(k-i),x1=x0+step+(k<j?.4:0)
      pieces[marked.indexOf(order[k])]=`<path class="felt" d="M${x0.toFixed(1)} ${(y+at(a,top)).toFixed(1)}L${x1.toFixed(1)} ${(y+at(b,top)).toFixed(1)}V${(y+h+at(b,foot)).toFixed(1)}L${x0.toFixed(1)} ${(y+h+at(a,foot)).toFixed(1)}Z"/>`
    }
    i=j+1
  }
  return pieces.join('')
}

// Gridlines for a ratio scale: doublings over a wide range, even steps over a narrow one.
function levels(lo,hi){
  if(hi/lo>3.2){
    const from=Math.ceil(Math.log2(lo)-.02),to=Math.ceil(Math.log2(hi))
    return Array.from({length:to-from+1},(_,i)=>2**(from+i))
  }
  const step=hi/lo>1.6?.25:hi/lo>1.25?.1:.05
  const from=Math.floor(lo/step+.35),to=Math.ceil(hi/step)
  return Array.from({length:to-from+1},(_,i)=>+((from+i)*step).toFixed(2))
}
function dateMarks(rows,x,span){
  const marks=[]
  if(rows.length<=40){
    const every=Math.ceil(rows.length/(span/72))
    rows.forEach((r,i)=>{if(i%every===0)marks.push({at:x(i),label:month(r.date),mid:(x(i)+x(i+1))/2})})
    return marks
  }
  let start=0
  rows.forEach((r,i)=>{
    const year=r.date.slice(0,4)
    if(i===rows.length-1||rows[i+1].date.slice(0,4)!==year){
      const width=x(i+1)-x(start)
      marks.push({at:x(start),label:width>34?year:width>17?'’'+year.slice(2):'',mid:(x(start)+x(i+1))/2})
      start=i+1
    }
  })
  return marks
}
const falls=wealth=>{let peak=0;return wealth.map(v=>v/(peak=Math.max(peak,v))-1)}

// Growth on a ratio scale, so that equal heights are equal percentage moves,
// with the fall from the highest month-end drawn underneath on the same months.
export function growth(box,{rows,index,stripped,marked,name,cash,onRead}){
  const TOP=26,GROW=box.clientWidth<620?250:312,GAP=54,FALL=84,LEFT=30
  const n=rows.length,W=Math.max(280,box.clientWidth),wide=W>=620,right=wide?136:4
  const span=W-LEFT-right,x=i=>LEFT+span*i/n
  const curve=list=>[1,...list.map(r=>r.wealth)]
  const own=curve(rows),other=curve(index),least=curve(stripped)
  const lines=levels(Math.min(...own,...other,...least),Math.max(...own,...other))
  const lo=Math.min(lines[0],...own,...other,...least)*.975,hi=lines.at(-1)
  const y=v=>TOP+GROW*Math.log(hi/v)/Math.log(hi/lo)
  const base=TOP+GROW+GAP,floor=Math.ceil(-10*Math.min(...falls(own),...falls(other),...falls(least)))/10
  const z=v=>base-FALL*v/floor,bottom=base+FALL
  let s=strokes(marked,x,TOP,GROW)
  lines.forEach((v,i)=>{
    const last=i===lines.length-1,label=(v<1||v%1?String(v):v.toFixed(0))
    s+=rule(last?0:LEFT,W-right,y(v),v===1?'axis':'grid')+text(0,last?y(v)-7:y(v)+5,last?`₹${label} lakh`:label)
  })
  for(let v=0;v<=floor+1e-9;v+=floor>.35?.2:.1)s+=rule(LEFT,W-right,z(-v),v?'grid':'axis')+text(0,z(-v)+5,v?'−'+(100*v).toFixed(0):'0%')
  s+=text(0,base-16,'Fall from the highest month-end','class="title"')
  dateMarks(rows,x,span).forEach(m=>{s+=`<path class="tick" d="M${m.at.toFixed(1)} ${bottom}v6"/>`+text(m.mid,bottom+20,m.label,'text-anchor="middle"')})
  s+=`<path class="fall"/><path class="fall-line"/><path class="index" d="${path(falls(other),x,z)}"/>`
  s+=`<path class="index" d="${path(other,x,y)}"/><path class="before" d="${path(own,x,y)}"/><path class="own"/>`
  if(cash)for(let i=0,j;i<n;i=j+1){
    for(j=i;rows[j]?.ret===0;j++);
    // Under the flat stretch if the index leaves room there, above it if not, else nowhere.
    const free=side=>other.slice(Math.max(0,i-3),j+4).every(v=>{const d=(y(v)-y(own[i]))*side;return d<-2||d>22})
    const side=free(1)?1:free(-1)?-1:0
    if(j-i>=4&&side)s+=text((x(i)+x(j))/2,y(own[i])+(side>0?17:-8),'cash','class="rest" text-anchor="middle"')
  }
  if(wide)s+='<g class="end"><text class="name"/><text class="value" y="19"/><text class="value" y="37"/></g>'
    +'<g class="end index-end"><text class="name">Nifty 50</text><text class="value" y="19"/><text class="value" y="37"/></g>'
  s+=`<g class="cursor" hidden><path d="M0 ${TOP-6}V${bottom}"/><circle class="dot-index" r="4"/><circle r="4.5"/></g>`
  box.innerHTML=`<svg viewBox="0 0 ${W} ${bottom+28}" height="${bottom+28}" role="img" aria-label="${name} and the Nifty 50, ${month(rows[0].date)} to ${month(rows.at(-1).date)}">${s}</svg>`
  const $=q=>box.querySelector(q),bands=[...box.querySelectorAll('.felt')],cursor=$('.cursor'),dots=cursor.querySelectorAll('circle')
  let shown=own
  function paint(wealth){
    shown=wealth
    const drop=falls(wealth)
    $('.own').setAttribute('d',path(wealth,x,y))
    $('.fall-line').setAttribute('d',path(drop,x,z))
    $('.fall').setAttribute('d',path(drop,x,z)+`L${x(n)} ${base}H${LEFT}Z`)
    if(!wide)return
    // Keep the two labels apart where the lines finish close together.
    const end=y(wealth.at(-1)),rival=y(other.at(-1)),push=Math.max(0,62-Math.abs(end-rival))/2*(end<=rival?1:-1)
    $('.end').setAttribute('transform',`translate(${x(n)+10} ${end-push-12})`)
    $('.index-end').setAttribute('transform',`translate(${x(n)+10} ${rival+push-12})`)
  }
  function label(group,values){group.querySelectorAll('.value').forEach((t,i)=>{t.textContent=values[i]})}
  if(wide)label($('.index-end'),[lakh(other.at(-1)),pct(other.at(-1)**(12/n)-1)+' a year'])
  function read(i){
    if(i==null){cursor.setAttribute('hidden','');return onRead(null)}
    cursor.removeAttribute('hidden')
    cursor.setAttribute('transform',`translate(${x(i+1)} 0)`)
    dots[0].setAttribute('cy',y(other[i+1]));dots[1].setAttribute('cy',y(shown[i+1]))
    onRead(i)
  }
  const at=e=>Math.max(0,Math.min(n-1,Math.round((e.clientX-box.getBoundingClientRect().left-LEFT)*n/span)-1))
  box.onpointermove=box.onpointerdown=e=>read(at(e))
  box.onpointerleave=e=>{if(e.pointerType==='mouse')read(null)}
  let run=0
  return {read,doubling:lines[1]===2*lines[0],
    show(list,taken,animate){
      const to=curve(list),from=shown,turn=++run
      cursor.setAttribute('hidden','')
      bands.forEach((b,j)=>b.classList.toggle('out',j<taken))
      $('.before').classList.toggle('seen',taken>0)
      box.querySelectorAll('.rest').forEach(t=>t.classList.toggle('gone',taken>0))
      if(wide){
        $('.end .name').textContent=taken?`Without ${taken} month${taken>1?'s':''}`:name
        label($('.end'),[lakh(to.at(-1)),pct(to.at(-1)**(12/n)-1)+' a year'])
      }
      if(!animate||matchMedia('(prefers-reduced-motion: reduce)').matches)return paint(to)
      const began=performance.now()
      requestAnimationFrame(function step(now){
        if(turn!==run)return
        const t=Math.min(1,Math.max(0,now-began)/380),e=1-(1-t)**3
        paint(to.map((v,i)=>Math.exp(Math.log(from[i])*(1-e)+Math.log(v)*e)))
        if(t<1)requestAnimationFrame(step)
      })
    }}
}

// Gap to the index at the end of every rolling window.
export function gaps(box,rows,onRead){
  const W=Math.max(280,box.clientWidth),LEFT=34,TOP=24,H=W<620?230:290,n=rows.length
  const top=Math.max(0,...rows.map(r=>r.spread)),low=Math.min(0,...rows.map(r=>r.spread))
  const step=[.02,.05,.1,.2,.25,.5,1].find(v=>(top-low)/v<=6)??2
  const hi=Math.ceil(top/step-1e-9)*step||step,lo=Math.floor(low/step+1e-9)*step
  const y=v=>TOP+H*(hi-v)/(hi-lo),x=i=>LEFT+(W-LEFT)*i/n,w=(W-LEFT)/n
  let s=''
  for(let v=hi;v>=lo-1e-9;v-=step){
    const p=Math.round(100*v),first=v===hi
    s+=rule(first?0:LEFT,W,y(v),p?'grid':'axis')+text(0,first?y(v)-7:y(v)+5,(p>0?'+':p<0?'−':'')+Math.abs(p)+(first?' points':''))
  }
  rows.forEach((r,i)=>{
    const a=y(Math.max(0,r.spread)),b=y(Math.min(0,r.spread)),bar=Math.min(30,Math.max(1,w-(w>5?1.5:.8)))
    s+=`<rect class="${r.spread<0?'behind':'ahead'}" x="${(x(i)+(w-bar)/2).toFixed(1)}" y="${a.toFixed(1)}" width="${bar.toFixed(1)}" height="${Math.max(.6,b-a).toFixed(1)}"/>`
  })
  const bottom=TOP+H
  dateMarks(rows,x,W-LEFT).forEach(m=>{s+=`<path class="tick" d="M${m.at.toFixed(1)} ${bottom}v6"/>`+text(m.mid,bottom+20,m.label,'text-anchor="middle"')})
  box.innerHTML=`<svg viewBox="0 0 ${W} ${bottom+28}" height="${bottom+28}" role="img" aria-label="Annualized gap to the Nifty 50 for ${n} windows">${s}<path class="pointer" hidden d="M0 ${TOP-6}V${bottom}"/></svg>`
  const pointer=box.querySelector('.pointer')
  const read=i=>{pointer.removeAttribute('hidden');pointer.setAttribute('transform',`translate(${x(i)+w/2} 0)`);onRead(i)}
  box.onpointermove=box.onpointerdown=e=>read(Math.max(0,Math.min(n-1,Math.floor((e.clientX-box.getBoundingClientRect().left-LEFT)/w))))
  box.onpointerleave=e=>{if(e.pointerType==='mouse'){pointer.setAttribute('hidden','');onRead(null)}}
  return {read}
}

// A year of closes in a table cell. A missing close leaves a gap.
export function spark(values){
  const clean=values.filter(Number.isFinite)
  if(clean.length<2)return ''
  const lo=Math.min(...clean),span=Math.max(...clean)-lo||1
  let d='',pen='M'
  values.forEach((v,i)=>{
    if(!Number.isFinite(v)){pen='M';return}
    d+=pen+(i*110/(values.length-1)).toFixed(1)+' '+(25-23*(v-lo)/span).toFixed(1)
    pen='L'
  })
  return `<svg class="spark" aria-hidden="true" viewBox="0 0 110 27" width="110" height="27"><path d="${d}"/></svg>`
}
