// Thomas Vikström | 2026-12-13 15:36 EET | Exercise the dashboard history loader without a live EVK.
const assert=require('node:assert/strict'), vm=require('node:vm');
const html=require('node:fs').readFileSync('dashboard.html','utf8');
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(m[1]);
const controls={}, requests=[];
function element(id){
 return controls[id]??={hidden:true,addEventListener(k,f){this[k]=f},replaceChildren(){},append(){}};
}
let tick,observe,finish;
const ctx={
 document:{getElementById:element,createElement:element,addEventListener(){}},
 MutationObserver:class{constructor(f){observe=f}observe(){}},
 fetch(url){requests.push(url);return new Promise(resolve=>{finish=()=>resolve({ok:true,json:async()=>({passes:[],total:70})})})},
 setInterval(f){tick=f},setTimeout,clearTimeout,AbortController
};
vm.runInNewContext('let meteorLoaded=false,meteorPasses,meteorControlToken;'+
 html.slice(html.indexOf('let meteorLimit='),html.indexOf("document.getElementById('meteor-pass').addEventListener"))+
 html.slice(html.indexOf("meteorMore.addEventListener"),html.indexOf('setInterval(refreshMeteor,5000);')+ 'setInterval(refreshMeteor,5000);'.length),ctx);
(async()=>{
 tick();assert.equal(requests.length,0);
 element('panel-satellites').hidden=false;observe();tick();observe();
 assert.deepEqual(requests,['/api/meteor?limit=30']);
 finish();await new Promise(setImmediate);tick();
 assert.equal(requests.length,1);
 assert.equal(element('meteor-more').hidden,false);
 element('meteor-more').click();assert.equal(requests[1],'/api/meteor?limit=60');
 finish();await new Promise(setImmediate);
 ctx.document.hidden=true;await ctx.loadMeteor(true);assert.equal(requests.length,2);
 console.log('History visibility, request deduplication, refresh and expansion passed');
})().catch(e=>{console.error(e);process.exit(1)});
