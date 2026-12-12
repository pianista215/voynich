"""E71 · ¿Clave por línea o elegida por la "mayúscula" del párrafo? (usuario 2026-12-12). Pruebas previas baratas:
1) reparto de glifos por clase (JS) frente a barajar; control positivo = latín con 5 claves por línea.
2) ¿la clase decide la VARIANTE (k/t, ch/sh...)? dispersión de la fracción entre clases; nulo = barajar DENTRO de cada página.
Uso: PYTHONPATH=. .venv/bin/python scripts/analisis/clases.py
"""
import sys; sys.path.insert(0, ".")
import re, numpy as np
from collections import Counter
from voynich import ivtff
from voynich.tokenize import tokenize
from voynich.search import pages
P=pages(); rows=[]   # (sec, fol, linea_parrafo, linea_pagina, capital, glifos sin la 1.ª palabra)
cap=None; k=0; lp={}
for raw in open('data/raw/voynich/ZL3b-n.txt',encoding='utf-8',errors='replace'):
    m=re.match(r'<(f\w+)\.(\d+),(.)(\w+)>\s+(.*)',raw)
    if not m: continue
    fol,ln,code,typ,txt=m.groups()
    if not typ.startswith('P'): continue
    w=[x for x in re.split(r'[.,]',ivtff.clean_line(txt)) if x]
    if not w: continue
    pg=P.get(fol); sec=pg.currier if pg else '?'
    if '<%>' in txt:
        k=0; cap=tokenize(w[0],'glyph')[0] if re.fullmatch('[a-z]+',w[0]) else '?'
    else: k+=1
    lp[fol]=lp.get(fol,-1)+1
    g=[x for ww in w[1:] if re.fullmatch('[a-z]+',ww) for x in tokenize(ww,'glyph')]
    i0=tokenize(w[0],'glyph')[0] if re.fullmatch('[a-z]+',w[0]) else '?'
    rows.append((sec,fol,k,lp[fol],cap,g,i0))
V=sorted({x for r in rows for x in r[5]})
ix={v:i for i,v in enumerate(V)}
def dist(rs):
    c=np.zeros(len(V)); 
    for r in rs:
        for x in r[5]: c[ix[x]]+=1
    return c
def js(a,b):
    a=(a+.5)/(a+.5).sum(); b=(b+.5)/(b+.5).sum(); m=(a+b)/2
    return float((a*np.log2(a/m)).sum()/2+(b*np.log2(b/m)).sum()/2)
rng=np.random.default_rng(0)
def prueba(nombre, rs, clase):
    cl=[clase(r) for r in rs]; cs=[c for c,n in Counter(cl).most_common() if n>=40]
    rs2=[(r,c) for r,c in zip(rs,cl) if c in cs]; lab=np.array([c for _,c in rs2]); R=[r for r,_ in rs2]
    def stat(lab):
        D={c:dist([R[i] for i in np.flatnonzero(lab==c)]) for c in cs}
        return np.mean([js(D[a],D[b]) for i,a in enumerate(cs) for b in cs[i+1:]])
    real=stat(lab); nul=[stat(rng.permutation(lab)) for _ in range(30)]
    print(f"{nombre:34s} clases {cs} real {real:.4f} azar {np.mean(nul):.4f} (máx {max(nul):.4f}) x{real/np.mean(nul):.1f}")
for sec in "BA":
    rs=[r for r in rows if r[0]==sec]
    prueba(f"{sec} línea en párrafo 0..4,5+", rs, lambda r: min(r[2],5))
    prueba(f"{sec} línea en párrafo 1..4,5+ (sin 1.ª)", [r for r in rs if r[2]>0], lambda r: min(r[2],5))
    prueba(f"{sec} línea en página 0..9,10+", rs, lambda r: min(r[3],10))
    prueba(f"{sec} mayúscula p/t/k/f/otra", rs, lambda r: r[4] if r[4] in 'ptkf' else 'otra')
    prueba(f"{sec} mayúscula (sin 1.ª línea)", [r for r in rs if r[2]>0], lambda r: r[4] if r[4] in 'ptkf' else 'otra')
