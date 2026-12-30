const fs=require('fs'),Pbf=require('pbf'),d3=require('d3-geo'),topo=require('topojson-client');
const C=JSON.parse(fs.readFileSync('../../../countries.json'));
const T=JSON.parse(fs.readFileSync('../../../world.json'));
// cities
const pbf=new Pbf(fs.readFileSync('../dl/atc/package/cities.pbf'));let lat=0,lon=0;const cities=[];
while(pbf.pos<pbf.length){cities.push(pbf.readMessage((tag,c,p)=>{if(tag===2)c.name=p.readString();else if(tag===3)c.country=p.readString();else if(tag===7)c.fc=p.readString();else if(tag===9)c.pop=p.readVarint();else if(tag===10){lon+=p.readSVarint();c.lon=lon/1e5}else if(tag===11){lat+=p.readSVarint();c.lat=lat/1e5}else if(tag===1)p.readSVarint();else if([4,5,6,8].includes(tag))p.readString()},{name:'',country:'',pop:0}))}
const byC={};for(const c of cities){if(c.fc&&c.fc.startsWith('PPLX'))continue;(byC[c.country]=byC[c.country]||[]).push(c)}
const out={};
for(const c of C){const l=(byC[c.c2.toUpperCase()]||[]).sort((a,b)=>b.pop-a.pop);const seen=new Set();const top=[];for(const x of l){if(seen.has(x.name))continue;if(top.some(t=>d3.geoDistance([t[2],t[1]],[x.lon,x.lat])*6371<22))continue;seen.add(x.name);top.push([x.name,+x.lat.toFixed(3),+x.lon.toFixed(3),x.pop]);if(top.length===3)break}out[c.id]={ci:top}}
// rivers
const R=JSON.parse(fs.readFileSync('../dl/rivers10.geojson')).features.filter(f=>f.properties.featurecla==='River'&&(f.properties.name_en||f.properties.name)&&f.properties.scalerank<=8&&!/Branch|Canal|Delta|Channel/i.test(f.properties.name_en||f.properties.name));
const groups={};for(const f of R){const n=(f.properties.name_en||f.properties.name).trim();const g=groups[n]=groups[n]||{n,sr:99,lines:[]};g.sr=Math.min(g.sr,f.properties.scalerank);const gm=f.geometry;for(const ln of gm.type==='LineString'?[gm.coordinates]:gm.coordinates)g.lines.push(ln)}
const G=Object.values(groups);for(const g of G){g.len=0;for(const l of g.lines)for(let i=1;i<l.length;i++)g.len+=d3.geoDistance(l[i-1],l[i])*6371;g.bb=d3.geoBounds({type:'MultiLineString',coordinates:g.lines})}
const ids=[...new Set(T.objects.countries.geometries.map(g=>g.id))];
const used={};
for(const id of ids){
  const poly={type:'Feature',geometry:topo.merge(T,T.objects.countries.geometries.filter(x=>x.id===id))};const bb=d3.geoBounds(poly);
  const cand=[];
  for(const g of G){
    if(bb[0][0]<=bb[1][0]&&g.bb[0][0]<=g.bb[1][0]&&(g.bb[1][0]<bb[0][0]||g.bb[0][0]>bb[1][0]||g.bb[1][1]<bb[0][1]||g.bb[0][1]>bb[1][1]))continue;
    let inside=0;for(const l of g.lines)for(let i=1;i<l.length;i++){const m=[(l[i-1][0]+l[i][0])/2,(l[i-1][1]+l[i][1])/2];if(m[0]<bb[0][0]-1&&bb[0][0]<=bb[1][0])continue;if(d3.geoContains(poly,m))inside+=d3.geoDistance(l[i-1],l[i])*6371}
    if(inside>=40)cand.push({n:g.n,sr:g.sr,inside,len:g.len});
  }
  cand.sort((a,b)=>(b.inside*(1+b.len/2000)/(1+a.sr*0)) - (a.inside*(1+a.len/2000)));
  const RN={Huang:'Yellow River',Amazonas:'Amazon','Godävari':'Godavari',Tajo:'Tagus',Duero:'Douro'};const top=cand.slice(0,2);out[id]=out[id]||{};out[id].rv=top.map(x=>[x.n,RN[x.n]||x.n]);for(const x of top)used[x.n]=1;
  out[id]._c=cand.slice(0,5).map(x=>x.n+':'+Math.round(x.inside)+'/'+Math.round(x.len)+'/'+x.sr).join(', ');
}
const riv={};for(const n in used){const g=groups[n];riv[n]=g.lines.map(l=>{const o=[];let last=null;for(const p of l){const q=[+p[0].toFixed(2),+p[1].toFixed(2)];if(!last||Math.abs(q[0]-last[0])+Math.abs(q[1]-last[1])>=0.04){o.push(q);last=q}}const e=l[l.length-1];o.push([+e[0].toFixed(2),+e[1].toFixed(2)]);return o})}
fs.writeFileSync('geo.json',JSON.stringify(out));fs.writeFileSync('../../../rivers.json',JSON.stringify(riv));
for(const id of ['USA','DEU','EGY','BRA','CHN','IND','FRA','GBR','RUS','NGA','AUS','JPN','ARG','COD','IRQ','PAK','CAN','MEX','ITA','ESP'])console.log(id,JSON.stringify(out[id].ci.map(x=>x[0])),'|',out[id]._c);
console.log('rivers used',Object.keys(riv).length,fs.statSync('../../../rivers.json').size);
console.log('no cities',C.filter(c=>!out[c.id].ci.length).map(c=>c.id).join(' '));
