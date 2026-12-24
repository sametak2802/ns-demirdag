# dördey yardımcıları (x,y,z,w)
import numpy as np
def qm(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float); x1,y1,z1,w1=np.moveaxis(a,-1,0);x2,y2,z2,w2=np.moveaxis(b,-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
def qi(a): return np.asarray(a,float)*np.array([-1,-1,-1,1.])
def qv(q,v):
    q=np.asarray(q,float);v=np.asarray(v,float); u=q[...,:3];w=q[...,3:4]; t=2*np.cross(u,v); return v+w*t+np.cross(u,t)
def q2m(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def m2q(m):
    m=np.asarray(m,float); t=np.trace(m)
    if t>0: s=np.sqrt(t+1)*2; q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m))); j=(i+1)%3;k=(i+2)%3; s=np.sqrt(m[i,i]-m[j,j]-m[k,k]+1)*2; q=[0,0,0,0]; q[i]=s/4; q[j]=(m[j,i]+m[i,j])/s; q[k]=(m[k,i]+m[i,k])/s; q[3]=(m[k,j]-m[j,k])/s
    q=np.array(q); return q/np.linalg.norm(q)
nz=lambda v:v/max(np.linalg.norm(v),1e-9)
def cerceve(a,b): # birinci eksen a, ikincisi b'nin dik parçası
    a=nz(np.asarray(a,float)); b=np.asarray(b,float); b=nz(b-a*np.dot(a,b)); return np.stack([a,b,np.cross(a,b)],1)
