# E128k · ¿okodar = «primero / comienzo / principio / oriente / uno»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| silabica | 616 | 588 | 18 | 29.4 | 0 | 5.9 |
| progresiva | 616 | 48 | 0 | 2.4 | 0 | 0.5 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| silabica | fwd | fnhd | ersten | puesta | 1565 | 41 | 1320 ± 200 (n=200) | 0.015 | a→t d→s k→er o→∅ r→en | 367× or→en, 339× ar→ten, 291× dar→sten, 144× r→en, 128× okar→erten, 67× dor→sen |
| silabica | rev | enm | oon | quitada | 524 | 18 | 219 ± 165 (n=200) | 0.015 | d→o k→n o→∅ ra→o | 293× rad→oo, 129× rako→on, 58× rak→on, 21× rado→oo, 7× rara→oo, 2× doko→on |
| silabica | rev | oc | comensamen | quitada | 1593 | 29 | 1277 ± 166 (n=200) | 0.020 | a→co d→men ko→men o→sa r→∅ | 372× ro→sa, 345× ra→co, 293× rad→comen, 161× o→sa, 129× rako→comen, 67× rod→samen |
| silabica | fwd | fnhd | ersten | quitada | 1581 | 41 | 1359 ± 160 (n=200) | 0.020 | a→t d→s k→er o→∅ r→en | 372× or→en, 345× ar→ten, 293× dar→sten, 144× r→en, 129× okar→erten, 67× dor→sen |
| silabica | rev | it | leuante | puesta | 1479 | 28 | 1068 ± 277 (n=200) | 0.020 | a→ua d→n k→te o→∅ r→le | 367× ro→le, 339× ra→leua, 291× rad→leuan, 144× r→le, 128× rako→leuate, 58× rak→leuate |
| silabica | rev | enm | oon | puesta | 520 | 18 | 221 ± 167 (n=200) | 0.020 | d→o k→n o→∅ ra→o | 291× rad→oo, 128× rako→on, 58× rak→on, 20× rado→oo, 7× rara→oo, 2× doko→on |
| silabica | rev | oc | comensamen | puesta | 1573 | 29 | 1283 ± 172 (n=200) | 0.025 | a→co d→men ko→men o→sa r→∅ | 367× ro→sa, 339× ra→co, 291× rad→comen, 160× o→sa, 128× rako→comen, 67× rod→samen |
| silabica | fwd | pcd | premier | quitada | 1546 | 21 | 1320 ± 174 (n=200) | 0.025 | a→er d→mi o→re ok→p r→∅ | 372× or→re, 345× ar→er, 293× dar→mier, 161× o→re, 129× okar→per, 67× dor→mire |
| silabica | rev | it | leuante | quitada | 1499 | 24 | 1099 ± 265 (n=200) | 0.025 | a→ua d→∅ o→te ok→n r→le | 372× ro→lete, 345× ra→leua, 293× rad→leua, 161× o→te, 144× r→le, 67× rod→lete |
| silabica | fwd | oc | primier | quitada | 1576 | 17 | 1393 ± 136 (n=200) | 0.030 | a→∅ d→mi o→ri ok→p r→er | 372× or→rier, 345× ar→er, 293× dar→mier, 161× o→ri, 144× r→er, 129× okar→per |
| silabica | fwd | oc | primier | puesta | 1556 | 16 | 1384 ± 126 (n=200) | 0.030 | a→∅ d→mi o→ri ok→p r→er | 367× or→rier, 339× ar→er, 291× dar→mier, 160× o→ri, 144× r→er, 128× okar→per |
| silabica | fwd | fnhd | ein | quitada | 525 | 18 | 368 ± 167 (n=200) | 0.030 | ar→n d→i k→e o→∅ | 293× dar→in, 129× okar→en, 58× kar→en, 21× odar→in, 7× arar→nn, 2× okod→ei |
| silabica | fwd | pcd | premier | puesta | 1531 | 21 | 1308 ± 185 (n=200) | 0.035 | a→er d→mi o→re ok→p r→∅ | 367× or→re, 339× ar→er, 291× dar→mier, 160× o→re, 128× okar→per, 67× dor→mire |
| silabica | fwd | pcd | premiers | quitada | 1546 | 21 | 1298 ± 185 (n=200) | 0.045 | a→ers d→mi o→re ok→p r→∅ | 372× or→re, 345× ar→ers, 293× dar→miers, 161× o→re, 129× okar→pers, 67× dor→mire |
| silabica | rev | fnhd | erst | quitada | 1303 | 26 | 993 ± 257 (n=200) | 0.045 | a→r d→∅ ko→t o→s r→e | 372× ro→es, 345× ra→er, 293× rad→er, 129× rako→ert, 67× rod→es, 21× rado→ers |
| silabica | fwd | oc | comensamen | quitada | 1548 | 23 | 1278 ± 183 (n=200) | 0.050 | a→men d→sa o→men ok→co r→∅ | 372× or→men, 345× ar→men, 293× dar→samen, 161× o→men, 129× okar→comen, 67× dor→samen |
| silabica | fwd | pcd | premiers | puesta | 1531 | 21 | 1279 ± 192 (n=200) | 0.050 | a→ers d→mi o→re ok→p r→∅ | 367× or→re, 339× ar→ers, 291× dar→miers, 160× o→re, 128× okar→pers, 67× dor→mire |
| silabica | rev | fnhd | erst | puesta | 1283 | 26 | 993 ± 242 (n=200) | 0.050 | a→r d→∅ ko→t o→s r→e | 367× ro→es, 339× ra→er, 291× rad→er, 128× rako→ert, 67× rod→es, 20× rado→ers |
| silabica | fwd | oc | premier | quitada | 1546 | 21 | 1393 ± 136 (n=200) | 0.055 | a→er d→mi o→re ok→p r→∅ | 372× or→re, 345× ar→er, 293× dar→mier, 161× o→re, 129× okar→per, 67× dor→mire |
| silabica | rev | gmh | erst | quitada | 1147 | 16 | 617 ± 292 (n=200) | 0.055 | a→r d→∅ ko→t o→s r→e | 372× ro→es, 345× ra→er, 293× rad→er, 67× rod→es, 21× rado→ers, 16× rar→ere |
| progresiva | fwd | nl_xv | eerste | quitada | 1031 | 9 | 484 ± 322 (n=200) | 0.055 | #K→6 a→t d→z k→y o→e r→y | 372× or→ee, 345× ar→te, 293× dar→zal, 7× oro→eer, 7× ok→ee, 4× oko→eer |
| progresiva | fwd | nl_xv | eerste | puesta | 1017 | 9 | 476 ± 318 (n=200) | 0.055 | #K→6 a→t d→z k→y o→e r→y | 367× or→ee, 339× ar→te, 291× dar→zal, 7× ok→ee, 6× oro→eer, 4× oko→eer |
| silabica | fwd | oc | premier | puesta | 1531 | 21 | 1384 ± 126 (n=200) | 0.060 | a→er d→mi o→re ok→p r→∅ | 367× or→re, 339× ar→er, 291× dar→mier, 160× o→re, 128× okar→per, 67× dor→mire |
| silabica | rev | oc | comenssa | quitada | 1584 | 40 | 1427 ± 131 (n=200) | 0.065 | a→men d→s k→sa o→∅ r→co | 372× ro→co, 345× ra→comen, 293× rad→comens, 144× r→co, 129× rako→comensa, 67× rod→cos |
| silabica | rev | oc | comenssa | puesta | 1568 | 40 | 1410 ± 141 (n=200) | 0.065 | a→men d→s k→sa o→∅ r→co | 367× ro→co, 339× ra→comen, 291× rad→comens, 144× r→co, 128× rako→comensa, 67× rod→cos |
| silabica | fwd | oc | comensamen | puesta | 1533 | 23 | 1249 ± 190 (n=200) | 0.065 | a→men d→sa o→men ok→co r→∅ | 367× or→men, 339× ar→men, 291× dar→samen, 160× o→men, 128× okar→comen, 67× dor→samen |
| silabica | rev | nl_xv | eerst | puesta | 1379 | 16 | 1048 ± 256 (n=200) | 0.065 | a→r d→∅ ko→t o→s r→ee | 367× ro→ees, 339× ra→eer, 291× rad→eer, 144× r→ee, 128× rako→eert, 67× rod→ees |
| silabica | rev | gmh | erst | puesta | 1129 | 16 | 642 ± 286 (n=200) | 0.065 | a→r d→∅ ko→t o→s r→e | 367× ro→es, 339× ra→er, 291× rad→er, 67× rod→es, 20× rado→ers, 16× rar→ere |
| silabica | fwd | enm | oon | quitada | 514 | 14 | 254 ± 171 (n=200) | 0.065 | ar→n d→o k→o o→∅ | 293× dar→on, 129× okar→on, 58× kar→on, 21× odar→on, 2× okod→oo, 2× kod→oo |
| silabica | fwd | enm | oon | puesta | 510 | 14 | 253 ± 169 (n=200) | 0.065 | ar→n d→o k→o o→∅ | 291× dar→on, 128× okar→on, 58× kar→on, 20× odar→on, 2× okod→oo, 2× kod→oo |
| silabica | fwd | it | leuante | puesta | 1393 | 15 | 1059 ± 254 (n=200) | 0.070 | a→t d→∅ o→uan ok→le r→e | 367× or→uane, 339× ar→te, 291× dar→te, 160× o→uan, 128× okar→lete, 67× dor→uane |
| silabica | rev | cs_old | ieden | puesta | 1317 | 18 | 877 ± 303 (n=200) | 0.070 | a→e d→d ko→n o→e r→i | 367× ro→ie, 339× ra→ie, 291× rad→ied, 128× rako→ien, 67× rod→ied, 32× roko→ien |
| silabica | rev | fnhd | ersten | quitada | 1508 | 22 | 1326 ± 168 (n=200) | 0.075 | a→er d→s ko→n o→te r→∅ | 372× ro→te, 345× ra→er, 293× rad→ers, 161× o→te, 129× rako→ern, 67× rod→tes |
| silabica | fwd | it | leuante | quitada | 1408 | 15 | 1107 ± 243 (n=200) | 0.075 | a→t d→∅ o→uan ok→le r→e | 372× or→uane, 345× ar→te, 293× dar→te, 161× o→uan, 129× okar→lete, 67× dor→uane |
| silabica | rev | cs_old | ieden | quitada | 1336 | 19 | 887 ± 330 (n=200) | 0.080 | a→e d→d ko→n o→e r→i | 372× ro→ie, 345× ra→ie, 293× rad→ied, 129× rako→ien, 67× rod→ied, 32× roko→ien |
| silabica | rev | gmh | anegenge | puesta | 1304 | 16 | 938 ± 276 (n=200) | 0.085 | a→an d→e k→n o→ge r→∅ | 367× ro→ge, 339× ra→an, 291× rad→ane, 160× o→ge, 58× rak→ann, 26× rok→gen |
| silabica | rev | nl_xv | eerst | quitada | 1393 | 16 | 1079 ± 262 (n=200) | 0.090 | a→r d→∅ ko→t o→s r→ee | 372× ro→ees, 345× ra→eer, 293× rad→eer, 144× r→ee, 129× rako→eert, 67× rod→ees |
| silabica | fwd | fnhd | ein | puesta | 520 | 17 | 389 ± 159 (n=200) | 0.090 | ar→n d→i k→e o→∅ | 291× dar→in, 128× okar→en, 58× kar→en, 20× odar→in, 7× arar→nn, 2× okod→ei |
| silabica | fwd | fr | premier | quitada | 1417 | 15 | 1163 ± 248 (n=200) | 0.104 | a→m d→∅ ko→e o→pr r→ier | 372× or→prier, 345× ar→mier, 293× dar→mier, 161× o→pr, 144× r→ier, 67× dor→prier |
| silabica | rev | gmh | ersten | puesta | 1397 | 13 | 996 ± 303 (n=200) | 0.104 | a→s d→∅ o→en ok→t r→er | 367× ro→eren, 339× ra→ers, 291× rad→ers, 160× o→en, 144× r→er, 67× rod→eren |
| silabica | rev | gmh | ersten | quitada | 1411 | 13 | 1006 ± 315 (n=200) | 0.109 | a→s d→∅ o→en ok→t r→er | 372× ro→eren, 345× ra→ers, 293× rad→ers, 161× o→en, 144× r→er, 67× rod→eren |
| silabica | rev | fr | premier | puesta | 1405 | 17 | 1143 ± 235 (n=200) | 0.109 | a→e d→∅ o→ier ok→m r→pr | 367× ro→prier, 339× ra→pre, 291× rad→pre, 160× o→ier, 144× r→pr, 67× rod→prier |
| silabica | rev | fnhd | ersten | puesta | 1492 | 22 | 1320 ± 158 (n=200) | 0.114 | a→er d→s ko→n o→te r→∅ | 367× ro→te, 339× ra→er, 291× rad→ers, 160× o→te, 128× rako→ern, 67× rod→tes |
| silabica | fwd | fr | primier | quitada | 1411 | 13 | 1163 ± 248 (n=200) | 0.114 | a→m d→∅ ko→i o→pr r→ier | 372× or→prier, 345× ar→mier, 293× dar→mier, 161× o→pr, 144× r→ier, 67× dor→prier |
| silabica | rev | fr | premier | quitada | 1419 | 17 | 1177 ± 237 (n=200) | 0.119 | a→e d→∅ o→ier ok→m r→pr | 372× ro→prier, 345× ra→pre, 293× rad→pre, 161× o→ier, 144× r→pr, 67× rod→prier |
| silabica | fwd | osp_xv | leuante | quitada | 1290 | 12 | 999 ± 262 (n=200) | 0.119 | a→ant d→∅ ko→u o→le r→e | 372× or→lee, 345× ar→ante, 293× dar→ante, 161× o→le, 67× dor→lee, 24× kor→ue |
| silabica | rev | gmh | anegenge | quitada | 1315 | 16 | 929 ± 273 (n=200) | 0.124 | a→an d→e k→n o→ge r→∅ | 372× ro→ge, 345× ra→an, 293× rad→ane, 161× o→ge, 58× rak→ann, 24× rok→gen |
| silabica | fwd | oc | comenssa | puesta | 1508 | 21 | 1364 ± 156 (n=200) | 0.129 | a→∅ d→s o→men ok→co r→sa | 367× or→mensa, 339× ar→sa, 291× dar→ssa, 160× o→men, 144× r→sa, 128× okar→cosa |
| silabica | fwd | fr | premier | puesta | 1403 | 15 | 1163 ± 230 (n=200) | 0.129 | a→m d→∅ ko→e o→pr r→ier | 367× or→prier, 339× ar→mier, 291× dar→mier, 160× o→pr, 144× r→ier, 67× dor→prier |
| silabica | fwd | oc | comenssa | quitada | 1528 | 22 | 1395 ± 126 (n=200) | 0.134 | a→∅ d→s o→men ok→co r→sa | 372× or→mensa, 345× ar→sa, 293× dar→ssa, 161× o→men, 144× r→sa, 129× okar→cosa |
| silabica | fwd | fr | primier | puesta | 1397 | 13 | 1163 ± 230 (n=200) | 0.134 | a→m d→∅ ko→i o→pr r→ier | 367× or→prier, 339× ar→mier, 291× dar→mier, 160× o→pr, 144× r→ier, 67× dor→prier |
| progresiva | rev | gmh | ersten | puesta | 661 | 5 | 334 ± 306 (n=176) | 0.147 | #K→9 a→h d→z k→r o→q r→e | 339× ra→er, 291× rad→ers, 20× rado→erst, 9× ad→hi, 2× dok→zal |
| silabica | fwd | pcd | orient | quitada | 1446 | 31 | 1305 ± 164 (n=200) | 0.149 | a→e d→i k→or o→∅ r→nt | 372× or→nt, 345× ar→ent, 293× dar→ient, 144× r→nt, 129× okar→orent, 58× kar→orent |
| progresiva | fwd | dum | eerste | puesta | 642 | 6 | 250 ± 282 (n=200) | 0.149 | #K→6 a→t d→z k→y o→e r→y | 339× ar→te, 291× dar→zal, 6× oro→eer, 4× oko→eer, 1× dr→ze, 1× aro→ter |
| progresiva | rev | gmh | ersten | quitada | 670 | 5 | 339 ± 310 (n=176) | 0.153 | #K→9 a→h d→z k→r o→q r→e | 345× ra→er, 293× rad→ers, 21× rado→erst, 9× ad→hi, 2× dok→zal |
| silabica | rev | gmh | erste | quitada | 1271 | 19 | 898 ± 323 (n=200) | 0.154 | a→s d→t k→e o→∅ r→er | 372× ro→er, 345× ra→ers, 293× rad→erst, 144× r→er, 32× roko→ere, 24× rok→ere |
| progresiva | fwd | dum | eerste | quitada | 651 | 6 | 255 ± 291 (n=200) | 0.154 | #K→6 a→t d→z k→y o→e r→y | 345× ar→te, 293× dar→zal, 7× oro→eer, 4× oko→eer, 1× dr→ze, 1× aro→ter |
| silabica | fwd | enm | est | quitada | 504 | 7 | 254 ± 171 (n=200) | 0.154 | ar→t d→s k→e o→∅ | 293× dar→st, 129× okar→et, 58× kar→et, 21× odar→st, 1× ookar→et, 1× doaro→st |
| silabica | fwd | enm | est | puesta | 500 | 7 | 253 ± 169 (n=200) | 0.154 | ar→t d→s k→e o→∅ | 291× dar→st, 128× okar→et, 58× kar→et, 20× odar→st, 1× ookar→et, 1× doaro→st |
| silabica | rev | ca | comensament | quitada | 1364 | 14 | 1100 ± 245 (n=159) | 0.156 | a→com d→en o→ent ok→sam r→∅ | 372× ro→ent, 345× ra→com, 293× rad→comen, 161× o→ent, 67× rod→enten, 54× d→en |
| silabica | rev | ca | comensament | puesta | 1350 | 14 | 1088 ± 242 (n=159) | 0.156 | a→com d→en o→ent ok→sam r→∅ | 367× ro→ent, 339× ra→com, 291× rad→comen, 160× o→ent, 67× rod→enten, 54× d→en |
| silabica | rev | dum | eerste | quitada | 1322 | 16 | 998 ± 323 (n=200) | 0.159 | a→er d→∅ o→te ok→s r→e | 372× ro→ete, 345× ra→eer, 293× rad→eer, 161× o→te, 67× rod→ete, 24× rok→es |
| silabica | fwd | osp_xv | leuante | puesta | 1278 | 12 | 983 ± 273 (n=200) | 0.164 | a→ant d→∅ ko→u o→le r→e | 367× or→lee, 339× ar→ante, 291× dar→ante, 160× o→le, 67× dor→lee, 26× kor→ue |
| silabica | rev | dum | eerst | quitada | 1289 | 19 | 966 ± 313 (n=200) | 0.169 | a→er d→∅ ko→t o→s r→e | 372× ro→es, 345× ra→eer, 293× rad→eer, 129× rako→eert, 67× rod→es, 32× roko→est |
| progresiva | rev | gl_pt_xv | comeca | quitada | 1150 | 14 | 942 ± 231 (n=200) | 0.169 | #K→22 a→q d→q k→l o→l r→c | 372× ro→ci, 345× ra→co, 293× rad→com, 67× rod→cim, 21× rado→come, 14× od→lo |
| silabica | fwd | gmh | erste | puesta | 1146 | 16 | 853 ± 288 (n=200) | 0.169 | a→st d→∅ ko→r o→e r→e | 367× or→ee, 339× ar→ste, 291× dar→ste, 67× dor→ee, 32× okor→ere, 26× kor→re |
| silabica | rev | dum | eerst | puesta | 1275 | 19 | 908 ± 328 (n=200) | 0.174 | a→er d→∅ ko→t o→s r→e | 367× ro→es, 339× ra→eer, 291× rad→eer, 128× rako→eert, 67× rod→es, 32× roko→est |
| progresiva | rev | gl_pt_xv | comeca | puesta | 1137 | 14 | 926 ± 232 (n=200) | 0.174 | #K→22 a→q d→q k→l o→l r→c | 367× ro→ci, 339× ra→co, 291× rad→com, 67× rod→cim, 20× rado→come, 14× od→lo |
| silabica | fwd | gml | ersten | quitada | 1468 | 26 | 1321 ± 180 (n=200) | 0.179 | a→e d→∅ o→st ok→er r→n | 372× or→stn, 345× ar→en, 293× dar→en, 161× o→st, 129× okar→eren, 67× dor→stn |
| silabica | rev | gmh | erste | puesta | 1254 | 19 | 895 ± 309 (n=200) | 0.179 | a→s d→t k→e o→∅ r→er | 367× ro→er, 339× ra→ers, 291× rad→erst, 144× r→er, 32× roko→ere, 26× rok→ere |
| silabica | fwd | gmh | erste | quitada | 1157 | 16 | 884 ± 279 (n=200) | 0.179 | a→st d→∅ ko→r o→e r→e | 372× or→ee, 345× ar→ste, 293× dar→ste, 67× dor→ee, 32× okor→ere, 24× kor→re |
| silabica | rev | fnhd | erste | quitada | 1370 | 33 | 1200 ± 223 (n=200) | 0.184 | a→s d→t k→e o→∅ r→er | 372× ro→er, 345× ra→ers, 293× rad→erst, 144× r→er, 67× rod→ert, 32× roko→ere |
| silabica | rev | fnhd | erste | puesta | 1353 | 33 | 1205 ± 214 (n=200) | 0.184 | a→s d→t k→e o→∅ r→er | 367× ro→er, 339× ra→ers, 291× rad→erst, 144× r→er, 67× rod→ert, 32× roko→ere |
| progresiva | fwd | ca | primer | quitada | 720 | 5 | 310 ± 298 (n=200) | 0.184 | #K→9 a→r d→i k→h o→p r→u | 372× or→pe, 345× ar→re, 1× okr→pro, 1× dr→ie, 1× dd→is |
| progresiva | fwd | ca | primer | puesta | 709 | 5 | 306 ± 294 (n=200) | 0.184 | #K→9 a→r d→i k→h o→p r→u | 367× or→pe, 339× ar→re, 1× okr→pro, 1× dr→ie, 1× dd→is |
| progresiva | fwd | osp_xv | primer | quitada | 374 | 3 | 149 ± 217 (n=200) | 0.194 | #K→9 a→r d→i k→h o→p r→u | 372× or→pe, 1× okr→pro, 1× dd→is |
| silabica | fwd | pcd | orient | puesta | 1428 | 31 | 1275 ± 202 (n=200) | 0.199 | a→e d→i k→or o→∅ r→nt | 367× or→nt, 339× ar→ent, 291× dar→ient, 144× r→nt, 128× okar→orent, 58× kar→orent |
| silabica | rev | la | oriens | quitada | 1123 | 12 | 826 ± 290 (n=200) | 0.199 | a→ri d→∅ o→s ok→en r→o | 372× ro→os, 345× ra→ori, 293× rad→ori, 67× rod→os, 21× rado→oris, 14× rao→oris |
| progresiva | fwd | osp_xv | primer | puesta | 369 | 3 | 153 ± 224 (n=200) | 0.199 | #K→9 a→r d→i k→h o→p r→u | 367× or→pe, 1× okr→pro, 1× dd→is |
| silabica | rev | nl_xv | eerste | puesta | 1349 | 13 | 1113 ± 290 (n=200) | 0.204 | a→r d→∅ ko→e o→st r→ee | 367× ro→eest, 339× ra→eer, 291× rad→eer, 144× r→ee, 128× rako→eere, 67× rod→eest |
