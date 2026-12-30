"""E126c bis · ¿Se adivina el color de la estrella (roja / sin rojo) por las palabras del párrafo? Bayes ingenuo dejando fuera cada página,
AUC frente a 300 permutaciones del color dentro de cada página. Lee results/imagenes/estrellas.json (scripts/analisis/estrellas.py). Sin letra alta.
"""
import json,sys,numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import estrellas as E
from collections import Counter
res=json.load(open('results/imagenes/estrellas.json'))
pars=[];lab=[];pag=[]
for f,fl in res.items():
    for fi in fl:
        pars.append(E.palabras(fi['texto'],True)); lab.append(fi['clase']=='roja'); pag.append(f)
lab=np.array(lab,int); pag=np.array(pag); pages=sorted(set(pag))
def auc(s,y):
    from scipy.stats import rankdata
    r=rankdata(s); n1=y.sum(); n0=len(y)-n1
    return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
def cv(y):
    s=np.zeros(len(y))
    for f in pages:
        tr=pag!=f
        C={0:Counter(),1:Counter()}
        for i in np.where(tr)[0]: C[y[i]].update(pars[i])
        V=set(C[0])|set(C[1]); n={c:sum(C[c].values()) for c in C}
        for i in np.where(~tr)[0]:
            s[i]=sum(np.log((C[1][w]+.5)/(n[1]+.5*len(V)))-np.log((C[0][w]+.5)/(n[0]+.5*len(V))) for w in pars[i])/max(1,len(pars[i]))
    return auc(s,y)
rng=np.random.default_rng(0)
real=cv(lab); nul=[]
for _ in range(300):
    p=lab.copy()
    for f in pages:
        ix=np.where(pag==f)[0]; p[ix]=rng.permutation(p[ix])
    nul.append(cv(p))
nul=np.array(nul); print('AUC real',round(real,3),'nulo',round(nul.mean(),3),'±',round(nul.std(),3),'p',np.mean(nul>=real))
