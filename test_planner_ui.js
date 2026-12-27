const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('dashboard.html','utf8');
const tab={},box={},ctx={el:id=>id==='tab-satellites'?tab:box};
box.style={};
vm.runInNewContext(html.slice(html.indexOf('function plannerHealth('),html.indexOf('function renderSchedule(')),ctx);
const now=Date.now();
for(const [age,re] of [[0,/^$/],[120,/overdue/],[480,/overdue/],[481,/STALE/],[-1,/unavailable/]]){
 const msg=ctx.plannerHealth({checked_at:new Date(now).toISOString(), generated_at:new Date(now-age*60000).toISOString()});
 assert.match(msg,re);
 ctx.showPlannerHealth(msg);
 assert.equal(box.hidden,!msg);
 if(age===481)assert.match(tab.textContent,/STALE/);
 if(age===0)assert.equal(tab.textContent,'Satellites');
 if(age===481)assert.equal(box.style.color,'#861c13');
}
const fresh={checked_at:new Date(now).toISOString(), generated_at:new Date(now).toISOString()};
assert.match(ctx.plannerHealth({...fresh,warnings:['M2-4 excluded']}),/M2-4 excluded/);
assert.match(ctx.plannerHealth({...fresh,dispatcher_active:false}),/inactive/);
assert.match(ctx.plannerHealth({}),/unavailable/);
assert.match(ctx.plannerHealth({planner_state:'paused'}),/paused/);
console.log('planner UI checks passed');
