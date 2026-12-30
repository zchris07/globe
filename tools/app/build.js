const fs=require('fs');
const ct=require('./countries-and-timezones-3.11.0/package/dist/index.js');
const wc=JSON.parse(fs.readFileSync('world-countries-5.1.0/package/countries.json'));
const cj=n=>JSON.parse(fs.readFileSync('country-json-2.3.0/package/src/country-by-'+n+'.json'));
const ab=cj('abbreviation'), byName={};for(const a of ab)byName[a.country]=a.abbreviation;
function idx(n,k){const o={};for(const r of cj(n)){const c=byName[r.country];if(c&&r[k]!=null)o[c]=r[k]}return o}
const pop=idx('population','population'),dish=idx('national-dish','dish'),ind=idx('independence-date','independence'),coast=idx('costline','costline'),land=idx('landlocked','landlocked');
const topo=JSON.parse(fs.readFileSync('world-atlas-2.0.2/package/countries-110m.json'));
const byN={};for(const c of wc)if(c.ccn3)byN[c.ccn3]=c.cca3;
const extra={'N. Cyprus':'CYP','Somaliland':'SOM','Kosovo':'UNK'};
const onMap=new Set();
for(const g of topo.objects.countries.geometries){const k=g.id?byN[g.id]:extra[g.properties.name];if(!k)throw g;g.id=k;onMap.add(k);delete g.properties}
fs.writeFileSync('out/world.json',JSON.stringify(topo));
const LEFT='AG AU BS BD BB BT BW BN CY DM TL SZ FJ GD GY HK IN ID IE JM JP KE KI LS MO MW MY MV MT MU MZ NA NR NP NZ PK PG KN LC VC WS SC SG SB ZA LK SR TZ TH TO TT TV UG GB ZM ZW VI VG KY BM FK MS TC AI IM JE GG CK NU NF CX CC SH PN'.split(' ');
const out=[];const missPop=[];
for(const c of wc){
  if(!(c.independent||c.unMember||onMap.has(c.cca3)))continue;
  if(c.cca3==='UMI')continue;
  const tz=ct.getCountry(c.cca2);
  const r={id:c.cca3,c2:c.cca2.toLowerCase(),n:c.name.common,o:c.name.official,cap:c.capital||[],reg:c.region,sub:c.subregion,
    lang:Object.values(c.languages||{}),cur:Object.entries(c.currencies||{}).map(([k,v])=>v.name+(v.symbol?' ('+v.symbol+')':'')),
    tz:tz?[...new Set(tz.timezones.map(z=>ct.getTimezone(z)?.utcOffsetStr).filter(Boolean))].sort():[],
    call:c.idd&&c.idd.root?(c.idd.suffixes.length===1?c.idd.root+c.idd.suffixes[0]:c.idd.root):'',
    drv:LEFT.includes(c.cca2)?'left':'right',b:c.borders||[],area:c.area,ll:c.latlng,ll2:c.landlocked,map:onMap.has(c.cca3)?1:0,
    pop:pop[c.cca2]||null,dish:dish[c.cca2]||null,ind:ind[c.cca2]||null,coast:coast[c.cca2]??null,un:c.unMember?1:0};
  if(!r.pop)missPop.push(c.cca3+' '+c.name.common);
  out.push(r);
}
fs.writeFileSync('out/countries.json',JSON.stringify(out));
console.log(out.length,'map',onMap.size,'nomap',out.filter(x=>!x.map).map(x=>x.id).join(' '));console.log('missPop',missPop.join(', '));
