#!/bin/bash
# çalışma klasöründen GitHub deposuna kopyalar (yalnız Demirdağ'a ait olanlar). kullanım: arac/depo.sh <depo klasörü>
set -e; cd "$(dirname "$0")/.."; R=${1:-/home/claude/ns-demirdag}; [ "$(pwd -P)" = "$(cd $R && pwd -P)" ] && { echo "zaten depodasın"; exit 0; }
for k in dag lib arac blender audio test insan hayvan agac; do rm -rf "$R/$k"; mkdir -p "$R/$k"; done
cp -r dag/. $R/dag/; cp lib/core.js $R/lib/; cp build.py quant.mjs rigout.mjs glbinfo.mjs $R/arac/ 2>/dev/null || true; mv $R/arac/build.py $R/build.py
for f in anim_az.py arazi.c dunya_paket.py fark.py glb.py lod.mjs lst.mjs pul.py say.mjs sikis.py simge.py depo.sh indir_dali.sh gok.py ot.py sesler.py yaprak2.py zemin2.py dag_yap.py yumusat.c damla.c; do cp arac/$f $R/arac/; done
for f in bl bocek canavar dunya dusman evren ikon kaya_doku koy kule rig silah tex_dag texlib yay; do cp blender/$f.py $R/blender/; done; cp blender/rig.json $R/blender/
cp insan/*.py insan/*.mjs insan/*.js insan/*.html insan/*.c insan/*.sh $R/insan/; rm -f $R/insan/dene*.py $R/insan/incelt5.mjs; cp hayvan/*.py $R/hayvan/; cp agac/*.py agac/*.c agac/*.mjs $R/agac/
cp audio/dag.py audio/savas.py audio/synth.py $R/audio/
for f in akin apk av1 b1 b2 b3 b4 b5 b6 bn bot2 bot_dag e1 e2 fr ft fz fz2 g1 h1 h2 hiz hl i1 i2 i3 ilk k1 k2 kapak kapak2 kr l1 mg mini oa oa2 oa3 ok ok2 ot pf2 pf3 pf4 ph r1 r2 rt s1 s2 s3 s4 s5 s6 s7 shot simge tk tl1 tl2 tp ts1 tz w1 w2 w3 yg yn yn2 z1 z2 z3 ct dz hr hy hz kn sf sp yy gor oa4 ot2 oy yk kapak3 ks dn agacbak sure sure2 bas sk; do [ -f test/$f.mjs ] && cp test/$f.mjs $R/test/; done; cp test/kontrol.sh $R/test/
echo "tamam"; du -sh $R/dag | cut -f1; ls $R/test | wc -l
