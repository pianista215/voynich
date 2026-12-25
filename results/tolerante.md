# Recuento tolerante de palabras (decisión 17: un glifo mal leído = una letra cambiada)

- Resultados repuntuados: **110224**; configuraciones con real y controles: **22947**. Tiempo 915 s.
- `exactas` = palabras distintas del diccionario (5-9 letras) presentes tal cual; `tol5`/`tol6` = exactas o a UNA letra de distancia (≥ 5 / ≥ 6 letras).
- Margen = real − el MEJOR de sus controles. Los resultados KL2 en repetición no están (se repuntúan al acabar).

## Calibración: 2000 letras de texto real no visto frente a su sustituto markov1 de letras

| lengua | palabras dicc. | real ex5 | real tol5 | real tol6 | markov ex5 | markov tol5 | markov tol6 |
|---|---|---|---|---|---|---|---|
| ca | 2998 | 156 | 686 | 267 | 16 | 417 | 84 |
| dum | 3970 | 174 | 999 | 416 | 41 | 699 | 191 |
| enm | 5329 | 132 | 816 | 282 | 27 | 571 | 119 |
| fr | 8558 | 193 | 1184 | 524 | 25 | 754 | 191 |
| gl_pt_xv | 4619 | 311 | 1375 | 608 | 34 | 729 | 136 |
| gmh | 2662 | 154 | 715 | 352 | 25 | 437 | 143 |
| gp | 3002 | 167 | 659 | 279 | 26 | 476 | 117 |
| it | 7119 | 249 | 1328 | 538 | 30 | 777 | 158 |
| la | 6619 | 172 | 891 | 436 | 21 | 562 | 132 |
| la_rit | 1233 | 95 | 246 | 138 | 4 | 112 | 21 |
| oc | 18826 | 281 | 2395 | 803 | 59 | 1635 | 301 |
| osp_med | 4393 | 168 | 826 | 363 | 26 | 581 | 138 |
| osp_xv | 5675 | 134 | 791 | 307 | 25 | 609 | 140 |

## Mejores márgenes tolerantes (≥ 6 letras), por fracción del salto texto real − markov de su lengua (1 = como un texto real)

