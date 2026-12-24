# Recuento tolerante de palabras (decisión 17: un glifo mal leído = una letra cambiada)

- Resultados repuntuados: **1500**; configuraciones con real y controles: **375**. Tiempo 15 s.
- `exactas` = palabras distintas del diccionario (5-9 letras) presentes tal cual; `tol5`/`tol6` = exactas o a UNA letra de distancia (≥ 5 / ≥ 6 letras).
- Margen = real − el MEJOR de sus controles. Los resultados KL2 en repetición no están (se repuntúan al acabar).

## Calibración: 2000 letras de texto real no visto frente a su sustituto markov1 de letras

| lengua | palabras dicc. | real ex5 | real tol5 | real tol6 | markov ex5 | markov tol5 | markov tol6 |
|---|---|---|---|---|---|---|---|
| ca | 2998 | 156 | 686 | 267 | 16 | 417 | 84 |
| enm | 5329 | 132 | 816 | 282 | 27 | 571 | 119 |
| gl_pt_xv | 4619 | 311 | 1375 | 608 | 34 | 729 | 136 |
| gmh | 2662 | 154 | 715 | 352 | 25 | 437 | 143 |
| gp | 3002 | 167 | 659 | 279 | 26 | 476 | 117 |
| it | 7119 | 249 | 1328 | 538 | 30 | 777 | 158 |
| la | 6619 | 172 | 891 | 436 | 21 | 562 | 132 |
| osp_med | 4393 | 168 | 826 | 363 | 26 | 581 | 138 |
| osp_xv | 5675 | 134 | 791 | 307 | 25 | 609 | 140 |

## Mejores márgenes tolerantes (≥ 6 letras), por fracción del salto texto real − markov de su lengua (1 = como un texto real)

| job | campaña | lengua | grupo | leg | Δleg | ex5 (ctrl) | tol6 (ctrl) | Δtol6 | fracción | Δex5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1389 | explore | enm | `f111r|eva|fwd|none` | 0.935 | +0.011 | 24 (19) | 122 (74) | +48 | 0.29 | +5 |
| 461 | explore | osp_xv | `f58v|eva|fwd|none` | 0.988 | +0.044 | 33 (24) | 154 (105) | +49 | 0.29 | +9 |
| 1353 | explore | gp | `f111r|eva|fwd|none` | 0.83 | +0.012 | 30 (15) | 108 (62) | +46 | 0.28 | +15 |
| 1065 | explore | enm | `f105r|glyph|fwd|none` | 0.864 | +0.043 | 24 (20) | 133 (92) | +41 | 0.25 | +4 |
| 1105 | explore | osp_xv | `f105r|glyph_i|fwd|none` | 0.656 | +0.068 | 20 (11) | 113 (76) | +37 | 0.22 | +9 |
| 97 | explore | gmh | `f58r|eva|fwd|none` | 0.623 | +0.014 | 15 (9) | 130 (94) | +36 | 0.17 | +6 |
| 441 | explore | la | `f58v|eva|fwd|none` | 0.904 | -0.003 | 27 (19) | 159 (108) | +51 | 0.17 | +8 |
| 429 | explore | gmh | `f58r|verbose|fwd|none` | 0.79 | +0.001 | 19 (20) | 110 (76) | +34 | 0.16 | -1 |
| 341 | explore | osp_med | `f58r|verbose|fwd|none` | 0.682 | +0.024 | 17 (6) | 96 (60) | +36 | 0.16 | +11 |
| 1101 | explore | osp_med | `f105r|glyph_i|fwd|none` | 0.814 | +0.001 | 20 (13) | 110 (74) | +36 | 0.16 | +7 |
| 921 | explore | gp | `f105r|eva|fwd|none` | 0.796 | -0.006 | 13 (12) | 82 (57) | +25 | 0.15 | +1 |
| 741 | explore | enm | `f58v|glyph_i|fwd|none` | 0.974 | +0.033 | 31 (21) | 134 (111) | +23 | 0.14 | +10 |
| 677 | explore | osp_xv | `f58v|glyph_i|fwd|none` | 1.045 | -0.017 | 33 (35) | 175 (153) | +22 | 0.13 | -2 |
| 41 | explore | ca | `f58r|eva|fwd|none` | 0.866 | +0.007 | 25 (30) | 124 (101) | +23 | 0.13 | -5 |
| 861 | explore | gmh | `f58v|verbose|fwd|none` | 0.871 | +0.006 | 26 (24) | 109 (83) | +26 | 0.12 | +2 |
| 1237 | explore | gp | `f105r|verbose|fwd|none` | 0.028 | +0.021 | 9 (9) | 43 (23) | +20 | 0.12 | +0 |
| 5 | explore | la | `f58r|eva|fwd|none` | 0.848 | +0.005 | 14 (14) | 137 (100) | +37 | 0.12 | +0 |
| 85 | explore | enm | `f58r|eva|fwd|none` | 0.643 | +0.012 | 16 (7) | 67 (47) | +20 | 0.12 | +9 |
| 1317 | explore | osp_med | `f111r|eva|fwd|none` | 0.834 | +0.046 | 25 (18) | 117 (90) | +27 | 0.12 | +7 |
| 785 | explore | osp_xv | `f58v|verbose|fwd|none` | 0.837 | -0.021 | 19 (12) | 96 (76) | +20 | 0.12 | +7 |
| 201 | explore | enm | `f58r|glyph|fwd|none` | 0.895 | +0.005 | 23 (25) | 120 (101) | +19 | 0.12 | -2 |
| 1493 | explore | enm | `f111r|glyph|fwd|none` | 0.909 | +0.031 | 27 (23) | 133 (114) | +19 | 0.12 | +4 |
| 469 | explore | ca | `f58v|eva|fwd|none` | 0.657 | +0.021 | 23 (9) | 83 (63) | +20 | 0.11 | +14 |
| 1233 | explore | ca | `f105r|verbose|fwd|none` | 0.817 | -0.001 | 25 (16) | 85 (65) | +20 | 0.11 | +9 |
| 1121 | explore | ca | `f105r|glyph_i|fwd|none` | 0.845 | -0.008 | 14 (19) | 87 (68) | +19 | 0.10 | -5 |
| 961 | explore | gmh | `f105r|eva|fwd|none` | 0.494 | +0.072 | 14 (6) | 63 (42) | +21 | 0.10 | +8 |
| 1185 | explore | gmh | `f105r|glyph_i|fwd|none` | 0.839 | +0.017 | 26 (26) | 106 (85) | +21 | 0.10 | +0 |
| 229 | explore | osp_med | `f58r|glyph_i|fwd|none` | 0.64 | -0.027 | 36 (22) | 131 (109) | +22 | 0.10 | +14 |
| 145 | explore | ca | `f58r|glyph|fwd|none` | 0.601 | +0.018 | 18 (13) | 95 (78) | +17 | 0.09 | +5 |
| 233 | explore | osp_med | `f58r|glyph_i|fwd|none` | 0.838 | -0.008 | 37 (27) | 153 (132) | +21 | 0.09 | +10 |

