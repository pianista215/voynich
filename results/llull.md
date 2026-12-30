# E125 · Combinatoria de Llull: ¿palabras = combinaciones de pocas casillas independientes?

**Conclusión: descartado** (ver BITACORA E125). Los controles de Llull (completo, parcial, copiado en orden) se reconocen; el Voynich no se parece a ninguno: rellena su tabla más que una lengua, pero sus combinaciones dependen unas de otras como en una lengua (KL 0,5 bits frente a 0,01) y las palabras seguidas no cambian una casilla cada vez.

Troceo en K casillas aprendido del texto (palabras con ≥ 2 apariciones). v90 = valores que cubren el 90 % de los tokens en cada casilla.
TC = correlación total entre casillas (bits); TC_ind = la que da el mismo troceo con casillas independientes y el mismo N (sesgo de muestra).
Tabla de Llull: TC/TC_ind ≈ 1 y relleno ≈ esperado. Orden: pares seguidos que cambian UNA sola casilla, real frente a otra línea cercana.

Cuasi-independencia: KL (bits/token) entre la tabla de valores frecuentes y el producto de márgenes con las casillas vacías como prohibidas
(tabla de Llull PARCIAL); KL_sim = lo que da una muestra de ese mismo modelo. Tabla de Llull parcial: KL ≈ KL_sim.

