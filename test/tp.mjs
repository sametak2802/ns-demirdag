// arazi görünüşü: AD=önek
export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:120000}); const A=process.env.AD||'tp';
  await pg.evaluate(()=>{ const K=T.YENI('Samet','alp'); K.saat=.40; K.x=0; K.z=250; T.basla(K); document.querySelector('#hud').hidden=true; }); await step(20); let i=0;
  for(const [p,l,f] of [[[-3,26,262],[-30,34,140],50],[[60,30,200],[-80,50,40],55],[[-380,26,205],[-470,40,130],55],[[430,3,150],[470,12,90],55],[[20,3,-300],[60,20,-380],55],[[-200,3,-150],[-140,20,-260],55]]){ await pg.evaluate(([p,l,f])=>{ const y=T.O.W.yer; p[1]=y.yuru(p[0],p[2])+2.4; l[1]=y.yuru(l[0],l[2])+1; T.me.p.set(p[0],p[1]-2,p[2]); T.O.bak={p,l,f}; },[p,l,f]); await step(3); await shot(A+'_'+(i++)); } };
