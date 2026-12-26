import sys; sys.path.insert(0,'/home/pianista/mios/voynich/scripts/analisis')
import pluma as P, numpy as np, json
rng=np.random.default_rng(0)
def stats(L):
    d=np.concatenate([np.diff(l[:-1]) for l in L if len(l)>=4]); d=d[np.isfinite(d)]
    q10,q50,q90=np.percentile(d,[10,50,90]); m=d.mean(); sd=d.std()
    return np.mean(d<0), (q90+q10-2*q50)/(q90-q10), ((d-m)**3).mean()/sd**3, len(d)
out={}
for nombre,rutas in (('voynich',P.VMS),('control',P.CTL)):
    for r in rutas:
        perf,hcu=P.perfiles(r,recta=(nombre=='control'))
        L=P.palabras_e99(perf,r.stem,min_px=1.5*hcu) if nombre=='voynich' else P.palabras_osc(perf,hcu,hueco=0.12,min_px=1.5*hcu)
        # tendencia a lo largo de la línea: pendiente media oscuridad ~ posición (palabras)
        pend=np.nanmean([np.polyfit(np.arange(len(l)),l,1)[0] for l in L if len(l)>=4])
        fb,qs,sk,n=stats(L)
        nb=np.array([stats([list(rng.permutation(l)) for l in L])[:3] for _ in range(300)])
        out[f"{nombre}/{r.stem}"]=dict(bajadas=fb,bajadas_nulo=nb[:,0].mean(),bajadas_sd=nb[:,0].std(),asim_cuantiles=qs,asim_cuant_sd=nb[:,1].std(),asim=sk,asim_sd=nb[:,2].std(),pendiente_linea=pend,n=n)
        print(f"{nombre} {r.stem}: bajadas {fb:.1%} (±{nb[:,0].std():.1%}) | cuantiles {qs:+.3f} (±{nb[:,1].std():.3f}) | asim {sk:+.2f} (±{nb[:,2].std():.2f}) | tendencia en la línea {pend:+.2f}/palabra | n={n}",flush=True)
json.dump(out,open('/home/pianista/mios/voynich/results/imagenes/pluma_robusta.json','w'),indent=1)
