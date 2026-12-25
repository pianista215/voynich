"""Sale con 0 si NO quedan trabajos en las campañas pedidas (para scripts/relevo.sh).
Uso: sin_pendientes.py kl2|flandes [--solo-pending]   (--solo-pending: los 'running' de otro trabajador no cuentan)"""
import sqlite3, sys
KL2 = ("posicional_fr posicional_nuevas aprendido_nuevas posicional aprendido cribs_nuevas cribs multi_fr pum brutal_fr slots_nuevas "
       "multi_nuevas transp_nuevas pum_nuevas slots brutal_nuevas transp multi brutal").split()
estados = ("pending",) if "--solo-pending" in sys.argv else ("pending", "running")
c = sqlite3.connect("file:state/search.db?mode=ro", uri=True, timeout=60)
q = f"select count(*) from jobs where status in ({','.join('?' * len(estados))})"
if sys.argv[1] == "kl2":
    n = c.execute(q + f" and campaign in ({','.join('?' * len(KL2))})", (*estados, *KL2)).fetchone()[0]
elif sys.argv[1] == "flandes":   # E97: gemelas <c>_flandes (neerlandés s. XV, bajo alemán medio, picardo)
    n = c.execute(q + " and campaign like '%\\_flandes' escape '\\'", estados).fetchone()[0]
else:
    sys.exit(2)
sys.exit(0 if n == 0 else 1)
