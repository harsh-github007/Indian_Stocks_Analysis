import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {replay,yearly,leadMonths} from './dashboard/model.mjs'
const data=JSON.parse(readFileSync('results/curves.json'))
const near=(a,b)=>assert.ok(Math.abs(a-b)<.00001,a+' vs '+b)
test('dashboard snapshots match the research files',()=>{
 for(const file of ['curves.json','shortlist.json'])assert.deepEqual(readFileSync('results/'+file),readFileSync('dashboard/'+file))
})
for(const key of ['A','B','EW','NIFTY'])test(key+' reconciles with the saved curve',()=>{
 const result=replay(data,key,'','z')
 assert.equal(result.rows.length,129)
 result.rows.forEach((r,i)=>near(r.wealth,data[key][i]))
 near(Object.values(yearly(result.rows)).reduce((a,b)=>a*b,1),result.wealth)
 if(key!=='NIFTY')near(result.annual,data.stats[key][0])
})
test('calendar split preserves wealth',()=>{
 const first=replay(data,'A','','2021'),last=replay(data,'A','2021','z')
 near(first.annual,.174610)
 near(last.annual,.344452)
 near(first.wealth*last.wealth,data.A.at(-1))
})
test('stress retains elapsed time',()=>{
 const r=replay(data,'A','','z',10)
 assert.equal(r.removed.length,10)
 assert.equal(r.rows.length,129)
 assert.equal((r.annual*100).toFixed(2),"11.87")
})
test('eleven best months carry the lead over the index',()=>{
 const index=replay(data,'NIFTY','','z').annual
 assert.equal(leadMonths(data,'A','','z'),11)
 assert.ok(replay(data,'A','','z',10).annual>index)
 assert.ok(replay(data,'A','','z',11).annual<=index)
 assert.equal(leadMonths(data,'B','','2021'),0,'already behind')
 const steady={labels:data.labels,NIFTY:data.NIFTY.map((_,i)=>.99**(i+1)),UP:data.labels.map((_,i)=>1.01**(i+1))}
 assert.equal(leadMonths(steady,'UP','','z'),null,'ahead without any gain')
})
test('first month can set the worst loss',()=>{
 const r=replay({labels:['a','b'],A:[.7,.8]},'A','','z')
 near(r.worst,-.3)
})

