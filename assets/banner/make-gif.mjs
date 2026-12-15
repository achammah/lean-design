import pw0 from 'playwright-core'; const pw=pw0.default||pw0;
const [url,dir]=process.argv.slice(2);
const b=await pw.webkit.launch(); const p=await b.newPage({viewport:{width:1280,height:440},deviceScaleFactor:1.25});
await p.goto(url,{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
const fps=20, ts=[];
for(let t=0;t<=10.2;t+=1/fps)ts.push(t);
for(let i=0;i<20;i++)ts.push(10.2);
for(let t=10.2;t>=0;t-=2/fps)ts.push(Math.min(t,9.6));
for(let i=0;i<12;i++)ts.push(0);
let k=0; for(const t of ts){await p.evaluate(t=>render(t),t); await p.screenshot({path:`${dir}/f${String(k++).padStart(4,'0')}.png`});}
await b.close(); console.log('frames',k);
