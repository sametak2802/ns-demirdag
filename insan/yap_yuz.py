# yap_yuz.py: bütün yüzler. python3 yap_yuz.py [klasör] [adlar...]
import sys; from yuz import *; import time
S1='makehuman_system_assets_cc0/hair/'; H1='hair01_cc0/hair/'; B5='bodyparts05_cc0/clothes/'; f=lambda k:sorted(p for p in glob.glob(D2+'skins0*/skins/*/*.png')+glob.glob(D2+'makehuman_system_assets_cc0/skins/*/*.png') if k in p and 'NRM' not in p and 'SPEC' not in p)[0][len(D2):]
E=dict(kas=.72,kilo=.5,boy=.58,oran=.65); K=dict(cins='female',kas=.42,kilo=.50,boy=.50,oran=.75)
_jm=None
def sakalgolge(g=.5,renk=(38,44,58)): # yüze kirli sakal gölgesi (Jartur derisinden maske)
    def f_(s):
        global _jm
        if _jm is None:
            a=cv2.imread(D2+f('Jartur_mid_old')).astype(np.float32).mean(2); b=cv2.imread(D2+f('middleage_lightskinned_male_diffuse2')).astype(np.float32).mean(2); a=cv2.GaussianBlur(a,(0,0),9)/cv2.GaussianBlur(a,(0,0),9).mean(); b=cv2.GaussianBlur(b,(0,0),9)/cv2.GaussianBlur(b,(0,0),9).mean(); m=np.clip((b-a-.05)/.20,0,1); m[:int(.17*2048)]=0; m[:,:int(.64*2048)]=0; yy,xx=np.mgrid[0:2048,0:2048]/2048.; m*=np.clip((xx-.845)/.03,0,1); r=np.random.default_rng(2).normal(size=(2048,2048)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),1.1); r=(r-r.min())/(r.max()-r.min()); _jm=(m*np.clip((r-.38)*4,0,1)*.8+m*.35).clip(0,1)
        k=(_jm*g)[:,:,None]; return (s*(1-k)+np.array(renk,np.float32)*k).clip(0,255).astype(np.uint8)
    return f_
def solgun(s): s=s.astype(np.float32); l=s.mean(2,keepdims=True); s=l+(s-l)*.52; yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]/s.shape[0]; g=np.zeros(s.shape[:2],np.float32); 
def bulgoz(s): return s
def goz_golge(k=.45,c=(60,40,50)): # göz çevresi koyuluğu
    def f_(s):
        h=s.shape[0]; yy,xx=np.mgrid[0:h,0:h]/h; m=np.zeros((h,h),np.float32)
        for cy in(.482,.551): m=np.maximum(m,np.exp(-(((xx-.840)/.022)**2+((yy-cy)/.030)**2)))
        q=(m*k)[:,:,None]; return (s*(1-q)+np.array(c,np.float32)*q).clip(0,255).astype(np.uint8)
    return f_
def zincirle(*F):
    def f_(s):
        for q in F: s=q(s)
        return s
    return f_
def boyali(s): # kam: yanaklarda ve alında aşı boyası çizgiler
    h=s.shape[0]; o=s.copy(); L=np.zeros((h,h),np.uint8); P=lambda x,y:(int(x*h),int(y*h))
    for sg in(1,-1):
        c=.5165
        for k,x in enumerate((.868,.879,.890)): cv2.line(L,P(x,c+sg*.040),P(x+.004,c+sg*(.082-.007*k)),255,int(h*.0024),cv2.LINE_AA)
    cv2.line(L,P(.775,c),P(.822,c),255,int(h*.0040),cv2.LINE_AA); cv2.circle(L,P(.768,c),int(h*.0036),255,-1,cv2.LINE_AA); m=cv2.GaussianBlur(L,(0,0),1.6).astype(np.float32)/255*.72; return (o*(1-m[:,:,None])+np.array([120,62,24],np.float32)*m[:,:,None]).clip(0,255).astype(np.uint8)
