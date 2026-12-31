# E128k · ¿okodar = «fin / final / último / cénit / occidente»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| silabica | 616 | 608 | 17 | 30.4 | 0 | 6.1 |
| progresiva | 616 | 22 | 0 | 1.1 | 0 | 0.2 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| silabica | rev | it | ponente | puesta | 1482 | 21 | 1068 ± 277 (n=200) | 0.015 | a→ne d→∅ o→te ok→n r→po | 367× ro→pote, 339× ra→pone, 291× rad→pone, 160× o→te, 144× r→po, 67× rod→pote |
| silabica | fwd | nl_xv | einde | puesta | 1449 | 32 | 1101 ± 251 (n=200) | 0.015 | a→n d→i k→e o→∅ r→de | 367× or→de, 339× ar→nde, 291× dar→inde, 144× r→de, 128× okar→ende, 58× kar→ende |
| silabica | fwd | dum | ende | puesta | 1289 | 21 | 811 ± 321 (n=200) | 0.020 | a→d d→∅ o→n ok→e r→e | 367× or→ne, 339× ar→de, 291× dar→de, 128× okar→ede, 67× dor→ne, 32× okor→ene |
| silabica | rev | ca | ponent | puesta | 1518 | 25 | 1204 ± 215 (n=200) | 0.025 | a→n d→en k→t o→∅ r→po | 367× ro→po, 339× ra→pon, 291× rad→ponen, 144× r→po, 128× rako→pont, 58× rak→pont |
| silabica | rev | it | ponente | quitada | 1494 | 21 | 1099 ± 265 (n=200) | 0.025 | a→ne d→∅ o→te ok→n r→po | 372× ro→pote, 345× ra→pone, 293× rad→pone, 161× o→te, 144× r→po, 67× rod→pote |
| silabica | fwd | gml | ende | puesta | 1348 | 34 | 1021 ± 258 (n=200) | 0.025 | a→d d→∅ o→n ok→e r→e | 367× or→ne, 339× ar→de, 291× dar→de, 128× okar→ede, 67× dor→ne, 32× okor→ene |
| silabica | fwd | dum | ende | quitada | 1303 | 21 | 813 ± 325 (n=200) | 0.025 | a→d d→∅ o→n ok→e r→e | 372× or→ne, 345× ar→de, 293× dar→de, 129× okar→ede, 67× dor→ne, 32× okor→ene |
| silabica | fwd | gml | ende | quitada | 1371 | 34 | 1005 ± 277 (n=200) | 0.030 | a→d d→∅ o→n ok→e r→e | 372× or→ne, 345× ar→de, 293× dar→de, 129× okar→ede, 67× dor→ne, 32× okor→ene |
| silabica | rev | gml | ende | quitada | 1320 | 30 | 1025 ± 247 (n=200) | 0.030 | a→n d→∅ ko→e o→d r→e | 372× ro→ed, 345× ra→en, 293× rad→en, 129× rako→ene, 67× rod→ed, 32× roko→ede |
| silabica | rev | ca | ponent | quitada | 1536 | 25 | 1225 ± 204 (n=200) | 0.035 | a→n d→en k→t o→∅ r→po | 372× ro→po, 345× ra→pon, 293× rad→ponen, 144× r→po, 129× rako→pont, 58× rak→pont |
| silabica | fwd | nl_xv | einde | quitada | 1471 | 32 | 1146 ± 237 (n=200) | 0.035 | a→n d→i k→e o→∅ r→de | 372× or→de, 345× ar→nde, 293× dar→inde, 144× r→de, 129× okar→ende, 58× kar→ende |
| silabica | rev | la | terminus | puesta | 1377 | 13 | 871 ± 286 (n=200) | 0.035 | a→te d→r ko→nus o→mi r→∅ | 367× ro→mi, 339× ra→te, 291× rad→ter, 160× o→mi, 128× rako→tenus, 32× roko→minus |
| silabica | rev | enm | laste | quitada | 1306 | 24 | 910 ± 294 (n=200) | 0.045 | a→s d→t k→e o→∅ r→la | 372× ro→la, 345× ra→las, 293× rad→last, 144× r→la, 67× rod→lat, 21× rado→last |
| silabica | fwd | la | terminus | quitada | 1287 | 15 | 837 ± 262 (n=200) | 0.045 | a→mi d→∅ ko→r o→te r→nus | 372× or→tenus, 345× ar→minus, 293× dar→minus, 161× o→te, 67× dor→tenus, 14× do→te |
| silabica | rev | nl_xv | ende | puesta | 1275 | 24 | 985 ± 256 (n=200) | 0.045 | a→n d→∅ ko→e o→d r→e | 367× ro→ed, 339× ra→en, 291× rad→en, 128× rako→ene, 67× rod→ed, 20× rado→end |
| silabica | fwd | fnhd | zenit | quitada | 1463 | 23 | 1188 ± 246 (n=200) | 0.050 | a→i d→∅ o→en ok→z r→t | 372× or→ent, 345× ar→it, 293× dar→it, 161× o→en, 129× okar→zit, 67× dor→ent |
| silabica | rev | gml | ende | puesta | 1304 | 29 | 1025 ± 238 (n=200) | 0.050 | a→n d→∅ ko→e o→d r→e | 367× ro→ed, 339× ra→en, 291× rad→en, 128× rako→ene, 67× rod→ed, 32× roko→ede |
| silabica | rev | ca | darrer | puesta | 1467 | 14 | 1204 ± 215 (n=200) | 0.055 | a→∅ d→r ko→r o→re r→da | 367× ro→dare, 339× ra→da, 291× rad→dar, 160× o→re, 144× r→da, 128× rako→dar |
| silabica | rev | la | terminus | quitada | 1392 | 13 | 887 ± 281 (n=200) | 0.055 | a→te d→r ko→nus o→mi r→∅ | 372× ro→mi, 345× ra→te, 293× rad→ter, 161× o→mi, 129× rako→tenus, 32× roko→minus |
| silabica | fwd | la | terminus | puesta | 1273 | 15 | 851 ± 264 (n=200) | 0.055 | a→mi d→∅ ko→r o→te r→nus | 367× or→tenus, 339× ar→minus, 291× dar→minus, 160× o→te, 67× dor→tenus, 14× do→te |
| silabica | rev | ca | darrer | quitada | 1487 | 15 | 1225 ± 204 (n=200) | 0.060 | a→∅ d→r ko→r o→re r→da | 372× ro→dare, 345× ra→da, 293× rad→dar, 161× o→re, 144× r→da, 129× rako→dar |
| silabica | rev | vec | ponente | quitada | 1451 | 17 | 1217 ± 185 (n=200) | 0.065 | a→ne d→∅ o→te ok→n r→po | 372× ro→pote, 345× ra→pone, 293× rad→pone, 161× o→te, 144× r→po, 67× rod→pote |
| silabica | rev | nl_xv | ende | quitada | 1294 | 24 | 985 ± 278 (n=200) | 0.065 | a→n d→∅ ko→e o→d r→e | 372× ro→ed, 345× ra→en, 293× rad→en, 129× rako→ene, 67× rod→ed, 21× rado→end |
| silabica | fwd | enm | end | quitada | 514 | 11 | 254 ± 171 (n=200) | 0.065 | ar→d d→n k→e o→∅ | 293× dar→nd, 129× okar→ed, 58× kar→ed, 21× odar→nd, 7× arar→dd, 1× ookar→ed |
| silabica | fwd | enm | end | puesta | 510 | 11 | 253 ± 169 (n=200) | 0.065 | ar→d d→n k→e o→∅ | 291× dar→nd, 128× okar→ed, 58× kar→ed, 20× odar→nd, 7× arar→dd, 1× ookar→ed |
| silabica | fwd | fnhd | zenit | puesta | 1447 | 22 | 1195 ± 224 (n=200) | 0.070 | a→i d→∅ o→en ok→z r→t | 367× or→ent, 339× ar→it, 291× dar→it, 160× o→en, 128× okar→zit, 67× dor→ent |
| silabica | fwd | gml | west | quitada | 1305 | 23 | 1005 ± 277 (n=200) | 0.070 | a→s d→∅ o→e ok→w r→t | 372× or→et, 345× ar→st, 293× dar→st, 129× okar→wst, 67× dor→et, 32× okor→wet |
| silabica | fwd | oc | derrier | quitada | 1528 | 17 | 1393 ± 136 (n=200) | 0.080 | a→er d→ri o→er ok→d r→∅ | 372× or→er, 345× ar→er, 293× dar→rier, 161× o→er, 129× okar→der, 67× dor→rier |
| silabica | rev | enm | laste | puesta | 1287 | 24 | 917 ± 279 (n=200) | 0.080 | a→s d→t k→e o→∅ r→la | 367× ro→la, 339× ra→las, 291× rad→last, 144× r→la, 67× rod→lat, 20× rado→last |
| silabica | rev | enm | fynal | quitada | 1282 | 12 | 910 ± 294 (n=200) | 0.080 | a→y d→∅ o→al ok→n r→f | 372× ro→fal, 345× ra→fy, 293× rad→fy, 161× o→al, 67× rod→fal, 16× rar→fyf |
| silabica | rev | gmh | ende | quitada | 1098 | 11 | 617 ± 292 (n=200) | 0.080 | a→n d→∅ o→e ok→d r→e | 372× ro→ee, 345× ra→en, 293× rad→en, 67× rod→ee, 9× or→ee, 4× oko→de |
| silabica | rev | vec | ponente | puesta | 1439 | 17 | 1212 ± 188 (n=200) | 0.085 | a→ne d→∅ o→te ok→n r→po | 367× ro→pote, 339× ra→pone, 291× rad→pone, 160× o→te, 144× r→po, 67× rod→pote |
| silabica | rev | nl_xv | laetste | puesta | 1418 | 16 | 1107 ± 269 (n=200) | 0.085 | a→a d→∅ ko→ste o→et r→l | 367× ro→let, 339× ra→la, 291× rad→la, 160× o→et, 128× rako→laste, 67× rod→let |
| silabica | fwd | enm | west | quitada | 1153 | 19 | 784 ± 292 (n=200) | 0.085 | a→s d→∅ o→e ok→w r→t | 372× or→et, 345× ar→st, 293× dar→st, 67× dor→et, 21× odar→est, 14× oar→est |
| silabica | rev | dum | einde | puesta | 1312 | 15 | 908 ± 328 (n=200) | 0.090 | a→i d→∅ o→de ok→n r→e | 367× ro→ede, 339× ra→ei, 291× rad→ei, 160× o→de, 67× rod→ede, 32× roko→ende |
| silabica | rev | dum | einde | quitada | 1324 | 15 | 966 ± 313 (n=200) | 0.095 | a→i d→∅ o→de ok→n r→e | 372× ro→ede, 345× ra→ei, 293× rad→ei, 161× o→de, 67× rod→ede, 32× roko→ende |
| silabica | fwd | gml | west | puesta | 1287 | 23 | 1021 ± 258 (n=200) | 0.095 | a→s d→∅ o→e ok→w r→t | 367× or→et, 339× ar→st, 291× dar→st, 128× okar→wst, 67× dor→et, 32× okor→wet |
| silabica | rev | enm | fynal | puesta | 1268 | 12 | 917 ± 279 (n=200) | 0.095 | a→y d→∅ o→al ok→n r→f | 367× ro→fal, 339× ra→fy, 291× rad→fy, 160× o→al, 67× rod→fal, 16× rar→fyf |
| silabica | fwd | oc | derrier | puesta | 1513 | 17 | 1384 ± 126 (n=200) | 0.100 | a→er d→ri o→er ok→d r→∅ | 367× or→er, 339× ar→er, 291× dar→rier, 160× o→er, 128× okar→der, 67× dor→rier |
| silabica | rev | nl_xv | laetste | quitada | 1438 | 16 | 1119 ± 274 (n=200) | 0.100 | a→a d→∅ ko→ste o→et r→l | 372× ro→let, 345× ra→la, 293× rad→la, 161× o→et, 129× rako→laste, 67× rod→let |
| silabica | fwd | it | estremo | puesta | 1312 | 20 | 1059 ± 254 (n=200) | 0.100 | a→m d→∅ o→re ok→est r→o | 367× or→reo, 339× ar→mo, 291× dar→mo, 160× o→re, 67× dor→reo, 20× odar→remo |
| silabica | fwd | enm | west | puesta | 1134 | 19 | 767 ± 296 (n=200) | 0.104 | a→s d→∅ o→e ok→w r→t | 367× or→et, 339× ar→st, 291× dar→st, 67× dor→et, 20× odar→est, 10× oar→est |
| silabica | rev | gmh | ende | puesta | 1085 | 11 | 642 ± 286 (n=200) | 0.104 | a→n d→∅ o→e ok→d r→e | 367× ro→ee, 339× ra→en, 291× rad→en, 67× rod→ee, 9× or→ee, 4× oko→de |
| silabica | fwd | enm | terme | puesta | 1288 | 16 | 940 ± 294 (n=200) | 0.109 | a→m d→∅ o→er ok→t r→e | 367× or→ere, 339× ar→me, 291× dar→me, 160× o→er, 67× dor→ere, 32× okor→tere |
| silabica | fwd | cs_old | skonanie | quitada | 1279 | 15 | 910 ± 277 (n=200) | 0.114 | a→ie d→n o→na ok→sko r→∅ | 372× or→na, 345× ar→ie, 293× dar→nie, 161× o→na, 32× okor→skona, 16× rar→ie |
| silabica | fwd | cs_old | skonanie | puesta | 1265 | 15 | 903 ± 267 (n=200) | 0.114 | a→ie d→n o→na ok→sko r→∅ | 367× or→na, 339× ar→ie, 291× dar→nie, 160× o→na, 32× okor→skona, 16× rar→ie |
| silabica | fwd | osp_xv | postrimero | puesta | 1100 | 10 | 877 ± 220 (n=200) | 0.114 | a→rim d→∅ ko→ost o→p r→ero | 367× or→pero, 339× ar→rimero, 291× dar→rimero, 67× dor→pero, 20× odar→primero, 10× oar→primero |
| silabica | fwd | it | estremo | quitada | 1331 | 20 | 1107 ± 243 (n=200) | 0.119 | a→m d→∅ o→re ok→est r→o | 372× or→reo, 345× ar→mo, 293× dar→mo, 161× o→re, 67× dor→reo, 21× odar→remo |
| silabica | fwd | enm | terme | quitada | 1302 | 16 | 954 ± 288 (n=200) | 0.124 | a→m d→∅ o→er ok→t r→e | 372× or→ere, 345× ar→me, 293× dar→me, 161× o→er, 67× dor→ere, 32× okor→tere |
| silabica | fwd | it | fino | puesta | 1139 | 13 | 877 ± 284 (n=200) | 0.124 | a→n d→∅ ko→i o→f r→o | 367× or→fo, 339× ar→no, 291× dar→no, 67× dor→fo, 32× okor→fio, 26× kor→io |
| silabica | fwd | enm | last | quitada | 1135 | 17 | 784 ± 292 (n=200) | 0.124 | a→s d→∅ o→a ok→l r→t | 372× or→at, 345× ar→st, 293× dar→st, 67× dor→at, 32× okor→lat, 7× aror→stat |
| silabica | fwd | osp_xv | postrimero | quitada | 1118 | 10 | 900 ± 221 (n=200) | 0.124 | a→rim d→∅ ko→ost o→p r→ero | 372× or→pero, 345× ar→rimero, 293× dar→rimero, 67× dor→pero, 21× odar→primero, 14× oar→primero |
| silabica | fwd | gmh | ende | quitada | 1098 | 11 | 630 ± 312 (n=200) | 0.124 | a→d d→∅ ko→n o→e r→e | 372× or→ee, 345× ar→de, 293× dar→de, 67× dor→ee, 9× ro→ee, 4× oko→en |
| silabica | fwd | gmh | ende | puesta | 1085 | 11 | 630 ± 306 (n=200) | 0.124 | a→d d→∅ ko→n o→e r→e | 367× or→ee, 339× ar→de, 291× dar→de, 67× dor→ee, 9× ro→ee, 4× oko→en |
| silabica | fwd | la | consummatum | puesta | 958 | 12 | 669 ± 254 (n=200) | 0.124 | a→tum d→ma o→sum ok→con r→∅ | 367× or→sum, 339× ar→tum, 160× o→sum, 32× okor→consum, 16× rar→tum, 15× ror→sum |
| silabica | rev | gml | lateste | quitada | 1478 | 12 | 1264 ± 222 (n=200) | 0.134 | a→t d→e ko→e o→st r→la | 372× ro→last, 345× ra→lat, 293× rad→late, 161× o→st, 144× r→la, 129× rako→late |
| silabica | rev | gml | lateste | puesta | 1461 | 11 | 1258 ± 216 (n=200) | 0.134 | a→t d→e ko→e o→st r→la | 367× ro→last, 339× ra→lat, 291× rad→late, 160× o→st, 144× r→la, 128× rako→late |
| silabica | fwd | enm | last | puesta | 1121 | 17 | 767 ± 296 (n=200) | 0.144 | a→s d→∅ o→a ok→l r→t | 367× or→at, 339× ar→st, 291× dar→st, 67× dor→at, 32× okor→lat, 6× aror→stat |
| silabica | fwd | ca | zenit | puesta | 1295 | 19 | 1171 ± 174 (n=200) | 0.149 | a→i d→∅ o→en ok→z r→t | 367× or→ent, 339× ar→it, 291× dar→it, 160× o→en, 67× dor→ent, 16× rar→tit |
| silabica | fwd | la | consummatum | quitada | 970 | 12 | 702 ± 263 (n=200) | 0.149 | a→tum d→ma o→sum ok→con r→∅ | 372× or→sum, 345× ar→tum, 161× o→sum, 32× okor→consum, 16× rar→tum, 15× ror→sum |
| silabica | fwd | ca | zenit | quitada | 1310 | 19 | 1177 ± 193 (n=200) | 0.154 | a→i d→∅ o→en ok→z r→t | 372× or→ent, 345× ar→it, 293× dar→it, 161× o→en, 67× dor→ent, 16× rar→tit |
| silabica | fwd | cs_old | posledni | puesta | 1224 | 13 | 903 ± 267 (n=200) | 0.154 | a→ni d→d ko→sle o→po r→∅ | 367× or→po, 339× ar→ni, 291× dar→dni, 160× o→po, 16× rar→ni, 15× ror→po |
| silabica | fwd | dum | laetste | puesta | 1430 | 16 | 1186 ± 251 (n=200) | 0.159 | a→t d→∅ o→ets ok→la r→e | 367× or→etse, 339× ar→te, 291× dar→te, 160× o→ets, 128× okar→late, 67× dor→etse |
| silabica | fwd | nl_xv | ende | puesta | 1193 | 27 | 937 ± 289 (n=200) | 0.164 | a→d d→∅ o→n ok→e r→e | 367× or→ne, 339× ar→de, 291× dar→de, 67× dor→ne, 32× okor→ene, 20× odar→nde |
| silabica | fwd | nl_xv | ende | quitada | 1213 | 27 | 944 ± 299 (n=200) | 0.169 | a→d d→∅ o→n ok→e r→e | 372× or→ne, 345× ar→de, 293× dar→de, 67× dor→ne, 32× okor→ene, 21× odar→nde |
| silabica | fwd | it | fino | quitada | 1150 | 13 | 905 ± 295 (n=200) | 0.169 | a→n d→∅ ko→i o→f r→o | 372× or→fo, 345× ar→no, 293× dar→no, 67× dor→fo, 32× okor→fio, 24× kor→io |
| silabica | fwd | cs_old | posledni | quitada | 1238 | 13 | 910 ± 277 (n=200) | 0.174 | a→ni d→d ko→sle o→po r→∅ | 372× or→po, 345× ar→ni, 293× dar→dni, 161× o→po, 16× rar→ni, 15× ror→po |
| silabica | fwd | dum | laetste | quitada | 1445 | 16 | 1195 ± 262 (n=200) | 0.179 | a→t d→∅ o→ets ok→la r→e | 372× or→etse, 345× ar→te, 293× dar→te, 161× o→ets, 129× okar→late, 67× dor→etse |
| silabica | fwd | fnhd | letst | quitada | 1352 | 23 | 1188 ± 246 (n=200) | 0.179 | a→s d→∅ ko→t o→le r→t | 372× or→let, 345× ar→st, 293× dar→st, 161× o→le, 67× dor→let, 24× kor→tt |
| silabica | fwd | pcd | terme | puesta | 1328 | 20 | 1189 ± 220 (n=200) | 0.184 | a→m d→∅ ko→r o→te r→e | 367× or→tee, 339× ar→me, 291× dar→me, 160× o→te, 67× dor→tee, 32× okor→tere |
| silabica | fwd | it | ponente | quitada | 1307 | 16 | 1107 ± 243 (n=200) | 0.184 | a→t d→∅ ko→en o→pon r→e | 372× or→pone, 345× ar→te, 293× dar→te, 161× o→pon, 67× dor→pone, 21× odar→ponte |
| silabica | rev | fr | derrain | puesta | 1341 | 11 | 1143 ± 235 (n=200) | 0.189 | a→de d→r ko→n o→rai r→∅ | 367× ro→rai, 339× ra→de, 291× rad→der, 160× o→rai, 128× rako→den, 16× rar→de |
| silabica | rev | osp_med | postrero | puesta | 1267 | 13 | 1018 ± 261 (n=200) | 0.189 | a→os d→∅ o→ero ok→tr r→p | 367× ro→pero, 339× ra→pos, 291× rad→pos, 160× o→ero, 67× rod→pero, 14× od→ero |
| silabica | fwd | pcd | fin | quitada | 521 | 15 | 402 ± 139 (n=200) | 0.194 | ar→n d→i k→f o→∅ | 293× dar→in, 129× okar→fn, 58× kar→fn, 21× odar→in, 7× arar→nn, 2× okod→fi |
| progresiva | rev | la | summum | puesta | 419 | 2 | 239 ± 237 (n=200) | 0.194 | #K→12 a→h d→m k→u o→z r→s | 291× rad→sum, 128× rako→suum |
| silabica | rev | osp_med | postrero | quitada | 1281 | 13 | 1017 ± 264 (n=200) | 0.199 | a→os d→∅ o→ero ok→tr r→p | 372× ro→pero, 345× ra→pos, 293× rad→pos, 161× o→ero, 67× rod→pero, 14× od→ero |
| silabica | fwd | osp_xv | poniente | puesta | 1252 | 11 | 975 ± 254 (n=200) | 0.199 | a→t d→∅ ko→ien o→pon r→e | 367× or→pone, 339× ar→te, 291× dar→te, 160× o→pon, 67× dor→pone, 14× do→pon |
| silabica | fwd | enm | laste | puesta | 1252 | 17 | 940 ± 294 (n=200) | 0.199 | a→t d→∅ o→s ok→la r→e | 367× or→se, 339× ar→te, 291× dar→te, 128× okar→late, 67× dor→se, 16× rar→ete |
| silabica | rev | dum | laetste | puesta | 1294 | 15 | 937 ± 305 (n=200) | 0.204 | a→et d→∅ o→te ok→s r→la | 367× ro→late, 339× ra→laet, 291× rad→laet, 160× o→te, 67× rod→late, 26× rok→las |
| silabica | fwd | la_rit | explicit | puesta | 942 | 9 | 721 ± 250 (n=200) | 0.204 | a→it d→ic ko→pl o→ex r→∅ | 367× or→ex, 339× ar→it, 160× o→ex, 26× kor→pl, 16× rar→it, 15× ror→ex |
