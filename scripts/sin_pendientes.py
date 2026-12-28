"""Sale con 0 si NO quedan trabajos en las campañas pedidas (para scripts/relevo.sh).
Uso: sin_pendientes.py kl2|flandes|desaparcadas|checo [--solo-pending]   (--solo-pending: los 'running' de otro trabajador no cuentan)"""
import sqlite3, sys
KL2 = ("posicional_fr posicional_nuevas aprendido_nuevas posicional aprendido cribs_nuevas cribs multi_fr pum brutal_fr slots_nuevas "
       "multi_nuevas transp_nuevas pum_nuevas slots brutal_nuevas transp multi brutal").split()
FLANDES = ("cribs_anagram_flandes aprendido_flandes anillos_espacio_flandes explore_flandes anagram_flandes cribs_flandes multi_flandes "
           "posicional_flandes anillos_flandes slots_flandes brutal_flandes pum_flandes transp_flandes").split()   # las 13 de E97 (lista fija)
# Desaparcadas 2026-12-27 (usuario: "Recupera todas las campañas que se puedan ejecutar y no hayamos lanzado sobre la gpu"), de la más corta a la más larga
DESAPARCADAS = ("posicional_progresivo_nuevas comun_flandes alberti_flandes posicional_progresivo_flandes comun alberti "
                "posicional_progresivo").split()
# E115/E116 (2026-12-28): checo antiguo (<c>_checo) + alemán del sur y véneto (<c>_sur), 32 campañas intercaladas, de la más corta a la más larga
CHECO = ("cribs_anagram_checo cribs_anagram_sur aprendido_checo aprendido_sur anillos_espacio_checo anillos_espacio_sur explore_checo explore_sur anagram_checo anagram_sur cribs_checo cribs_sur multi_checo multi_sur anillos_checo anillos_sur slots_checo slots_sur posicional_checo posicional_sur alberti_checo alberti_sur comun_checo comun_sur brutal_checo brutal_sur transp_checo transp_sur posicional_progresivo_checo posicional_progresivo_sur pum_checo pum_sur").split()
estados = ("pending",) if "--solo-pending" in sys.argv else ("pending", "running")
c = sqlite3.connect("file:state/search.db?mode=ro", uri=True, timeout=60)
q = f"select count(*) from jobs where status in ({','.join('?' * len(estados))})"
if sys.argv[1] == "kl2":
    n = c.execute(q + f" and campaign in ({','.join('?' * len(KL2))})", (*estados, *KL2)).fetchone()[0]
elif sys.argv[1] == "flandes":   # E97: las 13 gemelas <c>_flandes (las de 2026-12-27 van en 'desaparcadas')
    n = c.execute(q + f" and campaign in ({','.join('?' * len(FLANDES))})", (*estados, *FLANDES)).fetchone()[0]
elif sys.argv[1] == "desaparcadas":
    n = c.execute(q + f" and campaign in ({','.join('?' * len(DESAPARCADAS))})", (*estados, *DESAPARCADAS)).fetchone()[0]
elif sys.argv[1] == "checo":
    n = c.execute(q + f" and campaign in ({','.join('?' * len(CHECO))})", (*estados, *CHECO)).fetchone()[0]
else:
    sys.exit(2)
sys.exit(0 if n == 0 else 1)