# control positivo: latín por líneas de 40 letras, 5 claves monoalfabéticas distintas por línea mod 5
from voynich import langmodel
w=open('data/lang/la/corpus.txt').read().split(); x="".join(w[:400000])[:120000]
keys=[rng.permutation(24) for _ in range(5)]
fake=[]
for i in range(0,len(x)-40,40):
    li=i//40; ids=langmodel.to_ids(x[i:i+40]); fake.append(('L','x',li%5,0,'',[str(keys[li%5][c]) for c in ids]))
V=sorted({t for r in fake for t in r[5]}); ix={v:i for i,v in enumerate(V)}
prueba("CP latín, clave por línea mod 5", fake, lambda r: r[2])
fake2=[(a,b,c,d,e,[str(t) for t in langmodel.to_ids(x[i*40:i*40+40])]) for i,(a,b,c,d,e,f) in enumerate(fake)]
V=sorted({t for r in fake2 for t in r[5]}); ix={v:i for i,v in enumerate(V)}
prueba("CN latín, misma clave", fake2, lambda r: r[2])

pg_of=None
def perm_pag(lab):
    out=lab.copy()
    for f in set(pg_of):
        i=np.flatnonzero(pg_of==f); out[i]=lab[rng.permutation(i)]
    return out
print("\n== ¿la clase decide la VARIANTE? fracción de la 1.ª en cada pareja (z frente a barajar las líneas DENTRO de cada página)")
PAR=[("k","t"),("ch","sh"),("l","r"),("a","o"),("p","f"),("cth","ckh")]
def frac(rs,a,b):
    na=sum(r[5].count(a) for r in rs); nb=sum(r[5].count(b) for r in rs); return na/max(1,na+nb), na+nb
for sec in "BA":
    rs=[r for r in rows if r[0]==sec and r[2]>0]   # sin primera línea de párrafo
    for nombre,clase in (("línea párrafo",lambda r: min(r[2],5)),("mayúscula",lambda r: r[4] if r[4] in 'ptkf' else 'otra'),("línea página",lambda r: min(r[3],10))):
        lab=np.array([clase(r) for r in rs],dtype=object); cs=sorted(set(lab),key=str); pg_of=np.array([r[1] for r in rs])
        out=[]
        for a,b in PAR:
            def disp(lab):
                f=[frac([rs[i] for i in np.flatnonzero(lab==c)],a,b)[0] for c in cs if (lab==c).sum()>=40]
                return np.std(f)
            real=disp(lab); nul=[disp(perm_pag(lab)) for _ in range(40)]
            out.append(f"{a}/{b} z={(real-np.mean(nul))/np.std(nul):+.1f}")
        print(f"{sec} {nombre:14s}", " ".join(out))
    for c in 'ptkf':
        r2=[r for r in rs if r[4]==c]
        print(f"   {sec} párrafos con {c}: líneas {len(r2)}", " ".join(f"{a}/{b} {frac(r2,a,b)[0]:.2f}" for a,b in PAR))

print("\n== Inicial de CADA línea como selector (sin la 1.ª palabra)")
V=sorted({x for r in rows for x in r[5]}); ix={v:i for i,v in enumerate(V)}
for sec in "BA":
    rs=[r for r in rows if r[0]==sec]
    # la inicial de la línea es el 1.er glifo de la 1.ª palabra: la guardamos aparte
    prueba(f"{sec} inicial de línea", rs, lambda r: r[6] if len(r)>6 else '?')
print("\n== Sensibilidad: latín, 2 clases por línea alterna; la 2.ª clave cambia m letras (intercambios)")
xs=[langmodel.to_ids(x[i:i+40]) for i in range(0,len(x)-40,40)]
for m in (0,1,2,3,4,6,8):
    k1=np.arange(24); k2=k1.copy()
    for _ in range(m//2 if m>1 else 0):
        a,b=rng.choice(24,2,replace=False); k2[[a,b]]=k2[[b,a]]
    if m==1: k2[[0,4]]=k2[[4,0]]  # una sola pareja de letras frecuentes (a, e)
    fk=[('L','x',i%2,0,'',[str((k1 if i%2==0 else k2)[c]) for c in ids]) for i,ids in enumerate(xs)]
    V=sorted({t for r in fk for t in r[5]}); ix={v:i for i,v in enumerate(V)}
    prueba(f"CP m={m} (" + ("a<->e" if m==1 else f"{m//2} interc. al azar") + ")", fk, lambda r: r[2])
