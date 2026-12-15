import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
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
