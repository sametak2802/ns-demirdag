import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(process.argv[2]);
const r = doc.getRoot();
const walk=(n,d)=>{ if(d<14) console.log(' '.repeat(d)+n.getName()+(n.getMesh()?' [M:'+n.getMesh().getName()+']':'')+' t='+n.getTranslation().map(x=>x.toFixed(3))+' r='+n.getRotation().map(x=>x.toFixed(2))); n.listChildren().forEach(c=>walk(c,d+1)); };
r.listScenes()[0].listChildren().forEach(c=>walk(c,0));
console.log(r.listAnimations().map(a=>a.getName()+':'+Math.max(...a.listSamplers().map(s=>s.getInput().getMax([0])[0])).toFixed(2)).join('  '));
