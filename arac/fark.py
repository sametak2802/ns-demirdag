# canlıdaki son sürümden beri değişen dosyalar: python3 arac/fark.py [kaydet]
import hashlib,json,os,sys
R='/home/claude/oyun/dag'; M='/home/claude/oyun/yedek/canli.json'
now={os.path.relpath(os.path.join(d,f),R):hashlib.sha1(open(os.path.join(d,f),'rb').read()).hexdigest() for d,_,F in os.walk(R) for f in F}
if len(sys.argv)>1 and sys.argv[1]=='kaydet': json.dump(now,open(M,'w')); print('kaydedildi',len(now)); sys.exit()
old=json.load(open(M)); c=[k for k in sorted(now) if old.get(k)!=now[k]]; g=[k for k in old if k not in now]
print(json.dumps([{'as':k,'path':f'{R}/{k}'} for k in c])); print('silinen',g)
