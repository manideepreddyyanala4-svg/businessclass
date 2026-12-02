const assert = require('node:assert/strict');
const {gateAssignment} = require('./eligibility_gate');
let reservations = 0;
const reserve = () => { reservations++; return {decision:'ASSIGN'}; };
for (const consent of ['Yes','No','']) {
  for (const a of ['Yes','No','']) for (const b of ['Yes','No',''])
  for (const c of ['Yes','No','']) for (const d of ['Yes','No','']) {
    const result = gateAssignment(consent,[a,b,c,d],reserve);
    assert.equal(result.decision === 'ASSIGN', consent === 'Yes' && [a,b,c,d].every(x=>x==='Yes'));
  }
}
assert.equal(reservations,1);
assert.equal(gateAssignment('Yes',['Yes'],reserve).decision,'INCOMPLETE');
console.log('PASS 243 consent/screening combinations; only all-Yes reserves once');