import {marketModel,diagnostics,tail,episodes,rolling,uncertainty,basket,holdout,minimumVariance} from './dashboard/analysis.mjs'
const research=JSON.parse(readFileSync('dashboard/research.json'))
const selected=Object.keys(research.records).slice(0,5)
const [a,b]=['A','NIFTY'].map(k=>replay(data,k,'','z'))
const [x,y]=[a,b].map(s=>s.rows.map(r=>r.ret))
test('Newey–West estimates match independent matrix calculation',()=>{
 for(const [lag,se] of [[0,.00517101362],[3,.00621306041],[6,.00676758984],[12,.00709487452]]){
  const r=marketModel(x,y,0,lag)
  near(r.beta,.3684333);near(r.alpha,.01778944)
  assert.ok(Math.abs(r.se-se)<1e-10)
 }
 for(const lag of [0,3,6,12])assert.ok(marketModel(x,y,0,lag).low>0)
 assert.equal(marketModel(x,y.map(()=>0)),null)
})
test('historical tail and sample volatility',()=>{
 const r=diagnostics(x,y,0)
 near(r.risk,.20407149);near(r.es,.11433404)
 assert.equal(r.n,7)
 assert.deepEqual(tail([-.2,-.1,0,.1],.5),{n:2,var:.1,es:.15000000000000002})
})
test('paired blocks preserve identical series and seed',()=>{
 assert.deepEqual(uncertainty(x,x),[0,0,0])
 assert.deepEqual(uncertainty(x,y),uncertainty(x,y))
})
test('rolling windows and deepest loss',()=>{
 assert.equal(rolling(a,b,12).length,118)
 near(rolling(a,b,129)[0].spread,a.annual-b.annual)
 near(episodes(a.rows)[0].depth,a.worst)
})
test('a bad close removes both adjacent sessions for every share',()=>{
 for(const bad of [null,0,-5,Infinity,NaN,'12']){
  const d={dates:[1,2,3,4,5],records:{test:{closes:[2,3,bad,3,4]},other:{closes:[9,7,8,6,5]}}}
  const result=basket(d,['test','other'],4,'equal')
  assert.deepEqual(result.observations.map(o=>o.date),[2,5])
  assert.throws(()=>basket(d,['test','test'],4,'equal'),RangeError)
 }
})
test('paired resampling rejects a stalled loop and inconsistent observations',()=>{
 for(const block of [0,-1,1.5,x.length+1])assert.throws(()=>uncertainty(x,y,block),RangeError)
 assert.throws(()=>uncertainty(x,y,3,0),RangeError)
 assert.throws(()=>uncertainty(x,y.slice(1)),RangeError)
 assert.throws(()=>uncertainty([0,-1],[.1,0],1),RangeError)
})
test('missing covariance inputs cannot trigger an equal-weight fallback',()=>{
 for(const matrix of [[[1],[2]],[[1,2],[2,3,4]],[[1,NaN],[2,3]]])
  assert.throws(()=>minimumVariance(matrix,1),RangeError)
 assert.throws(()=>minimumVariance([[1,2]],NaN),RangeError)
 assert.throws(()=>minimumVariance([[1,2]],1,NaN),RangeError)
 assert.deepEqual(minimumVariance([[0,0],[0,0]],1),[.5,.5])
})
test('both samples need two complete return observations',()=>{
 const rows=[.01,-.02,.03,-.04].map(r=>({row:[r]}))
 assert.throws(()=>holdout(rows.slice(0,3)),RangeError)
 assert.throws(()=>holdout([...rows,{row:[.1,.2]}]),RangeError)
 const {train,test,models}=holdout(rows)
 assert.equal(train.length,2);assert.equal(test.length,2)
 assert.ok(models.every(m=>Number.isFinite(m.observed)))
})
test('basket variance contribution sums to one',()=>{
 for(const method of ['equal','inverse']){
  const o=basket(research,selected,252,method)
  near(o.assets.reduce((s,r)=>s+r.contribution,0),1)
  near(o.assets.reduce((s,r)=>s+r.weight,0),1)
 }
})
test('capped solution and infeasible constraints',()=>{
 const sample=[[1,-1,1,-1],[2,2,-2,-2]]
 near(minimumVariance(sample,1,0)[0],.8)
 near(minimumVariance(sample,.6,0)[0],.6)
 assert.throws(()=>minimumVariance(sample,.2))
})
test('future observations cannot affect training weights',()=>{
 const o=basket(research,selected,252,'equal')
 const first=holdout(o.observations)
 o.observations.at(-1).row[0]=.9
 const second=holdout(o.observations)
 assert.deepEqual(first.models.map(m=>m.w),second.models.map(m=>m.w))
 near(first.models[2].observed,.25594247)
 assert.ok(Math.max(...first.models[2].w)<=.35000001)
})
test('scripts contain no machine-specific paths',()=>{
 const files=readdirSync('scripts',{recursive:true}).filter(f=>/\.(py|sh)$/.test(f))
 assert.ok(files.length>60)
 for(const f of files)assert.doesNotMatch(readFileSync('scripts/'+f,'utf8'),/['"= (](\/tmp|\/mnt|\/home|\/Users|\/root)\//,f)
})
test('corrected results keep the months and benchmark of the original study',()=>{
 const original=JSON.parse(readFileSync('results/original/curves.json'))
 const october=original.labels.indexOf('2016-10-28')
 // The Diwali session on Sunday 30 October 2016 now ends that month.
 assert.equal(data.labels[october],'2016-10-30')
 assert.ok(Math.abs(data.NIFTY[october]-original.NIFTY[october])<.002)
 for(const key of ['labels','NIFTY'])assert.deepEqual(data[key].toSpliced(october,1),original[key].toSpliced(october,1))
 assert.equal((replay(data,'A','','z').annual*100).toFixed(2),'26.39')
 assert.equal((replay(original,'A','','z').annual*100).toFixed(2),'19.19')
})
test('ranking prices contain no unadjusted splits',()=>{
 for(const [symbol,{closes}] of Object.entries(research.records))
  closes.forEach((close,i)=>{if(i&&close&&closes[i-1])assert.ok(close/closes[i-1]>.6,symbol)})
})
test('price corrections use valid sessions and events',()=>{
 const read=f=>readFileSync('data/'+f,'utf8').trim().split('\n').slice(1).map(row=>row.split(','))
 const weekends=read('weekend_sessions.csv'),events=read('other_events.csv')
 assert.equal(weekends.length,12)
 for(const [date,next] of weekends){
  assert.ok([0,6].includes(new Date(date).getUTCDay()),date)
  assert.ok(next>date,date)
 }
 assert.equal(new Set(events.map(([date,symbol])=>date+symbol)).size,89)
 for(const date of ['2026-02-01','2026-11-08'])assert.ok(research.dates.includes(date),date)
})
