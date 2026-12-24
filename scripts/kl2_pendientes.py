"""Sale con 0 si NO quedan trabajos pending/running en las campañas de la repetición KL2 (para scripts/relevo.sh)."""
import sqlite3, sys
L = "posicional_fr posicional_nuevas aprendido_nuevas posicional aprendido cribs_nuevas cribs multi_fr pum brutal_fr slots_nuevas multi_nuevas transp_nuevas pum_nuevas slots brutal_nuevas transp multi brutal".split()
c = sqlite3.connect("state/search.db", timeout=60)
n = c.execute(f"select count(*) from jobs where status in ('pending','running') and campaign in ({','.join('?'*len(L))})", L).fetchone()[0]
sys.exit(0 if n == 0 else 1)
