# E95 · Palabras medianas (6-8 glifos) como cribs + escalado tolerante

Por configuración: máximo de palabras distintas del diccionario que salen al aplicar SIN reajustar la clave parcial de una pareja V=W a las demás
palabras (<= 1 letra libre o equivocada), con el diccionario REAL y con 2 pseudodiccionarios (mismo largo y frecuencia, palabras inventadas).
Señal = el real supera claramente al mejor pseudo. «acierto» (solo control positivo) = fracción de la clave de la mejor pareja que es correcta.

| id | V | U | parejas | máx real | máx pseudo | Δmáx | top10 real | top10 pseudo | mejor pareja (puntos, V = W, acierto) |
|---|---|---|---|---|---|---|---|---|---|
| cp/dum/dum/s1/n11600/r2 | 43 | 330 | 2464 | 44 | 18 | +26 | 38.8 | 15.2 | 44, `3·21·11·13·14·4` = sonder, 1.0 |
| cp/dum/dum/s1/n11600/r5 | 33 | 249 | 1655 | 40 | 15 | +25 | 33.2 | 13.7 | 40, `3·21·11·13·14·4` = sonder, 1.0 |
| cp/dum/dum/s2/n11600/r2 | 72 | 377 | 4349 | 51 | 20 | +31 | 44.3 | 16.8 | 51, `2·21·29·17·9·14·21·8` = uerstaen, 1.0 |
| cp/dum/dum/s2/n11600/r5 | 55 | 311 | 3656 | 51 | 22 | +29 | 36.2 | 15.8 | 51, `20·29·14·6·5·21·8` = draghen, 1.0 |
| cp/dum/fr/s1/n11600/r2 | 43 | 330 | 1705 | 17 | 15 | +2 | 14.3 | 11.3 | 17, `8·21·4·13·14·11` = portes |
| cp/fr/dum/s1/n11600/r2 | 29 | 229 | 2720 | 10 | 11 | -1 | 9.1 | 8.1 | 10, `19·21·23·4·14·3` = uoeten |
| cp/fr/fr | 147 | 810 | 21231 | 108 | 33 | +75 | 96.9 | 23.7 | 108, `19·1·11·7·14·1·15·13` = seigneur, 1.0 |
| cp/fr/fr/s1/n11600/r2 | 29 | 229 | 2069 | 28 | 9 | +19 | 16.6 | 7.3 | 28, `19·21·23·4·14·3` = poures, 1.0 |
| cp/fr/fr/s1/n11600/r5 | 29 | 183 | 2709 | 26 | 9 | +17 | 15.5 | 6.4 | 26, `19·14·4·3·21·11·11·14` = personne, 1.0 |
| cp/fr/fr/s2/n11600/r2 | 30 | 252 | 2565 | 33 | 11 | +22 | 20.5 | 7.4 | 33, `17·13·22·21·8·9` = soient, 1.0 |
| cp/fr/fr/s2/n11600/r5 | 25 | 194 | 2439 | 26 | 10 | +16 | 16.6 | 6.9 | 26, `10·13·8·17·21·22·12` = conseil, 1.0 |
| cp/it/it | 170 | 780 | 22040 | 105 | 23 | +82 | 71.2 | 17.5 | 105, `20·1·14·19·11·1·13·16` = pensiero, 1.0 |
| cp/it/it/s1/n11600/r2 | 75 | 352 | 3592 | 45 | 11 | +34 | 34.1 | 9.0 | 45, `23·14·4·22·21·22·11·17` = uergogna, 1.0 |
| cp/it/it/s1/n11600/r5 | 56 | 285 | 2378 | 41 | 12 | +29 | 29.9 | 9.2 | 41, `23·14·4·22·21·22·11·17` = uergogna, 1.0 |
| cp/it/it/s2/n11600/r2 | 85 | 388 | 4357 | 49 | 14 | +35 | 37.2 | 11.4 | 49, `10·22·14·17·10·2·8·13` = ciascuno, 1.0 |
| cp/it/it/s2/n11600/r5 | 66 | 305 | 3573 | 44 | 12 | +32 | 32.2 | 10.4 | 44, `10·22·14·17·10·2·8·13` = ciascuno, 1.0 |
| cp/it/la | 170 | 780 | 25156 | 13 | 13 | +0 | 11.4 | 10.9 | 13, `9·1·14·0·13·16` = uestra |
| cp/la/it | 106 | 443 | 4406 | 9 | 8 | +1 | 7.4 | 7.5 | 9, `15·1·13·11·0·27·19` = uentura |
| cp/la/la | 106 | 443 | 6340 | 62 | 9 | +53 | 43.3 | 7.3 | 62, `16·20·1·13·11·22·15·19` = operibus, 1.0 |
| cp/la/la/s1/n11600/r2 | 91 | 355 | 5515 | 44 | 9 | +35 | 36.3 | 6.8 | 44, `13·21·9·16·11·23·3` = dominus, 1.0 |
| cp/la/la/s1/n11600/r5 | 60 | 303 | 3132 | 43 | 9 | +34 | 31.1 | 6.6 | 43, `13·21·9·16·11·23·3` = dominus, 1.0 |
| cp/la/la/s2/n11600/r2 | 99 | 416 | 5957 | 49 | 9 | +40 | 40.7 | 7.0 | 49, `20·13·11·22·8·2·17` = dominus, 1.0 |
| cp/la/la/s2/n11600/r5 | 74 | 329 | 5160 | 43 | 9 | +34 | 37.4 | 6.8 | 43, `20·13·11·22·8·2·17` = dominus, 1.0 |
| cp/osp_xv/osp_xv | 26 | 169 | 916 | 28 | 6 | +22 | 14.7 | 4.6 | 28, `18·16·13·0·15·14·26·1` = fortunae, 1.0 |
| glyph/A/con/ca | 48 | 266 | 643 | 13 | 13 | +0 | 9.9 | 10.9 | 13, `qokchey` = contra |
| glyph/A/con/dum | 48 | 266 | 1176 | 19 | 14 | +5 | 16.0 | 12.1 | 19, `qokchey` = groten |
| glyph/A/con/enm | 48 | 266 | 705 | 14 | 17 | -3 | 12.3 | 10.7 | 14, `qokchey` = bettre |
| glyph/A/con/fr | 48 | 266 | 917 | 20 | 17 | +3 | 17.1 | 14.1 | 20, `qokchey` = poures |
| glyph/A/con/gl_pt_xv | 48 | 266 | 742 | 17 | 13 | +4 | 14.5 | 10.8 | 17, `qotchey` = destas |
| glyph/A/con/gmh | 48 | 266 | 1105 | 12 | 13 | -1 | 10.7 | 10.2 | 12, `qokchey` = fragen |
| glyph/A/con/gp | 48 | 266 | 906 | 14 | 15 | -1 | 12.3 | 10.3 | 14, `qotchey` = mostra |
| glyph/A/con/it | 48 | 266 | 978 | 19 | 13 | +6 | 16.3 | 11.3 | 19, `qokchey` = contra |
| glyph/A/con/la | 48 | 266 | 1160 | 14 | 13 | +1 | 13.0 | 10.6 | 14, `qotchey` = fueris |
| glyph/A/con/la_rit | 48 | 266 | 1197 | 8 | 6 | +2 | 6.6 | 4.8 | 8, `qotchey` = lignum |
| glyph/A/con/oc | 48 | 266 | 583 | 20 | 22 | -2 | 16.7 | 15.9 | 20, `qokchey` = contra |
| glyph/A/con/osp_med | 48 | 266 | 838 | 14 | 16 | -2 | 12.1 | 10.7 | 14, `qokchey` = contra |
| glyph/A/con/osp_xv | 48 | 266 | 811 | 15 | 12 | +3 | 11.6 | 10.9 | 15, `qokchey` = dentro |
| glyph/A/sin/ca | 48 | 267 | 643 | 13 | 13 | +0 | 10.3 | 11.3 | 13, `qokchey` = contra |
| glyph/A/sin/dum | 48 | 267 | 1174 | 19 | 14 | +5 | 16.2 | 12.0 | 19, `qokchey` = groten |
| glyph/A/sin/enm | 48 | 267 | 704 | 14 | 17 | -3 | 12.4 | 10.7 | 14, `qokchey` = bettre |
| glyph/A/sin/fr | 48 | 267 | 916 | 20 | 17 | +3 | 17.1 | 14.1 | 20, `qokchey` = poures |
| glyph/A/sin/gl_pt_xv | 48 | 267 | 742 | 18 | 13 | +5 | 14.9 | 10.8 | 18, `qokchey` = partes |
| glyph/A/sin/gmh | 48 | 267 | 1105 | 12 | 13 | -1 | 10.7 | 10.2 | 12, `qokchey` = fragen |
| glyph/A/sin/gp | 48 | 267 | 900 | 14 | 15 | -1 | 12.3 | 10.4 | 14, `qotchey` = mostra |
| glyph/A/sin/it | 48 | 267 | 971 | 19 | 13 | +6 | 16.4 | 11.7 | 19, `qokchey` = contra |
| glyph/A/sin/la | 48 | 267 | 1159 | 14 | 13 | +1 | 13.0 | 10.6 | 14, `qotchey` = fueris |
| glyph/A/sin/la_rit | 48 | 267 | 1195 | 8 | 6 | +2 | 6.6 | 4.9 | 8, `qotchey` = lignum |
| glyph/A/sin/oc | 48 | 267 | 581 | 20 | 22 | -2 | 16.9 | 16.1 | 20, `qokchey` = contra |
| glyph/A/sin/osp_med | 48 | 267 | 836 | 14 | 16 | -2 | 12.3 | 10.8 | 14, `qokchey` = contra |
| glyph/A/sin/osp_xv | 48 | 267 | 810 | 15 | 12 | +3 | 11.6 | 11.1 | 15, `qokchey` = dentro |
| glyph/B/con/ca | 158 | 609 | 10962 | 23 | 22 | +1 | 21.4 | 17.6 | 23, `qolchedy` = parents |
| glyph/B/con/dum | 158 | 609 | 15986 | 35 | 35 | +0 | 32.5 | 29.8 | 35, `olkchedy` = stonden |
| glyph/B/con/enm | 158 | 609 | 10844 | 27 | 27 | +0 | 24.8 | 23.8 | 27, `otechdy` = sherte |
| glyph/B/con/fr | 158 | 609 | 12514 | 36 | 34 | +2 | 33.5 | 28.6 | 36, `olkchedy` = parties |
| glyph/B/con/gl_pt_xv | 158 | 609 | 11078 | 36 | 27 | +9 | 28.5 | 20.0 | 36, `olkchedy` = doutras |
| glyph/B/con/gmh | 158 | 609 | 15345 | 35 | 21 | +14 | 29.8 | 18.7 | 35, `qolkeedy` = geritten |
| glyph/B/con/gp | 158 | 609 | 12250 | 25 | 20 | +5 | 22.2 | 18.3 | 25, `qolchedy` = mostrar |
| glyph/B/con/it | 158 | 609 | 13949 | 40 | 26 | +14 | 30.2 | 22.2 | 40, `olkchedy` = tornata |
| glyph/B/con/la | 158 | 609 | 17290 | 31 | 24 | +7 | 27.9 | 20.9 | 31, `olkchedy` = tertius |
| glyph/B/con/la_rit | 158 | 609 | 13092 | 11 | 11 | +0 | 10.4 | 8.4 | 11, `qokchedy` = dominus |
| glyph/B/con/oc | 158 | 609 | 10793 | 42 | 40 | +2 | 37.6 | 31.1 | 42, `olkchedy` = iauzens |
| glyph/B/con/osp_med | 158 | 609 | 12307 | 32 | 22 | +10 | 24.1 | 18.9 | 32, `olkchedy` = acuerdo |
| glyph/B/con/osp_xv | 158 | 609 | 15866 | 31 | 22 | +9 | 25.6 | 20.1 | 31, `olkchedy` = acuerdo |
| glyph/B/sin/ca | 158 | 599 | 11225 | 23 | 22 | +1 | 21.2 | 17.6 | 23, `qolchedy` = parents |
| glyph/B/sin/dum | 158 | 599 | 16307 | 35 | 31 | +4 | 32.0 | 28.8 | 35, `olkchedy` = stonden |
| glyph/B/sin/enm | 158 | 599 | 11054 | 27 | 28 | -1 | 24.9 | 23.8 | 27, `otechdy` = sherte |
| glyph/B/sin/fr | 158 | 599 | 12682 | 37 | 34 | +3 | 34.0 | 28.6 | 37, `chokedy` = treues |
| glyph/B/sin/gl_pt_xv | 158 | 599 | 11247 | 36 | 27 | +9 | 28.6 | 20.0 | 36, `olkchedy` = doutras |
| glyph/B/sin/gmh | 158 | 599 | 15766 | 35 | 21 | +14 | 29.6 | 18.7 | 35, `qolkeedy` = geritten |
| glyph/B/sin/gp | 158 | 599 | 12444 | 25 | 20 | +5 | 21.5 | 18.3 | 25, `qolchedy` = mostrar |
| glyph/B/sin/it | 158 | 599 | 14125 | 40 | 26 | +14 | 30.2 | 22.3 | 40, `olkchedy` = tornata |
| glyph/B/sin/la | 158 | 599 | 17509 | 31 | 24 | +7 | 27.9 | 21.1 | 31, `olkchedy` = tertius |
| glyph/B/sin/la_rit | 158 | 599 | 13058 | 11 | 11 | +0 | 10.4 | 8.4 | 11, `qokchedy` = dominus |
| glyph/B/sin/oc | 158 | 599 | 11086 | 42 | 40 | +2 | 37.5 | 31.3 | 42, `olkchedy` = iauzens |
| glyph/B/sin/osp_med | 158 | 599 | 12439 | 32 | 22 | +10 | 24.2 | 18.7 | 32, `olkchedy` = acuerdo |
| glyph/B/sin/osp_xv | 158 | 599 | 16192 | 31 | 22 | +9 | 25.6 | 20.3 | 31, `olkchedy` = acuerdo |
| glyph_i/A/con/ca | 48 | 198 | 3945 | 10 | 12 | -2 | 9.1 | 9.6 | 10, `qokchey` = darmes |
| glyph_i/A/con/dum | 48 | 198 | 6109 | 15 | 13 | +2 | 13.5 | 10.5 | 15, `qokchey` = beeste |
| glyph_i/A/con/enm | 48 | 198 | 4764 | 11 | 12 | -1 | 9.8 | 9.9 | 11, `qotchey` = bettre |
| glyph_i/A/con/fr | 48 | 198 | 3714 | 14 | 16 | -2 | 12.7 | 11.7 | 14, `qokchey` = mettre |
| glyph_i/A/con/gl_pt_xv | 48 | 198 | 3633 | 15 | 10 | +5 | 12.4 | 9.4 | 15, `qotchey` = destas |
| glyph_i/A/con/gmh | 48 | 198 | 4504 | 10 | 12 | -2 | 9.5 | 9.4 | 10, `qotchor` = weisen |
| glyph_i/A/con/gp | 48 | 198 | 4467 | 11 | 12 | -1 | 9.7 | 9.3 | 11, `qokchey` = contra |
| glyph_i/A/con/it | 48 | 198 | 4649 | 17 | 12 | +5 | 14.2 | 10.3 | 17, `qokchey` = contra |
| glyph_i/A/con/la | 48 | 198 | 4990 | 12 | 12 | +0 | 10.7 | 10.0 | 12, `qokchey` = fueris |
| glyph_i/A/con/la_rit | 48 | 198 | 4446 | 6 | 6 | +0 | 5.3 | 4.6 | 6, `qotchey` = palmis |
| glyph_i/A/con/oc | 48 | 198 | 3964 | 18 | 20 | -2 | 14.5 | 14.0 | 18, `qokchey` = contra |
| glyph_i/A/con/osp_med | 48 | 198 | 4348 | 12 | 14 | -2 | 11.1 | 10.1 | 12, `qokchey` = sanudo |
| glyph_i/A/con/osp_xv | 48 | 198 | 4470 | 13 | 11 | +2 | 10.8 | 9.7 | 13, `qokchey` = dentro |
| glyph_i/A/sin/ca | 48 | 199 | 3878 | 11 | 12 | -1 | 9.4 | 10.0 | 11, `qokchey` = darmes |
| glyph_i/A/sin/dum | 48 | 199 | 6012 | 16 | 13 | +3 | 13.7 | 10.5 | 16, `qokchey` = selden |
| glyph_i/A/sin/enm | 48 | 199 | 4669 | 11 | 12 | -1 | 9.9 | 9.9 | 11, `qotchey` = bettre |
| glyph_i/A/sin/fr | 48 | 199 | 3647 | 14 | 16 | -2 | 12.7 | 11.8 | 14, `qokchey` = mettre |
| glyph_i/A/sin/gl_pt_xv | 48 | 199 | 3573 | 16 | 10 | +6 | 12.6 | 9.4 | 16, `qokchey` = partes |
| glyph_i/A/sin/gmh | 48 | 199 | 4391 | 10 | 12 | -2 | 9.7 | 9.4 | 10, `qotchor` = weisen |
| glyph_i/A/sin/gp | 48 | 199 | 4390 | 11 | 12 | -1 | 10.1 | 9.4 | 11, `qokchey` = contra |
| glyph_i/A/sin/it | 48 | 199 | 4554 | 17 | 13 | +4 | 14.2 | 10.8 | 17, `qokchey` = contra |
| glyph_i/A/sin/la | 48 | 199 | 4890 | 12 | 12 | +0 | 10.7 | 10.0 | 12, `qokchey` = fueris |
| glyph_i/A/sin/la_rit | 48 | 199 | 4307 | 6 | 6 | +0 | 5.3 | 4.7 | 6, `qotchey` = palmis |
| glyph_i/A/sin/oc | 48 | 199 | 3864 | 18 | 20 | -2 | 14.7 | 14.1 | 18, `qokchey` = contra |
| glyph_i/A/sin/osp_med | 48 | 199 | 4264 | 12 | 14 | -2 | 11.3 | 10.2 | 12, `qokchey` = sanudo |
| glyph_i/A/sin/osp_xv | 48 | 199 | 4383 | 13 | 12 | +1 | 10.8 | 9.9 | 13, `qokchey` = dentro |
| glyph_i/B/con/ca | 158 | 487 | 25147 | 21 | 20 | +1 | 19.6 | 15.9 | 21, `qokchedy` = portaua |
| glyph_i/B/con/dum | 158 | 487 | 36408 | 36 | 31 | +5 | 32.3 | 26.3 | 36, `olkchedy` = stonden |
| glyph_i/B/con/enm | 158 | 487 | 28211 | 24 | 23 | +1 | 21.1 | 19.1 | 24, `olkchedy` = degrees |
| glyph_i/B/con/fr | 158 | 487 | 25013 | 36 | 28 | +8 | 30.7 | 25.0 | 36, `olkchedy` = glaiues |
| glyph_i/B/con/gl_pt_xv | 158 | 487 | 25231 | 29 | 23 | +6 | 24.3 | 17.6 | 29, `olkchedy` = doutras |
| glyph_i/B/con/gmh | 158 | 487 | 31733 | 32 | 19 | +13 | 26.3 | 16.9 | 32, `olkchedy` = geisten |
| glyph_i/B/con/gp | 158 | 487 | 26654 | 19 | 18 | +1 | 16.8 | 16.5 | 19, `polchedy` = deueria |
| glyph_i/B/con/it | 158 | 487 | 31756 | 37 | 23 | +14 | 26.5 | 19.5 | 37, `olkchedy` = tornata |
| glyph_i/B/con/la | 158 | 487 | 34519 | 28 | 22 | +6 | 24.5 | 17.7 | 28, `qokshedy` = quaeris |
| glyph_i/B/con/la_rit | 158 | 487 | 24035 | 11 | 10 | +1 | 9.6 | 8.1 | 11, `qokchedy` = dominum |
| glyph_i/B/con/oc | 158 | 487 | 28122 | 38 | 33 | +5 | 33.7 | 27.3 | 38, `olkchedy` = iauzens |
| glyph_i/B/con/osp_med | 158 | 487 | 28135 | 26 | 21 | +5 | 22.5 | 18.3 | 26, `olkchedy` = acuerdo |
| glyph_i/B/con/osp_xv | 158 | 487 | 35290 | 25 | 24 | +1 | 23.3 | 18.5 | 25, `olkchedy` = cuentas |
| glyph_i/B/sin/ca | 158 | 477 | 24870 | 21 | 20 | +1 | 19.5 | 15.9 | 21, `qokchedy` = portaua |
| glyph_i/B/sin/dum | 158 | 477 | 35947 | 36 | 29 | +7 | 32.2 | 25.3 | 36, `olkchedy` = stonden |
| glyph_i/B/sin/enm | 158 | 477 | 27743 | 24 | 23 | +1 | 21.1 | 19.1 | 24, `olkchedy` = degrees |
| glyph_i/B/sin/fr | 158 | 477 | 24722 | 35 | 28 | +7 | 31.0 | 24.9 | 35, `olkchedy` = glaiues |
| glyph_i/B/sin/gl_pt_xv | 158 | 477 | 24867 | 29 | 23 | +6 | 24.3 | 17.6 | 29, `olkchedy` = doutras |
| glyph_i/B/sin/gmh | 158 | 477 | 31450 | 32 | 19 | +13 | 26.1 | 16.9 | 32, `olkchedy` = geisten |
| glyph_i/B/sin/gp | 158 | 477 | 26348 | 18 | 18 | +0 | 16.2 | 16.5 | 18, `qolchedy` = mostrar |
| glyph_i/B/sin/it | 158 | 477 | 31281 | 37 | 23 | +14 | 26.4 | 19.5 | 37, `olkchedy` = tornata |
| glyph_i/B/sin/la | 158 | 477 | 34143 | 28 | 22 | +6 | 24.6 | 17.8 | 28, `qokshedy` = quaeris |
| glyph_i/B/sin/la_rit | 158 | 477 | 23744 | 11 | 10 | +1 | 9.6 | 8.1 | 11, `qokchedy` = dominum |
| glyph_i/B/sin/oc | 158 | 477 | 27652 | 38 | 33 | +5 | 33.7 | 27.5 | 38, `olkchedy` = iauzens |
| glyph_i/B/sin/osp_med | 158 | 477 | 27684 | 26 | 21 | +5 | 22.4 | 18.1 | 26, `olkchedy` = acuerdo |
| glyph_i/B/sin/osp_xv | 158 | 477 | 34840 | 25 | 24 | +1 | 23.5 | 18.8 | 25, `olkchedy` = acuerdo |
| verbose/A/con/ca | 45 | 252 | 5868 | 24 | 20 | +4 | 21.3 | 14.7 | 24, `chokeey` = uolra |
| verbose/A/con/dum | 45 | 252 | 7384 | 20 | 21 | -1 | 19.0 | 17.9 | 20, `qotchey` = waert |
| verbose/A/con/enm | 45 | 252 | 6451 | 19 | 20 | -1 | 17.6 | 16.3 | 19, `qokchey` = hoste |
| verbose/A/con/fr | 45 | 252 | 4374 | 22 | 21 | +1 | 20.5 | 18.2 | 22, `okeeey` = leurs |
| verbose/A/con/gl_pt_xv | 45 | 252 | 5144 | 27 | 23 | +4 | 24.3 | 19.2 | 27, `chokeey` = terra |
| verbose/A/con/gmh | 45 | 252 | 6110 | 15 | 16 | -1 | 13.9 | 14.4 | 15, `chokeey` = seist |
| verbose/A/con/gp | 45 | 252 | 5892 | 19 | 18 | +1 | 16.0 | 15.7 | 19, `chokeey` = terra |
| verbose/A/con/it | 45 | 252 | 5484 | 24 | 20 | +4 | 22.0 | 16.0 | 24, `chokeey` = sauio |
| verbose/A/con/la | 45 | 252 | 5639 | 17 | 18 | -1 | 16.4 | 15.1 | 17, `ykeody` = earum |
| verbose/A/con/la_rit | 45 | 252 | 5171 | 12 | 10 | +2 | 10.1 | 8.2 | 12, `qokchey` = huius |
| verbose/A/con/oc | 45 | 252 | 6512 | 31 | 29 | +2 | 29.4 | 27.1 | 31, `chokeey` = terra |
| verbose/A/con/osp_med | 45 | 252 | 5023 | 20 | 17 | +3 | 17.7 | 14.3 | 20, `chokeey` = deuia |
| verbose/A/con/osp_xv | 45 | 252 | 5433 | 21 | 16 | +5 | 17.6 | 14.1 | 21, `chokeey` = uerna |
| verbose/A/sin/ca | 45 | 252 | 5815 | 24 | 21 | +3 | 21.5 | 14.9 | 24, `chokeey` = uolra |
| verbose/A/sin/dum | 45 | 252 | 7311 | 20 | 21 | -1 | 19.0 | 17.9 | 20, `qotchey` = waert |
| verbose/A/sin/enm | 45 | 252 | 6379 | 19 | 20 | -1 | 17.6 | 16.4 | 19, `qokchey` = hoste |
| verbose/A/sin/fr | 45 | 252 | 4342 | 22 | 21 | +1 | 20.6 | 18.4 | 22, `okeeey` = leurs |
| verbose/A/sin/gl_pt_xv | 45 | 252 | 5104 | 27 | 23 | +4 | 24.4 | 19.6 | 27, `chokeey` = terra |
| verbose/A/sin/gmh | 45 | 252 | 6052 | 15 | 16 | -1 | 13.9 | 14.4 | 15, `chokeey` = seist |
| verbose/A/sin/gp | 45 | 252 | 5844 | 19 | 18 | +1 | 16.2 | 15.9 | 19, `chokeey` = terra |
| verbose/A/sin/it | 45 | 252 | 5435 | 24 | 21 | +3 | 22.1 | 16.4 | 24, `chokeey` = sauio |
| verbose/A/sin/la | 45 | 252 | 5578 | 18 | 18 | +0 | 16.7 | 15.2 | 18, `chokeey` = uitae |
| verbose/A/sin/la_rit | 45 | 252 | 5058 | 12 | 10 | +2 | 10.2 | 8.2 | 12, `qokchey` = huius |
| verbose/A/sin/oc | 45 | 252 | 6454 | 32 | 29 | +3 | 30.1 | 27.6 | 32, `chokeey` = terra |
| verbose/A/sin/osp_med | 45 | 252 | 4983 | 21 | 17 | +4 | 17.9 | 14.5 | 21, `chokeey` = deuia |
| verbose/A/sin/osp_xv | 45 | 252 | 5369 | 21 | 17 | +4 | 17.8 | 14.2 | 21, `chokeey` = uerna |
| verbose/B/con/ca | 154 | 554 | 32583 | 24 | 22 | +2 | 21.3 | 18.0 | 24, `chokeey` = uolia |
| verbose/B/con/dum | 154 | 554 | 43869 | 26 | 27 | -1 | 23.5 | 22.3 | 26, `okchedy` = selue |
| verbose/B/con/enm | 154 | 554 | 39405 | 26 | 23 | +3 | 23.3 | 20.0 | 26, `qokechy` = preye |
| verbose/B/con/fr | 154 | 554 | 26761 | 28 | 26 | +2 | 25.5 | 21.9 | 28, `oteeey` = tenus |
| verbose/B/con/gl_pt_xv | 154 | 554 | 33678 | 29 | 25 | +4 | 26.8 | 22.7 | 29, `ykchedy` = antes |
| verbose/B/con/gmh | 154 | 554 | 36830 | 21 | 21 | +0 | 18.9 | 18.2 | 21, `ykchedy` = eisen |
| verbose/B/con/gp | 154 | 554 | 31959 | 20 | 19 | +1 | 17.5 | 16.9 | 20, `ykchedy` = auian |
| verbose/B/con/it | 154 | 554 | 36243 | 24 | 20 | +4 | 22.7 | 19.0 | 24, `qokechy` = morta |
| verbose/B/con/la | 154 | 554 | 33717 | 23 | 17 | +6 | 20.8 | 16.3 | 23, `kcheody` = ueram |
| verbose/B/con/la_rit | 154 | 554 | 23463 | 12 | 11 | +1 | 10.9 | 9.6 | 12, `okcheey` = iesum |
| verbose/B/con/oc | 154 | 554 | 40623 | 39 | 35 | +4 | 35.5 | 32.7 | 39, `ykchedy` = suiet |
| verbose/B/con/osp_med | 154 | 554 | 31451 | 23 | 17 | +6 | 19.9 | 16.0 | 23, `ykchedy` = aluar |
| verbose/B/con/osp_xv | 154 | 554 | 39013 | 23 | 22 | +1 | 20.4 | 18.1 | 23, `kcheody` = ueras |
| verbose/B/sin/ca | 154 | 543 | 32630 | 24 | 22 | +2 | 21.4 | 18.0 | 24, `chokeey` = uolia |
| verbose/B/sin/dum | 154 | 543 | 43977 | 26 | 27 | -1 | 24.0 | 22.4 | 26, `otechdy` = naest |
| verbose/B/sin/enm | 154 | 543 | 39563 | 26 | 23 | +3 | 23.3 | 19.9 | 26, `qokechy` = preye |
| verbose/B/sin/fr | 154 | 543 | 26769 | 28 | 26 | +2 | 25.5 | 21.8 | 28, `oteeey` = tenus |
| verbose/B/sin/gl_pt_xv | 154 | 543 | 33662 | 29 | 25 | +4 | 26.8 | 22.7 | 29, `ykchedy` = antes |
| verbose/B/sin/gmh | 154 | 543 | 36976 | 21 | 21 | +0 | 18.8 | 18.2 | 21, `ykchedy` = eisen |
| verbose/B/sin/gp | 154 | 543 | 32007 | 20 | 19 | +1 | 17.4 | 16.8 | 20, `ykchedy` = auian |
| verbose/B/sin/it | 154 | 543 | 36230 | 24 | 20 | +4 | 22.7 | 18.9 | 24, `qokechy` = morta |
| verbose/B/sin/la | 154 | 543 | 33684 | 23 | 17 | +6 | 20.7 | 16.3 | 23, `chokedy` = uasis |
| verbose/B/sin/la_rit | 154 | 543 | 23438 | 12 | 11 | +1 | 10.9 | 9.6 | 12, `okcheey` = iesum |
| verbose/B/sin/oc | 154 | 543 | 40657 | 39 | 35 | +4 | 35.5 | 32.6 | 39, `ykchedy` = suiet |
| verbose/B/sin/osp_med | 154 | 543 | 31427 | 23 | 17 | +6 | 19.6 | 16.1 | 23, `ykchedy` = aluar |
| verbose/B/sin/osp_xv | 154 | 543 | 39130 | 22 | 22 | +0 | 20.1 | 18.1 | 22, `ykchedy` = armas |