## Rescatados por la tolerancia (margen exacto ≤ 0 pero tolerante ≥ 6 letras > 0), los 20 mayores

| job | campaña | lengua | grupo | Δleg | Δex5 | Δtol6 |
|---|---|---|---|---|---|---|
| 5 | explore | la | `f58r|eva|fwd|none` | +0.005 | +0 | +37 |
| 189 | explore | it | `f58r|glyph|fwd|none` | +0.011 | +0 | +35 |
| 429 | explore | gmh | `f58r|verbose|fwd|none` | +0.001 | -1 | +34 |
| 621 | explore | it | `f58v|glyph|fwd|none` | -0.006 | -1 | +25 |
| 41 | explore | ca | `f58r|eva|fwd|none` | +0.007 | -5 | +23 |
| 677 | explore | osp_xv | `f58v|glyph_i|fwd|none` | -0.017 | -2 | +22 |
| 1185 | explore | gmh | `f105r|glyph_i|fwd|none` | +0.017 | +0 | +21 |
| 1209 | explore | osp_med | `f105r|verbose|fwd|none` | -0.008 | -7 | +21 |
| 1237 | explore | gp | `f105r|verbose|fwd|none` | +0.021 | +0 | +20 |
| 201 | explore | enm | `f58r|glyph|fwd|none` | +0.005 | -2 | +19 |
| 1121 | explore | ca | `f105r|glyph_i|fwd|none` | -0.008 | -5 | +19 |
| 865 | explore | la | `f105r|eva|fwd|none` | +0.064 | -2 | +17 |
| 425 | explore | gmh | `f58r|verbose|fwd|none` | +0.004 | -9 | +16 |
| 269 | explore | gp | `f58r|glyph_i|fwd|none` | -0.001 | +0 | +15 |
| 569 | explore | osp_xv | `f58v|glyph|fwd|none` | +0.04 | -2 | +15 |
| 333 | explore | la | `f58r|verbose|fwd|none` | +0.004 | -2 | +14 |
| 761 | explore | la | `f58v|verbose|fwd|none` | +0.005 | -8 | +13 |
| 33 | explore | osp_xv | `f58r|eva|fwd|none` | +0.003 | -4 | +11 |
| 13 | explore | osp_med | `f58r|eva|fwd|none` | -0.012 | -5 | +10 |
| 245 | explore | osp_xv | `f58r|glyph_i|fwd|none` | -0.008 | -7 | +10 |

## Por campaña: márgenes tolerantes (≥ 6 letras)

| campaña | configs | Δtol6 medio | Δtol6 máx | fracción máx | % con Δtol6 > 0 |
|---|---|---|---|---|---|
| explore | 375 | -9.13 | +51 | 0.29 | 34 % |
