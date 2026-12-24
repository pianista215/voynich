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
| glyph/B/con/la | 158 | 609 | 17290 | 31 | 24 | +7 | 27.9 | 20.9 | 31, `olkchedy` = tertius |
| glyph/B/con/la_rit | 158 | 609 | 13092 | 11 | 11 | +0 | 10.4 | 8.4 | 11, `qokchedy` = dominus |

## Las 10 configuraciones del Voynich con más margen sobre los pseudodiccionarios

- glyph/B/con/la: real 31 / pseudo 24; mejores parejas: 31 `olkchedy`=tertius; 30 `olkchedy`=alterum; 29 `qokshedy`=quaeris; 29 `olkchedy`=angulis; 28 `olkchedy`=uestram
- glyph/B/con/la_rit: real 11 / pseudo 11; mejores parejas: 11 `qokchedy`=dominus; 11 `qokchedy`=dominum; 11 `qotchedy`=dominus; 11 `qokshedy`=dominum; 10 `qokchedy`=nostris
