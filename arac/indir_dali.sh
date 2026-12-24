#!/bin/bash
# APK'yı "indir" dalına koyar: README'deki link ve uygulamadaki "Yeni sürüm" düğmesi oradan indirir. kullanım: arac/indir_dali.sh <apk> <sürüm>
set -e; APK=$(realpath "$1"); S=$2; [ -n "$S" ] || { echo "sürüm yaz, örnek: 1.1"; exit 1; }
U=$(git -C "$(dirname "$0")/.." remote get-url origin); D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; cd "$D"
git init -q -b indir; git remote add origin "$U"; cp "$APK" NS-Demirdag.apk; echo "$S" > surum.txt
printf '# NS Demirdağ %s\n\n[NS-Demirdag.apk dosyasını indir](https://github.com/sametak2802/ns-demirdag/raw/indir/NS-Demirdag.apk)\n\nBu dal yalnız indirilecek dosyayı tutar. Kaynak kod [ana dalda](https://github.com/sametak2802/ns-demirdag).\n' "$S" > README.md
git add -A; git commit -q -m "NS Demirdağ $S"; git push --force origin indir
