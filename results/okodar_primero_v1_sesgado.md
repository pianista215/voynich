> **RETIRADO (2026-12-30)**: nulo sesgado (las palabras al azar que no encajaban en okodar contaban como 0). Ver la versión corregida en `okodar_primero.md`.

# E128k · ¿okodar = «primero / comienzo / principio / oriente / uno»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| sustitucion | 616 | 122 | 23 | 6.1 | 0 | 1.2 |
| verbosa | 616 | 462 | 19 | 23.1 | 3 | 4.6 |
| posicional | 616 | 264 | 21 | 13.2 | 7 | 2.6 |
| posic_verbosa | 616 | 528 | 7 | 26.4 | 0 | 5.3 |
| abreviada | 616 | 528 | 28 | 26.4 | 9 | 5.3 |
| anagrama | 308 | 104 | 8 | 5.2 | 1 | 1.0 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| verbosa | rev | fnhd | erste | puesta | 1616 | 40 | 1407 ± 235 | 0.005 | a→∅ d→st k→e o→∅ r→er | 367× ro→er, 339× ra→er, 291× rad→erst, 144× r→er, 128× rako→ere, 67× rod→erst |
| abreviada | fwd | ca | lleuant | quitada | 1490 | 46 | 1109 ± 103 | 0.005 | a→u d→e k→∅ o→l r→a | 372× or→la, 345× ar→ua, 293× dar→eua, 129× okar→lua, 67× dor→ela, 58× kar→ua |
| abreviada | fwd | nl_xv | eerste | quitada | 1478 | 43 | 1074 ± 103 | 0.005 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | dum | eerste | puesta | 1474 | 49 | 1087 ± 95 | 0.005 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | ca | lleuant | puesta | 1469 | 46 | 1100 ± 109 | 0.005 | a→u d→e k→∅ o→l r→a | 367× or→la, 339× ar→ua, 291× dar→eua, 128× okar→lua, 67× dor→ela, 58× kar→ua |
| verbosa | rev | gmh | anegenge | quitada | 1315 | 16 | 335 ± 380 | 0.005 | a→an d→e k→n o→ge r→∅ | 372× ro→ge, 345× ra→an, 293× rad→ane, 161× o→ge, 58× rak→ann, 24× rok→gen |
| abreviada | rev | gmh | erst | quitada | 1097 | 46 | 870 ± 185 | 0.005 | a→r d→s k→t o→∅ r→e | 345× ra→er, 293× rad→ers, 129× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| posicional | fwd | nl_xv | eerst | quitada | 571 | 7 | 289 ± 189 | 0.005 | a_med→s d_med→∅ k_med→e o_ini→e o_med→r r_fin→t | 372× or→et, 129× okar→eest, 32× okor→eert, 21× odar→est, 14× oar→est, 2× odr→et |
| posicional | rev | nl_xv | eerst | puesta | 561 | 8 | 274 ± 185 | 0.005 | a_med→e d_med→r k_med→s o_fin→t o_med→∅ r_ini→e | 367× ro→et, 128× rako→eest, 32× roko→est, 20× rado→eert, 10× rao→eet, 2× roo→et |
| posicional | fwd | gmh | ersten | quitada | 501 | 2 | 40 ± 94 | 0.005 | a_med→e d_med→t k_med→r o_ini→e o_med→s r_fin→n | 372× or→en, 129× okar→eren |
| anagrama | fwd | fnhd | erste | quitada | 1499 | 50 | 439 ± 637 | 0.010 | a→t d→r k→∅ o→e r→s | 372× or→es, 345× ar→ts, 293× dar→rts, 129× okar→ets, 67× dor→res, 58× kar→ts |
| abreviada | fwd | dum | eerste | quitada | 1493 | 49 | 1095 ± 84 | 0.010 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | nl_xv | eerst | quitada | 1436 | 36 | 1029 ± 164 | 0.010 | a→s d→r k→∅ o→e r→t | 372× or→et, 345× ar→st, 293× dar→rst, 129× okar→est, 67× dor→ret, 58× kar→st |
| verbosa | rev | gmh | anegenge | puesta | 1304 | 16 | 360 ± 393 | 0.010 | a→an d→e k→n o→ge r→∅ | 367× ro→ge, 339× ra→an, 291× rad→ane, 160× o→ge, 58× rak→ann, 26× rok→gen |
| abreviada | rev | gmh | erst | puesta | 1082 | 46 | 855 ± 185 | 0.010 | a→r d→s k→t o→∅ r→e | 339× ra→er, 291× rad→ers, 128× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| abreviada | rev | fnhd | erst | puesta | 1082 | 46 | 996 ± 109 | 0.010 | a→r d→s k→t o→∅ r→e | 339× ra→er, 291× rad→ers, 128× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| posicional | rev | nl_xv | eerst | quitada | 572 | 8 | 303 ± 186 | 0.010 | a_med→e d_med→r k_med→s o_fin→t o_med→∅ r_ini→e | 372× ro→et, 129× rako→eest, 32× roko→est, 21× rado→eert, 14× rao→eet, 2× roo→et |
| posicional | rev | gmh | ersten | quitada | 501 | 2 | 49 ± 107 | 0.010 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 372× ro→en, 129× rako→eren |
| posicional | fwd | gmh | ersten | puesta | 495 | 2 | 55 ± 119 | 0.010 | a_med→e d_med→t k_med→r o_ini→e o_med→s r_fin→n | 367× or→en, 128× okar→eren |
| posicional | rev | gmh | ersten | puesta | 495 | 2 | 49 ± 110 | 0.010 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 367× ro→en, 128× rako→eren |
| verbosa | fwd | oc | primier | puesta | 1487 | 15 | 1155 ± 218 | 0.015 | a→i d→m o→ri ok→p r→er | 367× or→rier, 339× ar→ier, 291× dar→mier, 160× o→ri, 144× r→er, 128× okar→pier |
| sustitucion | fwd | enm | oon | quitada | 991 | 30 | 704 ± 276 | 0.015 | a→o d→o k→∅ o→∅ r→n | 345× ar→on, 293× dar→oon, 129× okar→on, 67× dor→on, 58× kar→on, 21× odar→oon |
| verbosa | fwd | enm | oon | quitada | 991 | 30 | 732 ± 257 | 0.015 | a→o d→o k→∅ o→∅ r→n | 345× ar→on, 293× dar→oon, 129× okar→on, 67× dor→on, 58× kar→on, 21× odar→oon |
| sustitucion | fwd | enm | oon | puesta | 977 | 30 | 685 ± 273 | 0.015 | a→o d→o k→∅ o→∅ r→n | 339× ar→on, 291× dar→oon, 128× okar→on, 67× dor→on, 58× kar→on, 20× odar→oon |
| verbosa | fwd | enm | oon | puesta | 977 | 30 | 719 ± 256 | 0.015 | a→o d→o k→∅ o→∅ r→n | 339× ar→on, 291× dar→oon, 128× okar→on, 67× dor→on, 58× kar→on, 20× odar→oon |
| sustitucion | rev | enm | oon | puesta | 967 | 25 | 603 ± 274 | 0.015 | a→o d→n k→∅ o→∅ r→o | 339× ra→oo, 291× rad→oon, 128× rako→oo, 67× rod→on, 58× rak→oo, 20× rado→oon |
| sustitucion | fwd | nl_xv | eerst | quitada | 619 | 19 | 10 ± 104 | 0.015 | a→s d→r k→∅ o→e r→t | 372× or→et, 129× okar→est, 32× okor→eet, 24× kor→et, 14× oar→est, 14× do→re |
| verbosa | rev | fnhd | erste | quitada | 1635 | 41 | 1422 ± 261 | 0.020 | a→∅ d→st k→e o→∅ r→er | 372× ro→er, 345× ra→er, 293× rad→erst, 144× r→er, 129× rako→ere, 67× rod→erst |
| verbosa | rev | cs_old | ieden | puesta | 1593 | 44 | 1047 ± 379 | 0.020 | a→∅ d→de k→n o→∅ r→ie | 367× ro→ie, 339× ra→ie, 291× rad→iede, 144× r→ie, 128× rako→ien, 67× rod→iede |
| verbosa | fwd | fnhd | ersten | puesta | 1565 | 41 | 1303 ± 199 | 0.020 | a→t d→s k→er o→∅ r→en | 367× or→en, 339× ar→ten, 291× dar→sten, 144× r→en, 128× okar→erten, 67× dor→sen |
| anagrama | fwd | fnhd | erste | puesta | 1480 | 50 | 485 ± 652 | 0.020 | a→t d→r k→∅ o→e r→s | 367× or→es, 339× ar→ts, 291× dar→rts, 128× okar→ets, 67× dor→res, 58× kar→ts |
| abreviada | fwd | la | initium | quitada | 1459 | 41 | 1106 ± 109 | 0.020 | a→t d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ti, 293× dar→ti, 129× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | la | initium | puesta | 1442 | 41 | 1103 ± 110 | 0.020 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 128× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | dum | eerst | puesta | 1442 | 42 | 1053 ± 117 | 0.020 | a→s d→r k→∅ o→e r→t | 367× or→et, 339× ar→st, 291× dar→rst, 128× okar→est, 67× dor→ret, 58× kar→st |
| abreviada | fwd | nl_xv | eerst | puesta | 1418 | 36 | 1022 ± 155 | 0.020 | a→s d→r k→∅ o→e r→t | 367× or→et, 339× ar→st, 291× dar→rst, 128× okar→est, 67× dor→ret, 58× kar→st |
| verbosa | fwd | osp_xv | leuante | puesta | 1185 | 6 | 648 ± 261 | 0.020 | a→t d→an ko→u o→le r→e | 367× or→lee, 339× ar→te, 291× dar→ante, 160× o→le, 26× kor→ue, 2× kod→uan |
| abreviada | rev | fnhd | erst | quitada | 1097 | 46 | 1001 ± 127 | 0.020 | a→r d→s k→t o→∅ r→e | 345× ra→er, 293× rad→ers, 129× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| anagrama | fwd | enm | oon | quitada | 1040 | 46 | 914 ± 169 | 0.020 | a→n d→o k→∅ o→∅ r→o | 345× ar→no, 293× dar→ono, 129× okar→no, 67× dor→oo, 58× kar→no, 21× odar→ono |
| anagrama | fwd | enm | oon | puesta | 1022 | 45 | 905 ± 156 | 0.020 | a→n d→o k→∅ o→∅ r→o | 339× ar→no, 291× dar→ono, 128× okar→no, 67× dor→oo, 58× kar→no, 20× odar→ono |
| verbosa | rev | enm | oon | quitada | 983 | 25 | 672 ± 260 | 0.020 | a→o d→n k→∅ o→∅ r→o | 345× ra→oo, 293× rad→oon, 129× rako→oo, 67× rod→on, 58× rak→oo, 21× rado→oon |
| sustitucion | fwd | gmh | ein | quitada | 959 | 22 | 350 ± 300 | 0.020 | a→i d→e k→∅ o→∅ r→n | 345× ar→in, 293× dar→ein, 129× okar→in, 67× dor→en, 58× kar→in, 21× odar→ein |
| sustitucion | fwd | nl_xv | eerst | puesta | 611 | 19 | 15 ± 104 | 0.020 | a→s d→r k→∅ o→e r→t | 367× or→et, 128× okar→est, 32× okor→eet, 26× kor→et, 14× do→re, 10× oar→est |
| posicional | fwd | nl_xv | eerst | puesta | 560 | 7 | 295 ± 192 | 0.020 | a_med→s d_med→∅ k_med→e o_ini→e o_med→r r_fin→t | 367× or→et, 128× okar→eest, 32× okor→eert, 20× odar→est, 10× oar→est, 2× odr→et |
| verbosa | rev | gmh | erste | quitada | 1550 | 30 | 1078 ± 387 | 0.025 | a→st d→e k→∅ o→∅ r→er | 372× ro→er, 345× ra→erst, 293× rad→erste, 144× r→er, 129× rako→erst, 67× rod→ere |
| verbosa | rev | gmh | erste | puesta | 1532 | 30 | 1055 ± 385 | 0.025 | a→st d→e k→∅ o→∅ r→er | 367× ro→er, 339× ra→erst, 291× rad→erste, 144× r→er, 128× rako→erst, 67× rod→ere |
| abreviada | fwd | dum | eerst | quitada | 1463 | 42 | 1077 ± 108 | 0.025 | a→s d→r k→∅ o→e r→t | 372× or→et, 345× ar→st, 293× dar→rst, 129× okar→est, 67× dor→ret, 58× kar→st |
| abreviada | fwd | nl_xv | eerste | puesta | 1459 | 43 | 1067 ± 107 | 0.025 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | rev | enm | heed | quitada | 1091 | 46 | 942 ± 166 | 0.025 | a→e d→e k→d o→∅ r→h | 345× ra→he, 293× rad→hee, 129× rako→hed, 67× rod→he, 58× rak→hed, 32× roko→hd |
| sustitucion | fwd | nl_xv | een | puesta | 1016 | 43 | 508 ± 330 | 0.025 | a→e d→e k→∅ o→∅ r→n | 339× ar→en, 291× dar→een, 128× okar→en, 67× dor→en, 58× kar→en, 20× odar→een |
| sustitucion | rev | enm | oon | quitada | 983 | 25 | 630 ± 279 | 0.025 | a→o d→n k→∅ o→∅ r→o | 345× ra→oo, 293× rad→oon, 129× rako→oo, 67× rod→on, 58× rak→oo, 21× rado→oon |
| verbosa | rev | enm | oon | puesta | 967 | 25 | 650 ± 260 | 0.025 | a→o d→n k→∅ o→∅ r→o | 339× ra→oo, 291× rad→oon, 128× rako→oo, 67× rod→on, 58× rak→oo, 20× rado→oon |
| posicional | fwd | dum | ierst | quitada | 550 | 6 | 234 ± 188 | 0.025 | a_med→s d_med→r k_med→∅ o_ini→i o_med→e r_fin→t | 372× or→it, 129× okar→ist, 32× okor→iet, 14× oar→ist, 2× oor→iet, 1× okr→it |
| posicional | rev | gml | ersten | puesta | 538 | 5 | 214 ± 193 | 0.025 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 367× ro→en, 128× rako→eren, 32× roko→eten, 10× rao→ern, 1× rko→een |
| posicional | fwd | gml | ersten | quitada | 537 | 5 | 229 ± 189 | 0.025 | a_med→e d_med→t k_med→r o_ini→e o_med→s r_fin→n | 372× or→en, 129× okar→eren, 21× odar→eten, 14× oar→een, 1× okr→ern |
| abreviada | rev | la_rit | incipit | puesta | 1263 | 17 | 838 ± 232 | 0.030 | a→n d→c k→∅ o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→inc, 128× rako→ini, 58× rak→in, 26× rok→ii |
| abreviada | fwd | enm | heed | puesta | 1081 | 45 | 911 ± 221 | 0.030 | a→e d→e k→h o→∅ r→d | 339× ar→ed, 291× dar→eed, 128× okar→hed, 67× dor→ed, 58× kar→hed, 32× okor→hd |
| sustitucion | fwd | nl_xv | een | quitada | 1032 | 43 | 546 ± 334 | 0.030 | a→e d→e k→∅ o→∅ r→n | 345× ar→en, 293× dar→een, 129× okar→en, 67× dor→en, 58× kar→en, 21× odar→een |
| sustitucion | rev | nl_xv | een | quitada | 987 | 28 | 584 ± 336 | 0.030 | a→e d→n k→∅ o→∅ r→e | 345× ra→ee, 293× rad→een, 129× rako→ee, 67× rod→en, 58× rak→ee, 21× rado→een |
| sustitucion | fwd | dum | een | puesta | 956 | 34 | 467 ± 321 | 0.030 | a→e d→e k→∅ o→∅ r→n | 339× ar→en, 291× dar→een, 128× okar→en, 67× dor→en, 58× kar→en, 20× odar→een |
| sustitucion | fwd | osp_xv | uno | puesta | 941 | 19 | 363 ± 300 | 0.030 | a→n d→u k→∅ o→∅ r→o | 339× ar→no, 291× dar→uno, 128× okar→no, 67× dor→uo, 58× kar→no, 20× odar→uno |
| sustitucion | fwd | dum | eerst | quitada | 625 | 19 | 23 ± 133 | 0.030 | a→s d→r k→∅ o→e r→t | 372× or→et, 129× okar→est, 24× kor→et, 21× odar→erst, 14× oar→est, 14× do→re |
| posic_verbosa | fwd | ca | primera | quitada | 571 | 7 | 456 ± 91 | 0.030 | a_med→∅ d_med→er k_med→r o_ini→p o_med→im r_fin→a | 372× or→pa, 129× okar→pra, 32× okor→prima, 21× odar→pera, 14× oar→pa, 2× odr→pera |
| posic_verbosa | fwd | oc | primier | puesta | 569 | 8 | 519 ± 44 | 0.030 | a_med→i d_med→m k_med→pr o_ini→∅ o_med→i r_fin→er | 367× or→er, 128× okar→prier, 32× okor→prier, 20× odar→mier, 10× oar→ier, 8× odor→mier |
| posic_verbosa | fwd | ca | primera | puesta | 560 | 7 | 448 ± 90 | 0.030 | a_med→∅ d_med→er k_med→r o_ini→p o_med→im r_fin→a | 367× or→pa, 128× okar→pra, 32× okor→prima, 20× odar→pera, 10× oar→pa, 2× odr→pera |
| posicional | rev | dum | eerst | quitada | 558 | 7 | 267 ± 200 | 0.030 | a_med→∅ d_med→e k_med→s o_fin→t o_med→r r_ini→e | 372× ro→et, 129× rako→est, 32× roko→erst, 14× rao→et, 8× rodo→eret, 2× roo→ert |
| posicional | rev | dum | eerst | puesta | 548 | 7 | 245 ± 199 | 0.030 | a_med→∅ d_med→e k_med→s o_fin→t o_med→r r_ini→e | 367× ro→et, 128× rako→est, 32× roko→erst, 10× rao→et, 8× rodo→eret, 2× roo→ert |
| verbosa | fwd | fnhd | ersten | quitada | 1581 | 41 | 1319 ± 199 | 0.035 | a→t d→s k→er o→∅ r→en | 372× or→en, 345× ar→ten, 293× dar→sten, 144× r→en, 129× okar→erten, 67× dor→sen |
| verbosa | fwd | oc | primier | quitada | 1502 | 15 | 1159 ± 211 | 0.035 | a→i d→m o→ri ok→p r→er | 372× or→rier, 345× ar→ier, 293× dar→mier, 161× o→ri, 144× r→er, 129× okar→pier |
| abreviada | fwd | gl_pt_xv | comecamento | puesta | 1478 | 41 | 1173 ± 158 | 0.035 | a→n d→a k→o o→c r→o | 367× or→co, 339× ar→no, 291× dar→ano, 128× okar→cono, 67× dor→aco, 58× kar→ono |
| anagrama | fwd | dum | eerste | puesta | 1467 | 50 | 713 ± 604 | 0.035 | a→e d→s k→r o→e r→t | 367× or→et, 339× ar→et, 291× dar→set, 128× okar→eret, 67× dor→set, 58× kar→ret |
| anagrama | fwd | cs_old | ieden | quitada | 1396 | 34 | 299 ± 473 | 0.035 | a→d d→n k→∅ o→e r→i | 372× or→ei, 345× ar→di, 293× dar→ndi, 129× okar→edi, 67× dor→nei, 58× kar→di |
| abreviada | rev | la_rit | incipit | quitada | 1279 | 17 | 853 ± 233 | 0.035 | a→n d→c k→∅ o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→inc, 129× rako→ini, 58× rak→in, 24× rok→ii |
| sustitucion | fwd | osp_xv | uno | quitada | 955 | 19 | 374 ± 306 | 0.035 | a→n d→u k→∅ o→∅ r→o | 345× ar→no, 293× dar→uno, 129× okar→no, 67× dor→uo, 58× kar→no, 21× odar→uno |
| sustitucion | fwd | gmh | ein | puesta | 944 | 22 | 364 ± 304 | 0.035 | a→i d→e k→∅ o→∅ r→n | 339× ar→in, 291× dar→ein, 128× okar→in, 67× dor→en, 58× kar→in, 20× odar→ein |
| verbosa | rev | fr | premiere | puesta | 920 | 7 | 97 ± 259 | 0.035 | a→e d→mi k→r o→e r→pr | 367× ro→pre, 339× ra→pre, 144× r→pr, 54× d→mi, 7× ko→re, 7× do→mie |
| sustitucion | fwd | dum | eerst | puesta | 613 | 19 | 23 ± 131 | 0.035 | a→s d→r k→∅ o→e r→t | 367× or→et, 128× okar→est, 26× kor→et, 20× odar→erst, 14× do→re, 10× oar→est |
| posicional | rev | dum | ierst | quitada | 550 | 6 | 267 ± 200 | 0.035 | a_med→e d_med→r k_med→∅ o_fin→t o_med→s r_ini→i | 372× ro→it, 129× rako→iet, 32× roko→ist, 14× rao→iet, 2× roo→ist, 1× rko→it |
| posicional | rev | gml | ersten | quitada | 548 | 5 | 219 ± 196 | 0.035 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 372× ro→en, 129× rako→eren, 32× roko→eten, 14× rao→ern, 1× rko→een |
| posicional | fwd | dum | ierst | puesta | 540 | 6 | 234 ± 191 | 0.035 | a_med→s d_med→r k_med→∅ o_ini→i o_med→e r_fin→t | 367× or→it, 128× okar→ist, 32× okor→iet, 10× oar→ist, 2× oor→iet, 1× okr→it |
| posicional | fwd | la | oriens | quitada | 404 | 2 | 66 ± 134 | 0.035 | a_med→n d_med→e k_med→r o_ini→o o_med→i r_fin→s | 372× or→os, 32× okor→oris |
