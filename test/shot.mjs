// kullanım: node shot.mjs <oyun> <senaryo.mjs> [w] [h]
import { chromium } from 'playwright';
import http from 'http'; import fs from 'fs'; import path from 'path';
const root = path.resolve('.'); const [,, game, scen, W='1280', H='720', mob=''] = process.argv;
const mime = { html:'text/html', js:'text/javascript', mjs:'text/javascript', json:'application/json', glb:'model/gltf-binary', jpg:'image/jpeg', png:'image/png', webp:'image/webp', mp3:'audio/mpeg', css:'text/css' };
const srv = http.createServer((q,r)=>{ const p = path.join(root, game, decodeURIComponent(q.url.split('?')[0].replace(/\/$/,'/index.html'))); fs.readFile(p,(e,b)=>{ if(e){ r.writeHead(404); r.end(); return; } r.writeHead(200,{'content-type':mime[p.split('.').pop()]||'application/octet-stream','content-length':b.length}); r.end(b); }); }).listen(0);
const port = srv.address().port;
const br = await chromium.launch({ executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--autoplay-policy=no-user-gesture-required'] });
const ctx = await br.newContext({ viewport:{width:+W,height:+H}, deviceScaleFactor:1, hasTouch:!!mob, isMobile:!!mob });
const pg = await ctx.newPage();
if(!process.env.NOTEST) await pg.addInitScript(k=>{ window.__KL = k; window.__TEST = 1; try { if (!window.__KL) localStorage.setItem('ns-fare', '0'); } catch {} }, process.env.KL ? 1 : 0); else await pg.addInitScript((ms)=>{ let id=1; const m=new Map(); window.requestAnimationFrame=f=>{ const i=id++; m.set(i,setTimeout(()=>{ m.delete(i); f(performance.now()); },ms)); return i; }; window.cancelAnimationFrame=i=>{ clearTimeout(m.get(i)); m.delete(i); }; }, +process.env.NOTEST);
pg.on('console', m=>{ const t=m.text(); if(m.type()==='error'||m.type()==='warning'||t.startsWith('#')) console.log('['+m.type()+']', t.slice(0,1500)); });
pg.on('pageerror', e=>console.log('HATA', (e.stack||'').slice(0,900) || e.message || String(e)));
await pg.route(/cdn\.jsdelivr\.net\/npm\/three@[^/]+\/(.*)/, (rt)=>{ const f = rt.request().url().replace(/.*three@[^/]+\//,''); const p = path.join(root,'node_modules/three',f); rt.fulfill({ status:200, contentType:'text/javascript', body:fs.readFileSync(p) }); });
await pg.route(/fonts\.(googleapis|gstatic)\.com|cdn\.jsdelivr\.net\/npm\/@fontsource/, rt=>{ const u = rt.request().url(); const m = u.match(/@fontsource[^/]*\/([^@/]+)@[^/]+\/(.*)/); if(m){ const p = path.join(root,'node_modules',u.match(/@fontsource[^/]*/)[0],m[1],m[2]); if(fs.existsSync(p)) return rt.fulfill({ status:200, contentType: p.endsWith('css')?'text/css':'font/woff2', body: fs.readFileSync(p), headers:{'access-control-allow-origin':'*'} }); } rt.abort(); });
const t0 = Date.now(); await pg.goto(`http://127.0.0.1:${port}/`, { waitUntil:'domcontentloaded' });
const shot = async (n)=>{ await pg.screenshot({ path:`test/${n}.jpg`, type:'jpeg', quality:88, timeout:120000 }); console.log('kare', n, ((Date.now()-t0)/1000).toFixed(1)+'s'); };
// n adım simülasyon (çizmeden), sonra 1 kare çiz
const step = (n=1, dt=1/30)=> pg.evaluate(([n,dt])=>{ const E=window.__E; for(let i=0;i<n-1;i++) E.frame(dt,false); E.frame(dt,true); E.r.getContext().finish(); return { calls:E.r.info.render.calls, tris:E.r.info.render.triangles }; }, [n,dt]);
const m = await import(path.resolve(scen)); try { await m.default({ pg, shot, step, sleep:ms=>new Promise(r=>setTimeout(r,ms)) }); } catch(e){ console.log('SENARYO HATASI', e.message.slice(0,600)); }
await br.close(); srv.close(); process.exit(0);
