# kaya.py: taranmış kayalar -> dag/assets/kaya.json (sade ağ, birim boy)
import sys,json,subprocess,struct,base64,os,numpy as np
sys.path.insert(0,'/home/claude/oyun/agac'); import oku
K=[('rock_moss_set_01',0,620),('rock_moss_set_01',3,620),('rock_moss_set_01',4,620),('boulder_01',0,620),('namaqualand_boulder_02',0,560),('rock_moss_set_02',5,420),('rock_moss_set_02',0,90),('rock_moss_set_02',3,90)]
b64=lambda a:base64.b64encode(a.tobytes()).decode(); O=[]
for m,d,h in K:
    D=f'/tmp/ag/k_{m}_{d}'; oku.oku(m,d,D); subprocess.run(['/home/claude/oyun/agac/dal',D,'0','16','1','0','0','2'],check=True); subprocess.run(['node','/home/claude/oyun/agac/sade.mjs',D,json.dumps({0:h}),'.5'],check=True); g=json.load(open(D+'/geo.json'))[0]
    P=np.array(g['P']).reshape(-1,3); N=np.array(g['N']).reshape(-1,3); I=np.array(g['I']); u,ix=np.unique(np.round(P,5),axis=0,return_inverse=True); ix=ix.reshape(-1); n=np.zeros_like(u); np.add.at(n,ix,N); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; I=ix[I].reshape(-1,3); I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; P=u; lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; r=(hi[0]-lo[0]+hi[2]-lo[2])/4; P=(P-[c[0],lo[1],c[2]])/r; s=float(np.abs(P).max()); O.append(dict(s=s,p=b64(np.round(P/s*32767).astype('<i2')),n=b64((n*127).astype(np.int8)),i=b64(I.reshape(-1).astype('<u2')))); print(m,d,len(P),len(I),'boy',P[:,1].max().round(2))
json.dump(O,open('/home/claude/oyun/dag/assets/kaya.json','w')); print(os.path.getsize('/home/claude/oyun/dag/assets/kaya.json')//1024,'KB')
