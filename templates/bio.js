const $=id=>document.getElementById(id)
const names={johnson:"Cerro Johnson",yanez:"Panteón Yáñez","19389":"↳ Proyecto 19389"}
const order=['johnson','19389','yanez']
const row=xs=>'<tr>'+xs.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const taxon=(id,name)=>'<a href="https://www.inaturalist.org/taxa/'+Number(id)+'"><i>'+esc(name)+'</i></a>'
const fmt=x=>Number(x).toLocaleString('es-MX')
const signed=x=>x>0?'+'+x:String(x).replace('-','−')
$('totales').innerHTML=data.resumen.map(r=>row([names[r.universo==='19389'?'19389':r.site],...[r.registros,r.registros_elegibles,r.riqueza,r.jornadas].map(fmt)])).join('')
$('pares').innerHTML=order.map(s=>{
 const p=(s==='19389'?data.proyecto:data.periodos.filter(r=>r.site===s)).filter(r=>['2020-2022','2023-2025'].includes(r.periodo))
 const range=data.sensibilidad.find(r=>r.universo===s)
 return row([names[s],...p.map(r=>Number(r.riqueza_por_jornadas).toFixed(1)),range.n,signed(range.p025)+' a '+signed(range.p975)])
}).join('')
$('cold').innerHTML=data.termica_lista.map(r=>row([taxon(r.taxon_id,r.scientific_name),names[r.site],r.cool_days,r.cool_cells,r.cool_obs])).join('')
$('groups').innerHTML=Object.entries({mariposas:'Mariposas',abejas:'Abejas',colibries:'Colibríes',sirfidos:'Sírfidos',potenciales:'Total'}).map(([g,label])=>row([label,...order.map(s=>{
 const v=data.grupos.find(r=>r.site===s&&r.periodo==='2013-2026'&&r.grupo===g)
 return v.registros_elegibles+' / '+v.especies
})])).join('')
$('grass').innerHTML=data.buffel.filter(r=>r.site==='johnson').map(r=>row([r.periodo.replace('2024-2024','2024'),r.registros,r.dias_buffel,r.celdas_buffel+' / '+r.celdas_con_datos])).join('')
$('visits').innerHTML=data.recorridos.map(r=>row([r.id+' · '+names[r.site],signed(r.exceso_C)+' °C',r.ndvi,r.dias_inat_180m,'<a href="https://www.openstreetmap.org/?mlat='+r.lat+'&mlon='+r.lon+'#map=17/'+r.lat+'/'+r.lon+'">Ubicar ↗</a>'])).join('')
function chart(){
 const field=$('metric').value, max=Math.max(...data.anual.map(r=>Number(r[field])))
 let svg='<line x1="13" y1="230" x2="868" y2="230" stroke="#acb5a7"/>'
 for(let i=0;i<14;i++){
  const x=44+61*i
  svg+='<text x="'+x+'" y="258" text-anchor="middle" font-size="15">'+(2013+i)+'</text>'
  ;['johnson','yanez'].forEach((s,j)=>{
   const r=data.anual.find(r=>r.site===s&&Number(r.anio)===2013+i)
   const value=Number(r[field]),height=190*value/max,center=x+(j?13:-13),color=j?'#ad4023':'#166359'
   svg+='<rect x="'+(center-11)+'" y="'+(230-height)+'" width="22" height="'+height+'" fill="'+color+'"/><text x="'+center+'" y="'+(221-height)+'" text-anchor="middle" font-size="13" fill="'+color+'">'+(+r.jornadas?value:'—')+'</text>'
  })
 }
 $('annual').innerHTML=svg
}
$('metric').onchange=chart
chart()
const palette={temp:['#186875','#77b5ab','#d4d9ca','#f2b877','#d46536','#9d301f'],ndvi:['#aa6239','#deab73','#e1d4a0','#a0c490','#569673','#135648'],cool:['#1c7085','#d4d9ca']}
const labels={temp:['< −2 °C','−2 a −1','−1 a 0','0 a 1','1 a 2','≥ 2 °C'],ndvi:['< 0.10','0.10–0.13','0.13–0.16','0.16–0.19','0.19–0.22','≥ 0.22'],cool:['25 % más fresco de cada sitio','Demás celdas']}
function renderMaps(layer){
 document.querySelectorAll('[data-layer]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.layer===layer))
 $('legend').innerHTML=palette[layer].map((c,i)=>'<span><i class="circ" style="background:'+c+'"></i>'+labels[layer][i]+'</span>').join('')
 $('maps').innerHTML=['johnson','yanez'].map(s=>{
  const {cells,border,q25}=data.mapa[s]
  const vertices=border.flat(2)
  const xs=vertices.map(p=>p[0]),ys=vertices.map(p=>p[1])
  const a=Math.floor(Math.min(...xs))-.25,b=Math.floor(Math.min(...ys))-.25
  const w=Math.ceil(Math.max(...xs))-a+.25,h=Math.ceil(Math.max(...ys))-b+.25
  const path=border.flat(1).map(r=>'M'+r.map(p=>p.join(' ')).join('L')+'Z').join('')
  let g='<svg viewBox="'+[a,b,w,h].join(' ')+'" role="img" aria-label="Cuadrícula de '+names[s]+'"><defs><clipPath id="'+s+'"><path d="'+path+'" clip-rule="evenodd"/></clipPath></defs><g clip-path="url(#'+s+')">'
  for(const z of cells){
   const index=layer==='cool'?(z.cool?0:1):(layer==='temp'?[-2,-1,0,1,2]:[.10,.13,.16,.19,.22]).filter(t=>z[layer]>=t).length
   g+='<rect x="'+z.col+'" y="'+z.row+'" width="1" height="1" fill="'+palette[layer][index]+'"><title>'+signed(z.temp)+' °C recientes · NDVI '+z.ndvi+' · '+signed(z.longterm)+' °C históricos</title></rect>'
  }
  g+='</g><path d="'+path+'" stroke="#103c35" stroke-width=".035" fill="none"/>'
  for(const z of cells.filter(r=>r.code)){
   g+='<g transform="translate('+(z.col+.5)+' '+(z.row+.5)+')"><circle r=".397" stroke="white" stroke-width=".05" fill="#103c35"/><text text-anchor="middle" y=".13" font-size=".36" fill="white" font-weight="700">'+z.code+'</text></g>'
  }
  return '<figure><figcaption>'+names[s]+' · '+cells.length+' celdas</figcaption>'+g+'</svg><small>'+(layer==='cool'?'Cuartil fresco hasta '+q25.toFixed(2)+' °C respecto al sitio, 2013–26.':'Mayo y junio de 2023–26 · 120 m por celda.')+'</small></figure>'
 }).join('')
}
document.querySelectorAll('[data-layer]').forEach(b=>b.onclick=()=>renderMaps(b.dataset.layer))
renderMaps('temp')
function catalog(){
 const k=$('kind').value,q=$('search').value.trim().toLowerCase()
 const result=data.inventario.filter(r=>r.nombre.toLowerCase().includes(q)&&(k==='all'||(k==='both'?+r.johnson&&+r.yanez:+r[k])))
 $('count').textContent=result.length+(result.length===1?' especie':' especies')
 $('species').innerHTML=result.map(r=>row([taxon(r.taxon_id,r.nombre),r.johnson,r.proyecto_19389,r.yanez])).join('')||'<tr><td colspan="4">Sin coincidencias con este filtro.</td></tr>'
 $('inv').scrollTop=0
}
$('search').oninput=catalog
$('kind').onchange=catalog
catalog()