| texto | K | tokens | tipos | v90 | TC | TC_ind | TC/TC_ind | tabla | relleno | esperado | KL cuasi / sim | una casilla: real / nulo | 8 más frecuentes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Llull 2 casillas, sorteo (control +) | 2 | 23994 | 81 | 7/7 | 0.00 | 0.00 | 0.9 | 6×6 | 1.00 | 1.00 | 0.001 / 0.001 | 0.263 / 0.259 | x·amh hzl·amh l·amh x·rqu hzl·rqu x·gmp hzl·gmp ygr·amh |
| Llull 2 casillas de 20 valores, sorteo (control +) | 2 | 23994 | 399 | 15/16 | 0.01 | 0.01 | 0.9 | 12×13 | 1.00 | 1.00 | 0.006 / 0.006 | 0.127 / 0.127 | pbi·ntu pbi·iig duu·iig duu·ntu pbi·tob pbi·etu xqm·iig pbi·xpz |
| Llull 2 casillas, 30 % de combinaciones prohibidas | 2 | 23994 | 57 | 7/7 | 0.61 | 0.00 | 346.5 | 6×6 | 0.69 | 1.00 | 0.001 / 0.001 | 0.223 / 0.222 | xu·fq p·fq m·nb xu·x br·x m·gi p·x mgz·x |
| Llull 3 casillas, sorteo (control +) | 3 | 23960 | 662 | 7/6/7 | 0.02 | 0.02 | 1.1 | 5×4×6 | 1.00 | 1.00 | 0.005 / 0.006 | 0.077 / 0.076 | sx·f·sp sx·f·qny sx·x·sp g·f·sp g·f·qny sx·f·z sx·x·qny sx·p·sp |
| Llull 3 casillas, 30 % de combinaciones prohibidas | 3 | 23987 | 501 | 8/6/7 | 0.51 | 0.02 | 21.3 | 7×5×6 | 0.69 | 1.00 | 0.006 / 0.006 | 0.062 / 0.060 | s·s·e l·s·e m·s·e f·s·e mh·s·e l·s·s s·s·s m·s·s |
| Llull 3 de 9 copiado de la tabla (control + del orden) | 3 | 23994 | 84 | 5/6/4 | 0.95 | 0.01 | 101.2 | 4×5×3 | 0.78 | 1.00 | 0.006 / 0.002 | 0.707 / 0.113 | zt·d·xop bn·rr·d zt·d·g zt·d·d zt·s·b zt·gos·g zt·om·ro zt·d·ro |
| la (24.000 palabras) | 2 | 20635 | 2172 | 414/46 | 3.44 | 1.07 | 3.2 | 25×21 | 0.24 | 0.95 | 0.412 / 0.008 | 0.085 / 0.076 | e·t i·n a·d es·t u·t aute·m d·e qua·e |
| la (24.000 palabras) | 3 | 20635 | 2172 | 334/9/27 | 5.59 | 2.19 | 2.5 | 25×6×9 | 0.09 | 0.81 | 0.444 / 0.008 | 0.031 / 0.024 | e·t·∅ i·n·∅ a·d·∅ e·s·t u·t·∅ aut·e·m d·e·∅ qu·a·e |
| it (24.000 palabras) | 2 | 20755 | 1759 | 412/10 | 2.23 | 0.47 | 4.7 | 25×6 | 0.53 | 1.00 | 0.488 / 0.004 | 0.165 / 0.137 | e·∅ ch·e l·a l·∅ s·i d·i a·∅ p·er |
| it (24.000 palabras) | 3 | 20755 | 1759 | 16/13/69 | 4.55 | 1.46 | 3.1 | 12×7×20 | 0.11 | 0.77 | 0.750 / 0.009 | 0.025 / 0.042 | e·∅·∅ c·h·e l·a·∅ l·∅·∅ s·i·∅ d·i·∅ a·∅·∅ p·e·r |
| ca (24.000 palabras) | 2 | 22431 | 1408 | 137/45 | 2.71 | 0.58 | 4.7 | 25×20 | 0.27 | 0.95 | 0.593 / 0.005 | 0.100 / 0.092 | e·∅ d·e l·a l·o a·∅ qu·e e·n pe·r |
| ca (24.000 palabras) | 3 | 22431 | 1408 | 25/8/60 | 4.40 | 1.19 | 3.7 | 14×6×20 | 0.12 | 0.77 | 0.803 / 0.010 | 0.041 / 0.039 | e·∅·∅ d·e·∅ l·a·∅ l·o·∅ a·∅·∅ q·u·e e·n·∅ p·e·r |
| osp_xv (24.000 palabras) | 2 | 21248 | 1684 | 304/19 | 2.64 | 0.60 | 4.4 | 25×10 | 0.28 | 0.99 | 0.269 / 0.002 | 0.136 / 0.113 | qu·e d·e e·∅ n·o l·a a·∅ e·n m·i |
| osp_xv (24.000 palabras) | 3 | 21248 | 1684 | 57/7/89 | 4.89 | 1.57 | 3.1 | 16×5×25 | 0.07 | 0.66 | 0.504 / 0.006 | 0.031 / 0.032 | q·u·e d·e·∅ e·∅·∅ n·o·∅ l·a·∅ a·∅·∅ e·n·∅ m·i·∅ |
| fr (24.000 palabras) | 2 | 22505 | 1384 | 314/13 | 2.58 | 0.51 | 5.1 | 25×8 | 0.25 | 1.00 | 0.158 / 0.001 | 0.159 / 0.142 | e·t d·e e·n a·∅ l·e qu·e l·es l·a |
| fr (24.000 palabras) | 3 | 22505 | 1384 | 81/9/29 | 4.91 | 1.42 | 3.5 | 25×7×11 | 0.06 | 0.70 | 0.522 / 0.005 | 0.029 / 0.037 | e·t·∅ d·e·∅ e·n·∅ a·∅·∅ l·e·∅ q·u·e l·e·s l·a·∅ |
| gmh (24.000 palabras) | 2 | 21560 | 1656 | 268/20 | 3.15 | 0.68 | 4.6 | 25×13 | 0.27 | 1.00 | 0.512 / 0.004 | 0.067 / 0.083 | un·d i·∅ d·az de·r di·e s·o i·st mi·t |
| gmh (24.000 palabras) | 3 | 21560 | 1656 | 100/8/27 | 4.80 | 1.38 | 3.5 | 24×6×15 | 0.09 | 0.71 | 0.765 / 0.010 | 0.023 / 0.028 | u·n·d i·∅·∅ d·a·z d·e·r d·i·e s·o·∅ i·s·t m·i·t |
| cs_old (24.000 palabras) | 2 | 20339 | 2309 | 427/54 | 2.93 | 1.05 | 2.8 | 25×22 | 0.22 | 0.86 | 0.391 / 0.006 | 0.104 / 0.092 | a·∅ s·e n·a w·∅ i·∅ s·∅ t·o z·e |
| cs_old (24.000 palabras) | 3 | 20339 | 2309 | 64/12/149 | 5.51 | 2.39 | 2.3 | 22×6×25 | 0.06 | 0.60 | 0.545 / 0.012 | 0.027 / 0.028 | a·∅·∅ s·e·∅ n·a·∅ w·∅·∅ i·∅·∅ s·∅·∅ t·o·∅ z·e·∅ |
| enm (24.000 palabras) | 2 | 22326 | 1493 | 318/22 | 3.04 | 0.65 | 4.7 | 25×12 | 0.22 | 1.00 | 0.408 / 0.002 | 0.105 / 0.108 | a·nd th·at t·o th·e o·f i·n fo·r h·e |
| enm (24.000 palabras) | 3 | 22326 | 1493 | 58/15/34 | 5.50 | 1.66 | 3.3 | 19×9×12 | 0.06 | 0.78 | 0.671 / 0.005 | 0.018 / 0.020 | a·n·d th·a·t t·o·∅ t·h·e o·f·∅ i·n·∅ f·o·r h·e·∅ |
| Voynich B glyph con letra alta | 2 | 20527 | 1593 | 37/38 | 1.40 | 0.30 | 4.6 | 19×21 | 0.68 | 1.00 | 0.546 / 0.013 | 0.133 / 0.118 | ch·edy o·l sh·edy a·iin d·aiin qok·eedy a·r o·r |
| Voynich B glyph con letra alta | 3 | 20527 | 1593 | 29/12/10 | 3.00 | 0.70 | 4.3 | 16×8×7 | 0.23 | 0.93 | 0.696 / 0.012 | 0.090 / 0.076 | ch·e·dy o·l·∅ sh·e·dy a·i·in d·a·iin qok·ee·dy a·r·∅ o·r·∅ |
| Voynich B eva con letra alta | 2 | 20527 | 1593 | 37/38 | 1.41 | 0.31 | 4.5 | 19×21 | 0.67 | 1.00 | 0.537 / 0.012 | 0.133 / 0.119 | ch·edy o·l sh·edy a·iin d·aiin qok·eedy a·r o·r |
| Voynich B eva con letra alta | 3 | 20527 | 1593 | 30/12/11 | 3.07 | 0.72 | 4.3 | 17×8×7 | 0.22 | 0.92 | 0.583 / 0.011 | 0.089 / 0.077 | ch·e·dy o·l·∅ sh·e·dy a·i·in d·a·iin qok·ee·dy a·r·∅ o·r·∅ |
| Voynich A glyph con letra alta | 2 | 9157 | 1027 | 73/19 | 1.27 | 0.41 | 3.1 | 25×11 | 0.69 | 0.97 | 0.485 / 0.021 | 0.193 / 0.167 | d·aiin ch·ol s·∅ ch·or d·y sh·ol ch·y o·l |
| Voynich A glyph con letra alta | 3 | 9157 | 1027 | 32/9/11 | 2.90 | 0.91 | 3.2 | 18×6×6 | 0.28 | 0.85 | 0.705 / 0.024 | 0.116 / 0.089 | d·a·iin ch·o·l s·∅·∅ ch·o·r d·y·∅ sh·o·l ch·y·∅ o·l·∅ |
| Voynich A eva con letra alta | 2 | 9157 | 1027 | 49/26 | 1.36 | 0.41 | 3.3 | 25×14 | 0.63 | 0.97 | 0.449 / 0.021 | 0.174 / 0.147 | d·aiin ch·ol s·∅ ch·or d·y sh·ol ch·y o·l |
| Voynich A eva con letra alta | 3 | 9157 | 1027 | 35/10/12 | 3.23 | 1.00 | 3.2 | 22×6×7 | 0.20 | 0.78 | 0.702 / 0.023 | 0.114 / 0.083 | d·a·iin ch·o·l s·∅·∅ ch·o·r d·y·∅ sh·o·l c·h·y o·l·∅ |
| Voynich B glyph sin letra alta | 2 | 20642 | 1578 | 34/40 | 1.40 | 0.30 | 4.6 | 18×21 | 0.68 | 1.00 | 0.553 / 0.012 | 0.133 / 0.122 | ch·edy o·l sh·edy a·iin d·aiin qok·eedy a·r o·r |
| Voynich B glyph sin letra alta | 3 | 20642 | 1578 | 27/13/10 | 2.99 | 0.68 | 4.4 | 16×8×7 | 0.23 | 0.93 | 0.731 / 0.012 | 0.090 / 0.077 | ch·e·dy o·l·∅ sh·e·dy a·i·in d·a·iin qok·ee·dy a·r·∅ o·r·∅ |
| Voynich B eva sin letra alta | 2 | 20642 | 1578 | 33/41 | 1.40 | 0.30 | 4.7 | 18×22 | 0.67 | 1.00 | 0.540 / 0.013 | 0.133 / 0.120 | ch·edy o·l sh·edy a·iin d·aiin qok·eedy a·r o·r |
| Voynich B eva sin letra alta | 3 | 20642 | 1578 | 28/13/11 | 3.07 | 0.70 | 4.4 | 16×8×7 | 0.22 | 0.93 | 0.593 / 0.010 | 0.089 / 0.076 | ch·e·dy o·l·∅ sh·e·dy a·i·in d·a·iin qok·ee·dy a·r·∅ o·r·∅ |
| Voynich A glyph sin letra alta | 2 | 9197 | 1013 | 72/18 | 1.26 | 0.41 | 3.1 | 25×10 | 0.68 | 0.98 | 0.485 / 0.018 | 0.196 / 0.173 | d·aiin ch·ol s·∅ ch·or sh·ol d·y ch·y o·l |
| Voynich A glyph sin letra alta | 3 | 9197 | 1013 | 32/9/11 | 2.89 | 0.89 | 3.2 | 18×6×6 | 0.28 | 0.85 | 0.708 / 0.025 | 0.115 / 0.091 | d·a·iin ch·o·l s·∅·∅ ch·o·r sh·o·l d·y·∅ ch·y·∅ o·l·∅ |
| Voynich A eva sin letra alta | 2 | 9197 | 1013 | 68/20 | 1.29 | 0.43 | 3.0 | 25×10 | 0.66 | 0.98 | 0.438 / 0.019 | 0.194 / 0.164 | d·aiin ch·ol s·∅ ch·or sh·ol d·y ch·y o·l |
| Voynich A eva sin letra alta | 3 | 9197 | 1013 | 22/11/19 | 3.47 | 1.03 | 3.4 | 13×7×10 | 0.20 | 0.82 | 0.386 / 0.024 | 0.091 / 0.074 | d·a·iin c·h·ol s·∅·∅ c·h·or s·h·ol d·y·∅ c·h·y o·l·∅ |
