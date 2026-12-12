import pandas as pd, numpy as np
def load(f):
 d=pd.read_csv(f,encoding='cp949',skiprows=15,dtype={'번지':str,'본번':str,'부번':str})
 d=d[d['해제사유발생일'].eq('-')&d['전용면적(㎡)'].between(50,60)].copy()
 d['price']=d['거래금액(만원)'].str.replace(',','').astype(int)
 d['area']=d['전용면적(㎡)'].round(4)
 return d
a=load('2016_의정부_연립다세대_매매_국토부원자료.csv')
b=load('2025_의정부_연립다세대_매매_60㎡이하_국토부원자료.csv')
print('2016/25 valid',len(a),len(b))
keys=['시군구','번지','건물명','건축년도','area']
for samefloor in [True,False]:
 k=keys+(['층'] if samefloor else [])
 # aggregate all separate recorded trades per key/yr into median; weight key equally
 x=a.groupby(k,dropna=False).agg(p16=('price','median'),n16=('price','size')).reset_index()
 y=b.groupby(k,dropna=False).agg(p25=('price','median'),n25=('price','size')).reset_index()
 z=x.merge(y,on=k);z['ratio']=z.p25/z.p16;z['delta']=z.p25-z.p16
 print('samefloor',samefloor,'matched',len(z),'coverage 2016 unique',len(x),'2025 unique',len(y))
 for name,df in [('all',z),('2016price_10000_13500',z[z.p16.between(10000,13500)]),('2016price_10620_12980',z[z.p16.between(10620,12980)])]:
  print(name,'n',len(df),'p16 median',df.p16.median(),'p25 quantiles',df.p25.quantile([.1,.25,.5,.75,.9]).to_dict(),'ratio quantiles',df.ratio.quantile([.1,.25,.5,.75,.9]).to_dict(),'price loss count',sum(df.ratio<1))
  if samefloor and name=='2016price_10620_12980':print(df[['건물명','area','층','p16','p25','n16','n25']].to_string(index=False))
 z.to_csv(f'2016_2025_매칭_{"동층" if samefloor else "동면적"}.csv',index=False,encoding='utf-8-sig')
 print(z[['p16','p25']].describe())
