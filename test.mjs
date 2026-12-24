import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {replay,yearly} from './dashboard/model.mjs'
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
 near(first.annual,.141323)
 near(last.annual,.236336)
 near(first.wealth*last.wealth,data.A.at(-1))
})
test('stress retains elapsed time',()=>{
 const r=replay(data,'A','','z',10)
 assert.equal(r.removed.length,10)
 assert.equal(r.rows.length,129)
 assert.equal((r.annual*100).toFixed(2),"5.55")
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
 for(const [lag,se] of [[0,.00541505161],[3,.00639635802],[6,.00672586728],[12,.00648774430]]){
  const r=marketModel(x,y,0,lag)
  near(r.beta,.4095807);near(r.alpha,.01257027)
  assert.ok(Math.abs(r.se-se)<1e-10)
 }
 assert.ok(marketModel(x,y,0,3).low>0 && marketModel(x,y,0,6).low<0)
 assert.equal(marketModel(x,y.map(()=>0)),null)
})
test('historical tail and sample volatility',()=>{
 const r=diagnostics(x,y,0)
 near(r.risk,.21302243);near(r.es,.11593892)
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
 near(first.models[2].observed,.31765885)
 assert.ok(Math.max(...first.models[2].w)<=.35000001)
})
test('scripts contain no machine-specific paths',()=>{
 const files=readdirSync('scripts',{recursive:true}).filter(f=>/\.(py|sh)$/.test(f))
 assert.ok(files.length>60)
 for(const f of files)assert.doesNotMatch(readFileSync('scripts/'+f,'utf8'),/['"= (](\/tmp|\/mnt|\/home|\/Users|\/root)\//,f)
})
test('corrected curves cover the published months and share the benchmark',()=>{
 const c=JSON.parse(readFileSync('results/corrected/curves.json'))
 assert.deepEqual(c.labels,data.labels)
 assert.deepEqual(c.NIFTY,data.NIFTY)
 assert.equal((replay(c,'A','','z').annual*100).toFixed(2),'26.31')
})