## Las 10 configuraciones del Voynich con más margen sobre los pseudodiccionarios

- glyph/B/con/it: real 40 / pseudo 26; mejores parejas: 40 `olkchedy`=tornata; 34 `olkchedy`=maestro; 34 `olkchedy`=ardente; 30 `olkchedy`=diuenta; 28 `qokchedy`=maestro
- glyph/B/con/gmh: real 35 / pseudo 21; mejores parejas: 35 `qolkeedy`=geritten; 34 `olkchedy`=geisten; 33 `olkchedy`=sternen; 31 `olkchedy`=gmainen; 31 `olkchedy`=stainen
- glyph/B/sin/it: real 40 / pseudo 26; mejores parejas: 40 `olkchedy`=tornata; 34 `olkchedy`=maestro; 34 `olkchedy`=ardente; 30 `olkchedy`=diuenta; 28 `qokchedy`=maestro
- glyph/B/sin/gmh: real 35 / pseudo 21; mejores parejas: 35 `qolkeedy`=geritten; 34 `olkchedy`=geisten; 33 `olkchedy`=sternen; 30 `olkchedy`=gmainen; 30 `olkchedy`=stainen
- glyph_i/B/con/it: real 37 / pseudo 23; mejores parejas: 37 `olkchedy`=tornata; 28 `olkchedy`=diuenta; 28 `olkchedy`=ardente; 26 `olkchedy`=aspetto; 25 `olkchedy`=maestro
- glyph_i/B/sin/it: real 37 / pseudo 23; mejores parejas: 37 `olkchedy`=tornata; 28 `olkchedy`=diuenta; 28 `olkchedy`=ardente; 25 `olkchedy`=maestro; 25 `olkchedy`=aspetto
- glyph_i/B/con/gmh: real 32 / pseudo 19; mejores parejas: 32 `olkchedy`=geisten; 30 `olkchedy`=sternen; 26 `olkchedy`=starken; 26 `olkchedy`=stainen; 25 `olkchedy`=sterben
- glyph_i/B/sin/gmh: real 32 / pseudo 19; mejores parejas: 32 `olkchedy`=geisten; 30 `olkchedy`=sternen; 26 `olkchedy`=starken; 25 `olkchedy`=sterben; 25 `olkchedy`=stellen
- glyph/B/con/osp_med: real 32 / pseudo 22; mejores parejas: 32 `olkchedy`=acuerdo; 25 `olkchedy`=estando; 24 `qokedar`=faredes; 24 `qolkeedy`=cabellos; 23 `qokaldy`=paresce
- glyph/B/sin/osp_med: real 32 / pseudo 22; mejores parejas: 32 `olkchedy`=acuerdo; 25 `qokedar`=faredes; 25 `olkchedy`=estando; 24 `qolkeedy`=cabellos; 23 `qokaldy`=paresce

