import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, renderMedia} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const mode=process.argv[2], ids=process.argv.slice(3);
const url=await bundle({entryPoint:path.resolve('src/index.ts'),webpackOverride:(c)=>({...c,resolve:{...c.resolve,alias:{...(c.resolve?.alias??{}),'@':process.cwd()}}})});
for(const f of fs.readdirSync('../props').sort()){ const id=f.replace('.json',''); if(ids.length&&!ids.includes(id))continue;
 const p=JSON.parse(fs.readFileSync('../props/'+f)); const composition=await selectComposition({serveUrl:url,id:'Short',inputProps:p});
 if(mode==='stills'){ fs.mkdirSync('../st/'+id,{recursive:true}); const F=[2,...p.scenes.map(s=>s.from+Math.round(s.dur*.88))];
  for(let i=0;i<F.length;i++) await renderStill({composition,serveUrl:url,inputProps:p,frame:F[i],output:`../st/${id}/${i}.png`,scale:.4}); }
 else { await renderMedia({composition,serveUrl:url,inputProps:p,codec:'h264',crf:26,outputLocation:`../out/${id}.mp4`,concurrency:2}); }
 console.log(id,'done'); }
