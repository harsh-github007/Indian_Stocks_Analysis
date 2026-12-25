// Formatting and small helpers shared by the pages.
export const el=id=>document.getElementById(id)
const MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')
export const monthName=i=>MONTHS[i]

function signed(v,digits,plus=''){
  const text=Math.abs(v).toFixed(digits)
  return (Number(text)===0?'':v<0?'−':plus)+text
}
export const pct=(v,digits=2)=>v==null?'–':signed(100*v,digits)+'%'
export const points=(v,digits=2)=>signed(100*v,digits,'+')
export const num=(v,digits=2)=>v==null?'–':signed(v,digits)
export const lakh=v=>'₹'+v.toFixed(2)+'\u00a0lakh'
export const month=date=>MONTHS[+date.slice(5,7)-1]+' '+date.slice(0,4)
export const day=date=>+date.slice(8,10)+' '+month(date)
export const count=n=>['no','one','two','three','four','five','six','seven','eight','nine','ten'][n]??String(n)

// Red is for losses and nothing else.
export const ink=text=>text[0]==='−'?`<span class="loss">${text}</span>`:text

// The first cell of each row is its header. All cells are strings built by this app.
export function table(host,head,rows){
  const line=(row,tag)=>row.map((cell,i)=>i&&tag==='td'?`<td>${cell}</td>`:`<th scope="${tag==='td'?'row':'col'}">${cell}</th>`).join('')
  host.innerHTML=`<table><thead><tr>${line(head,'th')}</tr></thead><tbody>${rows.map(row=>`<tr>${line(row,'td')}</tr>`).join('')}</tbody></table>`
  return host.firstChild
}
export function saveCSV(name,rows){
  const link=document.createElement('a')
  link.download=name
  link.href=URL.createObjectURL(new Blob([rows.map(row=>row.join(',')).join('\n')],{type:'text/csv'}))
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
