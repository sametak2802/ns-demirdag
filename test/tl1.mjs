// telefon yatay: başlık, soy seçimi, oyun içi, ayarlar
export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:120000}); const Y=process.env.AD||'tl';
  await pg.evaluate(()=>{ T.O.inp.touch=matchMedia('(pointer:coarse)').matches; document.body.classList.toggle('touch',T.O.inp.touch); });
  await step(40); await sleep(1200); await step(2); await shot(Y+'_0');
  await pg.evaluate(()=>{ document.querySelector('#yeni').click(); }); await step(60); await sleep(200); await step(1); await shot(Y+'_1');
  await pg.evaluate(()=>{ document.querySelector('#ad-geri').click(); document.querySelector('#b-ayar').click(); }); await step(30); await shot(Y+'_2');
  await pg.evaluate(()=>{ document.querySelector('#a-kapat').click(); const K=T.YENI('Gökbörü','alp'); Object.assign(K,{sv:12,akce:7370,saat:.42,x:-8.8,z:226.8,at:1}); K.giy.silah={id:'b2',n:1,a:3}; K.giy.zirh={id:'z2',n:1,a:5}; K.bec={yer:3,firlat:2,hucum:3,kasirga:3}; K.gor={i:6,d:1,n:0}; T.basla(K); T.ekle('kizil',74); T.ekle('gok',45); T.UI.kurHud(); T.O.arayuz(); }); await step(90); await shot(Y+'_3');
  await pg.evaluate(()=>T.UI.ac('canta')); await sleep(200); await step(1); await shot(Y+'_4');
};
