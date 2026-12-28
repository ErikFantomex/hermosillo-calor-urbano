// Smoke test for the two embedded scripts, using Node's built-in modules.
const fs = require("node:fs"), assert = require("node:assert/strict"), vm = require("node:vm");
const html = fs.readFileSync("docs/naturalista.html", "utf8");
const els = Object.fromEntries([...html.matchAll(/\bid="?([A-Za-z]+)"?/g)].map(m=>[m[1],{value:"",innerHTML:""}]));
const buttons=["temp","ndvi","cool"].map(layer=>({dataset:{layer},setAttribute(){}}));
els.kind.value="all"; els.metric.value="riqueza";
const doc = {getElementById:id=>els[id],querySelectorAll:()=>buttons};
const js=[...html.matchAll(/<script>(.*?)<\/script>/gs)].map(m=>m[1]).join("\n");
vm.runInNewContext(js,{document:doc});
assert.equal(els.count.textContent,"363 especies");
for(const [k,n] of Object.entries({both:39,johnson:332,yanez:70,proyecto_19389:312})){
 els.kind.value=k; els.kind.onchange(); assert.equal(els.count.textContent,n+" especies");
}
els.search.value="ciliaris";els.search.oninput();assert.equal(els.count.textContent,"1 especie");
for(const button of buttons){
 button.onclick();
 assert.equal((els.maps.innerHTML.match(/<rect /g)||[]).length,108);
 assert.ok(!/undefined|NaN/.test(els.maps.innerHTML));
}
for(const metric of ["riqueza","jornadas","potenciales_jornadas","buffel_jornadas","buffel_registros"]){
 els.metric.value=metric;els.metric.onchange();assert.ok(!/NaN|undefined/.test(els.annual.innerHTML));
}
console.log("Visor OK");
