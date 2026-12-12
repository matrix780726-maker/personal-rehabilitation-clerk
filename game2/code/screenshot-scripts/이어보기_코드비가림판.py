import cv2, numpy as np, os, sys
auto_dir, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
W,H=1672,941
auto = ['08_졸업첫직장_코드비전','09_결혼첫아이_코드비전','10_택배개업첫집_코드비전','11_둘째출산_코드비전',
 '12_생애연표정지_주문수정','13_왜사건당사자가되지','21_다른선택_화풍4','22_누적불이익_화풍4_합성','23_큰불운_화풍4_합성',
 '24_경로나무_화풍4_합성','26_법률대리인_화풍4_합성'] + ['28-S1_도입대사%d_코드비전'%i for i in range(1,5)] + \
 ['28-S1_붉은표지_코드비전','28-S2_검토실_코드비전','28-S3_바다건너_코드비전','28-S4_오래된나라_코드비전','28-S5_이웃나라_코드비전',
  '28-S6_동의서_코드비전','28-S7_서랍_코드비전','28-S8_해석책상_코드비전','28-S9_문닫힘_코드비전']
B3=(262,112,1590,770)
rects = {'02_사건배정_화풍5':(250,80,1560,600),'30_사건종결_화풍5_합성':(250,80,1560,600),
 '31_결말_화풍5_시도1':(215,80,1630,620),'27_회생시도_화풍5':(350,110,1530,555),'28_전경로적용_화풍5_합성':(350,175,1585,625),
 '29_파산으로_화풍5_시도1':(370,75,1300,345),'03_생애구성':(500,80,1600,860),'04_직업':(560,215,1560,800),
 '05_거주학력':(460,215,1615,800),'06_가족':(870,225,1600,800),'07_생애연표_주문수정':(420,195,1635,815)}
for n in ['14_분기점_화풍3_합성','15_갈림길_화풍3_합성','16_선택카드_화풍3_합성','17_당시정보와사후정보','18_경로전개_화풍3_합성','19_비교_화풍3_합성','20_되돌아가기_화풍3_합성']:
    rects[n]=B3
for n in auto:
    os.replace if False else None
    m=cv2.imread(f'{auto_dir}/{n}.png',0); cv2.imwrite(f'{out}/{n}.png',m)
for n,(x0,y0,x1,y1) in rects.items():
    m=np.zeros((H,W),np.float32); m[y0+12:y1-12,x0+12:x1-12]=255
    m=cv2.GaussianBlur(m,(0,0),10)
    cv2.imwrite(f'{out}/{n}.png',cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.uint8))
print(len(os.listdir(out)))
# --- refine: gate dark boards, trim purple UI rects away from avatar
src='/home/user/personal-rehabilitation-clerk/game2/screenshots'
for n,(x0,y0,x1,y1) in rects.items():
    purple = n[:2] in ('03','04','05','06','07')
    if purple: x0=max(x0,610)
    m=np.zeros((H,W),np.float32); m[y0+12:y1-12,x0+12:x1-12]=1
    if not purple:
        im=cv2.imread(f'{src}/{n}.webp'); im=cv2.resize(im,(W,H))
        v=im.max(2)
        g=(v<62).astype(np.uint8)
        g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
        # remove gated components touching the avatar zone: keep components with large area only
        n2,lab,st,_=cv2.connectedComponentsWithStats(g)
        keep=np.zeros_like(g)
        for i in range(1,n2):
            if st[i,4]>6000: keep[lab==i]=1
        m*=keep
        ex={'02':(0,230,490,941),'30':(0,230,490,941),'31':(0,350,480,941),'27':(0,370,530,941),'28':(0,370,470,941),'29':(0,0,0,0)}.get(n[:2])
        if ex: m[ex[1]:ex[3],ex[0]:ex[2]]=0
    m=cv2.GaussianBlur(m*255,(0,0),5)
    cv2.imwrite(f'{out}/{n}.png',cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.uint8))
