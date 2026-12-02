const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
let closed = false, busy = false, writes = 0, failPrefill = false;
const rows = Array.from({length:50}, (_,i)=>[i+1,i%2?'B':'A','','UNISSUED']);
const sheet = {getRange(row,col){return {setValues(values){writes++; rows[row-2].splice(col-1,4,...values[0]);}}}};
const context = vm.createContext({
  PropertiesService:{getScriptProperties:()=>({getProperty:()=>closed?'NO':'YES'})},
  LockService:{getScriptLock:()=>({tryLock:()=>!busy,releaseLock(){}})},
  SpreadsheetApp:{openById:()=>({getSheetByName:()=>sheet}),flush(){}},
  Utilities:{getUuid:()=>String(writes+1).padStart(32,'0').split('').reverse().join('')},
  rows, mockUrl:(g,c)=>{if(failPrefill)throw Error('prefill failed');return 'https://docs.google.com/forms/mock/'+g+'/'+c;}
});
vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),context);
vm.runInContext('checkFomoLedger_ = () => rows; fomoPrefilledUrl_ = mockUrl;',context);
const reserve=(i)=>context.reserveFomoAssignment({browserToken:String(i).padStart(32,'0')});
assert.throws(()=>context.reserveFomoAssignment({browserToken:'short'}));
closed=true;assert.throws(()=>reserve(1));closed=false;
busy=true;assert.throws(()=>reserve(1));busy=false;
failPrefill=true;assert.throws(()=>reserve(1));failPrefill=false;assert.equal(writes,0);
const first=reserve(1);assert.equal(writes,1);assert.equal(reserve(1).url,first.url);assert.equal(writes,1);
assert.notEqual(reserve(2).url,first.url);assert.equal(writes,2);
for(let i=3;i<=50;i++)reserve(i);
assert.equal(reserve(51).full,true);assert.equal(reserve(1).url,first.url);assert.equal(writes,50);
console.log('PASS invalid token, closed, lock unavailable, failed prefill, first issue, same-token retry, new-token issue, exhaustion, retry after exhaustion');
