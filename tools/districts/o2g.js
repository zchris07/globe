const fs=require('fs'),o2g=require('osmtogeojson');
const d=JSON.parse(fs.readFileSync(process.argv[2]));const g=o2g(d,{flatProperties:true});
g.features=g.features.filter(f=>/Polygon/.test(f.geometry.type)&&String(f.id).startsWith('relation/'));
fs.writeFileSync(process.argv[3],JSON.stringify(g));
