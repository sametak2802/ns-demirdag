import json,numpy as np,sys; sys.path.insert(0,'/home/claude/oyun/insan'); from kq import *
class Kaynak:
    def __init__(s,p):
        d=json.load(open(p)); s.k=d['klip']; s.n={q['n']:q for q in d['iskelet']}; s.ad=[q['n'] for q in d['iskelet']]
        s.sira=[]; 
        def ek(a):
            if a in s.sira: return
            p=s.n[a]['p']
            if p: ek(p)
            s.sira.append(a)
        for a in s.ad: ek(a)
    def poz(s,klip=None,i=0): # dünya dönüş ve yerleri
        R={};P={};S={}
        for a in s.sira:
            q=s.n[a]; r=np.array(q['r']);t=np.array(q['t']);sc=np.array(q['s'])
            if klip:
                K=s.k[klip]
                if a in K['r']: r=np.array(K['r'][a][i*4:i*4+4])
                if a in K['t']: t=np.array(K['t'][a][i*3:i*3+3])
            p=q['p']
            if p: R[a]=qm(R[p],r); P[a]=P[p]+qv(R[p],t*S[p]); S[a]=S[p]*sc
            else: R[a]=r;P[a]=t;S[a]=sc
        return R,P,S
