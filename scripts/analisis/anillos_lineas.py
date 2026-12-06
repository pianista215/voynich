import sys
sys.path.insert(0,'.')
import numpy as np
from voynich.search import pages, load_cfg
P=load_cfg('pages'); fol=[p['folio'] for p in P['explore']]+P['sosas_ampliadas']
def stats(lines_words):
    # P(palabra de la línea L reaparece en la misma línea / en L+d)
    res={}
    for d in (0,1,2,3,5,10,25):
        hit=tot=0
        for i,L in enumerate(lines_words):
            j=i+d
            if j>=len(lines_words): break
            for a,w in enumerate(L):
                other = L[a+1:] if d==0 else lines_words[j]
                tot+=1; hit+= w in other
        res[d]=hit/max(tot,1)
    return res
acc=[]
for f in fol:
    ls=[[w for w in l.replace(',','.').split('.') if w and '?' not in w] for l in pages()[f].lines]
    ls=[l for l in ls if l]
    acc.append(stats(ls))
print('Voynich', {d: round(np.mean([a[d] for a in acc])*100,1) for d in acc[0]})
ws=open('data/lang/la/corpus.txt').read().split()[100000:140000]
for name,src in (('la',ws),('osp_xv',open('data/lang/osp_xv/corpus.txt').read().split()[50000:90000])):
    ls=[src[i:i+9] for i in range(0,len(src),9)]
    r=[stats(ls[k:k+40]) for k in range(0,len(ls)-40,40)]
    print(name,{d: round(np.mean([a[d] for a in r])*100,1) for d in r[0]})
