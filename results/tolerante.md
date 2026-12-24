# Recuento tolerante de palabras (decisión 17: un glifo mal leído = una letra cambiada)

- Resultados repuntuados: **3000**; configuraciones con real y controles: **756**. Tiempo 13 s.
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

## Mejores márgenes tolerantes (≥ 6 letras)

| job | campaña | lengua | grupo | leg | Δleg | ex5 (ctrl) | tol6 (ctrl) | Δtol6 | Δex5 |
|---|---|---|---|---|---|---|---|---|---|
| 441 | explore | la | `f58v|eva|fwd|none` | 0.904 | -0.003 | 27 (19) | 159 (108) | +51 | +8 |
| 461 | explore | osp_xv | `f58v|eva|fwd|none` | 0.988 | +0.044 | 33 (24) | 154 (105) | +49 | +9 |
| 1533 | explore | osp_med | `f111r|glyph_i|fwd|none` | 0.835 | +0.021 | 27 (17) | 130 (81) | +49 | +10 |
| 1389 | explore | enm | `f111r|eva|fwd|none` | 0.935 | +0.011 | 24 (19) | 122 (74) | +48 | +5 |
| 1353 | explore | gp | `f111r|eva|fwd|none` | 0.83 | +0.012 | 30 (15) | 108 (62) | +46 | +15 |
| 1065 | explore | enm | `f105r|glyph|fwd|none` | 0.864 | +0.043 | 24 (20) | 133 (92) | +41 | +4 |
| 5 | explore | la | `f58r|eva|fwd|none` | 0.848 | +0.005 | 14 (14) | 137 (100) | +37 | +0 |
| 1105 | explore | osp_xv | `f105r|glyph_i|fwd|none` | 0.656 | +0.068 | 20 (11) | 113 (76) | +37 | +9 |
| 97 | explore | gmh | `f58r|eva|fwd|none` | 0.623 | +0.014 | 15 (9) | 130 (94) | +36 | +6 |
| 341 | explore | osp_med | `f58r|verbose|fwd|none` | 0.682 | +0.024 | 17 (6) | 96 (60) | +36 | +11 |
| 1101 | explore | osp_med | `f105r|glyph_i|fwd|none` | 0.814 | +0.001 | 20 (13) | 110 (74) | +36 | +7 |
| 189 | explore | it | `f58r|glyph|fwd|none` | 0.812 | +0.011 | 21 (21) | 148 (113) | +35 | +0 |
| 429 | explore | gmh | `f58r|verbose|fwd|none` | 0.79 | +0.001 | 19 (20) | 110 (76) | +34 | -1 |
| 1693 | explore | it | `f111r|verbose|fwd|none` | 0.178 | +0.039 | 20 (7) | 96 (62) | +34 | +13 |
| 393 | explore | gl_pt_xv | `f58r|verbose|fwd|none` | 0.931 | -0.013 | 33 (30) | 131 (98) | +33 | +3 |
| 401 | explore | it | `f58r|verbose|fwd|none` | 0.667 | -0.002 | 19 (13) | 103 (71) | +32 | +6 |
| 1581 | explore | gl_pt_xv | `f111r|glyph_i|fwd|none` | 1.074 | +0.02 | 47 (35) | 205 (176) | +29 | +12 |
| 1317 | explore | osp_med | `f111r|eva|fwd|none` | 0.834 | +0.046 | 25 (18) | 117 (90) | +27 | +7 |
| 861 | explore | gmh | `f58v|verbose|fwd|none` | 0.871 | +0.006 | 26 (24) | 109 (83) | +26 | +2 |
| 1513 | explore | la | `f111r|glyph_i|fwd|none` | 0.493 | +0.021 | 18 (13) | 107 (81) | +26 | +5 |
| 621 | explore | it | `f58v|glyph|fwd|none` | 0.844 | -0.006 | 25 (26) | 159 (134) | +25 | -1 |
| 921 | explore | gp | `f105r|eva|fwd|none` | 0.796 | -0.006 | 13 (12) | 82 (57) | +25 | +1 |
| 169 | explore | gl_pt_xv | `f58r|glyph|fwd|none` | 0.664 | +0.014 | 26 (15) | 119 (95) | +24 | +11 |
| 497 | explore | gl_pt_xv | `f58v|eva|fwd|none` | 1.051 | +0.02 | 42 (34) | 154 (130) | +24 | +8 |
| 41 | explore | ca | `f58r|eva|fwd|none` | 0.866 | +0.007 | 25 (30) | 124 (101) | +23 | -5 |
| 741 | explore | enm | `f58v|glyph_i|fwd|none` | 0.974 | +0.033 | 31 (21) | 134 (111) | +23 | +10 |
| 1641 | explore | osp_med | `f111r|verbose|fwd|none` | 0.846 | +0.026 | 45 (37) | 169 (146) | +23 | +8 |
| 229 | explore | osp_med | `f58r|glyph_i|fwd|none` | 0.64 | -0.027 | 36 (22) | 131 (109) | +22 | +14 |
| 677 | explore | osp_xv | `f58v|glyph_i|fwd|none` | 1.045 | -0.017 | 33 (35) | 175 (153) | +22 | -2 |
| 1657 | explore | ca | `f111r|verbose|fwd|none` | 0.29 | +0.029 | 14 (13) | 71 (49) | +22 | +1 |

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
| 1557 | explore | ca | `f111r|glyph_i|fwd|none` | +0.011 | -5 | +16 |
| 1713 | explore | enm | `f111r|verbose|fwd|none` | +0.01 | -1 | +16 |
| 269 | explore | gp | `f58r|glyph_i|fwd|none` | -0.001 | +0 | +15 |
| 569 | explore | osp_xv | `f58v|glyph|fwd|none` | +0.04 | -2 | +15 |
| 333 | explore | la | `f58r|verbose|fwd|none` | +0.004 | -2 | +14 |
| 761 | explore | la | `f58v|verbose|fwd|none` | +0.005 | -8 | +13 |
| 33 | explore | osp_xv | `f58r|eva|fwd|none` | +0.003 | -4 | +11 |

## Por campaña: márgenes tolerantes (≥ 6 letras)

| campaña | configs | Δtol6 medio | Δtol6 máx | % con Δtol6 > 0 |
|---|---|---|---|---|
| anagram | 324 | -13.24 | +18 | 11 % |
| explore | 432 | -9.09 | +51 | 35 % |
