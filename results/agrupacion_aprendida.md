# Agrupación verbosa aprendida (todo el manuscrito)

Objetivo (huella media de las 9 lenguas a la misma longitud): d12=0.571, d23=0.432.
D = distancia a ese objetivo (0 = perfil de lengua). Reproducir: `scripts/vms pum learn`.

| paso | operación | D | d12 | d23 | símbolos |
|---|---|---|---|---|---|
| 0 | inicio | 1.099 | 1.50 | 0.24 | 25 |
| 1 | drop a | 0.837 | 1.25 | 0.26 | 24 |
| 2 | drop h | 0.588 | 0.97 | 0.23 | 23 |
| 3 | drop i | 0.396 | 0.76 | 0.21 | 22 |
| 4 | drop e | 0.270 | 0.61 | 0.20 | 21 |
| 5 | merge q o | 0.252 | 0.58 | 0.18 | 22 |
| 6 | merge o l | 0.245 | 0.56 | 0.19 | 23 |
| 7 | merge s o | 0.227 | 0.57 | 0.20 | 24 |
| 8 | merge o r | 0.218 | 0.57 | 0.21 | 25 |
| 9 | merge qo t | 0.213 | 0.57 | 0.21 | 26 |
| 10 | merge s ol | 0.209 | 0.57 | 0.22 | 27 |
| 11 | merge p c | 0.207 | 0.57 | 0.22 | 28 |
| 12 | merge t ol | 0.207 | 0.58 | 0.23 | 29 |
| 13 | merge o t | 0.198 | 0.57 | 0.23 | 30 |
| 14 | merge c or | 0.191 | 0.57 | 0.24 | 31 |
| 15 | merge c ol | 0.191 | 0.58 | 0.25 | 32 |
| 16 | merge so r | 0.183 | 0.58 | 0.26 | 33 |
| 17 | merge s n | 0.178 | 0.58 | 0.26 | 34 |
| 18 | merge k n | 0.176 | 0.59 | 0.27 | 35 |
| 19 | merge qo k | 0.156 | 0.56 | 0.29 | 36 |
| 20 | merge s y | 0.127 | 0.57 | 0.30 | 37 |
| 21 | merge d n | 0.118 | 0.57 | 0.32 | 38 |
| 22 | merge o k | 0.111 | 0.57 | 0.32 | 39 |
| 23 | merge o d | 0.096 | 0.58 | 0.34 | 40 |

**Lectura**: los 4 primeros pasos declaran NULOS `a`, `h`, `i`, `e` (los glifos de relleno más
predecibles: minims de `aiin`, la `h` de `ch`/`sh`, la `e` de `ee`); después fusiona pares (`qo`, `ol`, `or`, `ok`...).
Ojo: reducir la predictibilidad quitando glifos predecibles es casi automático, así que esto NO es una
prueba; es una agrupación candidata. El examen real es la campaña `aprendido` (sustitución en GPU con
controles): si con esta agrupación el texto se lee, "pum".
