import sys,base64,json,os,subprocess
sys.path.insert(0,'/home/claude/oyun/arac'); from sikis import sik
# /tmp/ad.glb -> sıkıştır -> dag/assets/ad.glb.json ;  -eski ad: eldeki base64 dosyayı küçült
def yaz(n,f): d,a,c=sik(f); s=json.dumps(d,separators=(',',':')); open(f'/home/claude/oyun/dag/assets/{n}.glb.json','w').write(s); print(n,a//1024,'->',len(s)//1024,'KB')
if sys.argv[1]=='-eski':
    for n in sys.argv[2:]:
        d=json.load(open(f'/home/claude/oyun/dag/assets/{n}.glb.json'))
        if 'b' in d: open(f'/tmp/{n}_e.glb','wb').write(base64.b64decode(d['b'])); yaz(n,f'/tmp/{n}_e.glb')
else:
    for n in sys.argv[1:]:
        r=subprocess.run(['node','quant.mjs',f'/tmp/{n}.glb',f'/tmp/{n}_q.glb'],capture_output=True,text=True,cwd='/home/claude/oyun'); print(r.stdout.strip().split('\n')[-1]); yaz(n,f'/tmp/{n}_q.glb')
