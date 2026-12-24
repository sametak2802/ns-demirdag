import { NodeIO, PropertyType } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { quantize, weld, prune, dedup, resample } from '@gltf-transform/functions'; import fs from 'fs';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const [,, a, b, keep] = process.argv; const doc = await io.read(a);
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) { const c = p.getAttribute('COLOR_0'); if (c && c.getType()==='VEC4') { const s = c.getArray(), n = c.getCount(), o = new Uint8Array(n*4); const k = s instanceof Uint16Array ? 1/257 : s instanceof Uint8Array ? 1 : 255; for (let i=0;i<n*4;i++) o[i] = Math.min(255, Math.round(s[i]*k)); c.setArray(o).setNormalized(true); } }
await doc.transform(weld(), dedup({ propertyTypes: [PropertyType.ACCESSOR] }), prune({ keepAttributes: true, keepLeaves: true }), resample(), quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 14, quantizeColor: 8, ...(keep?{pattern:/^(POSITION|NORMAL|TANGENT|TEXCOORD|COLOR|WEIGHTS)/}:{}) }));
await io.write(b, doc); console.log(b, (fs.statSync(b).size/1024|0)+' KB');
