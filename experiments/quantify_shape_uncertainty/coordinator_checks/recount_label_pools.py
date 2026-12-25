import sys,gzip,json,csv,collections,math,statistics as st
import numpy as np
F='results/shape_uncertainty/2026-12-25_weigh_answers_and_measure_local_spread'; E='results/active_sensing/2026-12-23_tell_missed_from_ambiguous'
lab={(c['seed'],c['layout']):c for c in json.load(open(E+'/labels.json'))['cases'] if c.get('label')}
passing=collections.Counter()
for r in csv.DictReader(gzip.open(E+'/fits.csv.gz','rt')):
    k=(int(r['seed']),r['layout'])
    if k in lab and r['kind']=='passes': passing[k]+=1
P=collections.defaultdict(dict)
f=lambda x: float(x) if x else None
for r in csv.DictReader(gzip.open(F+'/refits.csv.gz','rt')):
    if r['family']!='A' or 'label' not in r['pools']: continue
    k=(int(r['seed']),r['layout'])
    assert r['name'] not in P[k],(k,r['name']); P[k][r['name']]=r
print('labelled',len(lab),'pools',len(P),'ends',sum(map(len,P.values())),'match E2',all(len(P[k])==passing[k] for k in lab))
print(collections.Counter(r['final_outcome'] for v in P.values() for r in v.values()))
stat=collections.Counter(); worst=0; amb=[]
for k in lab:
    v=P.get(k,{}); c=[r for r in v.values() if r['final_outcome']=='candidate']
    s='empty' if not v else 'complete' if len(c)==len(v) else 'partial'; stat[k[1],s]+=1
    if c:
        a=[f(r['area_cm2']) for r in c]; worst=max(worst,max(a)/min(a)-1)
    if lab[k]['outcome']=='ambiguous': amb.append((k,s,v,c))
print(sorted(stat.items()),'worst area disagreement',worst)
print('ambiguous',collections.Counter((k[1],s,bool(c)) for k,s,v,c in amb))
print('\ncase status ends cand | stored area range | family area S | best stored S | far ends: n, their outcomes, stored S low, median gap | other ends median gap')
for k,s,v,c in sorted(amb,key=lambda x:(x[0][1],x[0][0])):
    A=[f(r['stored_area_cm2']) for r in v.values()]; b=min(v.values(),key=lambda r:f(r['stored_S']))
    ref=f(c[0]['area_cm2']) if c else f(b['stored_area_cm2'])
    far=[r for r in v.values() if max(f(r['stored_area_cm2'])/ref,ref/f(r['stored_area_cm2']))>=1.3]; near=[r for r in v.values() if r not in far]
    g=lambda rs: '%.1f'%st.median(f(r['gap_mm']) for r in rs if r['gap_mm']) if rs else '-'
    0 and print(k,s,len(v),len(c),'| %.1f-%.1f'%(min(A),max(A)),'| %.1f S %.1f'%(ref,f(c[0]['S'])) if c else '| none','| %.1f'%f(b['stored_S']),'|',len(far),dict(collections.Counter(r['final_outcome'] for r in far)),'%.1f'%min([f(r['stored_S']) for r in far],default=float('nan')),g(far),'|',g(near))
chk={}
for c in json.load(gzip.open(F+'/checks.json.gz','rt')):
    if c['family']==[0,1,-1,-2] and 'H' in c: chk.setdefault((c['seed'],c['layout'],tuple(c['family'])),c)
near=collections.Counter(); names=collections.defaultdict(list)
for k,st_,v,c in amb:
    if not c: near[k[1],'no family answer']+=1; continue
    ref,S0=f(c[0]['area_cm2']),min(f(r['S']) for r in c)
    far=[f(r['stored_S']) for r in v.values() if max(f(r['stored_area_cm2'])/ref,ref/f(r['stored_area_cm2']))>=1.3]
    t='no stored shape 1.3 away' if not far else 'rival fits better than family answer' if min(far)<S0 else 'rival within 3.84' if min(far)<=S0+3.84 else 'rival within 9.21' if min(far)<=S0+9.21 else 'rival worse by more'
    near[k[1],t]+=1; names[t].append((k[1],k[0],st_))
print(); [print(a,b) for a,b in sorted(near.items())]; print({t:n for t,n in names.items() if 'better' in t or '3.84' in t})
W=collections.defaultdict(list); row=collections.Counter()
for k in lab:
    v=P.get(k,{}); c=[r for r in v.values() if r['final_outcome']=='candidate']
    if not v or not c or k+((0,1,-1,-2),) not in chk: continue
    h=chk[k+((0,1,-1,-2),)]; q=np.array(h['q']); H=np.array(h['H']); r,m1,m2=q[2],q[3:5],q[5:7]
    area=np.pi*(r*r-m1@m1-2*m2@m2); g=np.r_[0,0,2*r,-2*m1,-4*m2,0]*np.pi/area; w=2*1.96*math.sqrt(g@np.linalg.inv(H)@g)
    W[k[1]].append(w)
    if len(c)==len(v): row[k[1],3 if w>=math.log(1.3) else 4]+=1
print('\nrows',sorted(row.items())); print({l:['%.3f'%x for x in np.quantile(w,[0,.25,.5,.75,1])] for l,w in W.items()})
