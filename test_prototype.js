// Logic smoke tests using a minimal DOM fixture; NOT a browser integration test.
const fs = require('fs'), vm = require('vm'), assert = require('assert/strict');
const path = require('path');
const html = fs.readFileSync(path.join(__dirname,'Context_Passport_Prototype.html'),'utf-8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
function el(id=''){
 const classes=new Set();
 return {id,dataset:{},textContent:'',innerHTML:'',attrs:{},open:false,
  classList:{toggle(name,force){const b=force===undefined?!classes.has(name):force;b?classes.add(name):classes.delete(name);return b;}},
  setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,fn){this[k]=fn;},
  showModal(){this.open=true},close(){this.open=false}};
}
const ids=['refs','scopes','notice','taskstatus','continue','result','activity','claims','receipt','consent','shareDialog','decline','approve','refresh','reset','d0'];
const els=Object.fromEntries(ids.map(id=>[id,el(id)]));const buttons=['local','shared','stale','failed'].map(s=>{let b=el();b.dataset.state=s;return b});
const ctx=vm.createContext({document:{getElementById:id=>els[id],querySelectorAll:()=>buttons}});
vm.runInContext(js,ctx);
assert.match(els.notice.textContent,/no team index/);assert.match(els.scopes.innerHTML,/Not shared/);
buttons[1].onclick();assert.match(els.refs.textContent,/Index: master/);assert.match(els.taskstatus.textContent,/Ready for scoped/);
buttons[2].onclick();assert.match(els.notice.textContent,/differs/);els.refresh.onclick();assert.match(els.activity.textContent,/still differs/);
buttons[3].onclick();assert.match(els.notice.textContent,/did not finish/);els.refresh.onclick();assert.match(els.activity.textContent,/unavailable/);
els.consent.onclick();assert.equal(els.shareDialog.open,true);els.decline.onclick();assert.equal(els.shareDialog.open,false);assert.match(els.notice.textContent,/no team index/);
els.consent.onclick();els.approve.onclick();assert.match(els.taskstatus.textContent,/Ready for scoped/);els.continue.onclick();assert.match(els.result.textContent,/receipt attached/);
els.reset.onclick();els.continue.onclick();assert.match(els.result.textContent,/scope limitation attached/);
const b=el();b.dataset.evidence='0';els.claims.click({target:{closest:()=>b}});assert.equal(b.attrs['aria-expanded'],true);assert.equal(b.textContent,'Hide evidence');
console.log('PASS: local, shared, stale, failed, consent decline/approve, refresh, handoff, evidence toggle, reset (DOM fixture only).');
