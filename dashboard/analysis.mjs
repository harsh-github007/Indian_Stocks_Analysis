export const mean = v => v.reduce((s,x)=>s+x,0)/v.length
const sum = v => v.reduce((s,x)=>s+x,0)
function cov(x,y){
  const a=mean(x),b=mean(y)
  return sum(x.map((v,i)=>(v-a)*(y[i]-b)))/(x.length-1)
}
const sd = x => Math.sqrt(cov(x,x))
const ratio = (x,y) => Math.abs(y)>1e-12 ? x/y : null
const compound = x => Math.expm1(mean(x.map(Math.log1p))*12)
const sorted = x => [...x].sort((a,b)=>a-b)
// Rows must have the same support. A NaN covariance can look like zero risk.
function requirePanel(rows,minColumns){
  const columns=rows[0]?.length
  if(!columns||columns<minColumns||rows.some(row=>row.length!==columns||!row.every(Number.isFinite)))
    throw RangeError('Use finite observations with equal row lengths')
}
export function tail(x,alpha=.05){
  const losses=sorted(x.map(v=>-v)).reverse()
  const n=Math.ceil(alpha*x.length)
  return {var:losses[n-1],es:mean(losses.slice(0,n)),n}
}
export function diagnostics(x,y,rate){
  const excess=x.map(r=>r-Math.expm1(Math.log1p(rate)/12))
  const active=x.map((r,i)=>r-y[i])
  const risk=sd(x)*Math.sqrt(12)
  const downside=Math.sqrt(mean(excess.map(r=>Math.min(0,r)**2)))
  return {risk,sharpe:ratio(mean(excess)*Math.sqrt(12),sd(x)),
    sortino:ratio(mean(excess)*Math.sqrt(12),downside),
    beta:ratio(cov(x,y),cov(y,y)),correlation:ratio(cov(x,y),sd(x)*sd(y)),
    tracking:sd(active)*Math.sqrt(12),ir:ratio(mean(active)*Math.sqrt(12),sd(active)),
    win:mean(active.map(v=>Number(v>0))),...tail(x)}
}
export function rolling(a,b,size){
  return a.rows.slice(size-1).map((row,i)=>{
    const x=a.rows.slice(i,i+size).map(r=>r.ret),y=b.rows.slice(i,i+size).map(r=>r.ret)
    const strategy=compound(x),index=compound(y)
    return {date:row.date,strategy,index,spread:strategy-index}
  })
}
// Matched circular blocks preserve contemporaneous stock/index dependence.
export function uncertainty(x,y,block=6,reps=2000){
  requirePanel([x,y],2)
  if(!Number.isInteger(block)||block<1||block>x.length||!Number.isInteger(reps)||reps<1)
    throw RangeError('Use a positive draw count and a block that fits the sample')
  if([x,y].some(series=>series.some(r=>r<=-1)))throw RangeError('Log returns require positive growth factors')
  let seed=1729
  const n=x.length,logs=[x,y].map(s=>s.map(Math.log1p))
  const spreads=sorted(Array.from({length:reps},()=>{
    let a=0,b=0
    for(let i=0;i<n;i+=block){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0
      const start=Math.floor(seed*n/4294967296)
      for(let j=0;j<block&&i+j<n;j++){
        const k=(start+j)%n
        a+=logs[0][k];b+=logs[1][k]
      }
    }
    return Math.exp(12*a/n)-Math.exp(12*b/n)
  }))
  return [.025,.5,.975].map(q=>spreads[Math.floor(q*reps)])
}
export function episodes(rows){
  const result=[]
  let peak='Start',ongoing
  rows.forEach((r,i)=>{
    if(r.drawdown>=-1e-12){
      if(ongoing)ongoing.recovered=r.date
      ongoing=null;peak=r.date
    }else{
      if(!ongoing){
        ongoing={peak,trough:r.date,depth:0,months:0}
        result.push(ongoing)
      }
      ongoing.months++
      if(r.drawdown<ongoing.depth){ongoing.depth=r.drawdown;ongoing.trough=r.date}
    }
  })
  return result.sort((a,b)=>a.depth-b.depth)
}
export function basket(data,symbols,days,weighting){
  if(!symbols.length)throw Error('Select a share')
  if(new Set(symbols).size!==symbols.length)throw RangeError('Select each share once')
  const validClose=p=>Number.isFinite(p)&&p>0
  const observations=[]
  for(let i=Math.max(1,data.dates.length-days);i<data.dates.length;i++){
    const row=symbols.map(s=>{
      const p=data.records[s].closes
      return validClose(p[i])&&validClose(p[i-1])?p[i]/p[i-1]-1:null
    })
    if(row.every(Number.isFinite))observations.push({date:data.dates[i],row})
  }
  if(observations.length<2)throw Error('Insufficient aligned observations')
  const series=symbols.map((_,i)=>observations.map(o=>o.row[i]))
  const vol=series.map(sd)
  const raw=vol.map(s=>weighting==='inverse'&&s>0?1/s:1)
  const weights=raw.map(v=>v/sum(raw))
  const returns=observations.map(o=>sum(o.row.map((v,i)=>v*weights[i])))
  const variance=cov(returns,returns)
  const assets=series.map((x,i)=>({symbol:symbols[i],weight:weights[i],vol:vol[i]*Math.sqrt(252),
    contribution:ratio(weights[i]*cov(x,returns),variance),
    correlations:series.map((y,j)=>ratio(cov(x,y),vol[i]*vol[j]))}))
  return {assets,returns,observations,volatility:Math.sqrt(252*variance),...tail(returns)}
}

