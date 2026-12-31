# E128k · ¿okodar = «llave / comienzo / inicio / primero / arranque»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| silabica | 512 | 512 | 10 | 25.6 | 2 | 5.1 |
| progresiva | 512 | 128 | 1 | 6.4 | 0 | 1.3 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| silabica | fwd | osp_xv | llaue | quitada | 1414 | 23 | 861 ± 325 (n=200) | 0.010 | a→a d→l k→l o→∅ r→ue | 372× or→ue, 345× ar→aue, 293× dar→laue, 144× r→ue, 129× okar→laue, 58× kar→laue |
| silabica | fwd | osp_xv | llaue | puesta | 1394 | 23 | 868 ± 300 (n=200) | 0.010 | a→a d→l k→l o→∅ r→ue | 367× or→ue, 339× ar→aue, 291× dar→laue, 144× r→ue, 128× okar→laue, 58× kar→laue |
| silabica | rev | oc | comensamen | quitada | 1593 | 29 | 1277 ± 166 (n=200) | 0.020 | a→co d→men ko→men o→sa r→∅ | 372× ro→sa, 345× ra→co, 293× rad→comen, 161× o→sa, 129× rako→comen, 67× rod→samen |
| silabica | rev | oc | comensamen | puesta | 1573 | 29 | 1283 ± 172 (n=200) | 0.025 | a→co d→men ko→men o→sa r→∅ | 367× ro→sa, 339× ra→co, 291× rad→comen, 160× o→sa, 128× rako→comen, 67× rod→samen |
| silabica | fwd | pcd | premier | quitada | 1546 | 21 | 1320 ± 174 (n=200) | 0.025 | a→er d→mi o→re ok→p r→∅ | 372× or→re, 345× ar→er, 293× dar→mier, 161× o→re, 129× okar→per, 67× dor→mire |
| silabica | fwd | pcd | premier | puesta | 1531 | 21 | 1308 ± 185 (n=200) | 0.035 | a→er d→mi o→re ok→p r→∅ | 367× or→re, 339× ar→er, 291× dar→mier, 160× o→re, 128× okar→per, 67× dor→mire |
| progresiva | rev | la | initia | puesta | 707 | 3 | 239 ± 237 (n=200) | 0.035 | #K→15 a→x d→c k→w o→x r→i | 367× ro→in, 339× ra→in, 1× rd→is |
| silabica | fwd | oc | claus | puesta | 1478 | 30 | 1285 ± 166 (n=200) | 0.040 | a→a d→l k→c o→∅ r→us | 367× or→us, 339× ar→aus, 291× dar→laus, 144× r→us, 128× okar→caus, 67× dor→lus |
| silabica | fwd | osp_xv | llaues | quitada | 1360 | 13 | 949 ± 318 (n=200) | 0.045 | a→es d→u o→la ok→l r→∅ | 372× or→la, 345× ar→es, 293× dar→ues, 161× o→la, 129× okar→les, 16× rar→es |
| silabica | fwd | oc | comensamen | quitada | 1548 | 23 | 1278 ± 183 (n=200) | 0.050 | a→men d→sa o→men ok→co r→∅ | 372× or→men, 345× ar→men, 293× dar→samen, 161× o→men, 129× okar→comen, 67× dor→samen |
| silabica | rev | vec | chiaue | puesta | 1459 | 16 | 1214 ± 168 (n=200) | 0.050 | a→ch d→i ko→e o→au r→∅ | 367× ro→au, 339× ra→ch, 291× rad→chi, 160× o→au, 128× rako→che, 67× rod→aui |
| silabica | fwd | oc | premier | quitada | 1546 | 21 | 1393 ± 136 (n=200) | 0.055 | a→er d→mi o→re ok→p r→∅ | 372× or→re, 345× ar→er, 293× dar→mier, 161× o→re, 129× okar→per, 67× dor→mire |
| silabica | fwd | osp_med | llaues | quitada | 1396 | 16 | 1012 ± 288 (n=200) | 0.055 | a→es d→u o→la ok→l r→∅ | 372× or→la, 345× ar→es, 293× dar→ues, 161× o→la, 129× okar→les, 32× okor→lla |
| silabica | fwd | osp_xv | llaues | puesta | 1345 | 13 | 904 ± 309 (n=200) | 0.055 | a→es d→u o→la ok→l r→∅ | 367× or→la, 339× ar→es, 291× dar→ues, 160× o→la, 128× okar→les, 16× rar→es |
| progresiva | fwd | nl_xv | eerste | quitada | 1031 | 9 | 484 ± 322 (n=200) | 0.055 | #K→6 a→t d→z k→y o→e r→y | 372× or→ee, 345× ar→te, 293× dar→zal, 7× oro→eer, 7× ok→ee, 4× oko→eer |
| progresiva | fwd | nl_xv | eerste | puesta | 1017 | 9 | 476 ± 318 (n=200) | 0.055 | #K→6 a→t d→z k→y o→e r→y | 367× or→ee, 339× ar→te, 291× dar→zal, 7× ok→ee, 6× oro→eer, 4× oko→eer |
| silabica | fwd | oc | premier | puesta | 1531 | 21 | 1384 ± 126 (n=200) | 0.060 | a→er d→mi o→re ok→p r→∅ | 367× or→re, 339× ar→er, 291× dar→mier, 160× o→re, 128× okar→per, 67× dor→mire |
| silabica | rev | vec | chiaue | quitada | 1474 | 16 | 1241 ± 160 (n=200) | 0.060 | a→ch d→i ko→e o→au r→∅ | 372× ro→au, 345× ra→ch, 293× rad→chi, 161× o→au, 129× rako→che, 67× rod→aui |
| silabica | rev | ca | comencar | puesta | 1469 | 21 | 1187 ± 237 (n=200) | 0.060 | a→co d→men ko→r o→ca r→∅ | 367× ro→ca, 339× ra→co, 291× rad→comen, 160× o→ca, 128× rako→cor, 54× d→men |
| progresiva | rev | la | initia | quitada | 718 | 3 | 278 ± 273 (n=200) | 0.060 | #K→15 a→x d→c k→w o→x r→i | 372× ro→in, 345× ra→in, 1× rd→is |
| progresiva | fwd | osp_med | llaues | quitada | 443 | 6 | 138 ± 213 (n=200) | 0.060 | #K→19 a→a d→l k→q o→l r→t | 372× or→lo, 58× kar→qui, 7× oro→loa, 4× oko→lla, 1× ka→qu, 1× dr→lo |
| progresiva | fwd | osp_med | llaues | puesta | 437 | 6 | 142 ± 211 (n=200) | 0.060 | #K→19 a→a d→l k→q o→l r→t | 367× or→lo, 58× kar→qui, 6× oro→loa, 4× oko→lla, 1× ka→qu, 1× dr→lo |
| silabica | rev | oc | comenssa | quitada | 1584 | 40 | 1427 ± 131 (n=200) | 0.065 | a→men d→s k→sa o→∅ r→co | 372× ro→co, 345× ra→comen, 293× rad→comens, 144× r→co, 129× rako→comensa, 67× rod→cos |
| silabica | rev | oc | comensar | quitada | 1584 | 26 | 1427 ± 131 (n=200) | 0.065 | a→co d→men ko→r o→sa r→∅ | 372× ro→sa, 345× ra→co, 293× rad→comen, 161× o→sa, 129× rako→cor, 67× rod→samen |
| silabica | rev | oc | comenssa | puesta | 1568 | 40 | 1410 ± 141 (n=200) | 0.065 | a→men d→s k→sa o→∅ r→co | 367× ro→co, 339× ra→comen, 291× rad→comens, 144× r→co, 128× rako→comensa, 67× rod→cos |
| silabica | fwd | oc | comensamen | puesta | 1533 | 23 | 1249 ± 190 (n=200) | 0.065 | a→men d→sa o→men ok→co r→∅ | 367× or→men, 339× ar→men, 291× dar→samen, 160× o→men, 128× okar→comen, 67× dor→samen |
| silabica | fwd | oc | claus | quitada | 1498 | 30 | 1328 ± 142 (n=200) | 0.065 | a→a d→l k→c o→∅ r→us | 372× or→us, 345× ar→aus, 293× dar→laus, 144× r→us, 129× okar→caus, 67× dor→lus |
| silabica | rev | ca | comencar | quitada | 1488 | 21 | 1224 ± 225 (n=200) | 0.065 | a→co d→men ko→r o→ca r→∅ | 372× ro→ca, 345× ra→co, 293× rad→comen, 161× o→ca, 129× rako→cor, 54× d→men |
| silabica | fwd | ca | clau | puesta | 1208 | 15 | 962 ± 252 (n=200) | 0.065 | a→a d→∅ o→l ok→c r→u | 367× or→lu, 339× ar→au, 291× dar→au, 128× okar→cau, 67× dor→lu, 4× oko→cl |
| silabica | rev | oc | comensar | puesta | 1564 | 26 | 1410 ± 141 (n=200) | 0.070 | a→co d→men ko→r o→sa r→∅ | 367× ro→sa, 339× ra→co, 291× rad→comen, 160× o→sa, 128× rako→cor, 67× rod→samen |
| silabica | fwd | osp_med | llaues | puesta | 1381 | 16 | 1000 ± 285 (n=200) | 0.070 | a→es d→u o→la ok→l r→∅ | 367× or→la, 339× ar→es, 291× dar→ues, 160× o→la, 128× okar→les, 32× okor→lla |
| silabica | fwd | fr | debut | puesta | 1319 | 12 | 1023 ± 275 (n=200) | 0.070 | a→∅ d→b o→e ok→d r→ut | 367× or→eut, 339× ar→ut, 291× dar→but, 144× r→ut, 128× okar→dut, 32× okor→deut |
| silabica | fwd | ca | clau | quitada | 1222 | 15 | 993 ± 250 (n=200) | 0.070 | a→a d→∅ o→l ok→c r→u | 372× or→lu, 345× ar→au, 293× dar→au, 129× okar→cau, 67× dor→lu, 4× oko→cl |
| progresiva | fwd | osp_xv | llaues | quitada | 441 | 5 | 149 ± 217 (n=200) | 0.070 | #K→19 a→a d→l k→q o→l r→t | 372× or→lo, 58× kar→qui, 9× oror→load, 1× ka→qu, 1× dr→lo |
| silabica | rev | it | chiaue | quitada | 1346 | 16 | 1016 ± 267 (n=200) | 0.075 | a→ch d→i o→ue ok→a r→∅ | 372× ro→ue, 345× ra→ch, 293× rad→chi, 161× o→ue, 67× rod→uei, 32× roko→aue |
| silabica | rev | it | chiaui | quitada | 1340 | 21 | 1016 ± 267 (n=200) | 0.075 | a→ch d→i o→ui ok→a r→∅ | 372× ro→ui, 345× ra→ch, 293× rad→chi, 161× o→ui, 67× rod→uii, 16× rar→ch |
| progresiva | rev | la_rit | initia | quitada | 718 | 3 | 273 ± 288 (n=59) | 0.083 | #K→15 a→x d→c k→w o→x r→i | 372× ro→in, 345× ra→in, 1× rd→is |
| progresiva | rev | la_rit | initia | puesta | 707 | 3 | 269 ± 285 (n=59) | 0.083 | #K→15 a→x d→c k→w o→x r→i | 367× ro→in, 339× ra→in, 1× rd→is |
| silabica | rev | gmh | anegenge | puesta | 1304 | 16 | 938 ± 276 (n=200) | 0.085 | a→an d→e k→n o→ge r→∅ | 367× ro→ge, 339× ra→an, 291× rad→ane, 160× o→ge, 58× rak→ann, 26× rok→gen |
| silabica | rev | ca | clau | quitada | 1172 | 21 | 966 ± 246 (n=200) | 0.085 | a→l d→∅ ko→u o→a r→c | 372× ro→ca, 345× ra→cl, 293× rad→cl, 67× rod→ca, 32× roko→cau, 21× rado→cla |
| silabica | rev | ca | clau | puesta | 1152 | 21 | 939 ± 241 (n=200) | 0.085 | a→l d→∅ ko→u o→a r→c | 367× ro→ca, 339× ra→cl, 291× rad→cl, 67× rod→ca, 32× roko→cau, 20× rado→cla |
| progresiva | fwd | ca | inicio | quitada | 756 | 8 | 310 ± 298 (n=200) | 0.090 | #K→12 a→i d→p k→a o→i r→b | 372× or→io, 345× ar→io, 21× odar→icio, 8× odor→icio, 7× ok→in, 1× dr→po |
| progresiva | fwd | ca | inicio | puesta | 743 | 7 | 306 ± 294 (n=200) | 0.090 | #K→12 a→i d→p k→a o→i r→b | 367× or→io, 339× ar→io, 20× odar→icio, 8× odor→icio, 7× ok→in, 1× dr→po |
| progresiva | fwd | it | inizio | quitada | 725 | 4 | 204 ± 256 (n=200) | 0.090 | #K→12 a→i d→m k→a o→i r→b | 372× or→io, 345× ar→io, 7× ok→in, 1× dr→mo |
| progresiva | fwd | it | inicio | quitada | 725 | 4 | 204 ± 256 (n=200) | 0.090 | #K→12 a→i d→p k→a o→i r→b | 372× or→io, 345× ar→io, 7× ok→in, 1× dr→po |
| progresiva | fwd | it | inizio | puesta | 714 | 4 | 195 ± 248 (n=200) | 0.090 | #K→12 a→i d→m k→a o→i r→b | 367× or→io, 339× ar→io, 7× ok→in, 1× dr→mo |
| progresiva | fwd | it | inicio | puesta | 714 | 4 | 195 ± 248 (n=200) | 0.090 | #K→12 a→i d→p k→a o→i r→b | 367× or→io, 339× ar→io, 7× ok→in, 1× dr→po |
| progresiva | fwd | osp_xv | llaues | puesta | 434 | 5 | 153 ± 224 (n=200) | 0.090 | #K→19 a→a d→l k→q o→l r→t | 367× or→lo, 58× kar→qui, 7× oror→load, 1× ka→qu, 1× dr→lo |
| progresiva | fwd | gml | slotel | quitada | 828 | 13 | 448 ± 327 (n=200) | 0.095 | #K→10 a→n d→n k→a o→s r→i | 372× or→st, 293× dar→nye, 67× dor→nde, 24× kor→ade, 15× ror→ide, 14× oar→sye |
| progresiva | fwd | gml | slotel | puesta | 819 | 13 | 442 ± 324 (n=200) | 0.095 | #K→10 a→n d→n k→a o→s r→i | 367× or→st, 291× dar→nye, 67× dor→nde, 26× kor→ade, 15× ror→ide, 14× do→nd |
| silabica | fwd | fr | premier | quitada | 1417 | 15 | 1163 ± 248 (n=200) | 0.104 | a→m d→∅ ko→e o→pr r→ier | 372× or→prier, 345× ar→mier, 293× dar→mier, 161× o→pr, 144× r→ier, 67× dor→prier |
| silabica | fwd | fr | debut | quitada | 1338 | 13 | 1039 ± 284 (n=200) | 0.104 | a→∅ d→b o→e ok→d r→ut | 372× or→eut, 345× ar→ut, 293× dar→but, 144× r→ut, 129× okar→dut, 32× okor→deut |
| silabica | rev | fr | premier | puesta | 1405 | 17 | 1143 ± 235 (n=200) | 0.109 | a→e d→∅ o→ier ok→m r→pr | 367× ro→prier, 339× ra→pre, 291× rad→pre, 160× o→ier, 144× r→pr, 67× rod→prier |
| silabica | fwd | fr | primier | quitada | 1411 | 13 | 1163 ± 248 (n=200) | 0.114 | a→m d→∅ ko→i o→pr r→ier | 372× or→prier, 345× ar→mier, 293× dar→mier, 161× o→pr, 144× r→ier, 67× dor→prier |
| silabica | rev | it | chiaue | puesta | 1332 | 16 | 1042 ± 271 (n=200) | 0.114 | a→ch d→i o→ue ok→a r→∅ | 367× ro→ue, 339× ra→ch, 291× rad→chi, 160× o→ue, 67× rod→uei, 32× roko→aue |
| silabica | rev | it | chiaui | puesta | 1323 | 21 | 1042 ± 271 (n=200) | 0.114 | a→ch d→i o→ui ok→a r→∅ | 367× ro→ui, 339× ra→ch, 291× rad→chi, 160× o→ui, 67× rod→uii, 16× rar→ch |
| silabica | rev | fr | premier | quitada | 1419 | 17 | 1177 ± 237 (n=200) | 0.119 | a→e d→∅ o→ier ok→m r→pr | 372× ro→prier, 345× ra→pre, 293× rad→pre, 161× o→ier, 144× r→pr, 67× rod→prier |
| silabica | rev | fr | debut | quitada | 1309 | 17 | 1068 ± 255 (n=200) | 0.119 | a→e d→∅ o→ut ok→b r→d | 372× ro→dut, 345× ra→de, 293× rad→de, 161× o→ut, 67× rod→dut, 21× rado→deut |
| silabica | rev | gmh | anegenge | quitada | 1315 | 16 | 929 ± 273 (n=200) | 0.124 | a→an d→e k→n o→ge r→∅ | 372× ro→ge, 345× ra→an, 293× rad→ane, 161× o→ge, 58× rak→ann, 24× rok→gen |
| silabica | fwd | oc | comenssa | puesta | 1508 | 21 | 1364 ± 156 (n=200) | 0.129 | a→∅ d→s o→men ok→co r→sa | 367× or→mensa, 339× ar→sa, 291× dar→ssa, 160× o→men, 144× r→sa, 128× okar→cosa |
| silabica | fwd | fr | premier | puesta | 1403 | 15 | 1163 ± 230 (n=200) | 0.129 | a→m d→∅ ko→e o→pr r→ier | 367× or→prier, 339× ar→mier, 291× dar→mier, 160× o→pr, 144× r→ier, 67× dor→prier |
| silabica | fwd | oc | comenssa | quitada | 1528 | 22 | 1395 ± 126 (n=200) | 0.134 | a→∅ d→s o→men ok→co r→sa | 372× or→mensa, 345× ar→sa, 293× dar→ssa, 161× o→men, 144× r→sa, 129× okar→cosa |
| silabica | fwd | fr | primier | puesta | 1397 | 13 | 1163 ± 230 (n=200) | 0.134 | a→m d→∅ ko→i o→pr r→ier | 367× or→prier, 339× ar→mier, 291× dar→mier, 160× o→pr, 144× r→ier, 67× dor→prier |
| silabica | rev | fr | debut | puesta | 1290 | 17 | 1034 ± 266 (n=200) | 0.134 | a→e d→∅ o→ut ok→b r→d | 367× ro→dut, 339× ra→de, 291× rad→de, 160× o→ut, 67× rod→dut, 20× rado→deut |
| silabica | fwd | oc | clau | puesta | 1306 | 26 | 1119 ± 221 (n=200) | 0.144 | a→a d→∅ o→l ok→c r→u | 367× or→lu, 339× ar→au, 291× dar→au, 128× okar→cau, 67× dor→lu, 32× okor→clu |
| progresiva | fwd | dum | eerste | puesta | 642 | 6 | 250 ± 282 (n=200) | 0.149 | #K→6 a→t d→z k→y o→e r→y | 339× ar→te, 291× dar→zal, 6× oro→eer, 4× oko→eer, 1× dr→ze, 1× aro→ter |
| silabica | fwd | oc | comensar | quitada | 1509 | 21 | 1395 ± 126 (n=200) | 0.154 | a→∅ d→s o→men ok→co r→ar | 372× or→menar, 345× ar→ar, 293× dar→sar, 161× o→men, 144× r→ar, 129× okar→coar |
| silabica | rev | gmh | erste | quitada | 1271 | 19 | 898 ± 323 (n=200) | 0.154 | a→s d→t k→e o→∅ r→er | 372× ro→er, 345× ra→ers, 293× rad→erst, 144× r→er, 32× roko→ere, 24× rok→ere |
| progresiva | fwd | dum | eerste | quitada | 651 | 6 | 255 ± 291 (n=200) | 0.154 | #K→6 a→t d→z k→y o→e r→y | 345× ar→te, 293× dar→zal, 7× oro→eer, 4× oko→eer, 1× dr→ze, 1× aro→ter |
| silabica | rev | ca | comensament | quitada | 1364 | 14 | 1100 ± 245 (n=159) | 0.156 | a→com d→en o→ent ok→sam r→∅ | 372× ro→ent, 345× ra→com, 293× rad→comen, 161× o→ent, 67× rod→enten, 54× d→en |
| silabica | rev | ca | comensament | puesta | 1350 | 14 | 1088 ± 242 (n=159) | 0.156 | a→com d→en o→ent ok→sam r→∅ | 367× ro→ent, 339× ra→com, 291× rad→comen, 160× o→ent, 67× rod→enten, 54× d→en |
| silabica | fwd | oc | comensar | puesta | 1489 | 20 | 1364 ± 156 (n=200) | 0.159 | a→∅ d→s o→men ok→co r→ar | 367× or→menar, 339× ar→ar, 291× dar→sar, 160× o→men, 144× r→ar, 128× okar→coar |
| silabica | rev | dum | eerste | quitada | 1322 | 16 | 998 ± 323 (n=200) | 0.159 | a→er d→∅ o→te ok→s r→e | 372× ro→ete, 345× ra→eer, 293× rad→eer, 161× o→te, 67× rod→ete, 24× rok→es |
| progresiva | rev | gl_pt_xv | comeca | quitada | 1150 | 14 | 942 ± 231 (n=200) | 0.169 | #K→22 a→q d→q k→l o→l r→c | 372× ro→ci, 345× ra→co, 293× rad→com, 67× rod→cim, 21× rado→come, 14× od→lo |
| silabica | fwd | gmh | erste | puesta | 1146 | 16 | 853 ± 288 (n=200) | 0.169 | a→st d→∅ ko→r o→e r→e | 367× or→ee, 339× ar→ste, 291× dar→ste, 67× dor→ee, 32× okor→ere, 26× kor→re |
| progresiva | rev | gl_pt_xv | comeca | puesta | 1137 | 14 | 926 ± 232 (n=200) | 0.174 | #K→22 a→q d→q k→l o→l r→c | 367× ro→ci, 339× ra→co, 291× rad→com, 67× rod→cim, 20× rado→come, 14× od→lo |
| silabica | rev | gmh | erste | puesta | 1254 | 19 | 895 ± 309 (n=200) | 0.179 | a→s d→t k→e o→∅ r→er | 367× ro→er, 339× ra→ers, 291× rad→erst, 144× r→er, 32× roko→ere, 26× rok→ere |
| silabica | fwd | gmh | erste | quitada | 1157 | 16 | 884 ± 279 (n=200) | 0.179 | a→st d→∅ ko→r o→e r→e | 372× or→ee, 345× ar→ste, 293× dar→ste, 67× dor→ee, 32× okor→ere, 24× kor→re |
| silabica | rev | fnhd | erste | quitada | 1370 | 33 | 1200 ± 223 (n=200) | 0.184 | a→s d→t k→e o→∅ r→er | 372× ro→er, 345× ra→ers, 293× rad→erst, 144× r→er, 67× rod→ert, 32× roko→ere |
| silabica | rev | fnhd | erste | puesta | 1353 | 33 | 1205 ± 214 (n=200) | 0.184 | a→s d→t k→e o→∅ r→er | 367× ro→er, 339× ra→ers, 291× rad→erst, 144× r→er, 67× rod→ert, 32× roko→ere |
