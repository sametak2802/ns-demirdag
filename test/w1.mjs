export default async ({pg,shot,step,sleep})=>{ await pg.waitForFunction(()=>window.T,{timeout:180000});
  const L=[['w_koy',[30,2.2,390],[0,12,250]],['w_ova',[-60,2,400],[60,6,300]],['w_orman',[-330,2,205],[-420,4,150]],['w_col',[420,2.5,165],[540,12,110]],['w_kar',[10,2.2,-170],[-4,20,-330]],['w_dag',[-10,2.5,-330],[0,60,-560]]];
  for(const [n,p,l,f,s] of (globalThis.LL||L)){ await pg.evaluate(([p,l,f,s])=>BAK(p,l,f,s),[p,l,f||55,s??.31]); const r=await step(2); await shot(n); console.log(n,JSON.stringify(r), await pg.evaluate(()=>T.W.yer.sayi)); } };
