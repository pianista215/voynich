import sys
sys.path.insert(0,'.')
import numpy as np
from collections import Counter
from voynich.search import pages, load_cfg
P=load_cfg('pages'); fol=[p['folio'] for p in P['explore']]+P['sosas_ampliadas']
texts=[[w for w in pages()[f].text_spaced.split() if '?' not in w] for f in fol]
glyphs=['cth','ckh','cph','cfh','ch','sh','k','t','p','f','q','o','a','i','n','r','l','d','y','e','s','m','g']
def count(g):
    within=np.zeros(11); wt=np.zeros(11); cross=np.zeros(11); ct=np.zeros(11); share=0; n=0
    for ws in texts:
        seg=np.cumsum([g in w for w in ws]); share+=seg[-1]; n+=len(ws)
        for i in range(len(ws)):
            for d in range(1,11):
                j=i+d
                if j>=len(ws): break
                eq= ws[i]==ws[j]
                if seg[i]==seg[j]: within[d]+=eq; wt[d]+=1
                else: cross[d]+=eq; ct[d]+=1
    w=[within[d]/wt[d] for d in range(1,11) if wt[d]>50 and ct[d]>50]
    c=[cross[d]/ct[d] for d in range(1,11) if wt[d]>50 and ct[d]>50]
    return share/n, (np.mean(w) if w else np.nan), (np.mean(c) if c else np.nan)
print('glifo  %palabras-disparo  rep_mismo_segmento%  rep_cruzando%  cociente')
for g in glyphs:
    s,w,c=count(g)
    print(f'{g:5s} {s*100:6.1f} {w*100:8.2f} {c*100:8.2f} {c/w if w else float("nan"):6.2f}')
