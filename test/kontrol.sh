#!/bin/bash
# bütün modülleri ESM olarak denetle
for f in $1/*.js; do cp $f /tmp/chk.mjs; node --check /tmp/chk.mjs 2>&1 | grep -B4 "SyntaxError" | cut -c1-400 | sed "s|^|$f: |"; done