| job | campaña | lengua | grupo | leg | Δleg | ex5 (ctrl) | tol6 (ctrl) | Δtol6 | fracción | Δex5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1990 | multi | enm | `f58v|glyph|fwd|none` | 0.925 | +0.003 | 41 (24) | 196 (106) | +90 | 0.55 | +17 |
| 49313 | anillos_brutal | enm | `f111v|glyph|fwd|none` | 0.623 | +0.084 | 29 (8) | 118 (45) | +73 | 0.45 | +21 |
| 120401 | anillos_nuevas | dum | `f58r|eva|fwd|none` | 0.77 | -0.151 | 53 (28) | 189 (97) | +92 | 0.41 | +25 |
| 57285 | anillos | osp_xv | `f58r|glyph|fwd|none` | 0.736 | +0.332 | 15 (13) | 99 (33) | +66 | 0.39 | +2 |
| 120455 | anillos_nuevas | dum | `f58r|eva|fwd|none` | 0.7 | -0.148 | 39 (19) | 167 (80) | +87 | 0.39 | +20 |
| 25257 | brutal | enm | `f106r|glyph|fwd|none` | 0.895 | -0.002 | 39 (20) | 166 (106) | +60 | 0.37 | +19 |
| 24645 | brutal | osp_med | `f104r|apr_todo|fwd|none` | 0.832 | -0.011 | 34 (25) | 240 (159) | +81 | 0.36 | +9 |
| 59205 | anillos | osp_xv | `f58v|glyph|fwd|none` | 0.806 | +0.298 | 25 (22) | 121 (62) | +59 | 0.35 | +3 |
| 7301 | transp | enm | `f58v|glyph|fwd|brev:5` | 0.196 | +0.039 | 9 (12) | 97 (42) | +55 | 0.34 | -3 |
| 10255 | transp | enm | `f111r|glyph_i|fwd|col:6` | 0.095 | +0.017 | 28 (12) | 156 (101) | +55 | 0.34 | +16 |
| 20495 | pum | osp_xv | `f105r|eva|fwd|nth:2:1` | 0.41 | +0.192 | 13 (3) | 95 (39) | +56 | 0.34 | +10 |
| 118201 | brutal_nuevas | dum | `f86v5|glyph|fwd|none` | 1.054 | +0.004 | 63 (41) | 297 (222) | +75 | 0.33 | +22 |
| 120305 | anillos_nuevas | dum | `f58r|eva|fwd|none` | 0.24 | +0.104 | 26 (17) | 140 (66) | +74 | 0.33 | +9 |
| 69113 | explore | fr | `f105r|glyph|fwd|none` | 0.976 | +0.088 | 36 (17) | 223 (119) | +104 | 0.31 | +19 |
| 9643 | transp | enm | `f111r|glyph|fwd|col:7` | 0.087 | +0.02 | 25 (18) | 146 (95) | +51 | 0.31 | +7 |
| 128639 | anillos_brutal_nuevas | dum | `f115r|eva|fwd|none` | 0.082 | +0.079 | 32 (18) | 139 (70) | +69 | 0.31 | +14 |
| 126185 | anillos_brutal_nuevas | oc | `f107v|eva|fwd|none` | 0.453 | +0.065 | 56 (23) | 252 (99) | +153 | 0.30 | +33 |
| 20515 | pum | enm | `f105r|eva|fwd|nth:2:1` | 0.311 | +0.103 | 25 (6) | 106 (57) | +49 | 0.30 | +19 |
| 22853 | pum | enm | `f111r|glyph|fwd|snake:2` | 0.176 | +0.07 | 27 (9) | 118 (69) | +49 | 0.30 | +18 |
| 1389 | explore | enm | `f111r|eva|fwd|none` | 0.935 | +0.011 | 24 (19) | 122 (74) | +48 | 0.29 | +5 |
| 461 | explore | osp_xv | `f58v|eva|fwd|none` | 0.988 | +0.044 | 33 (24) | 154 (105) | +49 | 0.29 | +9 |
| 9227 | transp | osp_xv | `f105r|glyph_i|fwd|brev:5` | 0.529 | -0.012 | 15 (13) | 126 (77) | +49 | 0.29 | +2 |
| 118721 | brutal_nuevas | dum | `f108r|glyph|fwd|none` | 0.637 | +0.008 | 60 (43) | 222 (156) | +66 | 0.29 | +17 |
| 125777 | anillos_brutal_nuevas | dum | `f106v|eva|fwd|none` | 0.732 | -0.091 | 38 (29) | 179 (113) | +66 | 0.29 | +9 |
| 124325 | anillos_brutal_nuevas | dum | `f103r|eva|fwd|none` | 0.508 | -0.241 | 57 (25) | 182 (117) | +65 | 0.29 | +32 |
| 34305 | anillos | osp_xv | `f58v|eva|fwd|none` | 0.757 | +0.283 | 23 (4) | 87 (39) | +48 | 0.29 | +19 |
| 120413 | anillos_nuevas | dum | `f58r|eva|fwd|none` | 0.981 | -0.038 | 35 (15) | 135 (71) | +64 | 0.28 | +20 |
| 1353 | explore | gp | `f111r|eva|fwd|none` | 0.83 | +0.012 | 30 (15) | 108 (62) | +46 | 0.28 | +15 |
| 7499 | transp | osp_xv | `f58v|glyph_i|fwd|col:2` | 0.13 | +0.029 | 12 (5) | 76 (29) | +47 | 0.28 | +7 |
| 69527 | transp | fr | `f58v|glyph|fwd|col:10` | 0.297 | +0.013 | 21 (12) | 186 (93) | +93 | 0.28 | +9 |

## Rescatados por la tolerancia (margen exacto ≤ 0 pero tolerante ≥ 6 letras > 0), los 20 mayores

| job | campaña | lengua | grupo | Δleg | Δex5 | Δtol6 |
|---|---|---|---|---|---|---|
| 69463 | transp | fr | `f58r|glyph_i|fwd|brev:2` | +0.044 | -2 | +77 |
| 119590 | comun_nuevas | oc | `C_farmaciaA|glyph_i|fwd|none` | -0.002 | +0 | +68 |
| 75359 | pum | fr | `f58r|glyph|fwd|snake:26` | +0.027 | -3 | +66 |
| 69823 | transp | fr | `f111r|glyph|fwd|brev:2` | +0.053 | -5 | +60 |
| 118377 | brutal_nuevas | oc | `f104r|glyph|fwd|none` | +0.029 | -8 | +59 |
| 9897 | transp | gmh | `f111r|glyph|fwd|brev:5` | +0.024 | -3 | +58 |
| 114457 | transp_nuevas | oc | `f111r|glyph_i|fwd|rail:3` | +0.036 | -2 | +58 |
| 7301 | transp | enm | `f58v|glyph|fwd|brev:5` | +0.039 | -3 | +55 |
| 113032 | transp_nuevas | oc | `f58r|glyph|fwd|col:6` | +0.028 | -5 | +54 |
| 123083 | anillos_brutal_nuevas | oc | `f66r|eva|fwd|none` | +0.009 | -5 | +53 |
| 119290 | comun_nuevas | oc | `C_recetas1|verbose|fwd|none` | -0.002 | +0 | +52 |
| 71109 | brutal_fr | fr | `f105v|glyph|fwd|none` | +0.069 | -1 | +50 |
| 57541 | anillos | gl_pt_xv | `f58r|glyph|fwd|none` | +0.091 | +0 | +49 |
| 63781 | anillos | la | `f111r|eva|fwd|none` | -0.0 | -9 | +49 |
| 132125 | pum_nuevas | oc | `f111r|eva|fwd|rail:4` | +0.032 | +0 | +49 |
| 130585 | pum_nuevas | dum | `f58r|glyph|fwd|snake:20` | +0.043 | -2 | +47 |
| 9467 | transp | gmh | `f111r|glyph|fwd|col:2` | +0.003 | -2 | +46 |
| 39513 | anillos_brutal | osp_xv | `f86v6|glyph|fwd|none` | -0.005 | -3 | +46 |
| 132337 | pum_nuevas | oc | `f111r|glyph|fwd|col:38` | -0.01 | -1 | +46 |
| 112825 | alberti_nuevas | oc | `f105r|glyph|fwd|none` | -0.011 | -9 | +44 |

