import sys, json; sys.path.insert(0,'/home/pianista/mios/voynich/scripts/analisis')
import pluma as P, numpy as np
from collections import Counter
res={}
for r in P.VMS:
    perf,hcu=P.perfiles(r)
    d=json.load(open(P.RAIZ/'results/imagenes/palabras.json'))['paginas'][r.stem]['palabras']
    por={}
    for w in d:
        if 0.75<=w['ancho_rel']<=1.33 and w['x1']-w['x0']>=1.5*hcu: por.setdefault(w['linea_img'],[]).append(w)
    seq=[]   # (oscuridad, palabra, es_primera_de_línea)
    for li in sorted(por):
        p=perf[li-1]; ws=sorted(por[li],key=lambda w:w['x0'])
        for k,w in enumerate(ws):
            v=np.nanmean(p['osc'][max(0,w['x0']-p['xs'][0]):max(0,w['x1']-p['xs'][0])])
            if np.isfinite(v): seq.append((float(v),w['palabra'],k==0, k==len(ws)-1))
    v=np.array([s[0] for s in seq]); dv=np.diff(v); thr=2.5*np.median(np.abs(dv))
    jumps=np.where(dv>thr)[0]+1     # índice de la palabra tras la recarga
    gaps=np.diff(jumps)
    prim=np.mean([seq[j][2] for j in jumps]); base=np.mean([s[2] for s in seq])
    ini=Counter(seq[j][1][:2] for j in jumps); inib=Counter(s[1][:2] for s in seq)
    res[r.stem]=dict(palabras=len(seq),recargas=len(jumps),cada_mediana=float(np.median(gaps)) if len(gaps) else None,
                     en_inicio_linea=float(prim),inicio_linea_base=float(base))
    print(f"{r.stem}: {len(seq)} palabras, {len(jumps)} subidas bruscas (> {thr:.1f}); separación mediana {np.median(gaps):.0f} palabras; "
          f"tras ellas, 1.ª de línea {prim:.0%} (base {base:.0%})")
json.dump(res,open('/home/pianista/mios/voynich/results/imagenes/pluma_recargas.json','w'),indent=1)
