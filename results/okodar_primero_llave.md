# E128k · ¿okodar = «llave / comienzo / inicio / primero / arranque»? (cuna en todas las familias de cifrado)

Clave parcial fijada por okodar = palabra (todas las claves posibles de cada familia); se leen todas las palabras del manuscrito hechas solo con esos glifos y se cuentan los tokens que salen palabra de la lengua (≥ 2 letras). p frente a 200 palabras al azar de la misma lengua y longitud que también encajan en okodar, tratadas igual. Familias y controles: ver el script y `results/okodar_primero_control.md`.

| familia | pruebas | encajan | p ≤ 0,05 | por azar | p ≤ 0,01 | por azar |
|---|---|---|---|---|---|---|
| sustitucion | 512 | 72 | 12 | 3.6 | 5 | 0.7 |
| verbosa | 512 | 384 | 8 | 19.2 | 1 | 3.8 |
| posicional | 512 | 280 | 0 | 14.0 | 0 | 2.8 |
| posic_verbosa | 512 | 452 | 0 | 22.6 | 0 | 4.5 |
| abreviada | 512 | 504 | 39 | 25.2 | 3 | 5.0 |
| anagrama | 256 | 92 | 7 | 4.6 | 0 | 0.9 |

(«por azar» sobre las que encajan: una palabra que no se puede leer en okodar con esa familia da p = 1.)

