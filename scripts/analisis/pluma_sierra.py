import sys; sys.path.insert(0,'/home/pianista/mios/voynich/scripts/analisis')
import pluma as P, numpy as np, json
rng=np.random.default_rng(0)
def qs(L):
    d=np.concatenate([np.diff(l[:-1]) for l in L if len(l)>=4]); d=d[np.isfinite(d)]
    q10,q50,q90=np.percentile(d,[10,50,90]); return (q90+q10-2*q50)/(q90-q10)
Ls=[]
for r in P.CTL:
    perf,hcu=P.perfiles(r,recta=True); Ls.append(P.palabras_osc(perf,hcu,hueco=0.12,min_px=1.5*hcu))
dif=np.concatenate([np.abs(np.diff(l)) for L in Ls for l in L]); print('|dif| mediana entre palabras (control)',round(float(np.nanmedian(dif)),1))
res={}
for N in (3,5,8,12):
    for A in (0,2,4,6,10,15):
        vals=[]
        for rep in range(20):
            tot=[]
            for L in Ls:
                fase=rng.integers(0,N)   # la recarga sigue de línea en línea (cuenta palabras seguidas de la página)
                k=fase; L2=[]
                for l in L:
                    l2=[]
                    for v in l:
                        l2.append(v + A*(1 - (k % N)/N)); k+=1
                    L2.append(l2)
                tot.append(qs(L2))
            vals.append(np.mean(tot))
        res[f"N{N}_A{A}"]=float(np.mean(vals))
    print(f"recarga cada {N} palabras: " + " ".join(f"A={A}:{res[f'N{N}_A{A}']:+.3f}" for A in (0,2,4,6,10,15)), flush=True)
json.dump(res,open('/home/pianista/mios/voynich/results/imagenes/pluma_sierra_control.json','w'),indent=1)
