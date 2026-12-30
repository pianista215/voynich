# E128k · ¿okodar = «fin / final / último / cénit / occidente»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| sustitucion | 616 | 168 | 10 | 8.4 | 1 | 1.7 |
| verbosa | 616 | 480 | 16 | 24.0 | 4 | 4.8 |
| posicional | 616 | 324 | 0 | 16.2 | 0 | 3.2 |
| posic_verbosa | 616 | 556 | 4 | 27.8 | 4 | 5.6 |
| abreviada | 616 | 548 | 27 | 27.4 | 0 | 5.5 |
| anagrama | 308 | 122 | 6 | 6.1 | 0 | 1.2 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| posic_verbosa | rev | it | ponente | quitada | 580 | 8 | 456 ± 120 (n=200) | 0.005 | a_med→on d_med→∅ k_med→t o_fin→e o_med→en r_ini→p | 372× ro→pe, 129× rako→ponte, 32× roko→pente, 21× rado→pone, 14× rao→pone, 8× rodo→pene |
| posic_verbosa | rev | it | ponente | puesta | 569 | 8 | 454 ± 106 (n=200) | 0.005 | a_med→on d_med→∅ k_med→t o_fin→e o_med→en r_ini→p | 367× ro→pe, 128× rako→ponte, 32× roko→pente, 20× rado→pone, 10× rao→pone, 8× rodo→pene |
| verbosa | rev | nl_xv | ende | quitada | 1616 | 46 | 1193 ± 297 (n=200) | 0.010 | a→∅ d→d k→e o→∅ r→en | 372× ro→en, 345× ra→en, 293× rad→end, 144× r→en, 129× rako→ene, 67× rod→end |
| verbosa | rev | nl_xv | ende | puesta | 1594 | 45 | 1187 ± 287 (n=200) | 0.010 | a→∅ d→d k→e o→∅ r→en | 367× ro→en, 339× ra→en, 291× rad→end, 144× r→en, 128× rako→ene, 67× rod→end |
| verbosa | rev | gml | lateste | quitada | 1514 | 26 | 946 ± 242 (n=200) | 0.010 | a→∅ d→∅ k→s o→te r→la | 372× ro→late, 345× ra→la, 293× rad→la, 161× o→te, 144× r→la, 67× rod→late |
| verbosa | rev | gml | lateste | puesta | 1494 | 25 | 933 ± 240 (n=200) | 0.010 | a→∅ d→∅ k→s o→te r→la | 367× ro→late, 339× ra→la, 291× rad→la, 160× o→te, 144× r→la, 67× rod→late |
| sustitucion | fwd | gml | ende | quitada | 1085 | 41 | 602 ± 272 (n=200) | 0.010 | a→d d→n k→e o→∅ r→e | 345× ar→de, 293× dar→nde, 129× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| posic_verbosa | fwd | it | ponente | quitada | 579 | 8 | 475 ± 104 (n=200) | 0.010 | a_med→te d_med→n k_med→n o_ini→po o_med→e r_fin→∅ | 372× or→po, 129× okar→ponte, 32× okor→pone, 21× odar→ponte, 14× oar→pote, 8× odor→pone |
| posic_verbosa | fwd | it | ponente | puesta | 568 | 8 | 445 ± 129 (n=200) | 0.010 | a_med→te d_med→n k_med→n o_ini→po o_med→e r_fin→∅ | 367× or→po, 128× okar→ponte, 32× okor→pone, 20× odar→ponte, 10× oar→pote, 8× odor→pone |
| verbosa | rev | ca | ponent | quitada | 1536 | 25 | 1165 ± 234 (n=200) | 0.015 | a→n d→en k→t o→∅ r→po | 372× ro→po, 345× ra→pon, 293× rad→ponen, 144× r→po, 129× rako→pont, 58× rak→pont |
| abreviada | fwd | gl_pt_xv | derradeira | quitada | 1507 | 46 | 1185 ± 155 (n=200) | 0.015 | a→r d→e k→e o→d r→a | 372× or→da, 345× ar→ra, 293× dar→era, 129× okar→dera, 67× dor→eda, 58× kar→era |
| abreviada | fwd | gl_pt_xv | derradeira | puesta | 1486 | 45 | 1177 ± 158 (n=200) | 0.015 | a→r d→e k→e o→d r→a | 367× or→da, 339× ar→ra, 291× dar→era, 128× okar→dera, 67× dor→eda, 58× kar→era |
| verbosa | rev | it | ponente | puesta | 1384 | 13 | 768 ± 282 (n=200) | 0.015 | a→n d→e o→te ok→n r→po | 367× ro→pote, 339× ra→pon, 291× rad→pone, 160× o→te, 144× r→po, 32× roko→ponte |
| abreviada | fwd | enm | ende | quitada | 1100 | 49 | 912 ± 240 (n=200) | 0.015 | a→d d→n k→e o→∅ r→e | 345× ar→de, 293× dar→nde, 129× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| verbosa | fwd | gml | ende | quitada | 1622 | 50 | 1212 ± 297 (n=200) | 0.020 | a→∅ d→n k→e o→∅ r→de | 372× or→de, 345× ar→de, 293× dar→nde, 144× r→de, 129× okar→ede, 67× dor→nde |
| verbosa | rev | ca | ponent | puesta | 1518 | 25 | 1148 ± 235 (n=200) | 0.020 | a→n d→en k→t o→∅ r→po | 367× ro→po, 339× ra→pon, 291× rad→ponen, 144× r→po, 128× rako→pont, 58× rak→pont |
| verbosa | rev | it | ponente | quitada | 1400 | 13 | 771 ± 295 (n=200) | 0.020 | a→n d→e o→te ok→n r→po | 372× ro→pote, 345× ra→pon, 293× rad→pone, 161× o→te, 144× r→po, 32× roko→ponte |
| sustitucion | rev | nl_xv | ende | quitada | 1080 | 39 | 580 ± 270 (n=200) | 0.020 | a→n d→d k→e o→∅ r→e | 345× ra→en, 293× rad→end, 129× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| sustitucion | rev | nl_xv | ende | puesta | 1065 | 39 | 597 ± 273 (n=200) | 0.020 | a→n d→d k→e o→∅ r→e | 339× ra→en, 291× rad→end, 128× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| anagrama | fwd | enm | end | quitada | 1040 | 46 | 918 ± 164 (n=200) | 0.020 | a→e d→n k→∅ o→∅ r→d | 345× ar→ed, 293× dar→ned, 129× okar→ed, 67× dor→nd, 58× kar→ed, 21× odar→ned |
| verbosa | fwd | gml | ende | puesta | 1600 | 49 | 1196 ± 281 (n=200) | 0.025 | a→∅ d→n k→e o→∅ r→de | 367× or→de, 339× ar→de, 291× dar→nde, 144× r→de, 128× okar→ede, 67× dor→nde |
| abreviada | rev | fr | derrenier | puesta | 1486 | 45 | 1267 ± 207 (n=200) | 0.025 | a→e d→r k→i o→e r→d | 367× ro→de, 339× ra→de, 291× rad→der, 128× rako→deie, 67× rod→der, 58× rak→dei |
| abreviada | rev | fnhd | letzt | puesta | 1402 | 37 | 1053 ± 114 (n=200) | 0.025 | a→e d→∅ k→z o→t r→l | 367× ro→lt, 339× ra→le, 291× rad→le, 128× rako→lezt, 67× rod→lt, 58× rak→lez |
| abreviada | fwd | enm | ende | puesta | 1085 | 49 | 910 ± 230 (n=200) | 0.025 | a→d d→n k→e o→∅ r→e | 339× ar→de, 291× dar→nde, 128× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| abreviada | rev | gl_pt_xv | derradeira | quitada | 1512 | 47 | 1378 ± 143 (n=200) | 0.030 | a→e d→r k→r o→a r→d | 372× ro→da, 345× ra→de, 293× rad→der, 129× rako→dera, 67× rod→dar, 58× rak→der |
| abreviada | rev | gl_pt_xv | derradeira | puesta | 1491 | 46 | 1347 ± 151 (n=200) | 0.030 | a→e d→r k→r o→a r→d | 367× ro→da, 339× ra→de, 291× rad→der, 128× rako→dera, 67× rod→dar, 58× rak→der |
| abreviada | rev | fnhd | letst | puesta | 1378 | 38 | 1053 ± 114 (n=200) | 0.030 | a→e d→∅ k→s o→t r→l | 367× ro→lt, 339× ra→le, 291× rad→le, 128× rako→lest, 67× rod→lt, 58× rak→les |
| sustitucion | rev | oc | ponen | puesta | 1321 | 25 | 937 ± 183 (n=200) | 0.030 | a→o d→∅ k→e o→n r→p | 367× ro→pn, 339× ra→po, 291× rad→po, 128× rako→poen, 67× rod→pn, 58× rak→poe |
| abreviada | rev | enm | ende | puesta | 1076 | 46 | 930 ± 165 (n=200) | 0.030 | a→n d→d k→e o→∅ r→e | 339× ra→en, 291× rad→end, 128× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| anagrama | fwd | enm | end | puesta | 1021 | 44 | 896 ± 171 (n=200) | 0.030 | a→e d→n k→∅ o→∅ r→d | 339× ar→ed, 291× dar→ned, 128× okar→ed, 67× dor→nd, 58× kar→ed, 20× odar→ned |
| verbosa | fwd | dum | einde | quitada | 1693 | 45 | 1282 ± 361 (n=200) | 0.035 | a→∅ d→in k→e o→∅ r→de | 372× or→de, 345× ar→de, 293× dar→inde, 144× r→de, 129× okar→ede, 67× dor→inde |
| verbosa | rev | enm | last | quitada | 1548 | 36 | 1068 ± 308 (n=200) | 0.035 | a→s d→∅ k→t o→∅ r→la | 372× ro→la, 345× ra→las, 293× rad→las, 144× r→la, 129× rako→last, 67× rod→la |
| abreviada | fwd | la | extremus | quitada | 1494 | 43 | 1141 ± 135 (n=200) | 0.035 | a→u d→m k→t o→e r→s | 372× or→es, 345× ar→us, 293× dar→mus, 129× okar→etus, 67× dor→mes, 58× kar→tus |
| sustitucion | rev | oc | ponen | quitada | 1339 | 25 | 906 ± 206 (n=200) | 0.035 | a→o d→∅ k→e o→n r→p | 372× ro→pn, 345× ra→po, 293× rad→po, 129× rako→poen, 67× rod→pn, 58× rak→poe |
| abreviada | fwd | it | fino | puesta | 1081 | 44 | 937 ± 192 (n=200) | 0.035 | a→n d→i k→f o→∅ r→o | 339× ar→no, 291× dar→ino, 128× okar→fno, 67× dor→io, 58× kar→fno, 32× okor→fo |
| sustitucion | rev | enm | last | quitada | 908 | 22 | 458 ± 256 (n=200) | 0.035 | a→a d→s k→t o→∅ r→l | 345× ra→la, 293× rad→las, 129× rako→lat, 58× rak→lat, 21× rado→las, 15× ror→ll |
| sustitucion | rev | enm | last | puesta | 892 | 22 | 440 ± 256 (n=200) | 0.035 | a→a d→s k→t o→∅ r→l | 339× ra→la, 291× rad→las, 128× rako→lat, 58× rak→lat, 20× rado→las, 15× ror→ll |
| verbosa | fwd | dum | einde | puesta | 1671 | 44 | 1297 ± 333 (n=200) | 0.040 | a→∅ d→in k→e o→∅ r→de | 367× or→de, 339× ar→de, 291× dar→inde, 144× r→de, 128× okar→ede, 67× dor→inde |
| abreviada | fwd | gl_pt_xv | derradeiro | quitada | 1495 | 41 | 1185 ± 155 (n=200) | 0.040 | a→r d→e k→e o→d r→o | 372× or→do, 345× ar→ro, 293× dar→ero, 129× okar→dero, 67× dor→edo, 58× kar→ero |
| verbosa | fwd | enm | west | quitada | 1493 | 35 | 1035 ± 325 (n=200) | 0.040 | a→e d→∅ k→w o→∅ r→st | 372× or→st, 345× ar→est, 293× dar→est, 144× r→st, 129× okar→west, 67× dor→st |
| abreviada | rev | vec | ponente | quitada | 1430 | 29 | 1095 ± 196 (n=200) | 0.040 | a→o d→n k→t o→e r→p | 372× ro→pe, 345× ra→po, 293× rad→pon, 129× rako→pote, 67× rod→pen, 58× rak→pot |
| anagrama | fwd | enm | ende | puesta | 1361 | 33 | 875 ± 227 (n=200) | 0.040 | a→n d→∅ k→∅ o→e r→d | 367× or→ed, 339× ar→nd, 291× dar→nd, 128× okar→end, 67× dor→ed, 58× kar→nd |
| abreviada | fwd | gmh | lest | quitada | 1084 | 40 | 805 ± 264 (n=200) | 0.040 | a→s d→e k→l o→∅ r→t | 345× ar→st, 293× dar→est, 129× okar→lst, 67× dor→et, 58× kar→lst, 32× okor→lt |
| abreviada | fwd | gmh | west | quitada | 1083 | 39 | 805 ± 264 (n=200) | 0.040 | a→s d→e k→w o→∅ r→t | 345× ar→st, 293× dar→est, 129× okar→wst, 67× dor→et, 58× kar→wst, 32× okor→wt |
| abreviada | fwd | la | extremus | puesta | 1474 | 43 | 1134 ± 141 (n=200) | 0.045 | a→u d→m k→t o→e r→s | 367× or→es, 339× ar→us, 291× dar→mus, 128× okar→etus, 67× dor→mes, 58× kar→tus |
| anagrama | fwd | gml | ende | quitada | 1464 | 53 | 1091 ± 220 (n=200) | 0.045 | a→d d→∅ k→∅ o→e r→n | 372× or→en, 345× ar→dn, 293× dar→dn, 129× okar→edn, 67× dor→en, 58× kar→dn |
| anagrama | fwd | gml | ende | puesta | 1441 | 51 | 1073 ± 199 (n=200) | 0.045 | a→d d→∅ k→∅ o→e r→n | 367× or→en, 339× ar→dn, 291× dar→dn, 128× okar→edn, 67× dor→en, 58× kar→dn |
| abreviada | rev | fnhd | letzt | quitada | 1420 | 38 | 1083 ± 123 (n=200) | 0.045 | a→e d→∅ k→z o→t r→l | 372× ro→lt, 345× ra→le, 293× rad→le, 129× rako→lezt, 67× rod→lt, 58× rak→lez |
| abreviada | rev | oc | ponen | quitada | 1414 | 31 | 1098 ± 81 (n=200) | 0.045 | a→o d→∅ k→e o→n r→p | 372× ro→pn, 345× ra→po, 293× rad→po, 129× rako→poen, 67× rod→pn, 58× rak→poe |
| abreviada | fwd | gml | ende | quitada | 1102 | 51 | 962 ± 186 (n=200) | 0.045 | a→d d→n k→e o→∅ r→e | 345× ar→de, 293× dar→nde, 129× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| abreviada | rev | gml | ende | quitada | 1095 | 45 | 952 ± 151 (n=200) | 0.045 | a→n d→d k→e o→∅ r→e | 345× ra→en, 293× rad→end, 129× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| abreviada | rev | gml | ende | puesta | 1079 | 44 | 938 ± 150 (n=200) | 0.045 | a→n d→d k→e o→∅ r→e | 339× ra→en, 291× rad→end, 128× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| abreviada | rev | nl_xv | ende | puesta | 1071 | 44 | 959 ± 138 (n=200) | 0.045 | a→n d→d k→e o→∅ r→e | 339× ra→en, 291× rad→end, 128× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| verbosa | rev | enm | last | puesta | 1530 | 36 | 1012 ± 332 (n=200) | 0.050 | a→s d→∅ k→t o→∅ r→la | 367× ro→la, 339× ra→las, 291× rad→las, 144× r→la, 128× rako→last, 67× rod→la |
| verbosa | rev | ca | darrer | quitada | 1487 | 15 | 1165 ± 234 (n=200) | 0.050 | a→∅ d→r ko→r o→re r→da | 372× ro→dare, 345× ra→da, 293× rad→dar, 161× o→re, 144× r→da, 129× rako→dar |
| abreviada | fwd | gl_pt_xv | derradeiro | puesta | 1477 | 41 | 1177 ± 158 (n=200) | 0.050 | a→r d→e k→e o→d r→o | 367× or→do, 339× ar→ro, 291× dar→ero, 128× okar→dero, 67× dor→edo, 58× kar→ero |
| anagrama | fwd | enm | ende | quitada | 1380 | 33 | 927 ± 237 (n=200) | 0.050 | a→n d→∅ k→∅ o→e r→d | 372× or→ed, 345× ar→nd, 293× dar→nd, 129× okar→end, 67× dor→ed, 58× kar→nd |
| sustitucion | rev | fnhd | letst | puesta | 1243 | 16 | 721 ± 291 (n=200) | 0.050 | a→e d→∅ k→s o→t r→l | 367× ro→lt, 339× ra→le, 291× rad→le, 128× rako→lest, 67× rod→lt, 20× rado→let |
| abreviada | fwd | it | fino | quitada | 1098 | 46 | 985 ± 175 (n=200) | 0.050 | a→n d→i k→f o→∅ r→o | 345× ar→no, 293× dar→ino, 129× okar→fno, 67× dor→io, 58× kar→fno, 32× okor→fo |
| abreviada | rev | nl_xv | ende | quitada | 1087 | 45 | 979 ± 134 (n=200) | 0.050 | a→n d→d k→e o→∅ r→e | 345× ra→en, 293× rad→end, 129× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| sustitucion | fwd | gml | ende | puesta | 1071 | 41 | 618 ± 297 (n=200) | 0.050 | a→d d→n k→e o→∅ r→e | 339× ar→de, 291× dar→nde, 128× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| abreviada | fwd | gmh | lest | puesta | 1068 | 39 | 790 ± 262 (n=200) | 0.050 | a→s d→e k→l o→∅ r→t | 339× ar→st, 291× dar→est, 128× okar→lst, 67× dor→et, 58× kar→lst, 32× okor→lt |
| sustitucion | rev | dum | west | quitada | 935 | 19 | 439 ± 296 (n=200) | 0.050 | a→e d→s k→t o→∅ r→w | 345× ra→we, 293× rad→wes, 129× rako→wet, 58× rak→wet, 32× roko→wt, 24× rok→wt |
| verbosa | rev | enm | laste | puesta | 1598 | 31 | 1139 ± 362 (n=200) | 0.055 | a→s d→te k→∅ o→∅ r→la | 367× ro→la, 339× ra→las, 291× rad→laste, 144× r→la, 128× rako→las, 67× rod→late |
| abreviada | rev | oc | ponen | puesta | 1398 | 31 | 1085 ± 85 (n=200) | 0.055 | a→o d→∅ k→e o→n r→p | 367× ro→pn, 339× ra→po, 291× rad→po, 128× rako→poen, 67× rod→pn, 58× rak→poe |
| abreviada | rev | enm | ende | quitada | 1091 | 46 | 947 ± 170 (n=200) | 0.055 | a→n d→d k→e o→∅ r→e | 345× ra→en, 293× rad→end, 129× rako→ene, 67× rod→ed, 58× rak→ene, 32× roko→ee |
| verbosa | rev | gml | west | puesta | 1533 | 31 | 1237 ± 273 (n=200) | 0.060 | a→s d→t k→∅ o→∅ r→we | 367× ro→we, 339× ra→wes, 291× rad→west, 144× r→we, 128× rako→wes, 67× rod→wet |
| abreviada | rev | la_rit | explicit | quitada | 1256 | 16 | 895 ± 227 (n=200) | 0.060 | a→x d→p k→∅ o→i r→e | 372× ro→ei, 345× ra→ex, 293× rad→exp, 129× rako→exi, 58× rak→ex, 24× rok→ei |
| verbosa | fwd | it | estremo | puesta | 1121 | 9 | 756 ± 233 (n=200) | 0.060 | a→m d→re o→st ok→e r→o | 367× or→sto, 339× ar→mo, 291× dar→remo, 54× d→re, 32× okor→esto, 20× odar→stremo |
| abreviada | fwd | enm | laste | quitada | 1106 | 53 | 1066 ± 99 (n=200) | 0.060 | a→t d→s k→l o→∅ r→e | 345× ar→te, 293× dar→ste, 129× okar→lte, 67× dor→se, 58× kar→lte, 32× okor→le |
| abreviada | fwd | enm | laste | puesta | 1089 | 51 | 1059 ± 98 (n=200) | 0.060 | a→t d→s k→l o→∅ r→e | 339× ar→te, 291× dar→ste, 128× okar→lte, 67× dor→se, 58× kar→lte, 32× okor→le |
| abreviada | fwd | gml | ende | puesta | 1086 | 50 | 936 ± 193 (n=200) | 0.060 | a→d d→n k→e o→∅ r→e | 339× ar→de, 291× dar→nde, 128× okar→ede, 67× dor→ne, 58× kar→ede, 32× okor→ee |
| abreviada | rev | fr | derrenier | quitada | 1506 | 46 | 1276 ± 194 (n=200) | 0.065 | a→e d→r k→i o→e r→d | 372× ro→de, 345× ra→de, 293× rad→der, 129× rako→deie, 67× rod→der, 58× rak→dei |
| verbosa | rev | ca | darrer | puesta | 1467 | 14 | 1148 ± 235 (n=200) | 0.065 | a→∅ d→r ko→r o→re r→da | 367× ro→dare, 339× ra→da, 291× rad→dar, 160× o→re, 144× r→da, 128× rako→dar |
| abreviada | rev | vec | ponente | puesta | 1413 | 28 | 1085 ± 180 (n=200) | 0.065 | a→o d→n k→t o→e r→p | 367× ro→pe, 339× ra→po, 291× rad→pon, 128× rako→pote, 67× rod→pen, 58× rak→pot |
| abreviada | rev | la | summum | puesta | 1398 | 35 | 985 ± 217 (n=200) | 0.065 | a→u d→∅ k→u o→m r→s | 367× ro→sm, 339× ra→su, 291× rad→su, 128× rako→suum, 67× rod→sm, 58× rak→suu |
| sustitucion | rev | fnhd | letzt | puesta | 1121 | 17 | 721 ± 291 (n=200) | 0.065 | a→e d→∅ k→z o→t r→l | 367× ro→lt, 339× ra→le, 291× rad→le, 67× rod→lt, 20× rado→let, 10× rao→let |
| abreviada | rev | fr | terme | quitada | 1106 | 54 | 1041 ± 132 (n=200) | 0.065 | a→e d→r k→e o→∅ r→t | 345× ra→te, 293× rad→ter, 129× rako→tee, 67× rod→tr, 58× rak→tee, 32× roko→te |
| abreviada | fwd | fnhd | west | quitada | 1097 | 45 | 939 ± 195 (n=200) | 0.065 | a→s d→e k→w o→∅ r→t | 345× ar→st, 293× dar→est, 129× okar→wst, 67× dor→et, 58× kar→wst, 32× okor→wt |
| abreviada | fwd | gmh | west | puesta | 1067 | 38 | 790 ± 262 (n=200) | 0.065 | a→s d→e k→w o→∅ r→t | 339× ar→st, 291× dar→est, 128× okar→wst, 67× dor→et, 58× kar→wst, 32× okor→wt |
