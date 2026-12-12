import csv,glob,io,statistics as st,sys
fs=sorted(glob.glob('/tmp/w/zipdata/*.csv')+glob.glob('/tmp/w/zip21/*.csv'))
try:
    import subprocess
except: pass
for f in fs:
    raw=open(f,'rb').read().decode('cp949')
    lines=raw.splitlines()
    i=[k for k,l in enumerate(lines) if l.startswith('"NO"')][0]
    rows=list(csv.reader(lines[i:]))
    h=rows[0]; rows=rows[1:]
    ai=h.index('전용면적(㎡)'); pi=h.index('거래금액(만원)'); fl=h.index('층'); ci=h.index('해제사유발생일')
    all_=[r for r in rows if len(r)>pi and r[ci] in ('-','')]
    sel=[int(r[pi].replace(',','')) for r in all_ if 50<=float(r[ai])<=60]
    seln=[int(r[pi].replace(',','')) for r in all_ if 50<=float(r[ai])<=60 and not r[fl].startswith('-')]
    q=st.quantiles(sel,n=20)
    print(f[-22:-9], 'n전체',len(all_),'50-60㎡',len(sel),'P10',round(q[1]),'P25',round(st.quantiles(sel,n=4)[0]),'중앙',st.median(sel),'P75',round(st.quantiles(sel,n=4)[2]),'| 지하제외 중앙',st.median(seln))
