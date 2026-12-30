const d3=require('d3-geo'),tj=require('topojson-client');global.window={};require('../../../x.js');
const w=require('../../../world.json');const fc=tj.feature(w,w.objects[Object.keys(w.objects)[0]]);
const by={};fc.features.forEach(f=>by[f.id]=f);
for(const [k,v] of Object.entries(window.X)){const f=by[k];if(!f)continue;
 for(const x of v.w){const p=[x[2],x[1]];if(d3.geoContains(f,p))continue;
  // distance to polygon centroid-ish: min distance to boundary sample
  let best=1e9;const g=f.geometry;const rings=g.type=='Polygon'?g.coordinates:g.coordinates.flat();
  for(const r of rings)for(const q of r){const dd=d3.geoDistance(p,q)*6371;if(dd<best)best=dd}
  if(best>60)console.log(k,x[0],Math.round(best)+'km');}}
