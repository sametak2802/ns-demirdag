// uygulama simgesi: tolgalı alp, arkasında yanan dağ (1024x1024)
export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:120000});
  const V=JSON.parse(process.env.V||'[]');
  await pg.evaluate(()=>{ const K=T.YENI('Samet','alp'); K.sv=45; K.giy={silah:{id:'k7',n:1,a:9},zirh:{id:'z3',n:1,a:7},kask:{id:'m3',n:1,a:4}}; T.basla(K); T.O.dene=1; T.O.giyin(); T.me.p.set(2.6,0,252.2); T.me.p.y=T.O.W.yer.yuru(2.6,252.2); T.me.yaw=.0; T.me.ch.yaw=0; T.SV.obek.forEach(o=>o.t=999); T.SV.mobs.slice().forEach(f=>{ f.yok=1; f.g.visible=false; }); for(const q of ['#hud','#duyuru','#etiket','#pad']) document.querySelector(q).style.display='none'; T.E.setQ('ultra'); });
  await step(46); let i=0; for(const v of V){ await pg.evaluate(v=>{ const p=T.me.p; T.me.yaw=v.y; T.me.ch.yaw=v.y; T.me.ch.g.rotation.y=v.y; T.O.W.saat=v.s; T.O.bak={p:[p.x+v.c[0],p.y+v.c[1],p.z+v.c[2]],l:[p.x+v.l[0],p.y+v.l[1],p.z+v.l[2]],f:v.f}; },v); await step(6); await shot((process.env.AD||'simge')+i++); }
};
