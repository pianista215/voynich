import sys, numpy as np
sys.path.insert(0, "/home/pianista/mios/voynich")
exec(open("/home/pianista/mios/voynich/scripts/analisis/macaronico/tramos2.py").read().split("print(\"CONTROLES")[0])
def gan(ids, a, b):
    global W
    W = 60
    la, lv = leg_win(ids, p.lang_model(a)), leg_win(ids, p.lang_model(b))
    W = 30
    return float(np.mean(la)), float(np.mean(np.maximum(la, lv))), float(np.mean(np.maximum(la, lv)) - np.mean(la))
print("ganancia = media(mejor de los dos por ventana de 60) - media(solo latín)")
for v in ["it", "fr", "oc", "gmh", "dum"]:
    a = gan(corpus_ids("mx_" + v), "la", v); b = gan(corpus_ids("la"), "la", v)
    print(f"  mixto la+{v}: solo la {a[0]:.2f}  mejor {a[1]:.2f}  GANANCIA {a[2]:+.2f}   |  latín puro: {b[0]:.2f} {b[1]:.2f} {b[2]:+.2f}")
