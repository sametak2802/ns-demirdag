import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { execSync } from 'child_process';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const fs = execSync('find /home/claude/ext/kk_adv /home/claude/ext/kk_skel -name "*.glb" | grep -i character | head -40').toString().trim().split('\n'); console.log(fs.map(f=>f.split('/').pop()).join(' '));
for (const f of [fs.find(x=>/Rogue\.glb/.test(x)), fs.find(x=>/Skeleton_Warrior/.test(x))].filter(Boolean)) { const d = await io.read(f); console.log(f.split('/').pop(), d.getRoot().listAnimations().length, d.getRoot().listAnimations().map(a=>a.getName()).join(' ')); }