def soluk(s): s=s.astype(np.float32); l=s.mean(2,keepdims=True); return (l+(s-l)*.45).clip(0,255).astype(np.uint8)
T=dict(
 alp=lambda:yuz('alp',mh.govde(**E,ek={'nose/nose-hump-incr':.40,'nose/nose-scale-vert-incr':.15,'cheek/{}-cheek-bones-incr':.6,'chin/chin-width-incr':.45,'chin/chin-prominent-incr':.35,'eyebrows/eyebrows-trans-down':.35,'head/head-rectangular':.30}),f('TatooedMale_Skin_Difuse'),'brown',S1+'ponytail01/*.mhclo',B5+'rehmanpolanski_beard_viking/*.mhclo',B5+'rehmanpolanski_moustache_viking/*.mhclo',kas='eyebrow009',tint=(.80,.70,.63),isle=sakalgolge(.75),sacR=(.17,.12,.09)),
 okcu=lambda:yuz('okcu',mh.govde(**E,irk=dict(caucasian=.35,asian=.65),ek={'cheek/{}-cheek-bones-incr':.7,'chin/chin-triangle':.4,'head/head-oval':.4,'eyes/{}-eye-corner2-up':.35}),f('young_lightskinned_male_diffuse3'),'brownlight',H1+'culturalibre_hair_02/*.mhclo',None,None,kas='eyebrow009',tint=(.86,.76,.66),isle=sakalgolge(.38),sacR=(.10,.075,.06)),
 kam=lambda:yuz('kam',mh.govde(**E,ek={'head/head-age-incr':.75,'cheek/{}-cheek-inner-decr':.6,'cheek/{}-cheek-bones-incr':.7,'nose/nose-hump-incr':.7,'eyes/{}-eye-bag-incr':.5,'eyebrows/eyebrows-trans-down':.5}),f('old_eurasian_male'),'bluegreen',H1+'culturalibre_hair_01/*.mhclo',B5+'rehmanpolanski_beard_viking/*.mhclo',B5+'rehmanpolanski_moustache_viking/*.mhclo',kas='eyebrow010',tint=(.78,.72,.68),gozr=(.72,.72,.72),isle=zincirle(sakalgolge(.5,(120,122,126)),boyali),sacR=(.40,.39,.38),kasR=(.34,.33,.32)),
 lanetli=lambda:yuz('lanetli',mh.govde(**E,ek={'cheek/{}-cheek-inner-decr':.8,'cheek/{}-cheek-bones-incr':.8,'chin/chin-triangle':.5,'head/head-invertedtriangular':.35,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-angle-down':.4}),f('young_lightskinned_male_diffuse2'),'ice',S1+'long01/*.mhclo',None,None,kas='eyebrow009',tint=(.80,.80,.82),isle=zincirle(soluk,goz_golge(.62,(52,34,44)),sakalgolge(.25)),sacR=(.56,.56,.59),kasR=(.30,.29,.30)),
 n1=lambda:yuz('n1',mh.govde(**E,ek={'nose/nose-hump-incr':.6,'nose/nose-scale-horiz-incr':.3,'head/head-square':.4,'chin/chin-width-incr':.4}),f('Jartur_mid_old'),'brown',S1+'short02/*.mhclo',None,B5+'rehmanpolanski_moustache_viking/*.mhclo',kas='eyebrow009',tint=(.80,.68,.58),isle=sakalgolge(.45),sacR=(.13,.10,.08),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2600,900,320),kod2=(2300,700,220),q=86),
 n2=lambda:yuz('n2',mh.govde(**E,ek={'head/head-fat-incr':.45,'head/head-round':.4,'nose/nose-volume-incr':.4,'head/head-age-incr':.3}),f('middleage_lightskinned_male_diffuse2'),'brown',S1+'short01/*.mhclo',B5+'grinsegold_beard_sigmund_wip/*.mhclo',None,kas='eyebrow010',tint=(.86,.75,.66),isle=sakalgolge(.7),sacR=(.21,.14,.10),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2600,900,320),kod2=(1500,500,160),q=86),
 n3=lambda:yuz('n3',mh.govde(**E,irk=dict(caucasian=.5,asian=.5),ek={'head/head-oval':.5,'nose/nose-hump-incr':.2}),f('male_diffuse_Bronze'),'brownlight',S1+'short04/*.mhclo',None,None,kas='eyebrow006',tint=(.84,.80,.80),isle=sakalgolge(.55),sacR=(.09,.07,.06),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2600,900,320),kod2=(1500,500,160),q=86),
 n4=lambda:yuz('n4',mh.govde(**E,ek={'head/head-age-incr':1.0,'nose/nose-hump-incr':.6,'cheek/{}-cheek-inner-decr':.5,'eyes/{}-eye-bag-incr':.6}),f('old_lightskinned_male_diffuse2'),'grey',S1+'short04/*.mhclo',B5+'grinsegold_beard_sigmund_wip/*.mhclo',None,kas='eyebrow010',tint=(.88,.84,.84),isle=sakalgolge(.4,(150,152,156)),sacR=(.44,.43,.42),kasR=(.34,.34,.34),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2600,900,320),kod2=(1500,500,160),q=86),
 k1=lambda:yuz('k1',mh.govde(**K,ek={'cheek/{}-cheek-bones-incr':.4,'head/head-oval':.4}),f('young_eurasian_female'),'brown',S1+'braid01/*.mhclo',None,None,kas='eyebrow001',tint=(.88,.78,.70),sacR=(.13,.085,.06),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(3000,1000,360),kod2=(1200,500,160),q=86),
 k2=lambda:yuz('k2',mh.govde(**K,ek={'head/head-age-incr':.4,'head/head-fat-incr':.3,'head/head-round':.3}),f('middleage_eurasian_female'),'brownlight',H1+'rehmanpolanski_hair_bun_brown/*.mhclo',None,None,kas='eyebrow001',tint=(.88,.78,.70),sacR=(.20,.13,.09),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2200,900,320),kod2=(1200,500,160),q=86),
 k3=lambda:yuz('k3',mh.govde(**K,ek={'head/head-age-incr':1.0,'cheek/{}-cheek-inner-decr':.4,'eyes/{}-eye-bag-incr':.5,'nose/nose-hump-incr':.4}),f('old_eurasian_female'),'grey',H1+'rehmanpolanski_hair_bun_brown/*.mhclo',None,None,kas='eyebrow001',tint=(.90,.82,.76),sacR=(.40,.39,.38),G=576,H=700,kilG=512,lod=(4200,1700,700),kod=(2200,900,320),kod2=(1200,500,160),q=86))
if __name__=='__main__':
    k=sys.argv[1] if len(sys.argv)>1 else CK; L=sys.argv[2:] or list(T); os.makedirs(k,exist_ok=True)
    for a in L: yaz_yuz(T[a](),k)
