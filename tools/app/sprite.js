const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
const list=JSON.parse(fs.readFileSync('../../countries.json')).map(c=>c.c2);
const C=17,w=96,h=72,R=Math.ceil(list.length/C);
const html='<html><body style="margin:0;background:transparent"><div style="display:grid;grid-template-columns:repeat('+C+','+w+'px);grid-auto-rows:'+h+'px">'+list.map(c=>'<img src="data:image/svg+xml;base64,'+fs.readFileSync('flag-icons-7.8.0/package/flags/4x3/'+c+'.svg').toString('base64')+'" style="width:'+w+'px;height:'+h+'px;display:block">').join('')+'</div></body></html>';
const b=await chromium.launch();const p=await b.newPage({viewport:{width:C*w,height:R*h},deviceScaleFactor:1});
await p.setContent(html);await p.waitForTimeout(1500);
await p.screenshot({path:'../../flags.png',omitBackground:true});
fs.writeFileSync('../../flagidx.json',JSON.stringify({C,w,h,R,order:list}));
await b.close();})();
