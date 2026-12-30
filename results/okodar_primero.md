# E128k · ¿okodar = «primero / comienzo / principio / oriente / uno»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| sustitucion | 616 | 122 | 19 | 6.1 | 2 | 1.2 |
| verbosa | 616 | 462 | 16 | 23.1 | 2 | 4.6 |
| posicional | 616 | 264 | 21 | 13.2 | 6 | 2.6 |
| posic_verbosa | 616 | 528 | 8 | 26.4 | 0 | 5.3 |
| abreviada | 616 | 528 | 23 | 26.4 | 7 | 5.3 |
| anagrama | 308 | 104 | 4 | 5.2 | 0 | 1.0 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| verbosa | rev | fnhd | erste | puesta | 1616 | 40 | 1426 ± 237 (n=200) | 0.005 | a→∅ d→st k→e o→∅ r→er | 367× ro→er, 339× ra→er, 291× rad→erst, 144× r→er, 128× rako→ere, 67× rod→erst |
| abreviada | fwd | ca | lleuant | quitada | 1490 | 46 | 1113 ± 109 (n=200) | 0.005 | a→u d→e k→∅ o→l r→a | 372× or→la, 345× ar→ua, 293× dar→eua, 129× okar→lua, 67× dor→ela, 58× kar→ua |
| abreviada | fwd | ca | lleuant | puesta | 1469 | 46 | 1099 ± 110 (n=200) | 0.005 | a→u d→e k→∅ o→l r→a | 367× or→la, 339× ar→ua, 291× dar→eua, 128× okar→lua, 67× dor→ela, 58× kar→ua |
| posicional | fwd | nl_xv | eerst | quitada | 571 | 7 | 286 ± 189 (n=200) | 0.005 | a_med→s d_med→∅ k_med→e o_ini→e o_med→r r_fin→t | 372× or→et, 129× okar→eest, 32× okor→eert, 21× odar→est, 14× oar→est, 2× odr→et |
| posicional | fwd | gmh | ersten | quitada | 501 | 2 | 51 ± 113 (n=200) | 0.005 | a_med→e d_med→t k_med→r o_ini→e o_med→s r_fin→n | 372× or→en, 129× okar→eren |
| posicional | rev | gmh | ersten | quitada | 501 | 2 | 40 ± 96 (n=200) | 0.005 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 372× ro→en, 129× rako→eren |
| posicional | fwd | gmh | ersten | puesta | 495 | 2 | 48 ± 110 (n=200) | 0.005 | a_med→e d_med→t k_med→r o_ini→e o_med→s r_fin→n | 367× or→en, 128× okar→eren |
| abreviada | fwd | dum | eerste | quitada | 1493 | 49 | 1091 ± 77 (n=200) | 0.010 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | dum | eerste | puesta | 1474 | 49 | 1083 ± 102 (n=200) | 0.010 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | rev | gmh | erst | quitada | 1097 | 46 | 861 ± 186 (n=200) | 0.010 | a→r d→s k→t o→∅ r→e | 345× ra→er, 293× rad→ers, 129× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| abreviada | rev | fnhd | erst | quitada | 1097 | 46 | 1016 ± 110 (n=200) | 0.010 | a→r d→s k→t o→∅ r→e | 345× ra→er, 293× rad→ers, 129× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| abreviada | rev | gmh | erst | puesta | 1082 | 46 | 853 ± 184 (n=200) | 0.010 | a→r d→s k→t o→∅ r→e | 339× ra→er, 291× rad→ers, 128× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| sustitucion | fwd | enm | oon | quitada | 991 | 30 | 706 ± 274 (n=200) | 0.010 | a→o d→o k→∅ o→∅ r→n | 345× ar→on, 293× dar→oon, 129× okar→on, 67× dor→on, 58× kar→on, 21× odar→oon |
| verbosa | fwd | enm | oon | quitada | 991 | 30 | 725 ± 261 (n=200) | 0.010 | a→o d→o k→∅ o→∅ r→n | 345× ar→on, 293× dar→oon, 129× okar→on, 67× dor→on, 58× kar→on, 21× odar→oon |
| sustitucion | fwd | enm | oon | puesta | 977 | 30 | 692 ± 268 (n=200) | 0.010 | a→o d→o k→∅ o→∅ r→n | 339× ar→on, 291× dar→oon, 128× okar→on, 67× dor→on, 58× kar→on, 20× odar→oon |
| posicional | rev | nl_xv | eerst | puesta | 561 | 8 | 304 ± 185 (n=200) | 0.010 | a_med→e d_med→r k_med→s o_fin→t o_med→∅ r_ini→e | 367× ro→et, 128× rako→eest, 32× roko→est, 20× rado→eert, 10× rao→eet, 2× roo→et |
| posicional | rev | gmh | ersten | puesta | 495 | 2 | 45 ± 106 (n=200) | 0.010 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 367× ro→en, 128× rako→eren |
| verbosa | fwd | fnhd | ersten | puesta | 1565 | 41 | 1307 ± 199 (n=200) | 0.015 | a→t d→s k→er o→∅ r→en | 367× or→en, 339× ar→ten, 291× dar→sten, 144× r→en, 128× okar→erten, 67× dor→sen |
| abreviada | fwd | dum | eerst | puesta | 1442 | 42 | 1049 ± 102 (n=200) | 0.015 | a→s d→r k→∅ o→e r→t | 367× or→et, 339× ar→st, 291× dar→rst, 128× okar→est, 67× dor→ret, 58× kar→st |
| abreviada | fwd | nl_xv | eerst | quitada | 1436 | 36 | 1025 ± 161 (n=200) | 0.015 | a→s d→r k→∅ o→e r→t | 372× or→et, 345× ar→st, 293× dar→rst, 129× okar→est, 67× dor→ret, 58× kar→st |
| verbosa | fwd | enm | oon | puesta | 977 | 30 | 714 ± 259 (n=200) | 0.015 | a→o d→o k→∅ o→∅ r→n | 339× ar→on, 291× dar→oon, 128× okar→on, 67× dor→on, 58× kar→on, 20× odar→oon |
| posicional | rev | nl_xv | eerst | quitada | 572 | 8 | 323 ± 184 (n=200) | 0.015 | a_med→e d_med→r k_med→s o_fin→t o_med→∅ r_ini→e | 372× ro→et, 129× rako→eest, 32× roko→est, 21× rado→eert, 14× rao→eet, 2× roo→et |
| verbosa | rev | fnhd | erste | quitada | 1635 | 41 | 1454 ± 232 (n=200) | 0.020 | a→∅ d→st k→e o→∅ r→er | 372× ro→er, 345× ra→er, 293× rad→erst, 144× r→er, 129× rako→ere, 67× rod→erst |
| abreviada | fwd | nl_xv | eerste | quitada | 1478 | 43 | 1090 ± 112 (n=200) | 0.020 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | dum | eerst | quitada | 1463 | 42 | 1064 ± 124 (n=200) | 0.020 | a→s d→r k→∅ o→e r→t | 372× or→et, 345× ar→st, 293× dar→rst, 129× okar→est, 67× dor→ret, 58× kar→st |
| abreviada | fwd | nl_xv | eerste | puesta | 1459 | 43 | 1062 ± 124 (n=200) | 0.020 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | rev | fnhd | erst | puesta | 1082 | 46 | 985 ± 125 (n=200) | 0.020 | a→r d→s k→t o→∅ r→e | 339× ra→er, 291× rad→ers, 128× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| anagrama | fwd | enm | oon | quitada | 1040 | 46 | 918 ± 164 (n=200) | 0.020 | a→n d→o k→∅ o→∅ r→o | 345× ar→no, 293× dar→ono, 129× okar→no, 67× dor→oo, 58× kar→no, 21× odar→ono |
| sustitucion | fwd | nl_xv | een | quitada | 1032 | 43 | 573 ± 316 (n=200) | 0.020 | a→e d→e k→∅ o→∅ r→n | 345× ar→en, 293× dar→een, 129× okar→en, 67× dor→en, 58× kar→en, 21× odar→een |
| anagrama | fwd | enm | oon | puesta | 1022 | 45 | 896 ± 171 (n=200) | 0.020 | a→n d→o k→∅ o→∅ r→o | 339× ar→no, 291× dar→ono, 128× okar→no, 67× dor→oo, 58× kar→no, 20× odar→ono |
| sustitucion | rev | enm | oon | puesta | 967 | 25 | 599 ± 273 (n=200) | 0.020 | a→o d→n k→∅ o→∅ r→o | 339× ra→oo, 291× rad→oon, 128× rako→oo, 67× rod→on, 58× rak→oo, 20× rado→oon |
| posicional | rev | dum | eerst | puesta | 548 | 7 | 228 ± 193 (n=200) | 0.020 | a_med→∅ d_med→e k_med→s o_fin→t o_med→r r_ini→e | 367× ro→et, 128× rako→est, 32× roko→erst, 10× rao→et, 8× rodo→eret, 2× roo→ert |
| anagrama | fwd | fnhd | erste | quitada | 1499 | 50 | 1353 ± 151 (n=200) | 0.025 | a→t d→r k→∅ o→e r→s | 372× or→es, 345× ar→ts, 293× dar→rts, 129× okar→ets, 67× dor→res, 58× kar→ts |
| verbosa | fwd | oc | primier | puesta | 1487 | 15 | 1161 ± 202 (n=200) | 0.025 | a→i d→m o→ri ok→p r→er | 367× or→rier, 339× ar→ier, 291× dar→mier, 160× o→ri, 144× r→er, 128× okar→pier |
| anagrama | fwd | fnhd | erste | puesta | 1480 | 50 | 1339 ± 142 (n=200) | 0.025 | a→t d→r k→∅ o→e r→s | 367× or→es, 339× ar→ts, 291× dar→rts, 128× okar→ets, 67× dor→res, 58× kar→ts |
| abreviada | fwd | la | initium | puesta | 1442 | 41 | 1107 ± 120 (n=200) | 0.025 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 128× okar→inti, 67× dor→ii, 58× kar→nti |
| sustitucion | fwd | nl_xv | een | puesta | 1016 | 43 | 573 ± 294 (n=200) | 0.025 | a→e d→e k→∅ o→∅ r→n | 339× ar→en, 291× dar→een, 128× okar→en, 67× dor→en, 58× kar→en, 20× odar→een |
| sustitucion | rev | enm | oon | quitada | 983 | 25 | 633 ± 281 (n=200) | 0.025 | a→o d→n k→∅ o→∅ r→o | 345× ra→oo, 293× rad→oon, 129× rako→oo, 67× rod→on, 58× rak→oo, 21× rado→oon |
| verbosa | rev | enm | oon | quitada | 983 | 25 | 680 ± 257 (n=200) | 0.025 | a→o d→n k→∅ o→∅ r→o | 345× ra→oo, 293× rad→oon, 129× rako→oo, 67× rod→on, 58× rak→oo, 21× rado→oon |
| verbosa | rev | enm | oon | puesta | 967 | 25 | 662 ± 258 (n=200) | 0.025 | a→o d→n k→∅ o→∅ r→o | 339× ra→oo, 291× rad→oon, 128× rako→oo, 67× rod→on, 58× rak→oo, 20× rado→oon |
| posicional | fwd | nl_xv | eerst | puesta | 560 | 7 | 303 ± 190 (n=200) | 0.025 | a_med→s d_med→∅ k_med→e o_ini→e o_med→r r_fin→t | 367× or→et, 128× okar→eest, 32× okor→eert, 20× odar→est, 10× oar→est, 2× odr→et |
| posicional | rev | dum | eerst | quitada | 558 | 7 | 240 ± 197 (n=200) | 0.025 | a_med→∅ d_med→e k_med→s o_fin→t o_med→r r_ini→e | 372× ro→et, 129× rako→est, 32× roko→erst, 14× rao→et, 8× rodo→eret, 2× roo→ert |
| verbosa | rev | cs_old | ieden | quitada | 1615 | 45 | 1086 ± 374 (n=200) | 0.030 | a→∅ d→de k→n o→∅ r→ie | 372× ro→ie, 345× ra→ie, 293× rad→iede, 144× r→ie, 129× rako→ien, 67× rod→iede |
| verbosa | fwd | fnhd | ersten | quitada | 1581 | 41 | 1287 ± 243 (n=200) | 0.030 | a→t d→s k→er o→∅ r→en | 372× or→en, 345× ar→ten, 293× dar→sten, 144× r→en, 129× okar→erten, 67× dor→sen |
| abreviada | fwd | gl_pt_xv | comecamento | quitada | 1497 | 41 | 1180 ± 153 (n=200) | 0.030 | a→n d→a k→o o→c r→o | 372× or→co, 345× ar→no, 293× dar→ano, 129× okar→cono, 67× dor→aco, 58× kar→ono |
| abreviada | fwd | la | initium | quitada | 1459 | 41 | 1112 ± 111 (n=200) | 0.030 | a→t d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ti, 293× dar→ti, 129× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | nl_xv | eerst | puesta | 1418 | 36 | 1038 ± 157 (n=200) | 0.030 | a→s d→r k→∅ o→e r→t | 367× or→et, 339× ar→st, 291× dar→rst, 128× okar→est, 67× dor→ret, 58× kar→st |
| abreviada | rev | enm | heed | puesta | 1076 | 45 | 930 ± 165 (n=200) | 0.030 | a→e d→e k→d o→∅ r→h | 339× ra→he, 291× rad→hee, 128× rako→hed, 67× rod→he, 58× rak→hed, 32× roko→hd |
| sustitucion | fwd | gmh | ein | quitada | 959 | 22 | 404 ± 324 (n=200) | 0.030 | a→i d→e k→∅ o→∅ r→n | 345× ar→in, 293× dar→ein, 129× okar→in, 67× dor→en, 58× kar→in, 21× odar→ein |
| sustitucion | fwd | osp_xv | uno | quitada | 955 | 19 | 397 ± 283 (n=200) | 0.030 | a→n d→u k→∅ o→∅ r→o | 345× ar→no, 293× dar→uno, 129× okar→no, 67× dor→uo, 58× kar→no, 21× odar→uno |
| sustitucion | rev | osp_xv | uno | quitada | 955 | 19 | 426 ± 315 (n=200) | 0.030 | a→n d→o k→∅ o→∅ r→u | 345× ra→un, 293× rad→uno, 129× rako→un, 67× rod→uo, 58× rak→un, 21× rado→uno |
| posic_verbosa | fwd | ca | primera | puesta | 560 | 7 | 452 ± 85 (n=200) | 0.030 | a_med→∅ d_med→er k_med→r o_ini→p o_med→im r_fin→a | 367× or→pa, 128× okar→pra, 32× okor→prima, 20× odar→pera, 10× oar→pa, 2× odr→pera |
| posicional | rev | dum | ierst | quitada | 550 | 6 | 240 ± 197 (n=200) | 0.030 | a_med→e d_med→r k_med→∅ o_fin→t o_med→s r_ini→i | 372× ro→it, 129× rako→iet, 32× roko→ist, 14× rao→iet, 2× roo→ist, 1× rko→it |
| posicional | rev | gml | ersten | quitada | 548 | 5 | 234 ± 198 (n=200) | 0.030 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 372× ro→en, 129× rako→eren, 32× roko→eten, 14× rao→ern, 1× rko→een |
| posicional | rev | dum | ierst | puesta | 540 | 6 | 228 ± 193 (n=200) | 0.030 | a_med→e d_med→r k_med→∅ o_fin→t o_med→s r_ini→i | 367× ro→it, 128× rako→iet, 32× roko→ist, 10× rao→iet, 2× roo→ist, 1× rko→it |
| verbosa | rev | gmh | erste | quitada | 1550 | 30 | 1091 ± 372 (n=200) | 0.035 | a→st d→e k→∅ o→∅ r→er | 372× ro→er, 345× ra→erst, 293× rad→erste, 144× r→er, 129× rako→erst, 67× rod→ere |
| verbosa | rev | gmh | erste | puesta | 1532 | 30 | 1094 ± 369 (n=200) | 0.035 | a→st d→e k→∅ o→∅ r→er | 367× ro→er, 339× ra→erst, 291× rad→erste, 144× r→er, 128× rako→erst, 67× rod→ere |
| sustitucion | fwd | dum | een | quitada | 971 | 35 | 526 ± 307 (n=200) | 0.035 | a→e d→e k→∅ o→∅ r→n | 345× ar→en, 293× dar→een, 129× okar→en, 67× dor→en, 58× kar→en, 21× odar→een |
| sustitucion | rev | nl_xv | een | puesta | 971 | 28 | 627 ± 277 (n=200) | 0.035 | a→e d→n k→∅ o→∅ r→e | 339× ra→ee, 291× rad→een, 128× rako→ee, 67× rod→en, 58× rak→ee, 20× rado→een |
| sustitucion | rev | it | uno | quitada | 957 | 21 | 570 ± 283 (n=200) | 0.035 | a→n d→o k→∅ o→∅ r→u | 345× ra→un, 293× rad→uno, 129× rako→un, 67× rod→uo, 58× rak→un, 21× rado→uno |
| sustitucion | fwd | dum | een | puesta | 956 | 34 | 531 ± 300 (n=200) | 0.035 | a→e d→e k→∅ o→∅ r→n | 339× ar→en, 291× dar→een, 128× okar→en, 67× dor→en, 58× kar→en, 20× odar→een |
| sustitucion | fwd | osp_med | uno | puesta | 941 | 19 | 436 ± 294 (n=200) | 0.035 | a→n d→u k→∅ o→∅ r→o | 339× ar→no, 291× dar→uno, 128× okar→no, 67× dor→uo, 58× kar→no, 20× odar→uno |
| sustitucion | rev | osp_med | uno | puesta | 941 | 19 | 466 ± 308 (n=200) | 0.035 | a→n d→o k→∅ o→∅ r→u | 339× ra→un, 291× rad→uno, 128× rako→un, 67× rod→uo, 58× rak→un, 20× rado→uno |
| posic_verbosa | fwd | ca | primera | quitada | 571 | 7 | 458 ± 85 (n=200) | 0.035 | a_med→∅ d_med→er k_med→r o_ini→p o_med→im r_fin→a | 372× or→pa, 129× okar→pra, 32× okor→prima, 21× odar→pera, 14× oar→pa, 2× odr→pera |
| posic_verbosa | fwd | oc | primier | puesta | 569 | 8 | 517 ± 47 (n=200) | 0.035 | a_med→i d_med→m k_med→pr o_ini→∅ o_med→i r_fin→er | 367× or→er, 128× okar→prier, 32× okor→prier, 20× odar→mier, 10× oar→ier, 8× odor→mier |
| posicional | fwd | dum | ierst | quitada | 550 | 6 | 238 ± 193 (n=200) | 0.035 | a_med→s d_med→r k_med→∅ o_ini→i o_med→e r_fin→t | 372× or→it, 129× okar→ist, 32× okor→iet, 14× oar→ist, 2× oor→iet, 1× okr→it |
| posicional | fwd | dum | ierst | puesta | 540 | 6 | 245 ± 202 (n=200) | 0.035 | a_med→s d_med→r k_med→∅ o_ini→i o_med→e r_fin→t | 367× or→it, 128× okar→ist, 32× okor→iet, 10× oar→ist, 2× oor→iet, 1× okr→it |
| posicional | fwd | la | oriens | quitada | 404 | 2 | 72 ± 135 (n=200) | 0.035 | a_med→n d_med→e k_med→r o_ini→o o_med→i r_fin→s | 372× or→os, 32× okor→oris |
| posicional | rev | la | oriens | quitada | 393 | 2 | 77 ± 141 (n=200) | 0.035 | a_med→r d_med→i k_med→n o_fin→s o_med→e r_ini→o | 372× ro→os, 21× rado→oris |
| verbosa | fwd | oc | primier | quitada | 1502 | 15 | 1172 ± 202 (n=200) | 0.040 | a→i d→m o→ri ok→p r→er | 372× or→rier, 345× ar→ier, 293× dar→mier, 161× o→ri, 144× r→er, 129× okar→pier |
| verbosa | fwd | osp_xv | leuante | quitada | 1197 | 6 | 637 ± 280 (n=200) | 0.040 | a→t d→an ko→u o→le r→e | 372× or→lee, 345× ar→te, 293× dar→ante, 161× o→le, 24× kor→ue, 2× kod→uan |
| abreviada | fwd | enm | heed | quitada | 1096 | 45 | 912 ± 240 (n=200) | 0.040 | a→e d→e k→h o→∅ r→d | 345× ar→ed, 293× dar→eed, 129× okar→hed, 67× dor→ed, 58× kar→hed, 32× okor→hd |
| sustitucion | fwd | gmh | ein | puesta | 944 | 22 | 389 ± 290 (n=200) | 0.040 | a→i d→e k→∅ o→∅ r→n | 339× ar→in, 291× dar→ein, 128× okar→in, 67× dor→en, 58× kar→in, 20× odar→ein |
| posic_verbosa | fwd | nl_xv | eerst | quitada | 582 | 10 | 522 ± 96 (n=200) | 0.040 | a_med→∅ d_med→s k_med→er o_ini→e o_med→∅ r_fin→t | 372× or→et, 129× okar→eert, 32× okor→eert, 21× odar→est, 14× oar→et, 8× odor→est |
| posic_verbosa | fwd | oc | primier | quitada | 580 | 8 | 530 ± 46 (n=200) | 0.040 | a_med→i d_med→m k_med→pr o_ini→∅ o_med→i r_fin→er | 372× or→er, 129× okar→prier, 32× okor→prier, 21× odar→mier, 14× oar→ier, 8× odor→mier |
| posicional | rev | gml | ersten | puesta | 538 | 5 | 216 ± 198 (n=200) | 0.040 | a_med→r d_med→s k_med→e o_fin→n o_med→t r_ini→e | 367× ro→en, 128× rako→eren, 32× roko→eten, 10× rao→ern, 1× rko→een |
| posicional | rev | la | oriens | puesta | 387 | 2 | 74 ± 141 (n=200) | 0.040 | a_med→r d_med→i k_med→n o_fin→s o_med→e r_ini→o | 367× ro→os, 20× rado→oris |
| abreviada | rev | la_rit | incipit | quitada | 1279 | 17 | 876 ± 232 (n=200) | 0.045 | a→n d→c k→∅ o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→inc, 129× rako→ini, 58× rak→in, 24× rok→ii |
| abreviada | rev | la_rit | incipit | puesta | 1263 | 17 | 856 ± 223 (n=200) | 0.045 | a→n d→c k→∅ o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→inc, 128× rako→ini, 58× rak→in, 26× rok→ii |
| abreviada | rev | la_rit | initium | puesta | 1200 | 20 | 856 ± 223 (n=200) | 0.045 | a→n d→∅ k→t o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 58× rak→int, 20× rado→ini |
