export default async ({pg})=>{ await pg.waitForFunction(()=>window.T,null,{timeout:200000}); console.log('BASLA', await pg.evaluate(()=>Math.round(performance.now()))); };
