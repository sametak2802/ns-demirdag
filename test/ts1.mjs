// karakter taşıma + uygulama köprüsü (sahte NSKabuk), geri tuşu, kare sınırı
import fs from 'fs';
export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:120000}); const Y=process.env.AD||'ts', K=JSON.parse(fs.readFileSync('/tmp/gokboru.json','utf8'));
  await pg.evaluate(()=>{ T.O.inp.touch=matchMedia('(pointer:coarse)').matches; document.body.classList.toggle('touch',T.O.inp.touch); });
  const g = await pg.evaluate(async K=>{ const m=await import('./kabuk.js'); const c=await m.kodla(K), d=await m.coz('  bak: '+c.slice(0,300)+'\n'+c.slice(300)+' '); const {yuva,...a}=K; const o=[]; for(const k in a) if(JSON.stringify(a[k])!==JSON.stringify(d[k])) o.push([k,JSON.stringify(a[k]).slice(0,200),JSON.stringify(d[k]).slice(0,200)]); return { boy:c.length, bas:c.slice(0,24), fark:o, bozuk:await m.coz(c.slice(0,-9)), bos:await m.coz('selam'), kod:c }; },K); console.log('# kod', g.boy, g.bas, 'fark', JSON.stringify(g.fark), 'bozuk', g.bozuk, 'bos', g.bos);
  await pg.click('#b-tasi'); await step(20); await shot(Y+'_0');
  await pg.evaluate(()=>document.querySelector('#ts-getir').click()); await sleep(100); console.log('# bos kutu:', await pg.textContent('#ts-son'));
  await pg.fill('#ts-kod', g.kod); await pg.evaluate(()=>document.querySelector('#ts-getir').click()); await sleep(400); console.log('# getir:', await pg.textContent('#ts-son')); await step(30); await shot(Y+'_1');
  await pg.fill('#ts-kod', g.kod); await pg.evaluate(()=>document.querySelector('#ts-getir').click()); await sleep(300); console.log('# ikinci:', await pg.textContent('#ts-son'), '|', await pg.textContent('#ts-getir')); await pg.evaluate(()=>document.querySelector('#ts-getir').click()); await sleep(300); console.log('# yerine:', await pg.textContent('#ts-son'));
  await pg.evaluate(()=>document.querySelector('#ts-kapat').click()); await step(60); await shot(Y+'_2'); console.log('# yuva', await pg.evaluate(()=>[...document.querySelectorAll('.yv')].map(b=>b.textContent.trim()).join(' | ')), 'kayit', await pg.evaluate(()=>(localStorage.getItem('ns-demirdag-2')||'').length));
  await pg.click('#b-tasi'); await sleep(200); await step(10); await shot(Y+'_3'); console.log('# geri taşıda', await pg.evaluate(()=>[nsGeri(), document.querySelector('#tasi').hidden, nsGeri()]));
  await pg.click('#b-ayar'); await step(5); await shot(Y+'_4'); console.log('# geri ayarda', await pg.evaluate(()=>[nsGeri(), document.querySelector('#ayar').hidden]));
  await pg.click('#devam'); await step(60); console.log('# oyunda', await pg.evaluate(()=>[T.mode, T.K().ad, T.K().sv, T.K().akce])); await step(60); await shot(Y+'_5');
  console.log('# geri oyunda', await pg.evaluate(()=>[nsGeri(), T.mode, nsGeri(), T.mode])); await pg.evaluate(()=>T.UI.ac('canta')); await sleep(200); await step(1); await shot(Y+'_6'); console.log('# geri pencerede', await pg.evaluate(()=>[T.UI.pencereAcik(), nsGeri(), T.UI.pencereAcik()]));
  await pg.evaluate(()=>nsGeri()); await sleep(100); await step(1); await shot(Y+'_7');
};
