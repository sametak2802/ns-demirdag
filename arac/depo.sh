#!/bin/bash
# çalışma klasöründen GitHub deposuna kopyalar (yalnız Demirdağ'a ait olanlar). kullanım: arac/depo.sh <depo klasörü>
set -e; cd "$(dirname "$0")/.."; R=${1:-/home/claude/ns-demirdag}; [ "$(pwd -P)" = "$(cd $R && pwd -P)" ] && { echo "zaten depodasın"; exit 0; }
for k in dag lib arac blender audio test; do rm -rf "$R/$k"; mkdir -p "$R/$k"; done
cp -r dag/. $R/dag/; cp lib/core.js $R/lib/; cp build.py quant.mjs rigout.mjs glbinfo.mjs $R/arac/ 2>/dev/null || true; mv $R/arac/build.py $R/build.py
for f in anim_az.py arazi.c dunya_paket.py fark.py glb.py lod.mjs lst.mjs pul.py say.mjs sikis.py simge.py depo.sh indir_dali.sh; do cp arac/$f $R/arac/; done
for f in alp bl bocek canavar dunya dusman evren hayvan ikon kahraman kaya_doku koy kule rig silah tex_dag tex_kil texlib yay; do cp blender/$f.py $R/blender/; done; cp blender/rig.json blender/kuyruk.json $R/blender/
cp audio/dag.py audio/savas.py audio/synth.py $R/audio/
for f in akin apk av1 b1 b2 b3 b4 b5 b6 bn bot2 bot_dag e1 e2 fr ft fz fz2 g1 h1 h2 hiz hl i1 i2 i3 ilk k1 k2 kapak kapak2 kr l1 mg mini oa oa2 oa3 ok ok2 ot pf2 pf3 pf4 ph r1 r2 rt s1 s2 s3 s4 s5 s6 s7 shot simge tk tl1 tl2 tp ts1 tz w1 w2 w3 yg yn yn2 z1 z2 z3; do [ -f test/$f.mjs ] && cp test/$f.mjs $R/test/; done; cp test/kontrol.sh $R/test/
echo "tamam"; du -sh $R/dag | cut -f1; ls $R/test | wc -l
