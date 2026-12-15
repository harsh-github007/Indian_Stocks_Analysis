// Each exported observation ends one holding period. The initial wealth is 1.
export function replay(data,key,from,to,skip=0){
  const rows=data.labels.map((date,i)=>({
    date,ret:data[key][i]/(i?data[key][i-1]:1)-1
  })).filter(r=>r.date>=from && r.date<=to)
  if(!rows.length)throw new RangeError('Empty period')
  const removed=rows.filter(r=>r.ret>0).sort((a,b)=>b.ret-a.ret).slice(0,skip)
  let wealth=1,peak=1,worst=0,low=null
  for(const r of rows){
    r.excluded=removed.includes(r)
    if(!r.excluded)wealth*=1+r.ret
    r.wealth=wealth
    peak=Math.max(wealth,peak)
    r.drawdown=wealth/peak-1
    if(r.drawdown<worst){worst=r.drawdown;low=r.date}
  }
  return {rows,wealth,worst,low,annual:wealth**(12/rows.length)-1,removed}
}
export function yearly(rows){
  const result={}
  for(const row of rows){
    const year=row.date.slice(0,4)
    result[year]=(result[year]??1)*(row.excluded?1:1+row.ret)
  }
  return result
}
