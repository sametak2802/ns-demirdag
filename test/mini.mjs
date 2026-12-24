export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:120000});
  await pg.evaluate(()=>{ T.O.inp.touch=true; document.body.classList.add('touch'); const K=T.YENI('Gökbörü','alp'); Object.assign(K,{sv:12,saat:.42,x:-8.8,z:226.8,at:1}); T.basla(K); });
  await step(200); await sleep(500); for(let i=0;i<14;i++) await step(1); await shot('mini'); };
