# core.js kopyala, dosya boyutlarını LIST içine yaz
import re,os,sys,shutil,base64,json,glob
g=sys.argv[1]; shutil.copy('lib/core.js',f'{g}/core.js'); 
for q in glob.glob(f'{g}/assets/*.glb'): json.dump({'b':base64.b64encode(open(q,'rb').read()).decode()},open(q+'.json','w')); os.remove(q)
p=f'{g}/oyun.js'; s=re.sub(r"\.glb'",".glb.json'",open(p).read())
def f(m): n=m.group(2); q=f'{g}/{n}'; return f"['{m.group(1)}', '{n}', {os.path.getsize(q) if os.path.exists(q) else 0}]"
s=re.sub(r"\['(\w+)', '(assets/[\w.]+)', \d+\]",f,s); open(p,'w').write(s)