## E95b · Control negativo: texto sintético que imita la sección B (Markov de orden k sobre glifos, sin significado)

Si el margen real − pseudo de la sección B (+10/+14) sale también aquí, es un artefacto de la estructura de las palabras del Voynich.

| id | V | U | máx real | máx pseudo | Δmáx | mejor pareja |
|---|---|---|---|---|---|---|
| neg/m1/s1/gmh | 127 | 452 | 22 | 17 | +5 | 22, `qolkedy` = uersten |
| neg/m1/s1/it | 127 | 452 | 25 | 23 | +2 | 25, `chokedy` = auendo |
| neg/m1/s1/la | 127 | 452 | 23 | 23 | +0 | 23, `qolkedy` = quaeris |
| neg/m1/s1/osp_med | 127 | 452 | 19 | 21 | -2 | 19, `qokchedy` = piedras |
| neg/m1/s2/gmh | 136 | 448 | 21 | 18 | +3 | 21, `qolchedy` = uersten |
| neg/m1/s2/it | 136 | 448 | 19 | 25 | -6 | 19, `qokchedy` = maestro |
| neg/m1/s2/la | 136 | 448 | 24 | 27 | -3 | 24, `qolkedy` = quaeris |
| neg/m1/s2/osp_med | 136 | 448 | 20 | 25 | -5 | 20, `qolkedy` = quieras |
| neg/m2/s1/gmh | 135 | 515 | 29 | 20 | +9 | 29, `qolkeedy` = geritten |
| neg/m2/s1/it | 135 | 515 | 30 | 25 | +5 | 30, `qotchedy` = diuenta |
| neg/m2/s1/la | 135 | 515 | 31 | 28 | +3 | 31, `qotchedy` = quaeris |
| neg/m2/s1/osp_med | 135 | 515 | 26 | 22 | +4 | 26, `qotchedy` = piedras |
| neg/m2/s2/gmh | 125 | 508 | 25 | 18 | +7 | 25, `qokshedy` = trosten |
| neg/m2/s2/it | 125 | 508 | 24 | 21 | +3 | 24, `qokchedy` = parenti |
| neg/m2/s2/la | 125 | 508 | 23 | 26 | -3 | 23, `okchedy` = melius |
| neg/m2/s2/osp_med | 125 | 508 | 22 | 22 | +0 | 22, `qokedar` = faredes |
| neg/m3/s1/gmh | 142 | 600 | 30 | 21 | +9 | 30, `olkchedy` = geisten |
| neg/m3/s1/it | 142 | 600 | 36 | 25 | +11 | 36, `olkchedy` = tornata |
| neg/m3/s1/la | 142 | 600 | 31 | 28 | +3 | 31, `qokshedy` = quaeris |
| neg/m3/s1/osp_med | 142 | 600 | 28 | 21 | +7 | 28, `olkchedy` = acuerdo |
| neg/m3/s2/gmh | 156 | 571 | 31 | 22 | +9 | 31, `olkchedy` = gmainen |
| neg/m3/s2/it | 156 | 571 | 35 | 26 | +9 | 35, `qokechdy` = uentura |
| neg/m3/s2/la | 156 | 571 | 29 | 25 | +4 | 29, `qokshedy` = quaeris |
| neg/m3/s2/osp_med | 156 | 571 | 29 | 22 | +7 | 29, `olkchedy` = acuerdo |
