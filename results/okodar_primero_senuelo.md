# E128k · ¿okodar = señuelos (control de sesgo: palabras de igual longitud y frecuencia que las candidatas, sin ese significado)? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| sustitucion | 4192 | 1094 | 44 | 54.7 | 3 | 10.9 |
| verbosa | 4192 | 3288 | 131 | 164.4 | 23 | 32.9 |
| posicional | 4192 | 2080 | 90 | 104.0 | 6 | 20.8 |
| posic_verbosa | 4192 | 3648 | 66 | 182.4 | 13 | 36.5 |
| abreviada | 4192 | 3616 | 177 | 180.8 | 24 | 36.2 |
| anagrama | 2096 | 854 | 34 | 42.7 | 1 | 8.5 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| verbosa | fwd | pcd | entendent | quitada | 1593 | 23 | 1035 ± 263 (n=200) | 0.005 | a→en d→d k→t o→en r→t | 372× or→ent, 345× ar→ent, 293× dar→dent, 161× o→en, 129× okar→entent, 67× dor→dent |
| verbosa | fwd | pcd | entendent | puesta | 1578 | 23 | 996 ± 280 (n=200) | 0.005 | a→en d→d k→t o→en r→t | 367× or→ent, 339× ar→ent, 291× dar→dent, 160× o→en, 128× okar→entent, 67× dor→dent |
| abreviada | rev | pcd | entendent | quitada | 1523 | 55 | 1277 ± 186 (n=200) | 0.005 | a→n d→e k→e o→n r→e | 372× ro→en, 345× ra→en, 293× rad→ene, 129× rako→enen, 67× rod→ene, 58× rak→ene |
| abreviada | fwd | fr | ennemis | quitada | 1506 | 46 | 1131 ± 111 (n=200) | 0.005 | a→i d→m k→n o→e r→s | 372× or→es, 345× ar→is, 293× dar→mis, 129× okar→enis, 67× dor→mes, 58× kar→nis |
| abreviada | rev | fnhd | geniessen | puesta | 1504 | 56 | 1239 ± 176 (n=200) | 0.005 | a→e d→n k→s o→e r→g | 367× ro→ge, 339× ra→ge, 291× rad→gen, 128× rako→gese, 67× rod→gen, 58× rak→ges |
| abreviada | rev | pcd | entendent | puesta | 1502 | 54 | 1261 ± 185 (n=200) | 0.005 | a→n d→e k→e o→n r→e | 367× ro→en, 339× ra→en, 291× rad→ene, 128× rako→enen, 67× rod→ene, 58× rak→ene |
| abreviada | rev | it | sedere | quitada | 1498 | 42 | 1069 ± 164 (n=200) | 0.005 | a→e d→d k→r o→e r→s | 372× ro→se, 345× ra→se, 293× rad→sed, 129× rako→sere, 67× rod→sed, 58× rak→ser |
| abreviada | fwd | ca | aluament | quitada | 1494 | 37 | 1137 ± 122 (n=200) | 0.005 | a→e d→m k→u o→a r→n | 372× or→an, 345× ar→en, 293× dar→men, 129× okar→auen, 67× dor→man, 58× kar→uen |
| abreviada | rev | gml | eneme | quitada | 1486 | 53 | 1032 ± 147 (n=200) | 0.005 | a→n d→∅ k→m o→e r→e | 372× ro→ee, 345× ra→en, 293× rad→en, 129× rako→enme, 67× rod→ee, 58× rak→enm |
| verbosa | fwd | dum | ghelaet | puesta | 1479 | 10 | 879 ± 311 (n=200) | 0.005 | a→a d→l o→he ok→g r→et | 367× or→heet, 339× ar→aet, 291× dar→laet, 160× o→he, 144× r→et, 128× okar→gaet |
| abreviada | rev | it | sedere | puesta | 1477 | 41 | 1070 ± 172 (n=200) | 0.005 | a→e d→d k→r o→e r→s | 367× ro→se, 339× ra→se, 291× rad→sed, 128× rako→sere, 67× rod→sed, 58× rak→ser |
| abreviada | rev | ca | armada | puesta | 1455 | 41 | 1075 ± 161 (n=200) | 0.005 | a→r d→m k→∅ o→a r→a | 367× ro→aa, 339× ra→ar, 291× rad→arm, 128× rako→ara, 67× rod→aam, 58× rak→ar |
| verbosa | rev | enm | litheth | quitada | 1352 | 21 | 684 ± 295 (n=200) | 0.005 | a→li d→∅ k→e o→th r→∅ | 372× ro→th, 345× ra→li, 293× rad→li, 161× o→th, 67× rod→th, 24× rok→the |
| verbosa | rev | enm | litheth | puesta | 1341 | 21 | 670 ± 276 (n=200) | 0.005 | a→li d→∅ k→e o→th r→∅ | 367× ro→th, 339× ra→li, 291× rad→li, 160× o→th, 67× rod→th, 26× rok→the |
| abreviada | rev | fnhd | eren | quitada | 1099 | 49 | 1016 ± 110 (n=200) | 0.005 | a→r d→e k→n o→∅ r→e | 345× ra→er, 293× rad→ere, 129× rako→ern, 67× rod→ee, 58× rak→ern, 32× roko→en |
| sustitucion | rev | fnhd | nnd | puesta | 1004 | 33 | 840 ± 209 (n=200) | 0.005 | a→n d→d k→∅ o→∅ r→n | 339× ra→nn, 291× rad→nnd, 128× rako→nn, 67× rod→nd, 58× rak→nn, 20× rado→nnd |
| posic_verbosa | fwd | it | messina | quitada | 580 | 8 | 475 ± 104 (n=200) | 0.005 | a_med→a d_med→n k_med→ss o_ini→me o_med→i r_fin→∅ | 372× or→me, 129× okar→messa, 32× okor→messi, 21× odar→mena, 14× oar→mea, 8× odor→meni |
| posic_verbosa | rev | gl_pt_xv | perteece | quitada | 578 | 7 | 437 ± 71 (n=200) | 0.005 | a_med→e d_med→rt k_med→ec o_fin→e o_med→e r_ini→p | 372× ro→pe, 129× rako→peece, 32× roko→peece, 21× rado→perte, 14× rao→pee, 8× rodo→perte |
| posic_verbosa | fwd | it | messina | puesta | 569 | 8 | 445 ± 129 (n=200) | 0.005 | a_med→a d_med→n k_med→ss o_ini→me o_med→i r_fin→∅ | 367× or→me, 128× okar→messa, 32× okor→messi, 20× odar→mena, 10× oar→mea, 8× odor→meni |
| posic_verbosa | fwd | oc | mandaria | quitada | 569 | 6 | 440 ± 89 (n=200) | 0.005 | a_med→i d_med→ar k_med→an o_ini→m o_med→d r_fin→a | 372× or→ma, 129× okar→mania, 32× okor→manda, 21× odar→maria, 14× oar→mia, 1× okr→mana |
| posic_verbosa | rev | gl_pt_xv | perteece | puesta | 567 | 7 | 425 ± 69 (n=200) | 0.005 | a_med→e d_med→rt k_med→ec o_fin→e o_med→e r_ini→p | 367× ro→pe, 128× rako→peece, 32× roko→peece, 20× rado→perte, 10× rao→pee, 8× rodo→perte |
| verbosa | rev | dum | sieti | puesta | 1678 | 48 | 1112 ± 394 (n=200) | 0.010 | a→∅ d→et k→i o→∅ r→si | 367× ro→si, 339× ra→si, 291× rad→siet, 144× r→si, 128× rako→sii, 67× rod→siet |
| verbosa | rev | gml | eneme | puesta | 1675 | 46 | 1392 ± 280 (n=200) | 0.010 | a→∅ d→em k→e o→∅ r→en | 367× ro→en, 339× ra→en, 291× rad→enem, 144× r→en, 128× rako→ene, 67× rod→enem |
| verbosa | rev | cs_old | nimiz | quitada | 1629 | 31 | 1086 ± 374 (n=200) | 0.010 | a→∅ d→∅ ko→z o→mi r→ni | 372× ro→nimi, 345× ra→ni, 293× rad→ni, 161× o→mi, 144× r→ni, 129× rako→niz |
| verbosa | rev | gl_pt_xv | nosu | quitada | 1621 | 49 | 1450 ± 163 (n=200) | 0.010 | a→∅ d→s k→u o→∅ r→no | 372× ro→no, 345× ra→no, 293× rad→nos, 144× r→no, 129× rako→nou, 67× rod→nos |
| verbosa | fwd | gl_pt_xv | aterra | puesta | 1608 | 33 | 1373 ± 151 (n=200) | 0.010 | a→r d→te k→a o→∅ r→ra | 367× or→ra, 339× ar→rra, 291× dar→terra, 144× r→ra, 128× okar→arra, 67× dor→tera |
| verbosa | fwd | cs_old | hodni | puesta | 1598 | 31 | 992 ± 356 (n=200) | 0.010 | a→d d→ho k→∅ o→∅ r→ni | 367× or→ni, 339× ar→dni, 291× dar→hodni, 144× r→ni, 128× okar→dni, 67× dor→honi |
| verbosa | rev | dum | siin | puesta | 1595 | 45 | 1028 ± 366 (n=200) | 0.010 | a→∅ d→i k→n o→∅ r→si | 367× ro→si, 339× ra→si, 291× rad→sii, 144× r→si, 128× rako→sin, 67× rod→sii |
| verbosa | rev | dum | sine | puesta | 1592 | 43 | 1028 ± 366 (n=200) | 0.010 | a→∅ d→n k→e o→∅ r→si | 367× ro→si, 339× ra→si, 291× rad→sin, 144× r→si, 128× rako→sie, 67× rod→sin |
| verbosa | rev | gmh | herren | quitada | 1578 | 19 | 958 ± 316 (n=200) | 0.010 | a→r d→∅ ko→n o→re r→he | 372× ro→here, 345× ra→her, 293× rad→her, 161× o→re, 144× r→he, 129× rako→hern |
| verbosa | rev | gmh | herren | puesta | 1557 | 18 | 934 ± 323 (n=200) | 0.010 | a→r d→∅ ko→n o→re r→he | 367× ro→here, 339× ra→her, 291× rad→her, 160× o→re, 144× r→he, 128× rako→hern |
| abreviada | rev | fnhd | geniessen | quitada | 1525 | 57 | 1248 ± 177 (n=200) | 0.010 | a→e d→n k→s o→e r→g | 372× ro→ge, 345× ra→ge, 293× rad→gen, 129× rako→gese, 67× rod→gen, 58× rak→ges |
| abreviada | rev | enm | despended | quitada | 1522 | 55 | 1230 ± 214 (n=200) | 0.010 | a→e d→s k→d o→e r→d | 372× ro→de, 345× ra→de, 293× rad→des, 129× rako→dede, 67× rod→des, 58× rak→ded |
| abreviada | fwd | pcd | entendent | quitada | 1514 | 48 | 1163 ± 137 (n=200) | 0.010 | a→e d→n k→n o→e r→t | 372× or→et, 345× ar→et, 293× dar→net, 129× okar→enet, 67× dor→net, 58× kar→net |
| abreviada | rev | fr | retournerent | puesta | 1507 | 58 | 1363 ± 149 (n=200) | 0.010 | a→e d→t k→r o→e r→r | 367× ro→re, 339× ra→re, 291× rad→ret, 128× rako→rere, 67× rod→ret, 58× rak→rer |
| verbosa | fwd | vec | prende | quitada | 1499 | 25 | 1179 ± 189 (n=200) | 0.010 | a→n d→∅ o→re ok→p r→de | 372× or→rede, 345× ar→nde, 293× dar→nde, 161× o→re, 144× r→de, 67× dor→rede |
| verbosa | fwd | dum | ghelaet | quitada | 1494 | 10 | 907 ± 322 (n=200) | 0.010 | a→a d→l o→he ok→g r→et | 372× or→heet, 345× ar→aet, 293× dar→laet, 161× o→he, 144× r→et, 129× okar→gaet |
| verbosa | fwd | la_rit | misit | quitada | 1490 | 32 | 729 ± 331 (n=200) | 0.010 | a→s d→∅ k→mi o→∅ r→it | 372× or→it, 345× ar→sit, 293× dar→sit, 144× r→it, 129× okar→misit, 67× dor→it |
| verbosa | rev | pcd | tantost | quitada | 1490 | 24 | 982 ± 249 (n=200) | 0.010 | a→an d→t ko→t o→os r→t | 372× ro→tos, 345× ra→tan, 293× rad→tant, 161× o→os, 129× rako→tant, 67× rod→tost |
| abreviada | rev | oc | remanha | puesta | 1484 | 51 | 1204 ± 170 (n=200) | 0.010 | a→e d→m k→n o→a r→r | 367× ro→ra, 339× ra→re, 291× rad→rem, 128× rako→rena, 67× rod→ram, 58× rak→ren |
| verbosa | fwd | vec | prende | puesta | 1480 | 25 | 1158 ± 196 (n=200) | 0.010 | a→n d→∅ o→re ok→p r→de | 367× or→rede, 339× ar→nde, 291× dar→nde, 160× o→re, 144× r→de, 67× dor→rede |
| verbosa | rev | pcd | tantost | puesta | 1475 | 24 | 979 ± 244 (n=200) | 0.010 | a→an d→t ko→t o→os r→t | 367× ro→tos, 339× ra→tan, 291× rad→tant, 160× o→os, 128× rako→tant, 67× rod→tost |
| abreviada | rev | ca | armada | quitada | 1475 | 42 | 1079 ± 168 (n=200) | 0.010 | a→r d→m k→∅ o→a r→a | 372× ro→aa, 345× ra→ar, 293× rad→arm, 129× rako→ara, 67× rod→aam, 58× rak→ar |
| abreviada | fwd | ca | aluament | puesta | 1474 | 37 | 1113 ± 119 (n=200) | 0.010 | a→e d→m k→u o→a r→n | 367× or→an, 339× ar→en, 291× dar→men, 128× okar→auen, 67× dor→man, 58× kar→uen |
| abreviada | rev | pcd | uilenie | puesta | 1471 | 38 | 1141 ± 183 (n=200) | 0.010 | a→i d→l k→n o→e r→u | 367× ro→ue, 339× ra→ui, 291× rad→uil, 128× rako→uine, 67× rod→uel, 58× rak→uin |
| verbosa | fwd | la_rit | misit | puesta | 1470 | 32 | 708 ± 325 (n=200) | 0.010 | a→s d→∅ k→mi o→∅ r→it | 367× or→it, 339× ar→sit, 291× dar→sit, 144× r→it, 128× okar→misit, 67× dor→it |
| abreviada | rev | gml | eneme | puesta | 1467 | 52 | 1015 ± 146 (n=200) | 0.010 | a→n d→∅ k→m o→e r→e | 367× ro→ee, 339× ra→en, 291× rad→en, 128× rako→enme, 67× rod→ee, 58× rak→enm |
| abreviada | fwd | gml | eneme | puesta | 1465 | 50 | 1066 ± 118 (n=200) | 0.010 | a→m d→∅ k→n o→e r→e | 367× or→ee, 339× ar→me, 291× dar→me, 128× okar→enme, 67× dor→ee, 58× kar→nme |
| abreviada | fwd | it | tratte | puesta | 1456 | 44 | 1095 ± 105 (n=200) | 0.010 | a→t d→∅ k→a o→t r→e | 367× or→te, 339× ar→te, 291× dar→te, 128× okar→tate, 67× dor→te, 58× kar→ate |
| anagrama | fwd | gmh | iemer | quitada | 1451 | 39 | 969 ± 296 (n=200) | 0.010 | a→i d→m k→∅ o→e r→r | 372× or→er, 345× ar→ir, 293× dar→mir, 129× okar→eir, 67× dor→mer, 58× kar→ir |
| abreviada | rev | cs_old | iestit | puesta | 1450 | 44 | 1018 ± 188 (n=200) | 0.010 | a→e d→∅ k→i o→t r→i | 367× ro→it, 339× ra→ie, 291× rad→ie, 128× rako→ieit, 67× rod→it, 58× rak→iei |
| abreviada | fwd | dum | uerheuen | puesta | 1437 | 42 | 1105 ± 100 (n=200) | 0.010 | a→e d→∅ k→r o→u r→n | 367× or→un, 339× ar→en, 291× dar→en, 128× okar→uren, 67× dor→un, 58× kar→ren |
| abreviada | fwd | enm | dedes | quitada | 1422 | 40 | 1066 ± 99 (n=200) | 0.010 | a→e d→∅ k→e o→d r→s | 372× or→ds, 345× ar→es, 293× dar→es, 129× okar→dees, 67× dor→ds, 58× kar→ees |
| verbosa | fwd | ca | caritat | puesta | 1398 | 12 | 912 ± 245 (n=200) | 0.010 | a→a d→it o→ar ok→c r→t | 367× or→art, 339× ar→at, 291× dar→itat, 160× o→ar, 128× okar→cat, 54× d→it |
| sustitucion | fwd | enm | goon | quitada | 993 | 30 | 400 ± 262 (n=200) | 0.010 | a→o d→o k→g o→∅ r→n | 345× ar→on, 293× dar→oon, 129× okar→gon, 67× dor→on, 58× kar→gon, 21× odar→oon |
| sustitucion | fwd | enm | goon | puesta | 979 | 30 | 413 ± 251 (n=200) | 0.010 | a→o d→o k→g o→∅ r→n | 339× ar→on, 291× dar→oon, 128× okar→gon, 67× dor→on, 58× kar→gon, 20× odar→oon |
| posicional | rev | enm | read | quitada | 582 | 10 | 288 ± 178 (n=200) | 0.010 | a_med→e d_med→a k_med→∅ o_fin→d o_med→∅ r_ini→r | 372× ro→rd, 129× rako→red, 32× roko→rd, 21× rado→read, 14× rao→red, 8× rodo→rad |
| posic_verbosa | rev | enm | schame | quitada | 582 | 10 | 484 ± 112 (n=200) | 0.010 | a_med→ch d_med→am k_med→∅ o_fin→e o_med→∅ r_ini→s | 372× ro→se, 129× rako→sche, 32× roko→se, 21× rado→schame, 14× rao→sche, 8× rodo→same |
| posic_verbosa | rev | oc | mandaria | quitada | 578 | 7 | 438 ± 105 (n=200) | 0.010 | a_med→a d_med→nd k_med→r o_fin→ia o_med→a r_ini→m | 372× ro→mia, 129× rako→maria, 32× roko→maria, 21× rado→mandia, 14× rao→maia, 8× rodo→mandia |
| posicional | rev | it | uerdi | quitada | 572 | 8 | 323 ± 189 (n=200) | 0.010 | a_med→e d_med→r k_med→∅ o_fin→i o_med→d r_ini→u | 372× ro→ui, 129× rako→uei, 32× roko→udi, 21× rado→ueri, 14× rao→uei, 2× roo→udi |
| posicional | fwd | enm | read | puesta | 571 | 10 | 288 ± 179 (n=200) | 0.010 | a_med→a d_med→∅ k_med→e o_ini→r o_med→∅ r_fin→d | 367× or→rd, 128× okar→read, 32× okor→red, 20× odar→rad, 10× oar→rad, 8× odor→rd |
| posic_verbosa | fwd | enm | read | puesta | 571 | 10 | 445 ± 118 (n=200) | 0.010 | a_med→a d_med→e k_med→∅ o_ini→r o_med→∅ r_fin→d | 367× or→rd, 128× okar→rad, 32× okor→rd, 20× odar→read, 10× oar→rad, 8× odor→red |
| posic_verbosa | rev | enm | read | puesta | 571 | 10 | 449 ± 122 (n=200) | 0.010 | a_med→e d_med→∅ k_med→∅ o_fin→d o_med→a r_ini→r | 367× ro→rd, 128× rako→red, 32× roko→rad, 20× rado→red, 10× rao→red, 8× rodo→rad |
| posic_verbosa | rev | oc | mandaria | puesta | 567 | 7 | 433 ± 94 (n=200) | 0.010 | a_med→a d_med→nd k_med→r o_fin→ia o_med→a r_ini→m | 367× ro→mia, 128× rako→maria, 32× roko→maria, 20× rado→mandia, 10× rao→maia, 8× rodo→mandia |
| posicional | rev | it | uerdi | puesta | 561 | 8 | 327 ± 178 (n=200) | 0.010 | a_med→e d_med→r k_med→∅ o_fin→i o_med→d r_ini→u | 367× ro→ui, 128× rako→uei, 32× roko→udi, 20× rado→ueri, 10× rao→uei, 2× roo→udi |
| posic_verbosa | fwd | gl_pt_xv | perteece | puesta | 558 | 7 | 429 ± 70 (n=200) | 0.010 | a_med→ec d_med→e k_med→e o_ini→p o_med→rt r_fin→e | 367× or→pe, 128× okar→peece, 32× okor→perte, 20× odar→peece, 8× odor→perte, 2× odr→pee |
| posic_verbosa | rev | fr | uaillant | quitada | 547 | 4 | 299 ± 183 (n=200) | 0.010 | a_med→ai d_med→ll k_med→n o_fin→t o_med→a r_ini→u | 372× ro→ut, 129× rako→uaint, 32× roko→uant, 14× rao→uait |
| posicional | fwd | la | debeo | puesta | 540 | 6 | 127 ± 159 (n=200) | 0.010 | a_med→e d_med→b k_med→∅ o_ini→d o_med→e r_fin→o | 367× or→do, 128× okar→deo, 32× okor→deo, 10× oar→deo, 2× oor→deo, 1× okr→do |
| posicional | rev | la | debeo | puesta | 540 | 6 | 127 ± 153 (n=200) | 0.010 | a_med→e d_med→b k_med→∅ o_fin→o o_med→e r_ini→d | 367× ro→do, 128× rako→deo, 32× roko→deo, 10× rao→deo, 2× roo→deo, 1× rko→do |
| posic_verbosa | rev | fr | uiennent | quitada | 539 | 6 | 299 ± 183 (n=200) | 0.010 | a_med→i d_med→en k_med→en o_fin→t o_med→n r_ini→u | 372× ro→ut, 129× rako→uient, 21× rado→uient, 14× rao→uit, 2× rdo→uent, 1× rko→uent |
| sustitucion | fwd | la_rit | uiuit | quitada | 1107 | 15 | 349 ± 272 (n=177) | 0.011 | a→i d→∅ k→i o→u r→t | 372× or→ut, 345× ar→it, 293× dar→it, 67× dor→ut, 9× ro→tu, 7× ok→ui |
| sustitucion | fwd | la_rit | uiuit | puesta | 1095 | 15 | 344 ± 268 (n=177) | 0.011 | a→i d→∅ k→i o→u r→t | 367× or→ut, 339× ar→it, 291× dar→it, 67× dor→ut, 9× ro→tu, 7× ok→ui |
| verbosa | rev | dum | sieti | quitada | 1700 | 49 | 1163 ± 405 (n=200) | 0.015 | a→∅ d→et k→i o→∅ r→si | 372× ro→si, 345× ra→si, 293× rad→siet, 144× r→si, 129× rako→sii, 67× rod→siet |
| verbosa | rev | gml | eneme | quitada | 1697 | 47 | 1443 ± 252 (n=200) | 0.015 | a→∅ d→em k→e o→∅ r→en | 372× ro→en, 345× ra→en, 293× rad→enem, 144× r→en, 129× rako→ene, 67× rod→enem |
| verbosa | fwd | gml | weten | puesta | 1678 | 48 | 1401 ± 248 (n=200) | 0.015 | a→∅ d→et k→w o→∅ r→en | 367× or→en, 339× ar→en, 291× dar→eten, 144× r→en, 128× okar→wen, 67× dor→eten |
| verbosa | fwd | gl_pt_xv | aterra | quitada | 1626 | 33 | 1386 ± 157 (n=200) | 0.015 | a→r d→te k→a o→∅ r→ra | 372× or→ra, 345× ar→rra, 293× dar→terra, 144× r→ra, 129× okar→arra, 67× dor→tera |
| verbosa | rev | gmh | meinr | quitada | 1625 | 34 | 1091 ± 372 (n=200) | 0.015 | a→∅ d→in k→r o→∅ r→me | 372× ro→me, 345× ra→me, 293× rad→mein, 144× r→me, 129× rako→mer, 67× rod→mein |
| verbosa | rev | dum | siin | quitada | 1617 | 46 | 1076 ± 363 (n=200) | 0.015 | a→∅ d→i k→n o→∅ r→si | 372× ro→si, 345× ra→si, 293× rad→sii, 144× r→si, 129× rako→sin, 67× rod→sii |
| verbosa | rev | dum | wiilen | quitada | 1610 | 20 | 977 ± 345 (n=200) | 0.015 | a→i d→∅ ko→n o→le r→wi | 372× ro→wile, 345× ra→wii, 293× rad→wii, 161× o→le, 144× r→wi, 129× rako→wiin |
| verbosa | fwd | enm | goon | quitada | 1550 | 30 | 1035 ± 325 (n=200) | 0.015 | a→o d→g k→∅ o→∅ r→on | 372× or→on, 345× ar→oon, 293× dar→goon, 144× r→on, 129× okar→oon, 67× dor→gon |