// Single-index OLS. The intercept influence weights are row one of (X'X)^-1 X'.
export function marketModel(strategy,index,rate=0,lags=3){
  const n=strategy.length,rf=Math.expm1(Math.log1p(rate)/12)
  const x=index.map(v=>v-rf),y=strategy.map(v=>v-rf)
  const mx=mean(x),my=mean(y),ss=sum(x.map(t=>(t-mx)**2))
  if(n<=lags+2||ss<1e-14)return null
  const beta=cov(x,y)/cov(x,x),alpha=my-beta*mx
  const residuals=y.map((v,i)=>v-alpha-beta*x[i])
  const u=residuals.map((e,i)=>e*(1/n-mx*(x[i]-mx)/ss))
  let variance=sum(u.map(v=>v*v))
  for(let lag=1;lag<=lags;lag++){
    const weight=1-lag/(lags+1)
    variance+=2*weight*sum(u.slice(lag).map((v,i)=>v*u[i]))
  }
  const se=Math.sqrt(Math.max(0,variance)*n/(n-2))
  const r2=ratio(beta**2*cov(x,x),cov(y,y))
  return {beta,alpha,se,t:ratio(alpha,se),r2,low:alpha-1.96*se,high:alpha+1.96*se}
}

// Euclidean projection onto a long-only, fully invested capped simplex.
function project(v,cap){
  let lo=Math.min(...v)-cap,hi=Math.max(...v)
  const clip=(x,t)=>Math.max(0,Math.min(cap,x-t))
  for(let j=0;j<50;j++){
    const t=(lo+hi)/2
    if(sum(v.map(x=>clip(x,t)))>1)lo=t
    else hi=t
  }
  return v.map(x=>clip(x,hi))
}
export function minimumVariance(series,cap,shrink=.25){
  const n=series.length
  requirePanel(series,2)
  if(!Number.isFinite(cap)||!Number.isFinite(shrink)||n*cap<1-1e-12||cap>1||shrink<0||shrink>1)
    throw RangeError('Infeasible constraints')
  const matrix=series.map((x,i)=>series.map((y,j)=>cov(x,y)*(i===j?1:1-shrink)))
  const bound=Math.max(...matrix.map(row=>sum(row.map(Math.abs))))
  let w=series.map(()=>1/n)
  if(!Number.isFinite(bound))throw RangeError('Invalid covariance matrix')
  if(bound===0)return w
  for(let i=0;i<3000;i++){
    const next=project(matrix.map((row,k)=>w[k]-sum(row.map((v,j)=>v*w[j]))/bound),cap)
    if(Math.max(...w.map((v,j)=>Math.abs(next[j]-v)))<1e-10)return next
    w=next
  }
  throw Error('Variance search did not converge')
}
export function holdout(observations,shrink=.25){
  if(observations.length<4)throw RangeError('Need at least two training and two test returns')
  requirePanel(observations.map(o=>o.row),1)
  const cut=Math.floor(observations.length*2/3)
  const train=observations.slice(0,cut),test=observations.slice(cut)
  const series=train[0].row.map((_,i)=>train.map(o=>o.row[i]))
  const cap=Math.max(.35,1/series.length)
  const inverse=series.map(v=>1/Math.max(1e-10,sd(v)))
  const models=[['Equal weight',series.map(()=>1/series.length)],
    ['Inverse volatility',inverse.map(v=>v/sum(inverse))],
    ['Minimum variance',minimumVariance(series,cap,shrink)]]
  const evaluate=(rows,w)=>rows.map(o=>sum(o.row.map((x,i)=>x*w[i])))
  const vol=v=>sd(v)*Math.sqrt(252)
  return {cap,train,test,models:models.map(([label,w])=>{
    const r=evaluate(test,w)
    return {label,w,fit:vol(evaluate(train,w)),observed:vol(r),worst:Math.min(...r),
      effective:1/sum(w.map(v=>v**2))}
  })}
}
