"""Render one representative fit per family, selected by paired loss difference."""
import sys
from pathlib import Path
sys.path.insert(0,'experiments/joint-inversion/local')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fresh import cases, folder, geometry, read, L, np

root=folder('validation')
rows=cases('validation')
records=[]
for row in rows:
    for d in [0,1]:
        f=root/f'draw_{d}'/row['case_id']/'block.json'
        paths=read(f)['paths']
        records.append((row,d,paths))
def loss(p,m):
    return p[m]['scores']['E']
def delta(x):
    return loss(x[2],'fixed')-loss(x[2],'adaptive')
plt.rcParams['font.family']='Liberation Sans'
fig=plt.figure(figsize=(16,9),dpi=120)
ink,muted,teal,rust='#102E3A','#405D65','#007E73','#B8452B'
def text(x,y,label,size=16,color=ink,bold=False,ha='left'):
    fig.text(x,y,label,fontsize=size,color=color,weight='bold' if bold else 'normal',ha=ha,va='center')
text(.044,.925,'The three crossed starting pairs made a difference',32,bold=True)
text(.045,.855,'32 new simulated shapes, two noise draws each. Mean shape loss fell from 57.09% to 26.28%. Lower is better.',18,muted)
for col,(family,name) in enumerate([('smooth','Smooth'),('concave_star','Concave stars'),('narrow_notch','Narrow notches'),('fine_lobes','Fine lobes')]):
    data=[r for r in records if r[0]['family']==family]
    med=np.median([delta(x) for x in data])
    row,d,p=min(data,key=lambda x:abs(delta(x)-med))
    xc=.155+col*.23
    print(family,row['index'],d,round(delta((row,d,p)),5))
    text(xc,.755,name,19,ink,True,'center')
    _,poly,_=geometry(row)
    ax=fig.add_axes([xc-.109,.343,.218,.388])
    ax.set(aspect='equal',xlim=(-205,205),ylim=(-205,205))
    ax.axis('off')
    z=np.array(poly.exterior.coords)*1000
    ax.fill(*z.T,color='#DEECEB')
    for method,color in [('fixed',rust),('adaptive',teal)]:
        answer=p[method]['answer']
        if answer:
            c=L.stage_model(5).state(np.array(answer['q'])).points(512)*1000
            c=np.r_[c,c[:1]]
            ax.plot(c.real,c.imag,color=color,lw=2.3)
    ax.plot(*z.T,lw=1.65,color=ink,ls='--')
    text(xc,.339,f"Case {row['index']}, draw {d}",13,muted,False,'center')
    for i,(m,key,c) in enumerate([('fixed','Uniform',rust),('adaptive','Crossed start',teal)]):
        v=np.mean([loss(a[2],m) for a in data])
        text(xc,.276-.048*i,f'{key}   {v:.1%}',17,c,True,'center')
text(.045,.142,'Dashed outlines show truth. Each example is nearest its family’s median gain. Percentages average all 16 fits per family.',15,muted)
text(.045,.092,'Missing fits score 100% loss and have no line. The crossed start failed 20 of 64 times. Only two runs added a fourth pair.',15,muted)
text(.045,.043,'Validation   /   1 January 2027      •      Five pairs, 25 readings and 0.927 seconds allowed per fit      •      Common scale in all four panels',13,muted)
fig.savefig(Path(__file__).parent/'figures/validation.png')
