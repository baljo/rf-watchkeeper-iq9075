const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('dashboard.html','utf8');
const box={style:{}},ctx={document:{getElementById:id=>{assert.equal(id,'rf-watchdog-alert');return box;}}};
vm.runInNewContext(html.slice(html.indexOf('function renderWatchdogAlert('),html.indexOf('function renderRFHealth(')),ctx);
const now=Date.now();
function render(status,result,age=0){
 ctx.renderWatchdogAlert({server_time:new Date(now).toISOString(),rf_health:[{serial:'V4MAIN01',status,detail:'3 consecutive failed RF jobs',watchdog_alerts:result?[{result,detail:result,timestamp:new Date(now-age*1000).toISOString()}]:[]}]});
}
render('GREEN');assert.ok(box.hidden);
render('RED');assert.match(box.textContent,/3 consecutive/);
render('BUSY','failed');assert.match(box.textContent,/failed/);
render('GREEN','recovered',1799);assert.equal(box.style.color,'#14532d');assert.ok(!box.hidden);
render('GREEN','recovered',1800);assert.ok(box.hidden);
render('RED','recovered');assert.equal(box.style.color,'#861c13');
render('DISABLED','failed');assert.ok(box.hidden);
console.log('RF dashboard alert checks passed');
