import re,sys
sys.path.insert(0,'.')
import numpy as np
from voynich.ivtff import clean_line
from voynich.search import load_cfg
P=load_cfg('pages'); fol=set([p['folio'] for p in P['explore']]+P['sosas_ampliadas'])
LR=re.compile(r"^<(f\w+)\.(\d+),([^>]*)>\s*(.*)$")
pg={}
for raw in open('data/raw/voynich/ZL3b-n.txt',encoding='latin-1'):
    m=LR.match(raw.rstrip())
    if not m or m.group(1) not in fol or 'P' not in m.group(3): continue
    t=m.group(4); start='<%>' in t
    ws=[w for w in clean_line(t).replace(',','.').split('.') if w and '?' not in w]
    if ws: pg.setdefault(m.group(1),[]).append((start,ws))
same=[0,0]; cross=[0,0]; npar=0
for f,ls in pg.items():
    par=0; lab=[]
    for s,_ in ls:
        if s: par+=1
        lab.append(par)
    npar+=par
    # comparar línea i con línea i+d (d=1..4): ¿mismo párrafo o cruzando frontera?
    for i in range(len(ls)):
        for d in (1,2,3,4):
            j=i+d
            if j>=len(ls): break
            tgt=same if lab[i]==lab[j] else cross
            for w in ls[i][1]:
                tgt[1]+=1; tgt[0]+= w in ls[j][1]
print('párrafos',npar,'páginas',len(pg))
print('mismo párrafo  %.1f %% (n=%d)'%(100*same[0]/same[1],same[1]))
print('cruzando párr. %.1f %% (n=%d)'%(100*cross[0]/cross[1],cross[1]))