| familia | sentido | lengua | palabra | letra alta | tokens leídos | tipos | nulo | p | clave | ejemplos (veces, glifos → lectura) |
|---|---|---|---|---|---|---|---|---|---|---|
| verbosa | rev | fnhd | erste | puesta | 1616 | 40 | 1426 ± 237 (n=200) | 0.005 | a→∅ d→st k→e o→∅ r→er | 367× ro→er, 339× ra→er, 291× rad→erst, 144× r→er, 128× rako→ere, 67× rod→erst |
| abreviada | fwd | osp_xv | llaue | puesta | 1451 | 43 | 1042 ± 131 (n=200) | 0.005 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 128× okar→lue, 67× dor→ale, 58× kar→ue |
| sustitucion | fwd | osp_xv | llaue | quitada | 1151 | 16 | 317 ± 249 (n=200) | 0.005 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 58× kar→ue, 24× kor→le, 21× odar→laue |
| sustitucion | fwd | osp_xv | llaue | puesta | 1139 | 16 | 333 ± 260 (n=200) | 0.005 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 58× kar→ue, 26× kor→le, 20× odar→laue |
| abreviada | fwd | dum | eerste | quitada | 1493 | 49 | 1091 ± 77 (n=200) | 0.010 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | dum | eerste | puesta | 1474 | 49 | 1083 ± 102 (n=200) | 0.010 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| sustitucion | fwd | osp_med | llaue | quitada | 1133 | 16 | 382 ± 279 (n=200) | 0.010 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 58× kar→ue, 24× kor→le, 14× do→al |
| sustitucion | fwd | osp_med | llaue | puesta | 1122 | 16 | 371 ± 266 (n=200) | 0.010 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 58× kar→ue, 26× kor→le, 14× do→al |
| sustitucion | fwd | it | inicio | quitada | 1108 | 8 | 457 ± 251 (n=200) | 0.010 | a→i d→c k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→cio, 67× dor→cio, 14× do→ci, 9× da→ci |
| anagrama | fwd | osp_med | llaue | quitada | 1470 | 39 | 973 ± 392 (n=200) | 0.015 | a→u d→e k→∅ o→l r→a | 372× or→la, 345× ar→ua, 293× dar→eua, 129× okar→lua, 67× dor→ela, 58× kar→ua |
| abreviada | fwd | osp_xv | llaues | puesta | 1451 | 43 | 1065 ± 97 (n=200) | 0.015 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 128× okar→lue, 67× dor→ale, 58× kar→ue |
| sustitucion | fwd | it | inicio | puesta | 1095 | 8 | 447 ± 238 (n=200) | 0.015 | a→i d→c k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→cio, 67× dor→cio, 14× do→ci, 9× da→ci |
| verbosa | rev | fnhd | erste | quitada | 1635 | 33 | 1454 ± 232 (n=200) | 0.020 | a→∅ d→∅ ko→e o→st r→er | 372× ro→erst, 345× ra→er, 293× rad→er, 161× o→st, 144× r→er, 129× rako→ere |
| abreviada | fwd | nl_xv | eerste | quitada | 1478 | 43 | 1090 ± 112 (n=200) | 0.020 | a→t d→s k→∅ o→e r→e | 372× or→ee, 345× ar→te, 293× dar→ste, 129× okar→ete, 67× dor→see, 58× kar→te |
| abreviada | fwd | osp_xv | llaue | quitada | 1470 | 43 | 1067 ± 140 (n=200) | 0.020 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 129× okar→lue, 67× dor→ale, 58× kar→ue |
| abreviada | fwd | osp_xv | llaues | quitada | 1470 | 43 | 1072 ± 114 (n=200) | 0.020 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 129× okar→lue, 67× dor→ale, 58× kar→ue |
| abreviada | fwd | nl_xv | eerste | puesta | 1459 | 43 | 1062 ± 124 (n=200) | 0.020 | a→t d→s k→∅ o→e r→e | 367× or→ee, 339× ar→te, 291× dar→ste, 128× okar→ete, 67× dor→see, 58× kar→te |
| anagrama | fwd | osp_med | llaue | puesta | 1448 | 38 | 947 ± 384 (n=200) | 0.020 | a→u d→e k→∅ o→l r→a | 367× or→la, 339× ar→ua, 291× dar→eua, 128× okar→lua, 67× dor→ela, 58× kar→ua |
| abreviada | fwd | osp_med | llaues | quitada | 1403 | 31 | 1071 ± 81 (n=200) | 0.020 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 129× okar→lue, 67× dor→ale, 58× kar→ue |
| sustitucion | fwd | vec | inicio | puesta | 1205 | 15 | 607 ± 215 (n=200) | 0.020 | a→i d→c k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→cio, 67× dor→cio, 58× kar→nio, 26× kor→nio |
| sustitucion | fwd | it | inizio | quitada | 1084 | 5 | 457 ± 251 (n=200) | 0.020 | a→i d→z k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→zio, 67× dor→zio, 7× ok→in |
| sustitucion | fwd | it | inizio | puesta | 1071 | 5 | 447 ± 238 (n=200) | 0.020 | a→i d→z k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→zio, 67× dor→zio, 7× ok→in |
| anagrama | fwd | fnhd | erste | quitada | 1499 | 50 | 1353 ± 151 (n=200) | 0.025 | a→t d→r k→∅ o→e r→s | 372× or→es, 345× ar→ts, 293× dar→rts, 129× okar→ets, 67× dor→res, 58× kar→ts |
| anagrama | fwd | fnhd | erste | puesta | 1480 | 50 | 1339 ± 142 (n=200) | 0.025 | a→t d→r k→∅ o→e r→s | 367× or→es, 339× ar→ts, 291× dar→rts, 128× okar→ets, 67× dor→res, 58× kar→ts |
| abreviada | fwd | la | initium | puesta | 1442 | 41 | 1107 ± 120 (n=200) | 0.025 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 128× okar→inti, 67× dor→ii, 58× kar→nti |
| sustitucion | fwd | vec | inicio | quitada | 1219 | 15 | 655 ± 220 (n=200) | 0.025 | a→i d→c k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→cio, 67× dor→cio, 58× kar→nio, 24× kor→nio |
| abreviada | rev | la_rit | initio | quitada | 1217 | 20 | 828 ± 214 (n=200) | 0.025 | a→n d→∅ k→t o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→in, 67× rod→ii, 58× rak→int, 21× rado→ini |
| abreviada | rev | la_rit | initia | quitada | 1217 | 20 | 828 ± 214 (n=200) | 0.025 | a→n d→∅ k→t o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→in, 67× rod→ii, 58× rak→int, 21× rado→ini |
| abreviada | rev | la_rit | initio | puesta | 1200 | 20 | 817 ± 214 (n=200) | 0.025 | a→n d→∅ k→t o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 58× rak→int, 20× rado→ini |
| abreviada | rev | la_rit | initia | puesta | 1200 | 20 | 817 ± 214 (n=200) | 0.025 | a→n d→∅ k→t o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 58× rak→int, 20× rado→ini |
| abreviada | fwd | gl_pt_xv | comecamento | quitada | 1497 | 41 | 1180 ± 153 (n=200) | 0.030 | a→n d→a k→o o→c r→o | 372× or→co, 345× ar→no, 293× dar→ano, 129× okar→cono, 67× dor→aco, 58× kar→ono |
| abreviada | fwd | la | initium | quitada | 1459 | 41 | 1112 ± 111 (n=200) | 0.030 | a→t d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ti, 293× dar→ti, 129× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | osp_med | llaue | puesta | 1386 | 31 | 1014 ± 157 (n=200) | 0.030 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 128× okar→lue, 67× dor→ale, 58× kar→ue |
| abreviada | rev | la_rit | inicio | quitada | 1206 | 18 | 828 ± 214 (n=200) | 0.030 | a→n d→∅ k→c o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→in, 67× rod→ii, 58× rak→inc, 21× rado→ini |
| abreviada | rev | la_rit | inicio | puesta | 1188 | 18 | 817 ± 214 (n=200) | 0.030 | a→n d→∅ k→c o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 58× rak→inc, 20× rado→ini |
| verbosa | fwd | fr | debut | quitada | 1564 | 36 | 1205 ± 311 (n=200) | 0.035 | a→∅ d→b k→de o→∅ r→ut | 372× or→ut, 345× ar→ut, 293× dar→but, 144× r→ut, 129× okar→deut, 67× dor→but |
| verbosa | rev | gmh | erste | quitada | 1550 | 30 | 1091 ± 372 (n=200) | 0.035 | a→st d→e k→∅ o→∅ r→er | 372× ro→er, 345× ra→erst, 293× rad→erste, 144× r→er, 129× rako→erst, 67× rod→ere |
| verbosa | rev | gmh | erste | puesta | 1532 | 30 | 1094 ± 369 (n=200) | 0.035 | a→st d→e k→∅ o→∅ r→er | 367× ro→er, 339× ra→erst, 291× rad→erste, 144× r→er, 128× rako→erst, 67× rod→ere |
| abreviada | fwd | la | initio | puesta | 1442 | 41 | 1084 ± 117 (n=200) | 0.035 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 128× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | la | initia | puesta | 1442 | 41 | 1084 ± 117 (n=200) | 0.035 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 128× okar→inti, 67× dor→ii, 58× kar→nti |
| abreviada | fwd | la | inicio | puesta | 1427 | 38 | 1084 ± 117 (n=200) | 0.035 | a→i d→∅ k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→io, 128× okar→inio, 67× dor→io, 58× kar→nio |
| abreviada | fwd | vec | inicio | puesta | 1402 | 26 | 1053 ± 100 (n=200) | 0.035 | a→i d→c k→∅ o→i r→o | 367× or→io, 339× ar→io, 291× dar→cio, 128× okar→iio, 67× dor→cio, 58× kar→io |
| verbosa | fwd | osp_xv | llaues | quitada | 1386 | 15 | 817 ± 308 (n=200) | 0.035 | a→∅ d→au k→∅ o→l r→es | 372× or→les, 345× ar→es, 293× dar→aues, 144× r→es, 129× okar→les, 58× kar→es |
| abreviada | fwd | la_rit | initia | quitada | 1146 | 21 | 892 ± 203 (n=200) | 0.035 | a→i d→∅ k→n o→i r→a | 372× or→ia, 345× ar→ia, 293× dar→ia, 67× dor→ia, 16× rar→aia, 15× ror→aia |
| abreviada | fwd | la_rit | initio | quitada | 1142 | 23 | 892 ± 203 (n=200) | 0.035 | a→t d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ti, 293× dar→ti, 67× dor→ii, 24× kor→nii, 9× ro→ii |
| sustitucion | rev | ca | inici | puesta | 1120 | 17 | 608 ± 263 (n=200) | 0.035 | a→n d→∅ k→c o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 15× ror→iii, 9× or→ii |
| anagrama | fwd | osp_med | llaues | quitada | 1445 | 42 | 1067 ± 296 (n=200) | 0.040 | a→u d→s k→e o→l r→a | 372× or→la, 345× ar→ua, 293× dar→sua, 129× okar→leua, 67× dor→sla, 58× kar→eua |
| abreviada | fwd | osp_med | llaue | quitada | 1403 | 31 | 1017 ± 176 (n=200) | 0.040 | a→u d→a k→∅ o→l r→e | 372× or→le, 345× ar→ue, 293× dar→aue, 129× okar→lue, 67× dor→ale, 58× kar→ue |
| abreviada | fwd | osp_med | llaues | puesta | 1386 | 31 | 1060 ± 106 (n=200) | 0.040 | a→u d→a k→∅ o→l r→e | 367× or→le, 339× ar→ue, 291× dar→aue, 128× okar→lue, 67× dor→ale, 58× kar→ue |
| abreviada | fwd | la_rit | inicio | quitada | 1115 | 19 | 892 ± 203 (n=200) | 0.040 | a→i d→∅ k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→io, 67× dor→io, 9× ro→oi, 7× ok→in |
| abreviada | fwd | it | inizio | quitada | 1442 | 37 | 1095 ± 108 (n=200) | 0.045 | a→i d→∅ k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→io, 129× okar→inio, 67× dor→io, 58× kar→nio |
| abreviada | fwd | it | inicio | quitada | 1442 | 37 | 1095 ± 108 (n=200) | 0.045 | a→i d→∅ k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→io, 129× okar→inio, 67× dor→io, 58× kar→nio |
| anagrama | fwd | osp_med | llaues | puesta | 1425 | 41 | 1062 ± 287 (n=200) | 0.045 | a→u d→s k→e o→l r→a | 367× or→la, 339× ar→ua, 291× dar→sua, 128× okar→leua, 67× dor→sla, 58× kar→eua |
| verbosa | fwd | osp_med | llaues | quitada | 1396 | 16 | 894 ± 277 (n=200) | 0.045 | a→es d→u o→la ok→l r→∅ | 372× or→la, 345× ar→es, 293× dar→ues, 161× o→la, 129× okar→les, 32× okor→lla |
| verbosa | fwd | osp_xv | llaues | puesta | 1369 | 14 | 866 ± 304 (n=200) | 0.045 | a→∅ d→au k→∅ o→l r→es | 367× or→les, 339× ar→es, 291× dar→aues, 144× r→es, 128× okar→les, 58× kar→es |
| abreviada | rev | la_rit | incipit | quitada | 1279 | 17 | 876 ± 232 (n=200) | 0.045 | a→n d→c k→∅ o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→inc, 129× rako→ini, 58× rak→in, 24× rok→ii |
| abreviada | rev | la_rit | incipit | puesta | 1263 | 17 | 856 ± 223 (n=200) | 0.045 | a→n d→c k→∅ o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→inc, 128× rako→ini, 58× rak→in, 26× rok→ii |
| abreviada | rev | la_rit | initium | puesta | 1200 | 20 | 856 ± 223 (n=200) | 0.045 | a→n d→∅ k→t o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 58× rak→int, 20× rado→ini |
| sustitucion | rev | ca | inici | quitada | 1136 | 17 | 637 ± 279 (n=200) | 0.045 | a→n d→∅ k→c o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→in, 67× rod→ii, 15× ror→iii, 9× roro→iiii |
| abreviada | fwd | la_rit | initia | puesta | 1134 | 21 | 880 ± 212 (n=200) | 0.045 | a→i d→∅ k→n o→i r→a | 367× or→ia, 339× ar→ia, 291× dar→ia, 67× dor→ia, 16× rar→aia, 15× ror→aia |
| abreviada | fwd | la_rit | initio | puesta | 1132 | 23 | 880 ± 212 (n=200) | 0.045 | a→t d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ti, 291× dar→ti, 67× dor→ii, 26× kor→nii, 9× ro→ii |
| abreviada | fwd | vec | inicio | quitada | 1419 | 26 | 1070 ± 108 (n=200) | 0.050 | a→i d→c k→∅ o→i r→o | 372× or→io, 345× ar→io, 293× dar→cio, 129× okar→iio, 67× dor→cio, 58× kar→io |
| abreviada | fwd | gl_pt_xv | inicio | puesta | 1405 | 27 | 1092 ± 88 (n=200) | 0.050 | a→i d→c k→∅ o→i r→o | 367× or→io, 339× ar→io, 291× dar→cio, 128× okar→iio, 67× dor→cio, 58× kar→io |
| anagrama | fwd | osp_xv | llaues | quitada | 1394 | 28 | 1002 ± 275 (n=200) | 0.050 | a→u d→s k→a o→l r→e | 372× or→le, 345× ar→ue, 293× dar→sue, 129× okar→laue, 67× dor→sle, 58× kar→aue |
| abreviada | fwd | vec | inizio | puesta | 1273 | 37 | 1053 ± 100 (n=200) | 0.050 | a→i d→∅ k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→io, 67× dor→io, 58× kar→nio, 26× kor→nio |
| abreviada | fwd | ca | inici | puesta | 1189 | 26 | 1049 ± 121 (n=200) | 0.050 | a→c d→∅ k→n o→i r→i | 367× or→ii, 339× ar→ci, 291× dar→ci, 67× dor→ii, 20× odar→ici, 16× rar→ici |
| abreviada | fwd | gl_pt_xv | comecamento | puesta | 1478 | 41 | 1174 ± 156 (n=200) | 0.055 | a→n d→a k→o o→c r→o | 367× or→co, 339× ar→no, 291× dar→ano, 128× okar→cono, 67× dor→aco, 58× kar→ono |
| verbosa | rev | vec | chiaue | quitada | 1474 | 16 | 1169 ± 198 (n=200) | 0.055 | a→ch d→i ko→e o→au r→∅ | 372× ro→au, 345× ra→ch, 293× rad→chi, 161× o→au, 129× rako→che, 67× rod→aui |
| abreviada | fwd | la | inicium | quitada | 1407 | 37 | 1112 ± 111 (n=200) | 0.055 | a→i d→∅ k→n o→i r→m | 372× or→im, 345× ar→im, 293× dar→im, 129× okar→inim, 67× dor→im, 58× kar→nim |
| abreviada | fwd | gmh | slussel | quitada | 1297 | 28 | 1073 ± 112 (n=200) | 0.055 | a→e d→s k→∅ o→s r→l | 372× or→sl, 345× ar→el, 293× dar→sel, 129× okar→sel, 58× kar→el, 24× kor→sl |
| abreviada | fwd | vec | inizio | quitada | 1290 | 38 | 1070 ± 108 (n=200) | 0.055 | a→i d→∅ k→n o→i r→o | 372× or→io, 345× ar→io, 293× dar→io, 67× dor→io, 58× kar→nio, 24× kor→nio |
| abreviada | rev | la_rit | initium | quitada | 1217 | 20 | 876 ± 232 (n=200) | 0.055 | a→n d→∅ k→t o→i r→i | 372× ro→ii, 345× ra→in, 293× rad→in, 67× rod→ii, 58× rak→int, 21× rado→ini |
| abreviada | fwd | ca | inici | quitada | 1209 | 26 | 1063 ± 129 (n=200) | 0.055 | a→c d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ci, 293× dar→ci, 67× dor→ii, 21× odar→ici, 16× rar→ici |
| abreviada | fwd | la_rit | inicio | puesta | 1103 | 19 | 880 ± 212 (n=200) | 0.055 | a→i d→∅ k→n o→i r→o | 367× or→io, 339× ar→io, 291× dar→io, 67× dor→io, 9× ro→oi, 7× ok→in |
| abreviada | rev | gmh | erste | puesta | 1082 | 46 | 943 ± 181 (n=200) | 0.055 | a→r d→s k→t o→∅ r→e | 339× ra→er, 291× rad→ers, 128× rako→ert, 67× rod→es, 58× rak→ert, 32× roko→et |
| verbosa | fwd | osp_med | llaues | puesta | 1381 | 16 | 879 ± 299 (n=200) | 0.060 | a→es d→u o→la ok→l r→∅ | 367× or→la, 339× ar→es, 291× dar→ues, 160× o→la, 128× okar→les, 32× okor→lla |
| anagrama | fwd | osp_xv | llaues | puesta | 1381 | 28 | 981 ± 282 (n=200) | 0.060 | a→u d→s k→a o→l r→e | 367× or→le, 339× ar→ue, 291× dar→sue, 128× okar→laue, 67× dor→sle, 58× kar→aue |
| abreviada | fwd | gmh | slussel | puesta | 1280 | 27 | 1049 ± 133 (n=200) | 0.060 | a→e d→s k→∅ o→s r→l | 367× or→sl, 339× ar→el, 291× dar→sel, 128× okar→sel, 58× kar→el, 26× kor→sl |
| abreviada | fwd | ca | inicio | quitada | 1209 | 26 | 1075 ± 120 (n=200) | 0.060 | a→c d→∅ k→n o→i r→i | 372× or→ii, 345× ar→ci, 293× dar→ci, 67× dor→ii, 21× odar→ici, 16× rar→ici |
| abreviada | rev | ca | inici | puesta | 1135 | 22 | 1032 ± 118 (n=200) | 0.060 | a→n d→∅ k→c o→i r→i | 367× ro→ii, 339× ra→in, 291× rad→in, 67× rod→ii, 15× ror→iii, 9× or→ii |