## Por campaña: márgenes tolerantes (≥ 6 letras)

| campaña | configs | Δtol6 medio | Δtol6 máx | fracción máx | % con Δtol6 > 0 |
|---|---|---|---|---|---|
| alberti_nuevas | 96 | -16.03 | +79 | 0.16 | 30 % |
| anagram | 360 | -12.23 | +18 | 0.11 | 11 % |
| anagram_fr | 36 | -25.17 | +2 | 0.01 | 3 % |
| anagram_nuevas | 72 | -29.97 | +34 | 0.15 | 14 % |
| anillos | 2720 | -14.99 | +66 | 0.39 | 16 % |
| anillos_brutal | 3564 | -13.73 | +73 | 0.45 | 18 % |
| anillos_brutal_nuevas | 1040 | -32.88 | +153 | 0.31 | 17 % |
| anillos_espacio | 792 | -1.93 | +11 | 0.06 | 14 % |
| anillos_espacio_nuevas | 144 | -3.29 | +39 | 0.08 | 11 % |
| anillos_fr | 272 | -24.68 | +76 | 0.23 | 17 % |
| anillos_nuevas | 544 | -37.43 | +97 | 0.41 | 17 % |
| aprendido | 176 | -12.03 | +48 | 0.15 | 22 % |
| aprendido_nuevas | 32 | -25.34 | +23 | 0.05 | 12 % |
| brutal | 1560 | -13.09 | +81 | 0.37 | 22 % |
| brutal_fr | 156 | -15.74 | +54 | 0.16 | 31 % |
| brutal_nuevas | 312 | -29.22 | +77 | 0.33 | 19 % |
| comun_nuevas | 72 | -17.72 | +68 | 0.24 | 29 % |
| cribs | 156 | -21.33 | +34 | 0.20 | 12 % |
| cribs_anagram | 156 | -11.41 | +10 | 0.03 | 8 % |
| cribs_anagram_nuevas | 48 | -30.83 | +10 | 0.04 | 2 % |
| cribs_nuevas | 48 | -53.15 | +0 | 0.00 | 0 % |
| explore | 528 | -8.29 | +104 | 0.31 | 36 % |
| explore_nuevas | 96 | -16.94 | +94 | 0.19 | 32 % |
| multi | 240 | -14.73 | +90 | 0.55 | 21 % |
| multi_fr | 24 | -41.08 | +42 | 0.13 | 8 % |
| multi_nuevas | 48 | -43.79 | +61 | 0.12 | 17 % |
| posicional | 240 | -14.25 | +28 | 0.16 | 18 % |
| posicional_fr | 24 | -21.12 | +66 | 0.20 | 33 % |
| posicional_nuevas | 48 | -18.06 | +71 | 0.20 | 25 % |
| posicional_progresivo_nuevas | 357 | -3.73 | +30 | 0.13 | 29 % |
| pum | 4290 | -0.08 | +74 | 0.34 | 49 % |
| pum_nuevas | 640 | +0.12 | +87 | 0.24 | 50 % |
| slots | 264 | -26.17 | +39 | 0.10 | 7 % |
| slots_nuevas | 48 | -58.25 | +9 | 0.04 | 4 % |
| transp | 3168 | -0.78 | +93 | 0.34 | 47 % |
| transp_nuevas | 576 | -2.85 | +128 | 0.26 | 44 % |
