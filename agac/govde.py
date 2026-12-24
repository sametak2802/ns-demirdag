# govde.py: ağaç gövdesi dokuları -> agac_g.webp (renk, 4x4x512) ve agac_gn.webp (normal)
import json,cv2,numpy as np
K='/home/claude/ext2/phm/'; J=json.load(open('/home/claude/oyun/agac/agac.json'))['_k']; assert len(J)<=16; C=np.zeros((2048,2048,3),np.uint8); N=np.full((2048,2048,3),(255,128,128),np.uint8)
for i,(m,u) in enumerate(J):
    a=cv2.resize(cv2.imread(K+m+'/'+u),(512,512),interpolation=cv2.INTER_AREA); n=cv2.resize(cv2.imread(K+m+'/'+u.replace('_diff_','_nor_gl_')),(512,512),interpolation=cv2.INTER_AREA); y,x=i//4*512,i%4*512; C[y:y+512,x:x+512]=a; N[y:y+512,x:x+512]=n; print(i,m,a.reshape(-1,3).mean(0)[::-1].round())
cv2.imwrite('/home/claude/oyun/dag/assets/agac_g.webp',C,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite('/home/claude/oyun/dag/assets/agac_gn.webp',N,[cv2.IMWRITE_WEBP_QUALITY,78])
