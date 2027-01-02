# E129 · Anillos por pares/impares y por posición: criptograma sobre rótulos (ideas del usuario 2027-01-01)

Solucionador de criptogramas con poda (haz de 300, el rótulo con menos candidatos primero): nº de rótulos que son palabra EXACTA del léxico, frente a colecciones markov1 con los mismos largos resueltas igual. Control positivo (f67r2, la): sustitución simple y anillos fáciles recuperan 17-20/20; anillos libres a medias; con TERMINACIÓN inventa lecturas (13-15 'palabras', 0-2 verdaderas): ahí no cuenta como señal.

522 pruebas; p ≤ 0,05 en 41 (por azar ≈ 26.1); p ≤ 0,01 en 0 (≈ 5.2).

| colección | lengua | letra alta | sentido | horario | anillo | term. | exactas | nulos | máx nulo | p | giros | lecturas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f67r2_rueda | osp_med | puesta | rev | ext_med | libre |  | 14/20 | 9.97 ± 1.02 | 12 | 0.032 | [0, 0] | casadas casar passada pasada · · · · sera · casada casada cras casas assi casada · auras cada para |
| f67r2_rueda | osp_med | quitada | rev | ext_med | libre |  | 14/20 | 10.1 ± 1.35 | 13 | 0.032 | [0, 0] | casadas casar passada pasada · · · · sera · casada casada cras casas asi casada · auras cada para |
| f67r2_rueda | it | puesta | rev | palabra_par | libre | sí | 14/20 | 10.1 ± 1.25 | 13 | 0.032 | [0, 0] | · douersi disdice · · · · auuerra cede · uedere douere udire douere ella douere debole ardore uice lode |
| f67r2_rueda | osp_xv | puesta | rev | palabra_par | libre | sí | 14/20 | 10.27 ± 1.18 | 13 | 0.032 | [0, 0] | · sacando murmurar · · · · alcanzar rara · camara sacaua crudo sacado assi sacaua raposa ayrado cura casa |
| f67r2_rueda | osp_med | quitada | rev | palabra_par | libre | sí | 14/20 | 10.17 ± 1.04 | 12 | 0.032 | [0, 0] | deuedes senores · · · · auedes senores omnes · deuedes senores diera senora mundo senores despues senera · ueses |
| f67r2_rueda | osp_med | quitada | rev | fin_resto | libre |  | 13/20 | 8.67 ± 1.16 | 11 | 0.032 | [0, 0] | mananas mando · · · · · · cura manana manana manana mias manas una manana · ueras maca fama |
| f67r2_rueda | osp_med | puesta | rev | ini_resto | facil |  | 13/20 | 9.3 ± 0.86 | 11 | 0.032 | [0, 12] | casadas casas · · · espada · · fria · casada casada cras casas esso casada · erias casa papa |
| f67r2_rueda | la | quitada | rev | palabra_par | libre | sí | 13/20 | 10.13 ± 1.02 | 12 | 0.032 | [0, 0] | · dixerunt · · attendit · · dixerunt dabit · dederit dixerit · debet autem dixerit negauit dixit dedit uidit |
| f67r2_rueda | osp_xv | quitada | rev | ini_resto | libre | sí | 13/20 | 9.73 ± 1.06 | 12 | 0.032 | [0, 0] | paladar passado passaren · · espada · · para · pasada pasada plata · ella pasada · errata para capa |
| f67r2_rueda | it | quitada | rev | ext_med | libre |  | 12/20 | 9.6 ± 1.08 | 11 | 0.032 | [0, 0] | · uenne uendere uenere accende · · · come · uedere uenere · · era uenere uenire · uere aere |
| f67r2_rueda | osp_xv | puesta | rev | palabra_par | libre |  | 12/20 | 9.27 ± 1.09 | 11 | 0.032 | [0, 0] | · · murmura · · · · senores rara · camara donoso · dolor assi donoso raposa senor cura todo |
| f67r2_rueda | osp_xv | quitada | fwd | fin_resto | libre |  | 12/20 | 8.73 ± 1.09 | 11 | 0.032 | [0, 0] | · dudas · aradas · · · · alas · aradas aradas mais · uua aradas auiuas malla amas acad |
| f67r2_rueda | osp_med | puesta | rev | uno | facil |  | 12/20 | 8.07 ± 1.15 | 11 | 0.032 | [0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | osp_xv | puesta | rev | letra_par | facil |  | 12/20 | 9.37 ± 0.87 | 11 | 0.032 | [0, 21] | moradas morir · · · · · · · · manada morada muro morar hora morada ramera honor mora toma |
| f67r2_rueda | osp_xv | quitada | rev | letra_par | facil |  | 12/20 | 9.27 ± 0.96 | 11 | 0.032 | [0, 21] | moradas morir · · · · · · · · manada morada muro morar por morada ramera pauor mora toma |
| f67r2_rueda | osp_med | puesta | rev | letra_par | facil |  | 12/20 | 8.73 ± 0.89 | 11 | 0.032 | [0, 0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | osp_med | puesta | rev | palabra_par | facil |  | 12/20 | 7.67 ± 0.98 | 10 | 0.032 | [0, 0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | osp_med | puesta | rev | ext_med | facil |  | 12/20 | 8.37 ± 0.95 | 10 | 0.032 | [0, 0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | osp_med | puesta | rev | fin_resto | facil |  | 12/20 | 8.7 ± 0.94 | 11 | 0.032 | [0, 0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | la | puesta | rev | palabra_par | libre | sí | 12/20 | 9.87 ± 0.81 | 11 | 0.032 | [0, 0] | · uocauit perpeti uocaui · · speret · · · peperit uocauit puerum · illi uocauit · ipsorum petit nouit |
| f67r2_rueda | it | quitada | rev | ini_resto | libre | sí | 12/20 | 9.1 ± 0.79 | 11 | 0.032 | [0, 0] | · tenebre tennero tenero auuenne · · · cose · tenere tenere · · ella tenere debole esser · aere |
| f67r2_rueda | osp_xv | puesta | rev | ini_resto | libre | sí | 12/20 | 9.27 ± 1.12 | 11 | 0.032 | [0, 0] | · pensar centeno · assentaos · atenas · todas · patadas penadas · pasan assi penadas · anden penas · |
| f67r2_rueda | osp_xv | quitada | fwd | fin_resto | libre | sí | 12/20 | 9.1 ± 1.33 | 11 | 0.032 | [0, 0] | · dudas · aradas · · · · acad · aradas aradas mais · uuas aradas auiuas macias amas acad |
| f67r2_rueda | osp_xv | puesta | rev | uno | facil |  | 11/20 | 7.77 ± 0.99 | 10 | 0.032 | [0] | paladar pasos · · · espada · · sera · pasada pasada pias · ella pasada · · pasa capa |
| f67r2_rueda | osp_med | puesta | fwd | fin_resto | libre |  | 11/20 | 8.63 ± 1.11 | 10 | 0.032 | [0, 0] | · dedes · · · · · · ante · asadas ayades ueas · ella ayades aldeas uenga aues auer |
| f67r2_rueda | it | puesta | rev | fin_resto | facil |  | 11/20 | 8.77 ± 0.88 | 10 | 0.032 | [0, 14] | uoltato · · · · · · · taci · · uostri uuoi uolti alla uostri strali ancoi uoti noui |
| f67r2_rueda | osp_xv | puesta | rev | palabra_par | facil |  | 11/20 | 7.97 ± 0.84 | 10 | 0.032 | [0, 0] | paladar pasos · · · espada · · sera · pasada pasada pias · ella pasada · · pasa capa |
| f67r2_rueda | vec | puesta | rev | fin_resto | libre | sí | 11/20 | 8.57 ± 0.99 | 10 | 0.032 | [0, 0] | doloroso dolce · · · · · · uere · dolore dolore · dolore ella dolore · errore doue code |
| f67r2_rueda | vec | quitada | rev | fin_resto | libre | sí | 11/20 | 8.3 ± 0.97 | 10 | 0.032 | [0, 0] | doloroso dolce · · · · · · uere · dolore dolore · dolore elo dolore · errore doue code |
| f67r2_rueda | osp_med | puesta | rev | uno | facil | sí | 11/20 | 8.13 ± 0.96 | 10 | 0.032 | [0] | · partes garganta · · · · · nada · pagada paraua plan pasan assi paraua · andan · papa |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | facil | sí | 11/20 | 8.07 ± 0.89 | 9 | 0.032 | [0, 6] | · tenente · tenente · · · · · tenente tenente tenente tres · annus tenente tenente agnes · mente |
| f67r2_rueda | la | quitada | rev | uno | facil |  | 10/20 | 7.77 ± 0.88 | 9 | 0.032 | [0] | · domum · · · · · · siti · didici domini duos donis · domini diuini istos · fodi |
| f67r2_rueda | la_rit | quitada | rev | letra_par | libre |  | 10/20 | 8.07 ± 0.63 | 9 | 0.032 | [0, 0] | · dicere · · · · pluere · sine · · dicere deus · ora dicere terrae omnis · fide |
| f67r2_rueda | ca | puesta | fwd | uno | facil |  | 10/20 | 7.47 ± 0.99 | 9 | 0.032 | [0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | la | puesta | rev | palabra_par | facil |  | 10/20 | 7.73 ± 0.85 | 9 | 0.032 | [0, 0] | · domum · · · · · · sagi · didici domini duos donis anni domini diuini · · fodi |
| f67r2_rueda | it | puesta | fwd | palabra_par | facil |  | 10/20 | 7.87 ± 0.81 | 9 | 0.032 | [0, 0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | vec | quitada | rev | ext_med | facil |  | 10/20 | 8.23 ± 0.84 | 9 | 0.032 | [0, 9] | · uiuere · · · · · · ello · ueneno uiuero uoie · uoy uiuero · uelie uiuo tilo |
| f67r2_rueda | ca | puesta | fwd | palabra_par | facil |  | 10/20 | 7.63 ± 0.66 | 9 | 0.032 | [0, 0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | libre | sí | 10/20 | 7.23 ± 1.09 | 9 | 0.032 | [0, 0] | satanam sancte · · · · · · uitae satanam satanae sanatae suam · ita sanatae · istam · · |
| f67r2_rueda | la_rit | quitada | rev | ext_med | facil |  | 9/20 | 7.13 ± 0.81 | 8 | 0.032 | [0, 22] | seculum · · · · · iterum · suis · · seruos spes secus sca seruos · · · deus |
| f67r2_rueda | vec | puesta | rev | palabra_par | facil |  | 9/20 | 7.07 ± 0.68 | 8 | 0.032 | [0, 0] | · · · · · · · · lece · uedere uolere uuol · ella uolere legale · uole doue |
| f67r2_rueda | ca | quitada | rev | palabra_par | libre | sí | 14/20 | 10.37 ± 1.28 | 14 | 0.065 | [0, 0] | merexer tenen retretes · · · · banderes tenia · merexia tendria · tenda eren tendria tendria bonea metia metia |
| f67r2_rueda | osp_xv | quitada | rev | palabra_par | libre | sí | 13/20 | 9.97 ± 1.33 | 14 | 0.065 | [0, 0] | penadas palabra · · arreglar · llegar palabras lugar · paladar paladar · pagar unas paladar · pagar pelar · |
| f67r2_rueda | vec | quitada | fwd | palabra_par | libre | sí | 13/20 | 9.73 ± 1.48 | 13 | 0.065 | [0, 0] | · esere contento couerto · · spento · poco · · uiuere onze tuore ffare uiuere · trouare pone uerso |
| f67r2_rueda | osp_med | quitada | rev | ini_resto | libre | sí | 13/20 | 9.57 ± 1.45 | 13 | 0.065 | [0, 0] | casadas casado passada pasada · · · · mata · casada casada cuando · esto casada · estando cada para |
| f67r2_rueda | la | puesta | fwd | palabra_par | libre |  | 12/20 | 9.7 ± 1.22 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere illa uiuere · fruar · uero |
| f67r2_rueda | la | quitada | fwd | palabra_par | libre |  | 12/20 | 9.4 ± 1.11 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere · uiuere inquit fruar · uero |
| f67r2_rueda | it | puesta | rev | ini_resto | libre |  | 12/20 | 8.97 ± 1.33 | 12 | 0.065 | [0, 0] | · · uendere uenere attender · · · fede · uedere uenere · · anni uenere femine arder uere aere |
| f67r2_rueda | osp_med | quitada | rev | palabra_par | libre |  | 12/20 | 9.7 ± 1.16 | 12 | 0.065 | [0, 0] | · · · · · · agenas senales suya · pagada manana pues malas uee manana · solas pesa fama |
| f67r2_rueda | osp_med | quitada | rev | letra_par | facil |  | 12/20 | 8.8 ± 1.22 | 12 | 0.065 | [0, 12] | mananas manana · · · tamana manana · · · manana manana mana · tan manana · toman mana fama |
| f67r2_rueda | osp_med | quitada | fwd | fin_resto | libre |  | 11/20 | 8.83 ± 1.16 | 11 | 0.065 | [0, 0] | dauales dedes · · · · · · ante · · ayades ueas · lla ayades aldeas uenga aues auer |
| f67r2_rueda | osp_xv | puesta | rev | ext_med | facil |  | 11/20 | 8.6 ± 0.92 | 11 | 0.065 | [0, 0] | paladar pasos · · · espada · · sera · pasada pasada pias · ella pasada · · pasa capa |
| f67r2_rueda | osp_xv | puesta | rev | fin_resto | facil |  | 11/20 | 8.67 ± 0.87 | 11 | 0.065 | [0, 0] | paladar pasos · · · espada · · sera · pasada pasada pias · ella pasada · · pasa capa |
| f67r2_rueda | vec | puesta | rev | ini_resto | libre | sí | 11/20 | 8.87 ± 0.92 | 11 | 0.065 | [0, 0] | · metili mettere metile · · · · meti · mitili metili miele · illi metili fiioli · · meti |
| f67r2_rueda | osp_med | quitada | rev | uno | facil | sí | 11/20 | 8.37 ± 1.02 | 11 | 0.065 | [0] | deuedes deuedes · · · · · · dades · deuedes deuedes diese deuese auia deuedes · · dedes dedes |
| f67r2_rueda | la_rit | puesta | rev | ext_med | facil | sí | 11/20 | 8.47 ± 1.02 | 11 | 0.065 | [0, 6] | · tenente · tenente · · · · · tenente tenente tenente tres · annus tenente tenente agnes · mente |
| f67r2_rueda | la | puesta | rev | uno | facil |  | 10/20 | 7.63 ± 1.05 | 10 | 0.065 | [0] | · domum · · · · · · sagi · didici domini duos donis anni domini diuini · · fodi |
| f67r2_rueda | vec | quitada | fwd | uno | facil |  | 10/20 | 7.37 ± 0.91 | 10 | 0.065 | [0] | · esere · uiuere · · · · uiua · · uiuere arme autre ttu uiuere · · uare uero |
| f67r2_rueda | la | puesta | rev | fin_resto | facil |  | 10/20 | 8.2 ± 0.79 | 10 | 0.065 | [0, 0] | · domum · · · · · · sagi · didici domini duos donis anni domini diuini · · fodi |
| f67r2_rueda | la | quitada | rev | palabra_par | facil |  | 10/20 | 7.6 ± 1.02 | 10 | 0.065 | [0, 0] | · domum · · · · · · siti · didici domini duos donis · domini diuini istos · fodi |
| f67r2_rueda | osp_xv | quitada | rev | palabra_par | facil |  | 10/20 | 8.0 ± 0.97 | 11 | 0.065 | [0, 0] | paredes parar · · · · · arreada sabe · · parece pias pares · parece · ambas pase · |
| f67r2_rueda | vec | quitada | fwd | palabra_par | facil |  | 10/20 | 7.53 ± 0.85 | 10 | 0.065 | [0, 0] | · esere · uiuere · · · · uiua · · uiuere arme autre ttu uiuere · · uare uero |
| f67r2_rueda | osp_med | quitada | rev | palabra_par | facil |  | 10/20 | 7.77 ± 0.84 | 10 | 0.065 | [0, 0] | casadas casas · · · · · · sana · casada casada cras casas · casada · · casa caca |
| f67r2_rueda | osp_xv | puesta | rev | uno | facil | sí | 10/20 | 7.87 ± 1.02 | 10 | 0.065 | [0] | · curar murmura · · · · · rara · camara curada cruda casada assi curada · · cura · |
| f67r2_rueda | ca | puesta | fwd | uno | facil | sí | 10/20 | 8.0 ± 0.93 | 10 | 0.065 | [0] | · · · acabant · · · · anaua · acabada acabada tarda · ella acabada aludaren tanta · amat |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | facil | sí | 10/20 | 7.17 ± 1.07 | 10 | 0.065 | [0, 16] | satanam sancte · · · · · · uitae satanam satanae sanatae suam · item sanatae · istam · · |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | libre |  | 9/20 | 7.07 ± 0.85 | 9 | 0.065 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · est facias · eruas · · |
| f67r2_rueda | la_rit | puesta | rev | uno | facil | sí | 9/20 | 6.7 ± 0.97 | 9 | 0.065 | [0] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · annus satanae · aquae · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | facil | sí | 9/20 | 7.17 ± 0.86 | 9 | 0.065 | [0, 0] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · ante satanae · aquae · · |
| f67r2_rueda | vec | puesta | rev | letra_par | libre | sí | 14/20 | 10.63 ± 1.52 | 14 | 0.097 | [0, 0] | pouereto podere · · cocodollo sapore cotale · male · peuere podere potro pouero soura podere uedoue · pome · |
| f67r2_rueda | osp_med | puesta | rev | letra_par | libre | sí | 13/20 | 11.13 ± 1.23 | 14 | 0.097 | [0, 0] | mananas manera · · · · maneras canauera cosa · manana manana mundo · conde manana · casado maca fama |
| f67r2_rueda | it | puesta | rev | palabra_par | libre |  | 12/20 | 9.6 ± 1.38 | 12 | 0.097 | [0, 0] | · · disdire · · · · allotta rege · uedere coloro udir color ella coloro debole ancor · poco |
| f67r2_rueda | it | puesta | rev | ext_med | libre |  | 12/20 | 9.6 ± 1.08 | 12 | 0.097 | [0, 0] | · uenne uendere uenere attender · · · nome · uedere uenere · uelen ella uenere · · uere aere |
| f67r2_rueda | osp_xv | quitada | rev | ext_med | libre |  | 12/20 | 9.67 ± 1.11 | 12 | 0.097 | [0, 0] | paladar passo passada pasada · · · · sera · pasada pasada pias · ali pasada · atras · para |
| f67r2_rueda | osp_med | puesta | rev | ini_resto | libre |  | 12/20 | 9.47 ± 1.18 | 12 | 0.097 | [0, 0] | casadas · passara pasada · · · · para · casada casada · casar assi casada raposa · cara para |
| f67r2_rueda | it | puesta | rev | ini_resto | libre | sí | 12/20 | 9.87 ± 1.26 | 12 | 0.097 | [0, 0] | · uenire rendero · attender · · · come · uedere uenere · ueleno alla uenere · almeno uere aere |
| f67r2_rueda | ca | quitada | fwd | ext_med | libre | sí | 12/20 | 9.73 ± 1.29 | 12 | 0.097 | [0, 0] | reberen foren guerres · · · · · armes · aberen aberen · feren pres aberen · ferres auen aren |
| f67r2_rueda | it | puesta | fwd | fin_resto | libre |  | 11/20 | 8.7 ± 1.24 | 12 | 0.097 | [0, 0] | dauanti · attenti auanti · · · · amar · · auanti · tanti anni auanti animal · atti alto |
| f67r2_rueda | it | quitada | rev | fin_resto | facil |  | 11/20 | 9.17 ± 0.86 | 11 | 0.097 | [0, 14] | uoltato · · · · · · · taci · · uostri uuoi uolti ala uostri strali ancoi uoti noui |
| f67r2_rueda | osp_xv | puesta | rev | fin_resto | libre | sí | 11/20 | 8.9 ± 1.27 | 12 | 0.097 | [0, 0] | paladar parte garganta · · · · · nero · pagado parado plata · ella parado · errata pano · |
| f67r2_rueda | osp_xv | quitada | rev | fin_resto | libre | sí | 11/20 | 9.0 ± 1.15 | 11 | 0.097 | [0, 0] | paladar parte garganta · · · · · nero · pagado parado plata · ella parado · errata pano · |
| f67r2_rueda | it | puesta | fwd | uno | facil |  | 10/20 | 7.7 ± 1.07 | 10 | 0.097 | [0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | la | puesta | fwd | ext_med | facil |  | 10/20 | 8.37 ± 0.84 | 10 | 0.097 | [0, 17] | · mitis sciatis statis · · · · · statis · statis uias · tuus statis · uiris scis · |
| f67r2_rueda | la | puesta | fwd | fin_resto | facil |  | 10/20 | 8.47 ± 0.85 | 10 | 0.097 | [0, 17] | · bibat · amabat · · · · anae · amabat amabat · · tuus amabat audiat manus amat · |
| f67r2_rueda | it | puesta | fwd | ext_med | facil |  | 10/20 | 8.53 ± 0.81 | 11 | 0.097 | [0, 0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | osp_xv | quitada | rev | ext_med | facil |  | 10/20 | 8.33 ± 0.7 | 10 | 0.097 | [0, 0] | paredes parar · · · · · arreada sabe · · parece pias pares · parece · ambas pase · |
| f67r2_rueda | osp_med | puesta | fwd | uno | facil | sí | 10/20 | 8.47 ± 1.06 | 12 | 0.097 | [0] | · · · acabado · · · · ayades · acabado acabado mando · ella acabado alabado · amado atal |
| f67r2_rueda | la_rit | puesta | rev | letra_par | facil | sí | 10/20 | 7.7 ± 1.07 | 10 | 0.097 | [0, 15] | locutus locutus · locutus · · · · cuius · · locutus · locutus escam locutus · · locus solus |
| f67r2_rueda | la_rit | quitada | rev | ext_med | facil | sí | 10/20 | 8.1 ± 1.04 | 10 | 0.097 | [0, 3] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · ante satanae · aquae · papae |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | libre |  | 9/20 | 7.33 ± 0.87 | 9 | 0.097 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · esse facias · eruas · · |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | libre |  | 9/20 | 7.17 ± 1.1 | 11 | 0.097 | [0, 0] | aeterne migne · · · · regnat · uiam eterne · · ante · ora · · anima · ueni |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | facil | sí | 9/20 | 7.27 ± 0.77 | 9 | 0.097 | [0, 0] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · annus satanae · aquae · · |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | facil | sí | 9/20 | 7.37 ± 0.8 | 9 | 0.097 | [0, 16] | · sancte · · · · · · uitae satanam satanae sanatae suam · illum sanatae · istam · · |
| f67r2_rueda | it | quitada | fwd | ext_med | libre |  | 12/20 | 9.7 ± 1.27 | 12 | 0.129 | [0, 0] | beuendo auendo andando auendo · · · auuenia agio · · auendo odio · una auendo · · ando ando |
| f67r2_rueda | ca | quitada | rev | palabra_par | libre |  | 12/20 | 9.67 ± 1.35 | 13 | 0.129 | [0, 0] | · entrat · · offerta · · entrame tela · · entrar · entra ell entrar tailla egona feta oner |
| f67r2_rueda | la | quitada | fwd | palabra_par | libre | sí | 12/20 | 10.13 ± 1.02 | 12 | 0.129 | [0, 0] | · edere turberis frueris · · · · autem · amabat uiuere uret · uuas uiuere audiant tradas · uero |
| f67r2_rueda | ca | quitada | fwd | palabra_par | libre | sí | 12/20 | 10.17 ± 1.04 | 12 | 0.129 | [0, 0] | · · · anaren aquella · · · anaua · · anaren dels tauen lla anaren aludaren terra ades anem |
| f67r2_rueda | osp_med | quitada | fwd | palabra_par | libre | sí | 12/20 | 9.83 ± 1.39 | 13 | 0.129 | [0, 0] | · dedes · seades atreuudo · · · agora · amatar ayades · fases llos ayades alabado fechos auer · |
| f67r2_rueda | it | quitada | rev | ini_resto | libre |  | 11/20 | 9.03 ± 1.17 | 12 | 0.129 | [0, 0] | · · tennero tenero auuenne · · · cose · tenere tenere · · ell tenere fedele esser · aere |
| f67r2_rueda | osp_xv | puesta | rev | ini_resto | libre |  | 11/20 | 8.83 ± 1.37 | 12 | 0.129 | [0, 0] | paladar pasos passado pasado · · · · toda · pasada pasada · · alla pasada · andad · para |
| f67r2_rueda | ca | quitada | fwd | fin_resto | libre |  | 11/20 | 8.93 ± 1.12 | 11 | 0.129 | [0, 0] | · · · anauen aquells · · · anar · · anauen · uaien iia anauen aiudar uenia auen ades |
| f67r2_rueda | osp_med | quitada | fwd | fin_resto | facil |  | 11/20 | 9.0 ± 1.13 | 11 | 0.129 | [0, 22] | dauales leales · cuales · · · · · · · atales ueas · lla atales aldeas uenga aues auer |
| f67r2_rueda | la | quitada | fwd | ini_resto | libre | sí | 11/20 | 9.23 ± 1.09 | 11 | 0.129 | [0, 0] | dicitis estis amittit · · · nititur · super · scitis scitis uias uitis atque scitis · · · · |
| f67r2_rueda | osp_med | puesta | fwd | fin_resto | libre | sí | 11/20 | 8.7 ± 1.35 | 11 | 0.129 | [0, 0] | · dedes · · · · · · ante · asadas ayades ueas · ella ayades aldeas uenga aues auer |
| f67r2_rueda | osp_med | puesta | rev | fin_resto | libre | sí | 11/20 | 9.07 ± 1.24 | 12 | 0.129 | [0, 0] | · parte garganta · · · · · nada · pagada paraua plan pasan assi paraua · andan · papa |
| f67r2_rueda | osp_med | quitada | fwd | fin_resto | libre | sí | 11/20 | 9.1 ± 0.98 | 11 | 0.129 | [0, 0] | · dedes · · · · · · ante · asadas ayades ueas · lla ayades aldeas uenga aues auer |
| f67r2_rueda | osp_xv | quitada | rev | uno | facil |  | 10/20 | 7.77 ± 1.26 | 10 | 0.129 | [0] | paredes parar · · · · · arreada sabe · · parece pias pares · parece · ambas pase · |
| f67r2_rueda | la | puesta | rev | letra_par | facil |  | 10/20 | 8.43 ± 0.8 | 10 | 0.129 | [0, 21] | · domini · · · · · · mihi · diuini domini dari · mori domini minori · domi fodi |
| f67r2_rueda | la | quitada | fwd | ext_med | facil |  | 10/20 | 8.37 ± 0.91 | 10 | 0.129 | [0, 17] | · motus · statue · · · · suas status · status suis · bis status siloae · · saul |
| f67r2_rueda | vec | quitada | fwd | fin_resto | facil |  | 10/20 | 8.47 ± 0.81 | 11 | 0.129 | [0, 0] | · esere · uiuere · · · · uiua · · uiuere arme autre ttu uiuere · · uare uero |
| f67r2_rueda | ca | puesta | fwd | ext_med | facil |  | 10/20 | 8.5 ± 0.85 | 10 | 0.129 | [0, 0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | ca | puesta | fwd | fin_resto | facil |  | 10/20 | 8.57 ± 0.92 | 11 | 0.129 | [0, 0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | osp_xv | quitada | rev | uno | facil | sí | 10/20 | 8.27 ± 1.29 | 12 | 0.129 | [0] | · curar murmurar · · · · · reia · camara curada cruda casada esta curada · · cura · |
| f67r2_rueda | osp_med | quitada | fwd | uno | facil | sí | 10/20 | 8.2 ± 1.17 | 11 | 0.129 | [0] | · · · acabado · · · · ayades · acabado acabado mando · lla acabado alabado · amado atal |
| f67r2_rueda | la | quitada | fwd | palabra_par | facil | sí | 10/20 | 8.3 ± 1.04 | 10 | 0.129 | [0, 0] | · · amittit · · · · · itaque · initium initium mirum · uuas initium iussit mitras · igitur |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | facil | sí | 10/20 | 8.03 ± 1.11 | 11 | 0.129 | [0, 3] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · ante satanae · aquae · papae |
| f67r2_rueda | vec | quitada | rev | palabra_par | facil |  | 9/20 | 7.47 ± 0.88 | 10 | 0.129 | [0, 0] | · · · · · · · · late · uedere uolere uuol · all uolere legale · uole doue |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | libre | sí | 9/20 | 7.47 ± 0.96 | 10 | 0.129 | [0, 0] | · · · initio · · · · igitur · initio initio cito · annus initio initio · · igitur |
| f67r2_rueda | la_rit | quitada | rev | letra_par | facil | sí | 9/20 | 7.57 ± 0.88 | 10 | 0.129 | [0, 10] | satanam satanam · satanam · · · · totam · · satanam super · deus satanam sanctam · · · |
| f67r2_rueda | osp_xv | puesta | rev | letra_par | libre |  | 13/20 | 11.47 ± 1.2 | 15 | 0.161 | [0, 0] | paredes parar · · · · africa afrenta sabe · · parece para pares abre parece tendre ambas pase · |
| f67r2_rueda | osp_xv | puesta | fwd | letra_par | libre | sí | 13/20 | 11.0 ± 1.39 | 14 | 0.161 | [0, 0] | remedio · · · · abarca recibe · agora · abaiar acabar fiar · anda acabar anciano fiero amar arado |
| f67r2_rueda | la | puesta | rev | letra_par | libre |  | 12/20 | 10.73 ± 1.06 | 14 | 0.161 | [0, 0] | dominis domum · · · · fructu similis mihi · diuini domini deus · sume domini · · domi fodi |
| f67r2_rueda | it | quitada | rev | palabra_par | libre |  | 12/20 | 9.7 ± 1.37 | 12 | 0.161 | [0, 0] | · · disdire · · · · allotta rege · uedere coloro udir color ell coloro debole ancor · poco |
| f67r2_rueda | it | puesta | rev | ext_med | libre | sí | 12/20 | 10.0 ± 1.55 | 13 | 0.161 | [0, 0] | · uenne fendendo · attender · · · come · uedere uenere · ueleno alla uenere · almeno uene aere |
| f67r2_rueda | it | quitada | rev | palabra_par | libre | sí | 12/20 | 10.1 ± 1.3 | 12 | 0.161 | [0, 0] | malizia guarda · · abbaglia · · giardino maria · milizia guardia · guari alla guardia · graui · bugia |
| f67r2_rueda | osp_med | puesta | fwd | palabra_par | libre | sí | 12/20 | 9.9 ± 1.76 | 14 | 0.161 | [0, 0] | · · · · cabdillo · · palabras agora · acabado acabado · casado ellas acabado alabado cartas auido atal |
| f67r2_rueda | osp_med | quitada | rev | ini_resto | libre |  | 11/20 | 9.1 ± 1.4 | 13 | 0.161 | [0, 0] | casadas · passada pasada · · · · para · casada casada · · · casada raposa parad cada para |
| f67r2_rueda | osp_xv | puesta | rev | ini_resto | facil |  | 11/20 | 9.23 ± 1.05 | 12 | 0.161 | [0, 11] | paladar pasos · · · · · · esta · pasada pasada pias · ella pasada · estas pasa cada |
| f67r2_rueda | osp_xv | quitada | rev | ini_resto | facil |  | 11/20 | 9.17 ± 1.13 | 12 | 0.161 | [0, 19] | · manan · · · · · · nada manana manana manana mias · uee manana · uidas masa para |
| f67r2_rueda | la | puesta | rev | ini_resto | libre | sí | 11/20 | 9.3 ± 1.35 | 13 | 0.161 | [0, 0] | malitia maritus · pariter apparuit · · · eorum · · maritum · · illi maritum uitulum iurare manum · |
| f67r2_rueda | la | puesta | rev | letra_par | facil | sí | 11/20 | 9.6 ± 1.14 | 12 | 0.161 | [0, 5] | didicit dimitte dimidium · · · · · dabit · didicit dimisit dudum · uidit dimisit · urbium · uidit |
| f67r2_rueda | la | puesta | fwd | ini_resto | libre |  | 10/20 | 8.53 ± 1.23 | 12 | 0.161 | [0, 0] | uirilis estis amittit · · · · · enim · eritis eritis uias uilis illi eritis · · · · |
| f67r2_rueda | vec | puesta | fwd | ini_resto | libre |  | 10/20 | 8.27 ± 1.09 | 10 | 0.161 | [0, 0] | · danino honiini · · · · · dreo · danino danino onto · osse danino · · dono dona |
| f67r2_rueda | la | quitada | rev | letra_par | facil |  | 10/20 | 8.4 ± 0.95 | 10 | 0.161 | [0, 13] | dimisit diuini · · · · · · esti · dimisi diuini deus · eam diuini · · diei uidi |
| f67r2_rueda | la | quitada | rev | fin_resto | facil |  | 10/20 | 8.37 ± 0.95 | 10 | 0.161 | [0, 0] | · domum · · · · · · siti · didici domini duos donis · domini diuini istos · fodi |
| f67r2_rueda | it | quitada | fwd | ext_med | facil |  | 10/20 | 8.6 ± 0.99 | 12 | 0.161 | [0, 8] | · taglia · luglio · · · · poca · · paglia aita · nel paglia pelago · pria pria |
| f67r2_rueda | osp_xv | quitada | fwd | fin_resto | facil |  | 10/20 | 8.87 ± 0.81 | 11 | 0.161 | [0, 22] | paladar tratar · · · · · · alta · alabar acatar caer · · acatar adorar calor · atar |
| f67r2_rueda | ca | puesta | fwd | letra_par | facil |  | 10/20 | 8.5 ± 0.85 | 10 | 0.161 | [0, 0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | osp_med | quitada | rev | ext_med | facil |  | 10/20 | 8.5 ± 0.96 | 11 | 0.161 | [0, 0] | casadas casas · · · · · · sana · casada casada cras casas · casada · · casa caca |
| f67r2_rueda | osp_med | quitada | rev | fin_resto | facil |  | 10/20 | 8.73 ± 0.93 | 11 | 0.161 | [0, 0] | casadas casas · · · · · · sana · casada casada cras casas · casada · · casa caca |
| f67r2_rueda | la | quitada | fwd | uno | facil | sí | 10/20 | 8.27 ± 1.06 | 11 | 0.161 | [0] | · · amittit · · · · · itaque · initium initium mirum · uuas initium iussit mitras · igitur |
| f67r2_rueda | osp_xv | quitada | fwd | uno | facil | sí | 10/20 | 8.37 ± 1.22 | 11 | 0.161 | [0] | · · · · · · · · antes · acabado acabado mando · uuas acabado auisado mandas amado acad |
| f67r2_rueda | ca | quitada | rev | uno | facil | sí | 10/20 | 8.1 ± 1.14 | 11 | 0.161 | [0] | perduda pendre · · essencia · · · deuia perduda · pendria · perdia eren pendria · enueia · · |
| f67r2_rueda | la | quitada | fwd | fin_resto | facil | sí | 10/20 | 8.47 ± 0.88 | 10 | 0.161 | [0, 21] | · rerum stuprum suarum · · · · absque · · alarum tuum · uuas alarum auream · · apud |
| f67r2_rueda | vec | quitada | rev | uno | facil |  | 9/20 | 7.07 ± 1.06 | 9 | 0.161 | [0] | · · · · · · · · late · uedere uolere uuol · all uolere legale · uole doue |
| f67r2_rueda | vec | puesta | rev | fin_resto | facil |  | 9/20 | 7.63 ± 0.75 | 9 | 0.161 | [0, 0] | · · · · · · · · lece · uedere uolere uuol · ella uolere legale · uole doue |
| f67r2_rueda | la_rit | quitada | rev | uno | facil | sí | 9/20 | 6.77 ± 1.23 | 9 | 0.161 | [0] | sanatae satanam · · · · · · · sanatae sanatae satanae suae · ante satanae · aquae · · |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | facil | sí | 9/20 | 7.7 ± 1.07 | 12 | 0.161 | [0, 12] | · · · erroris · · · · eorum · erroris erroris artis · erat erroris erroris · · eorum |
| f67r2_rueda | la_rit | puesta | rev | letra_par | facil |  | 8/20 | 6.93 ± 0.57 | 8 | 0.161 | [0, 21] | · · · dicere · · · · rege · · dicere domo · hora dicere decore · · fide |
| f67r2_rueda | ca | puesta | fwd | palabra_par | libre |  | 11/20 | 9.4 ± 1.25 | 12 | 0.194 | [0, 0] | · · · anaren · · · · amic · acabat anaren cort tauen iiii anaren aiudar terra · anem |
| f67r2_rueda | osp_med | quitada | rev | ini_resto | facil |  | 11/20 | 9.37 ± 1.25 | 12 | 0.194 | [0, 9] | casadas casas · casado · · · · cosa · casada casada cras casas · casada · · casa casa |
| f67r2_rueda | osp_xv | quitada | fwd | ext_med | libre | sí | 11/20 | 9.33 ± 1.16 | 12 | 0.194 | [0, 0] | reuesar andar guardar · · · · · quien · querer quedar caer · usar quedar · causar · qual |
| f67r2_rueda | osp_med | quitada | rev | uno | facil |  | 10/20 | 7.93 ± 1.34 | 11 | 0.194 | [0] | casadas casas · · · · · · sana · casada casada cras casas · casada · · casa caca |
| f67r2_rueda | la | quitada | fwd | ini_resto | facil |  | 10/20 | 8.67 ± 0.75 | 10 | 0.194 | [0, 10] | · parere · · · · · · caro curare curare carere · · per carere celare · core cera |
| f67r2_rueda | la | quitada | rev | ext_med | facil |  | 10/20 | 8.83 ± 0.78 | 11 | 0.194 | [0, 22] | · saluti · · · · · salutis suis · suauis saluos suas sumus · saluos · scias · laus |
| f67r2_rueda | it | puesta | fwd | fin_resto | facil |  | 10/20 | 8.83 ± 0.86 | 11 | 0.194 | [0, 22] | dauanti · · · · · · · · · · auanti stai santi anni auanti animal stati asti alto |
| f67r2_rueda | it | puesta | rev | letra_par | facil |  | 10/20 | 9.0 ± 0.68 | 11 | 0.194 | [0, 14] | · uoleua · · · · · · tale · uedere uolere uizi · lito uolere leuate · uote doue |
| f67r2_rueda | it | puesta | rev | ext_med | facil |  | 10/20 | 8.6 ± 0.84 | 10 | 0.194 | [0, 10] | mettiti · · sentia · · · · · · · mentre miei metti atto mentre stette aurei · tebe |
| f67r2_rueda | it | quitada | fwd | fin_resto | facil |  | 10/20 | 8.73 ± 0.77 | 10 | 0.194 | [0, 15] | dauanti · · auanti · · · · amai · · auanti stai santi · auanti andrai · asti asti |
| f67r2_rueda | osp_xv | puesta | fwd | fin_resto | facil |  | 10/20 | 8.77 ± 0.84 | 11 | 0.194 | [0, 11] | · tratar · · · · · · arco · acabar acatar caer casar esso acatar · cargo · afan |
| f67r2_rueda | vec | quitada | fwd | letra_par | facil |  | 10/20 | 8.43 ± 0.96 | 10 | 0.194 | [0, 21] | · hauere · sauere · · · · uose · · uiuere hore · ros uiuere uoraue · uere uero |
| f67r2_rueda | ca | puesta | fwd | ini_resto | facil |  | 10/20 | 8.7 ± 0.74 | 10 | 0.194 | [0, 0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | ca | quitada | fwd | ext_med | facil |  | 10/20 | 8.7 ± 0.82 | 10 | 0.194 | [0, 20] | · · · aberen · · · · aneu · aberen aberen · uenen ina aberen anaren uenia · aren |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | libre | sí | 10/20 | 8.47 ± 1.09 | 10 | 0.194 | [0, 0] | sanatae sanctum · · · · · sanctorum papae · sanatae sanctae · sancte annus sanctae satanae · · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | libre | sí | 10/20 | 8.7 ± 0.94 | 11 | 0.194 | [0, 0] | · satanam · · acceptam · · litaniae etiam · satanam satanam · · tuum satanam tamquam lauabis · · |
| f67r2_rueda | la_rit | quitada | rev | ext_med | libre | sí | 9/20 | 7.63 ± 0.87 | 9 | 0.194 | [0, 0] | satanam sancte cantantur · · · · · aquae · satanae sanatae · · etc sanatae · · · papae |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | libre | sí | 9/20 | 7.63 ± 1.08 | 11 | 0.194 | [0, 0] | satanam sancte cantantur · · · · · aquae · satanae sanatae · · item sanatae · · · papae |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | facil |  | 8/20 | 7.07 ± 0.63 | 9 | 0.194 | [0, 13] | · agamus · agamus · · · · · · · oramus suis salus illa oramus · supra · · |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | facil |  | 8/20 | 6.87 ± 0.76 | 9 | 0.194 | [0, 22] | seculum · · · · · iterum · usus · · seruos spes secus sca seruos · · · · |
| f67r2_rueda | osp_xv | puesta | rev | letra_par | libre | sí | 13/20 | 11.33 ± 1.3 | 14 | 0.226 | [0, 0] | cayaras camino · · solamente · demanda · sera · camara camara como · mayor camara · miras casa saca |
| f67r2_rueda | la | quitada | rev | palabra_par | libre |  | 11/20 | 9.6 ± 1.23 | 12 | 0.226 | [0, 0] | · · · · attende · · aeterna · · sedere latere stes legem hii latere · abram sese male |
| f67r2_rueda | it | quitada | fwd | palabra_par | libre |  | 11/20 | 9.53 ± 1.18 | 12 | 0.226 | [0, 0] | · · · · uenimmo · · innanzi uuol · uiueua auanti lima santi uuo auanti · stati · aita |
| f67r2_rueda | osp_xv | puesta | rev | ext_med | libre |  | 11/20 | 9.6 ± 1.2 | 12 | 0.226 | [0, 0] | celadas · · · arreglar · llegar · otro celada calado · creo · alla · hazelo arreo ceuo · |
| f67r2_rueda | la | puesta | fwd | palabra_par | libre | sí | 11/20 | 9.77 ± 1.09 | 13 | 0.226 | [0, 0] | · edere gratiarum · · · · · iugum · initio uiuere raro · annis uiuere inopiae gratis · uero |
| f67r2_rueda | osp_xv | quitada | rev | ext_med | libre | sí | 11/20 | 9.07 ± 1.69 | 14 | 0.226 | [0, 0] | penadas · · segadas arreglar · llegar · sacar penadas paladar · · penas una · · ueces pesar · |
| f67r2_rueda | it | puesta | rev | fin_resto | libre |  | 10/20 | 8.43 ± 1.2 | 11 | 0.226 | [0, 0] | · uista disdice · · · · · care uiuere uedere · udir · alla · · aprir uice uiue |
| f67r2_rueda | osp_xv | puesta | fwd | ini_resto | libre |  | 10/20 | 8.6 ± 1.14 | 11 | 0.226 | [0, 0] | · essas · · pensallo · · · usan uieias uienes · · helas ella · ulises hasta unas · |
| f67r2_rueda | la | puesta | rev | ext_med | facil |  | 10/20 | 8.63 ± 0.87 | 10 | 0.226 | [0, 22] | · saluti · · · · · salutis suis · suauis saluos suas · suum saluos · scias · laus |
| f67r2_rueda | vec | quitada | fwd | ext_med | facil |  | 10/20 | 8.7 ± 0.97 | 11 | 0.226 | [0, 0] | · esere · uiuere · · · · uiua · · uiuere arme autre ttu uiuere · · uare uero |
| f67r2_rueda | la | puesta | fwd | fin_resto | libre | sí | 10/20 | 8.57 ± 1.09 | 11 | 0.226 | [0, 0] | · bibat · · · · · · ante · amabat amabat · · tuum amabat audiam manum amat adam |
| f67r2_rueda | la | quitada | rev | fin_resto | libre | sí | 10/20 | 8.87 ± 0.96 | 11 | 0.226 | [0, 0] | deberet dentes · · attendit · · · dicit dederunt dederit · · debet ibi · · iacet dedit · |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | libre | sí | 10/20 | 8.8 ± 1.17 | 12 | 0.226 | [0, 0] | honorem · · · · · ioseph · illum · initio initio uero · iuris initio iussit uerbis · · |
| f67r2_rueda | osp_xv | puesta | fwd | uno | facil | sí | 10/20 | 8.37 ± 1.38 | 11 | 0.226 | [0] | · · · · cabrillas · · · alas · acabado alarido · salido ella alarido aleiar silla · auias |
| f67r2_rueda | ca | quitada | fwd | uno | facil | sí | 10/20 | 8.2 ± 1.33 | 11 | 0.226 | [0] | · · · acabant · · · · anaua · acabada acabada tarda · lla acabada aludaren tanta · amat |
| f67r2_rueda | vec | puesta | fwd | fin_resto | facil |  | 9/20 | 8.0 ± 0.86 | 11 | 0.226 | [0, 6] | dauanti · · · · · cantar · anci · · auanti · canti anni auanti · · acti acti |
| f67r2_rueda | ca | puesta | rev | palabra_par | facil |  | 9/20 | 7.7 ± 0.82 | 9 | 0.226 | [0, 12] | prenent · · · · · · · · · · celada pare · ueer celada anaren hauer pren peca |
| f67r2_rueda | osp_med | quitada | fwd | palabra_par | facil |  | 9/20 | 7.77 ± 1.02 | 10 | 0.226 | [0, 0] | dauales dedes · · · · · · · · · ayades ueas · lla ayades aldeas uenga aues · |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | facil | sí | 9/20 | 7.97 ± 0.8 | 10 | 0.226 | [0, 12] | · · · erroris · · · · eorum · erroris erroris artis · erat erroris erroris · · eorum |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | facil |  | 8/20 | 7.03 ± 0.71 | 9 | 0.226 | [0, 16] | · asino · domine · · · · domo · · domino · · mum domino · · dono dono |
| f67r2_rueda | it | puesta | rev | letra_par | libre |  | 12/20 | 10.87 ± 1.59 | 14 | 0.258 | [0, 0] | · uiuere · · · · numero auuerra doue · uedere uiuere uomo · arca uiuere uerace · uide uiue |
| f67r2_rueda | vec | quitada | rev | letra_par | libre | sí | 12/20 | 10.6 ± 1.85 | 17 | 0.258 | [0, 0] | receuera · · · uenecia · pietade macenali tale · receue receue · · mondo receue · molena rete uere |
| f67r2_rueda | ca | quitada | fwd | letra_par | libre | sí | 12/20 | 10.73 ± 1.26 | 13 | 0.258 | [0, 0] | batalla · · · abillats · tailla · anaua · acabat acabat · palla lla acabat aludaren plora amat · |
| f67r2_rueda | la | quitada | rev | ext_med | libre | sí | 11/20 | 9.73 ± 1.03 | 11 | 0.258 | [0, 0] | peterent pereat uertetur · afferte · · · ecce · petere · · petere ita · · iacere pete aere |
| f67r2_rueda | it | puesta | fwd | palabra_par | libre | sí | 11/20 | 9.77 ± 1.02 | 12 | 0.258 | [0, 0] | · · diuenuto · · · · eziandio uidi · uiueua auanti · santi accio auanti · studio uiua aita |
| f67r2_rueda | osp_xv | puesta | rev | ext_med | libre | sí | 11/20 | 9.57 ± 1.52 | 13 | 0.258 | [0, 0] | celadas · · segadas arreglar · llegar · como celadas calado · creer · ella · hazelo · ceuo · |
| f67r2_rueda | vec | quitada | rev | ext_med | libre | sí | 11/20 | 9.53 ± 1.36 | 13 | 0.258 | [0, 0] | uertute uerita serpenti · · · aperto · monde · · uertude udese · era uertude · · uende perde |
| f67r2_rueda | ca | quitada | fwd | ini_resto | libre |  | 10/20 | 8.73 ± 1.41 | 13 | 0.258 | [0, 0] | manaren tauen · · aquella · · · anar · · anauen · taren era anauen · tenia aren · |
| f67r2_rueda | la | puesta | rev | ini_resto | facil |  | 10/20 | 8.77 ± 0.99 | 11 | 0.258 | [0, 8] | · domum · · · · · · · · diuini domini duos donis anni domini diuini alios · noui |
| f67r2_rueda | osp_xv | quitada | rev | fin_resto | facil |  | 10/20 | 8.83 ± 0.93 | 11 | 0.258 | [0, 13] | · tomara · · · · · · dado · tamano tomado · tomar ama tomado · ardor todo doto |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | libre | sí | 10/20 | 8.73 ± 1.09 | 11 | 0.258 | [0, 0] | ciuitas · · · · · dicatur · illum · initio initio malo · tuae initio iussit mariae · · |
| f67r2_rueda | osp_xv | puesta | fwd | fin_resto | libre | sí | 10/20 | 8.6 ± 1.5 | 11 | 0.258 | [0, 0] | · · · · cabrillas · · · assi · acabado alarido · · ella alarido aleiar uista auido auias |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | libre |  | 9/20 | 7.83 ± 1.04 | 10 | 0.258 | [0, 0] | · domum · domine accoliti · · · sint · · domini · dicit ille domini · · post · |
| f67r2_rueda | vec | puesta | rev | uno | facil |  | 9/20 | 7.5 ± 1.23 | 10 | 0.258 | [0] | · · · · · · · · lece · uedere uolere uuol · ella uolere legale · uole doue |
| f67r2_rueda | it | quitada | rev | palabra_par | facil |  | 9/20 | 7.97 ± 0.95 | 10 | 0.258 | [0, 0] | · · · · accende · · · naue · uedere uenere · uelen all uenere debole · uene · |
| f67r2_rueda | vec | quitada | rev | uno | facil | sí | 9/20 | 7.93 ± 1.06 | 10 | 0.258 | [0] | pouereto potesta · · · · · · stie · peuere potere · pouero tuto potere · · · pope |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | facil |  | 8/20 | 7.0 ± 0.68 | 8 | 0.258 | [0, 16] | · asino · domine · · · · domo · · domino · · tuum domino · · dono dono |
| f67r2_rueda | osp_xv | quitada | fwd | letra_par | libre |  | 13/20 | 11.47 ± 1.63 | 15 | 0.290 | [0, 0] | tenemos dedos · · · acorde redoma · assi · acabar amador roer remos mas amador · roias · aros |
| f67r2_rueda | ca | quitada | fwd | palabra_par | libre |  | 11/20 | 9.93 ± 0.96 | 12 | 0.290 | [0, 0] | · · · anaren · · · · amat · acabat anaren tant tauen iia anaren aiudar terra · anem |
| f67r2_rueda | osp_med | puesta | rev | ext_med | libre | sí | 11/20 | 9.6 ± 1.14 | 12 | 0.290 | [0, 0] | casadas cantar · danados arrancar · · · senor casados cacador · cras casas assi · · · calor · |
| f67r2_rueda | it | puesta | rev | letra_par | facil | sí | 11/20 | 9.9 ± 1.14 | 13 | 0.290 | [0, 1] | · uolesse · dolersi · · · · lume · uedere uolere uanno · tutto uolere · temono uole doue |
| f67r2_rueda | la | quitada | rev | ini_resto | libre |  | 10/20 | 8.97 ± 1.22 | 13 | 0.290 | [0, 0] | · praua fratres · · · · · iste · petere praebe pure · · praebe deuote patre · prae |
| f67r2_rueda | la_rit | puesta | rev | letra_par | libre |  | 10/20 | 8.83 ± 1.1 | 11 | 0.290 | [0, 0] | · dicere · · · · pluere · ille · · dicere deus · fiat dicere terrae filii · fide |
| f67r2_rueda | vec | quitada | rev | palabra_par | libre |  | 10/20 | 8.9 ± 1.16 | 11 | 0.290 | [0, 0] | · · · · esserti · · ascolta tati · mitili sicomo · · all sicomo · autin meti uiso |
| f67r2_rueda | it | puesta | fwd | letra_par | facil |  | 10/20 | 8.87 ± 0.92 | 11 | 0.290 | [0, 0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | it | quitada | rev | letra_par | facil |  | 10/20 | 8.8 ± 1.08 | 11 | 0.290 | [0, 12] | · menata · · · · · · · · madama menaua mare · per menaua natura poter mera tema |
| f67r2_rueda | vec | quitada | fwd | ini_resto | facil |  | 10/20 | 9.03 ± 1.17 | 12 | 0.290 | [0, 10] | · parere · corere · · · · caro · corere corere · · per corere celare · core cera |
| f67r2_rueda | vec | quitada | rev | ini_resto | facil |  | 10/20 | 8.77 ± 0.99 | 11 | 0.290 | [0, 19] | · parer · parere · · · · mele parere peuere parere · · zoo parere · · pare raue |
| f67r2_rueda | it | quitada | rev | fin_resto | libre | sí | 10/20 | 9.07 ± 1.03 | 12 | 0.290 | [0, 0] | pensossi pesci testeso · arresta · stesso · sara · · · · pensi ando · · aurei pesa · |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | libre |  | 9/20 | 8.13 ± 1.02 | 11 | 0.290 | [0, 0] | · · · · · · · monitum iesu · initio initio uero filio · initio iussit finem · · |
| f67r2_rueda | la | puesta | fwd | uno | facil | sí | 9/20 | 7.97 ± 1.11 | 10 | 0.290 | [0] | · · · initium · · · · igitur · initio initio dico · anni initio inquit digni · · |
| f67r2_rueda | vec | puesta | fwd | uno | facil | sí | 9/20 | 8.03 ± 1.11 | 11 | 0.290 | [0] | · · · asapere · · sapesse · amare · · asapere · · ella asapere alesare · auere auere |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | facil | sí | 9/20 | 7.97 ± 0.87 | 10 | 0.290 | [0, 13] | · agamus · oramus · · · · orate · · oramus suis salus illum oramus · sursum · · |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | libre | sí | 8/20 | 6.93 ± 0.93 | 9 | 0.290 | [0, 0] | seculum secula · · effectum · · · iesum · · seculum · · ecce seculum · ensem · · |
| f67r2_rueda | osp_med | quitada | rev | letra_par | libre | sí | 12/20 | 11.0 ± 1.71 | 16 | 0.323 | [0, 0] | mananas manera · · · · conseio · cosa mananas manana manana mundo · non manana · · maca fama |
| f67r2_rueda | ca | puesta | fwd | palabra_par | libre | sí | 11/20 | 9.87 ± 1.43 | 12 | 0.323 | [0, 0] | · · barberia · · · · paraules arbre · acabat anauen · tauen elles anauen aludaren tendes · anem |
| f67r2_rueda | la | puesta | fwd | fin_resto | libre |  | 10/20 | 8.87 ± 1.02 | 11 | 0.323 | [0, 0] | · bibat · · · · · · ante · amabat amabat · · tuum amabat audiam manum amat adam |
| f67r2_rueda | osp_xv | quitada | rev | ini_resto | libre |  | 10/20 | 9.0 ± 1.21 | 12 | 0.323 | [0, 0] | · casas passada pasada · · · · para · casada casada · · uee casada · · cada para |
| f67r2_rueda | ca | puesta | fwd | fin_resto | libre |  | 10/20 | 8.93 ± 1.29 | 12 | 0.323 | [0, 0] | · · · acabat · · · · anar · acabat acabat tant · miia acabat aiudar tanta · amat |
| f67r2_rueda | osp_med | puesta | rev | fin_resto | libre |  | 10/20 | 8.53 ± 1.33 | 11 | 0.323 | [0, 0] | · mando · · arrancar · · · cada · macada manana · malas alli manana · andas maca · |
| f67r2_rueda | la | quitada | rev | ini_resto | facil |  | 10/20 | 9.07 ± 0.93 | 11 | 0.323 | [0, 8] | · domum · domino · · · · boni · diuini domini duos donis · domini diuini · · noui |
| f67r2_rueda | it | quitada | fwd | fin_resto | libre | sí | 10/20 | 8.93 ± 1.46 | 12 | 0.323 | [0, 0] | · · · amauano auualla · · · atante · amauano amauano · · uuo amauano aueuano matto amano · |
| f67r2_rueda | ca | quitada | rev | fin_resto | libre | sí | 10/20 | 8.87 ± 1.12 | 11 | 0.323 | [0, 0] | cicilia cicilia · cicilia · · · · hauia · cicilia cicilia crit · aco cicilia · · · ticia |
| f67r2_rueda | la | puesta | fwd | fin_resto | facil | sí | 10/20 | 9.07 ± 1.12 | 11 | 0.323 | [0, 2] | · bibat · · · · · · atque · amabat amabat eant · tuus amabat audiant eatis · aran |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | libre |  | 9/20 | 8.1 ± 0.91 | 10 | 0.323 | [0, 0] | bonorum eorum aquarum · · · · · tuae · · tuorum · eorum ora tuorum · · · tuum |
| f67r2_rueda | it | quitada | rev | uno | facil |  | 9/20 | 7.9 ± 1.19 | 10 | 0.323 | [0] | · · · · accende · · · naue · uedere uenere · uelen all uenere debole · uene · |
| f67r2_rueda | osp_med | quitada | fwd | uno | facil |  | 9/20 | 8.03 ± 0.98 | 11 | 0.323 | [0] | dauales dedes · · · · · · · · · ayades ueas · lla ayades aldeas uenga aues · |
| f67r2_rueda | ca | quitada | rev | letra_par | facil |  | 9/20 | 8.13 ± 0.88 | 11 | 0.323 | [0, 5] | · manals · · · · · · noua · manaua manaua meus · iau manaua · · mana fama |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | libre | sí | 9/20 | 7.87 ± 1.12 | 10 | 0.323 | [0, 0] | bonorum eorum aquarum · · · · · super · · suorum tuum · ora suorum · · · siue |
| f67r2_rueda | vec | puesta | rev | uno | facil | sí | 9/20 | 8.0 ± 1.15 | 10 | 0.323 | [0] | sentito sentire zenzeuro · · · · · uanto · · sentito stento · anni sentito · · · pesto |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | libre |  | 8/20 | 7.13 ± 0.85 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · tuum ibidem iussit · idem item |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | libre |  | 8/20 | 7.07 ± 1.0 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · uum ibidem iussit · idem item |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | facil |  | 8/20 | 7.1 ± 0.98 | 9 | 0.323 | [0, 2] | · · · · · · famulo · · · · agamus suis salus illo agamus · summo · aqua |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | facil |  | 8/20 | 7.13 ± 0.76 | 9 | 0.323 | [0, 3] | · · · · · · · · · cereum · uerbum quam · hec uerbum uenire · unum uiui |
| f67r2_rueda | la_rit | puesta | fwd | uno | facil |  | 7/20 | 6.03 ± 0.87 | 8 | 0.323 | [0] | · · · agamus · · · · · · · agamus suis · anna agamus animam supra · · |
| f67r2_rueda | osp_med | quitada | rev | letra_par | libre |  | 13/20 | 11.43 ± 1.45 | 14 | 0.355 | [0, 0] | mananas · · · fasanas · danoso senales lena · manana manana mano · son manana · senal mala fama |
| f67r2_rueda | it | quitada | fwd | palabra_par | libre | sí | 11/20 | 9.87 ± 1.5 | 13 | 0.355 | [0, 0] | · · · · uenisse · · innanzi uuole · uiueua auanti risa santi uuo auanti · stati · aita |
| f67r2_rueda | la | quitada | fwd | ini_resto | libre |  | 10/20 | 8.97 ± 1.17 | 11 | 0.355 | [0, 0] | · ostio amittit · · · · · iram · initio initio cito · tua initio iussit circa · · |
| f67r2_rueda | osp_xv | quitada | fwd | ext_med | libre |  | 10/20 | 9.2 ± 1.38 | 13 | 0.355 | [0, 0] | galanes · alegres · · · · albarda · alabes llagas · seas sanas una · · seria · leer |
| f67r2_rueda | osp_xv | quitada | fwd | ini_resto | libre |  | 10/20 | 8.87 ± 1.23 | 12 | 0.355 | [0, 0] | galanes tales · · · · talega · leal llaues llagas · uees uanas una · · ueela · · |
| f67r2_rueda | it | puesta | fwd | ini_resto | facil |  | 10/20 | 9.17 ± 1.13 | 12 | 0.355 | [0, 0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | osp_xv | puesta | fwd | ini_resto | facil |  | 10/20 | 9.07 ± 1.09 | 12 | 0.355 | [0, 23] | · · · manana · · · · mena manana manana manana · · ueen manana melena · mana mano |
| f67r2_rueda | osp_xv | quitada | fwd | ini_resto | facil |  | 10/20 | 9.3 ± 0.82 | 11 | 0.355 | [0, 23] | · · · manana · · · · mena manana manana manana · · den manana melena · mana mano |
| f67r2_rueda | la | quitada | fwd | fin_resto | libre | sí | 10/20 | 9.0 ± 1.39 | 12 | 0.355 | [0, 0] | · rerum aquarum alarum · · · · adam · · alarum quam · uuas alarum auream · · apud |
| f67r2_rueda | vec | puesta | rev | ext_med | facil |  | 9/20 | 8.3 ± 0.97 | 11 | 0.355 | [0, 0] | · · · · · · · · lece · uedere uolere uuol · ella uolere legale · uole doue |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | facil | sí | 9/20 | 8.23 ± 0.84 | 10 | 0.355 | [0, 9] | · · · spiritus · · · · · · spiritus spiritus uirtus · tuus spiritus subdita uiuis · suis |
| f67r2_rueda | la | puesta | fwd | uno | facil |  | 8/20 | 7.23 ± 0.72 | 9 | 0.355 | [0] | · bibat · · · · · · agam · amabat amabat · · illa amabat · magna amat · |
| f67r2_rueda | vec | puesta | fwd | uno | facil |  | 8/20 | 7.23 ± 1.05 | 10 | 0.355 | [0] | dauanti · · · · · cantar · · · · auanti stri santi anni auanti · stadi · · |
| f67r2_rueda | la | quitada | rev | letra_par | libre |  | 12/20 | 11.2 ± 1.35 | 14 | 0.387 | [0, 0] | · domum · · · · libitu similis tibi · didici domini dabo dixit sex domini dilexi · · fodi |
| f67r2_rueda | it | quitada | fwd | letra_par | libre | sí | 12/20 | 11.17 ± 1.16 | 13 | 0.387 | [0, 0] | cicilia · · · · uiuace uicino · udito · uiueua uiueua uita · lei uiueua uentura uieni uiua · |
| f67r2_rueda | osp_med | puesta | rev | palabra_par | libre | sí | 11/20 | 9.9 ± 1.42 | 14 | 0.387 | [0, 0] | ensanar · entender · · · tentar conoscer dades · · senores · senor assi senores · comer · ueses |
| f67r2_rueda | osp_xv | quitada | rev | fin_resto | libre |  | 10/20 | 8.8 ± 1.22 | 11 | 0.387 | [0, 0] | posadas · · · essotro · brotar · mato posada parado · · pasar asi · · autor pomo · |
| f67r2_rueda | vec | puesta | rev | palabra_par | libre |  | 10/20 | 8.97 ± 1.35 | 11 | 0.387 | [0, 0] | · · · · · · · ascolta dise · uedere sicomo · · illi sicomo metile autin unde uiso |
| f67r2_rueda | vec | quitada | fwd | palabra_par | libre |  | 10/20 | 9.17 ± 0.93 | 11 | 0.387 | [0, 0] | qiiilli · · amante · · figlia · iiii · · auanti illi santi lli auanti · stata · · |
| f67r2_rueda | it | quitada | fwd | ini_resto | facil |  | 10/20 | 9.33 ± 0.75 | 11 | 0.387 | [0, 18] | · nostra · · · marato · · muoi · · mostra cria · cio mostra · crudo mira mare |
| f67r2_rueda | vec | puesta | fwd | ini_resto | libre | sí | 10/20 | 9.33 ± 1.32 | 13 | 0.387 | [0, 0] | · danino honiini · · · · · drita · danino danino onto · illi danino · · dono dona |
| f67r2_rueda | ca | puesta | fwd | fin_resto | libre | sí | 10/20 | 8.73 ± 1.18 | 11 | 0.387 | [0, 0] | · · · acabat · · · · anar · acabat acabat tant · ells acabat aludaren tants · amat |
| f67r2_rueda | ca | puesta | rev | palabra_par | libre | sí | 10/20 | 9.5 ± 1.31 | 13 | 0.387 | [0, 0] | · deualla · · acceptada · · caualler bella · batalla deualla · demana ells deualla · cadena · · |
| f67r2_rueda | la | quitada | fwd | letra_par | facil | sí | 10/20 | 9.17 ± 1.16 | 13 | 0.387 | [0, 20] | · teipsum · · · · · · ipsum · initium idipsum totum · eas idipsum · totus ipsum iesus |
| f67r2_rueda | la | puesta | fwd | letra_par | facil |  | 9/20 | 8.27 ± 0.81 | 10 | 0.387 | [0, 5] | · didici · · · · · · dedi didici · didici · · uidi didici diuide · dici dico |
| f67r2_rueda | la | quitada | fwd | letra_par | facil |  | 9/20 | 8.27 ± 0.81 | 10 | 0.387 | [0, 19] | · · · · · · · · amen · adamae adamae suae · aue adamae audiam surge anae · |
| f67r2_rueda | it | puesta | rev | palabra_par | facil |  | 9/20 | 8.13 ± 0.92 | 10 | 0.387 | [0, 0] | · · · · attender · · · naue · uedere uenere · uelen alla uenere debole · uene · |
| f67r2_rueda | vec | puesta | rev | letra_par | facil |  | 9/20 | 8.33 ± 0.75 | 10 | 0.387 | [0, 1] | · uedere · · · · · · dele · uedere uedere unde · dona uedere · · uede neue |
| f67r2_rueda | vec | quitada | rev | letra_par | facil |  | 9/20 | 8.33 ± 0.91 | 10 | 0.387 | [0, 1] | · uedere · · · · · · nome · uedere uedere uedo · non uedere · · uene neue |
| f67r2_rueda | vec | quitada | rev | fin_resto | facil |  | 9/20 | 8.3 ± 0.69 | 10 | 0.387 | [0, 0] | · · · · · · · · late · uedere uolere uuol · all uolere legale · uole doue |
| f67r2_rueda | it | puesta | fwd | uno | facil | sí | 9/20 | 8.17 ± 1.32 | 10 | 0.387 | [0] | · · · · · · · · accio · amauano amauano fanno · abbia amauano abbiate faccia · abate |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | libre |  | 8/20 | 7.23 ± 0.99 | 9 | 0.387 | [0, 0] | · editio · · · · · · erat · editio editio cito · iuua editio · circa · · |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | libre |  | 8/20 | 7.1 ± 0.91 | 9 | 0.387 | [0, 0] | · domum · domini · · · · tibi · · domini · dicit ecce domini · · · soli |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | facil | sí | 8/20 | 7.23 ± 0.84 | 9 | 0.387 | [0, 17] | · · · · · · · · inter · · ibidem deum · uum ibidem iussit · idem iterum |
| f67r2_rueda | la | quitada | rev | letra_par | libre | sí | 12/20 | 11.2 ± 1.49 | 15 | 0.419 | [0, 0] | dimisit didicit · uidistis · · obuiam abdicatis dixit · diuisit didicit deus · autem didicit · · · uidit |
| f67r2_rueda | it | puesta | rev | letra_par | libre | sí | 12/20 | 11.07 ± 1.24 | 13 | 0.419 | [0, 0] | cicilia cicilia · cicilia coricasse · famoso · abbia · cicilia cicilia come · accio cicilia · abbia · · |
| f67r2_rueda | osp_xv | quitada | rev | letra_par | libre | sí | 12/20 | 11.13 ± 1.31 | 13 | 0.419 | [0, 0] | cayaras camino · · · · hombres comadres para · camara camara como · casa camara · · capa saca |
| f67r2_rueda | vec | puesta | fwd | letra_par | libre | sí | 11/20 | 10.1 ± 1.3 | 13 | 0.419 | [0, 0] | uederay · · · · · pecato aspecta amare · · amante sale seray · amante alquanto sauia arte · |
| f67r2_rueda | it | quitada | fwd | ini_resto | libre |  | 10/20 | 9.03 ± 1.38 | 11 | 0.419 | [0, 0] | diuieto tosto coteste · · · · · caro · · cristo atto · per cristo · · coto coto |
| f67r2_rueda | it | quitada | fwd | fin_resto | libre |  | 10/20 | 9.1 ± 1.08 | 11 | 0.419 | [0, 0] | dauanti · attenti auanti · · · · amar · · auanti · tanti · auanti animal · atti alto |
| f67r2_rueda | it | puesta | rev | ini_resto | facil |  | 10/20 | 9.3 ± 1.0 | 11 | 0.419 | [0, 2] | · · · · · · · · · · uedere uedere uien uelen alla uedere fedele auien uene mese |
| f67r2_rueda | la | puesta | rev | ext_med | libre | sí | 10/20 | 9.43 ± 1.36 | 13 | 0.419 | [0, 0] | · uenit tendere · attendit · · · iesus · uidimus uenimus · · ecce uenimus · essent uerus · |
| f67r2_rueda | it | puesta | fwd | ext_med | facil | sí | 10/20 | 9.6 ± 0.99 | 12 | 0.419 | [0, 4] | · · · erauate · · · · erano · erauate erauate parte · enne erauate entrare parte · erano |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | libre |  | 9/20 | 8.27 ± 0.96 | 10 | 0.419 | [0, 0] | · · · · · · · monitum · · initio initio uero filio tuum initio iussit finem · · |
| f67r2_rueda | it | puesta | rev | uno | facil |  | 9/20 | 7.97 ± 1.49 | 11 | 0.419 | [0] | · · · · attender · · · naue · uedere uenere · uelen alla uenere debole · uene · |
| f67r2_rueda | it | puesta | rev | fin_resto | libre | sí | 9/20 | 8.33 ± 1.42 | 12 | 0.419 | [0, 0] | · fondo concorsi · acconcera · · · rado · fecero · · fecer accio · · ardor foro · |
| f67r2_rueda | vec | quitada | fwd | uno | facil | sí | 9/20 | 8.37 ± 1.11 | 11 | 0.419 | [0] | · esere · tauerna · · · · uita · · uiuere arme · ffare uiuere · · uare uerso |
| f67r2_rueda | ca | puesta | rev | uno | facil |  | 8/20 | 7.47 ± 0.72 | 9 | 0.419 | [0] | · · · · · · · · lica · manaua manaua · · iiii manaua naixia · mala fama |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | facil |  | 7/20 | 6.33 ± 0.87 | 8 | 0.419 | [0, 9] | · · · uersus · · · · sibi · · uersus laus · ille uersus · · · deus |
| f67r2_rueda | osp_xv | quitada | rev | letra_par | libre |  | 12/20 | 11.0 ± 1.39 | 15 | 0.452 | [0, 0] | sonauas · · · · · senora · para sonaua sacaua solana sino · con solana cadena · sopa cosa |
| f67r2_rueda | la | quitada | fwd | letra_par | libre | sí | 12/20 | 11.23 ± 1.58 | 14 | 0.452 | [0, 0] | dicitis · · initium · · dicitur indicium igitur · initio initio dico · tuum initio iussit dictum · · |
| f67r2_rueda | osp_xv | quitada | fwd | letra_par | libre | sí | 12/20 | 11.07 ± 1.46 | 14 | 0.452 | [0, 0] | palabra · · · · · padres · agora · acabar amador · cabra buen amador auisado crimen amor aros |
| f67r2_rueda | osp_xv | quitada | fwd | palabra_par | libre |  | 10/20 | 9.57 ± 1.09 | 12 | 0.452 | [0, 0] | · · · · · · · officio amar · acabar iuicio refr uieio uua iuicio auisar uisto · · |
| f67r2_rueda | ca | quitada | rev | fin_resto | libre |  | 10/20 | 9.27 ± 1.15 | 11 | 0.452 | [0, 0] | demanar deuia · · · · · · part denant dauant deuant dies · ama deuant · apres · · |
| f67r2_rueda | vec | puesta | rev | ini_resto | facil |  | 10/20 | 9.2 ± 1.01 | 11 | 0.452 | [0, 4] | · parer · · · · · · rete parere peuere parere pian · illi parere · · pane male |
| f67r2_rueda | ca | quitada | rev | ini_resto | libre | sí | 10/20 | 9.53 ± 1.26 | 12 | 0.452 | [0, 0] | perduda pendre uencedor · essencia · · · hauia · · pendria · perdia eren pendria · enueia · · |
| f67r2_rueda | la | quitada | fwd | ext_med | facil | sí | 10/20 | 9.47 ± 0.96 | 12 | 0.452 | [0, 17] | · · sciatis statis · · · · suarum statim · statim uiam · satis statim sabbati uiuetis · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | libre |  | 9/20 | 8.1 ± 1.04 | 10 | 0.452 | [0, 0] | · domum · domine immunde · · · ante · · domini · dicit · domini deinde · tuae · |
| f67r2_rueda | osp_xv | puesta | rev | fin_resto | libre |  | 9/20 | 8.53 ± 1.12 | 12 | 0.452 | [0, 0] | celadas · · · arreglar · llegar · uano celada calado · creo · alla · · · ceuo · |
| f67r2_rueda | vec | puesta | rev | ini_resto | libre |  | 9/20 | 8.23 ± 1.26 | 11 | 0.452 | [0, 0] | · · lassato · · · · · dona · basaua basaua brat · illi basaua tauola · · casa |
| f67r2_rueda | la | quitada | fwd | fin_resto | facil |  | 9/20 | 8.67 ± 0.98 | 11 | 0.452 | [0, 17] | · bibat · amabat · · · · anae · amabat amabat · · · amabat audiat manus amat · |
| f67r2_rueda | vec | puesta | fwd | ext_med | facil |  | 9/20 | 8.37 ± 0.95 | 11 | 0.452 | [0, 16] | · faora · · · · · inamori dura · · dimora arma · illi dimora · · dira dire |
| f67r2_rueda | it | puesta | fwd | fin_resto | libre | sí | 9/20 | 8.3 ± 1.32 | 11 | 0.452 | [0, 0] | · · · · · · · · altro · amauano amauano danno · alla amauano alquante dalla · abate |
| f67r2_rueda | it | puesta | rev | uno | facil | sí | 9/20 | 8.3 ± 1.16 | 11 | 0.452 | [0] | · · disdice · · · · · cede uiuere uedere · udito · ella · debole · uice uiue |
| f67r2_rueda | la_rit | puesta | rev | ext_med | facil |  | 8/20 | 7.2 ± 0.87 | 9 | 0.452 | [0, 12] | · terrae · terras · · · · · · · terrae tres · suum terrae · sedes · rege |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | facil | sí | 8/20 | 7.5 ± 0.81 | 9 | 0.452 | [0, 17] | · · · · · · · · inter · · ibidem deum · tuum ibidem iussit · idem iterum |
| f67r2_rueda | la | puesta | fwd | letra_par | libre |  | 11/20 | 10.43 ± 1.63 | 14 | 0.484 | [0, 0] | similis · · · mittitur · · ancilla iram · initio initio uiuo uilis · initio inquit uirga · · |
| f67r2_rueda | ca | quitada | fwd | letra_par | libre |  | 11/20 | 10.37 ± 1.45 | 13 | 0.484 | [0, 0] | parades · · · · · tament · amat · acabat abatut text tades dia abatut aiudat terra · · |
| f67r2_rueda | ca | quitada | rev | letra_par | libre | sí | 11/20 | 10.4 ± 1.08 | 12 | 0.484 | [0, 0] | cicilia · cicilia · · · millor · hauia · cicilia cicilia color · amat cicilia ciencia · · ticia |
| f67r2_rueda | it | quitada | rev | ini_resto | facil |  | 10/20 | 9.43 ± 1.02 | 11 | 0.484 | [0, 13] | · · rendere · accende · · · fede · uedere uenere · · sii uenere bestie seder uere · |
| f67r2_rueda | vec | puesta | rev | ext_med | libre | sí | 10/20 | 9.6 ± 1.43 | 14 | 0.484 | [0, 0] | maledeto · lassali · · · · · dona · meseda masena · · illi masena cepola · mala casa |
| f67r2_rueda | vec | quitada | rev | ini_resto | libre | sí | 10/20 | 9.57 ± 0.92 | 11 | 0.484 | [0, 0] | · uerita perdere · · · · · fede uedere uedere · uiene · core · · cadene uere bene |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | libre |  | 9/20 | 8.47 ± 1.12 | 11 | 0.484 | [0, 0] | benedic · · · · · · imperii alia · · agamus fias · dni agamus animae filii · · |
| f67r2_rueda | vec | puesta | fwd | letra_par | facil |  | 9/20 | 8.4 ± 0.66 | 9 | 0.484 | [0, 21] | · hauere · · · · · · unde · · uiuere hore · fora uiuere uoraue · uere uero |
| f67r2_rueda | ca | quitada | fwd | letra_par | facil |  | 9/20 | 8.57 ± 0.8 | 11 | 0.484 | [0, 18] | · abatut · · · · · · · · acabat abatut hoit · ica abatut acabat hoida abut · |
| f67r2_rueda | osp_med | puesta | fwd | fin_resto | facil |  | 9/20 | 8.6 ± 0.99 | 12 | 0.484 | [0, 22] | · · · · · · · · arca · amatar acabar caer · ella acabar alabar carta · atal |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | libre | sí | 8/20 | 7.67 ± 1.47 | 12 | 0.484 | [0, 0] | · sancte cantantur · · · · · aquae · satanae sanatae · · tuum sanatae · · · papae |
| f67r2_rueda | la | quitada | fwd | letra_par | libre |  | 11/20 | 10.67 ± 1.45 | 14 | 0.516 | [0, 0] | milites · · · · · · ancilla iram · initio initio uero uitis tua initio iussit uerba · · |
| f67r2_rueda | la | puesta | fwd | letra_par | libre | sí | 11/20 | 11.03 ± 1.8 | 16 | 0.516 | [0, 0] | milites · · · · · dicens · iesus · initio initio uero uitis inter initio inquit uester · · |
| f67r2_rueda | osp_xv | quitada | fwd | palabra_par | libre | sí | 11/20 | 10.47 ± 1.15 | 13 | 0.516 | [0, 0] | · · uiniendo · · · · palabras aqui · abaiar acabar · matar uuas acabar auisado mandas · arado |
| f67r2_rueda | vec | quitada | fwd | letra_par | libre | sí | 11/20 | 10.57 ± 1.48 | 14 | 0.516 | [0, 0] | angnoli quante · · · · · adonqua amare · · amante alde · ora amante arquanto altra arte · |
| f67r2_rueda | la | puesta | rev | palabra_par | libre |  | 10/20 | 9.33 ± 1.22 | 12 | 0.516 | [0, 0] | · · recreas · · · preces aeterna · · gerere latere · legem suum latere · abram · male |
| f67r2_rueda | ca | puesta | rev | palabra_par | libre |  | 10/20 | 9.27 ± 1.36 | 12 | 0.516 | [0, 0] | · tornar · · · · claros tornant pero · doloro tornen drap · ells tornen · temor · · |
| f67r2_rueda | osp_med | puesta | rev | palabra_par | libre |  | 10/20 | 9.7 ± 1.35 | 13 | 0.516 | [0, 0] | · · · · fiiuelos · · senales pero · goloso manana · malas ella manana · solas · fama |
| f67r2_rueda | osp_med | puesta | fwd | ini_resto | libre | sí | 10/20 | 9.53 ± 1.65 | 12 | 0.516 | [0, 0] | · · sienten · centella tiento detenia · trota · tienen · · · fiio · tienen yerro tien · |
| f67r2_rueda | it | puesta | fwd | fin_resto | facil | sí | 10/20 | 9.4 ± 1.33 | 12 | 0.516 | [0, 11] | · · · · · · · · amore · amauano amauano magno · alla amauano alquante mamma amano abate |
| f67r2_rueda | vec | puesta | fwd | palabra_par | libre |  | 9/20 | 8.8 ± 1.14 | 12 | 0.516 | [0, 0] | · · · · temanzza · · aprenda elio · · esente onze sente illi esente · stata · · |
| f67r2_rueda | ca | puesta | fwd | ini_resto | libre |  | 9/20 | 8.63 ± 1.02 | 10 | 0.516 | [0, 0] | · grans cantant · · · · · puia coerns poetes · unes ueles alli · · · pans · |
| f67r2_rueda | vec | puesta | fwd | ini_resto | facil |  | 9/20 | 8.63 ± 0.95 | 11 | 0.516 | [0, 8] | · · · · · · · · dise beueua deueua deueua nuda · · deueua daraue · deua daua |
| f67r2_rueda | ca | puesta | rev | letra_par | facil |  | 9/20 | 8.6 ± 0.92 | 11 | 0.516 | [0, 6] | · · · · · · · · tada · manaua manaua mata · tats manaua · tedat mata fama |
| f67r2_rueda | ca | quitada | rev | ext_med | facil |  | 9/20 | 8.6 ± 0.95 | 11 | 0.516 | [0, 23] | · · · · · · auants · sens · · tantes tras · don tantes · donas tats naus |
| f67r2_rueda | ca | quitada | rev | fin_resto | facil |  | 9/20 | 8.53 ± 0.96 | 11 | 0.516 | [0, 16] | · · · · · · · · ilua · diuina diuina deia · lum diuina uingua lauia · uida |
| f67r2_rueda | osp_med | quitada | fwd | ext_med | facil |  | 9/20 | 8.77 ± 1.05 | 12 | 0.516 | [0, 8] | · · · estaua · · · · · estaua · cataua auia · rie cataua cierta aurie · crus |
| f67r2_rueda | vec | puesta | fwd | fin_resto | libre | sí | 9/20 | 8.5 ± 1.06 | 11 | 0.516 | [0, 0] | · · andando amando · · · · amare · · amando · · illi amando alquanto · ando andare |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | facil |  | 7/20 | 6.73 ± 0.89 | 8 | 0.516 | [0, 0] | · · · agamus · · · · · · · agamus suis · anna agamus animam supra · · |
| f67r2_rueda | la_rit | quitada | rev | letra_par | facil |  | 7/20 | 6.53 ± 0.56 | 8 | 0.516 | [0, 18] | · domum · domino · · · · soli · · domini deum · uel domini · · · · |
| f67r2_rueda | la | puesta | rev | letra_par | libre | sí | 12/20 | 11.5 ± 1.5 | 15 | 0.548 | [0, 0] | deberet dederunt · dederunt · · oculos · dixit · dederit dederit deus · tibi dederit · · dedit dedit |
| f67r2_rueda | la | quitada | fwd | ext_med | libre |  | 10/20 | 9.8 ± 1.14 | 13 | 0.548 | [0, 0] | · uiuit tribuit · · · · · eius · exibit exiuit sint · est exiuit · · erit enim |
| f67r2_rueda | osp_xv | puesta | fwd | palabra_par | libre |  | 10/20 | 9.6 ± 1.14 | 12 | 0.548 | [0, 0] | · · · · · · · officio amar · acabar iuicio refr uieio ella iuicio aleiar uisto · · |
| f67r2_rueda | osp_med | puesta | fwd | palabra_par | libre |  | 10/20 | 9.53 ± 1.12 | 11 | 0.548 | [0, 0] | · · · · · · · sepades auia · acabar amador amor casar assi amador asadas cosas · · |
| f67r2_rueda | osp_med | puesta | rev | ini_resto | libre | sí | 10/20 | 9.63 ± 1.4 | 12 | 0.548 | [0, 0] | · mananas mancana · arrancar · · · cada · · manana · · assi manana danosa andan mana · |
| f67r2_rueda | la | puesta | rev | ini_resto | libre |  | 9/20 | 8.6 ± 1.11 | 11 | 0.548 | [0, 0] | · praua fratres · · · · · esse · petere praebe pure · tuum praebe · · · prae |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.548 | [0, 0] | generis · · · · · · imperii tuis · · totius fias · mari totius tacite filii · · |
| f67r2_rueda | it | puesta | fwd | ini_resto | libre |  | 9/20 | 8.67 ± 1.14 | 11 | 0.548 | [0, 0] | · festa poteste · · · · · · purita durera · stea · alla · · stata dota dato |
| f67r2_rueda | it | quitada | rev | fin_resto | libre |  | 9/20 | 8.7 ± 1.24 | 12 | 0.548 | [0, 0] | pensoso pesci testeso · arresti · stesso · suoi · · · · penso una · · · pesi · |
| f67r2_rueda | ca | quitada | rev | ini_resto | libre |  | 9/20 | 8.63 ± 1.17 | 11 | 0.548 | [0, 0] | · partir parlaua partia · · · · tant · · partit plau · ell partit · · · tant |
| f67r2_rueda | la | puesta | fwd | ini_resto | facil |  | 9/20 | 8.53 ± 0.88 | 10 | 0.548 | [0, 10] | · carum · · · · · · · · plebem puerum tuum tecum ecce puerum · tubae pium · |
| f67r2_rueda | ca | quitada | fwd | ini_resto | facil |  | 9/20 | 8.73 ± 0.93 | 11 | 0.548 | [0, 19] | · fallia · millia · · · · fora · · fallia uida · dir fallia · · faia faia |
| f67r2_rueda | osp_med | puesta | fwd | letra_par | facil |  | 9/20 | 8.63 ± 1.02 | 11 | 0.548 | [0, 16] | · · · · · amando · · amxy · amauan amauan gran · pudo amauan · · ayan anal |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | libre | sí | 9/20 | 8.73 ± 0.96 | 11 | 0.548 | [0, 0] | · · · · · · · monitum · · initio initio uero filio uum initio iussit finem · · |
| f67r2_rueda | it | quitada | fwd | uno | facil | sí | 9/20 | 8.83 ± 1.46 | 13 | 0.548 | [0] | · · · · · · · · amore · amauano amauano danno dauano uuo amauano aueuano · · abate |
| f67r2_rueda | ca | quitada | fwd | fin_resto | libre | sí | 9/20 | 8.7 ± 0.9 | 10 | 0.548 | [0, 0] | · · · anauen aquells · · · amat · · anauen · · lla anauen aludaren · aren ades |
| f67r2_rueda | it | quitada | fwd | uno | facil |  | 8/20 | 7.7 ± 1.22 | 11 | 0.548 | [0] | muouere · · · · · · · uita · · uiuere arte auere · uiuere uedeua · · uero |
| f67r2_rueda | osp_xv | puesta | fwd | uno | facil |  | 8/20 | 7.7 ± 1.29 | 12 | 0.548 | [0] | · dudas · · · · · · acad · aradas aradas days · ella aradas · · · asaz |
| f67r2_rueda | ca | quitada | rev | uno | facil |  | 8/20 | 7.8 ± 1.08 | 11 | 0.548 | [0] | · · armaren · · · · · enga · · armada apre · nuu armada manaua negre · · |
| f67r2_rueda | osp_xv | quitada | fwd | palabra_par | facil |  | 8/20 | 7.77 ± 1.12 | 10 | 0.548 | [0, 0] | · dudas · · · · · · acad · aradas aradas days · uua aradas · · · asaz |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | libre | sí | 8/20 | 7.5 ± 0.99 | 9 | 0.548 | [0, 0] | · · · · · · · · illum · · ibidem deum · uum ibidem iussit · idem iterum |
| f67r2_rueda | it | puesta | fwd | letra_par | libre |  | 11/20 | 10.77 ± 1.23 | 14 | 0.581 | [0, 0] | dauanti · · · · · · innanzi · · inizia idiota stea santi anni idiota inizio stati ista · |
| f67r2_rueda | vec | puesta | rev | letra_par | libre |  | 11/20 | 10.53 ± 1.36 | 13 | 0.581 | [0, 0] | · · dolente · anzoleta · uenuto · sole · uedere uolere · uoles ella uolere legale · uose · |
| f67r2_rueda | ca | puesta | fwd | letra_par | libre | sí | 11/20 | 10.9 ± 1.64 | 15 | 0.581 | [0, 0] | general · · acabant · · · acceptar anaua · acabat acabat part · · acabat acabant parlar amat · |
| f67r2_rueda | ca | puesta | rev | letra_par | libre | sí | 11/20 | 10.57 ± 1.48 | 14 | 0.581 | [0, 0] | cicilia · cicilia · noticies · milles · hauia · cicilia cicilia color · anch cicilia ciencia · · · |
| f67r2_rueda | it | puesta | fwd | palabra_par | libre |  | 10/20 | 9.83 ± 1.21 | 13 | 0.581 | [0, 0] | · · istette · · · · innanzi · · uiueua auanti stea santi elli auanti · stati · aita |
| f67r2_rueda | osp_med | quitada | fwd | palabra_par | libre |  | 10/20 | 9.6 ± 1.23 | 12 | 0.581 | [0, 0] | · · · · · · · sepades amas · acabar ayades seer malas lla ayades aldeas menos · · |
| f67r2_rueda | osp_xv | puesta | fwd | ini_resto | libre | sí | 10/20 | 9.5 ± 1.36 | 12 | 0.581 | [0, 0] | · antes sienten · centellas · detener · usado · uienes · · · hiia · uienen desta uies · |
| f67r2_rueda | vec | puesta | rev | palabra_par | libre | sí | 10/20 | 9.77 ± 1.23 | 13 | 0.581 | [0, 0] | · · desdegno · · · · camelino gine · uedere comete uieni · illi comete · caponi · noce |
| f67r2_rueda | la | puesta | fwd | ini_resto | facil | sí | 10/20 | 9.77 ± 1.17 | 12 | 0.581 | [0, 10] | · parere · · · · · · cumque · curare carere erue · tuum carere curare eruam · certe |
| f67r2_rueda | la | quitada | fwd | ini_resto | facil | sí | 10/20 | 9.93 ± 1.26 | 13 | 0.581 | [0, 10] | · · merearis · · · · · cibum · carere curare prae · laus curare castra primus · certe |
| f67r2_rueda | vec | quitada | rev | ini_resto | libre |  | 9/20 | 8.67 ± 1.16 | 12 | 0.581 | [0, 0] | · · lassato · · · · · dona · basaua basaua brat · xtt basaua sancta · · casa |
| f67r2_rueda | it | quitada | fwd | letra_par | facil |  | 9/20 | 9.03 ± 1.17 | 12 | 0.581 | [0, 12] | · auanti · auanti · · · · amar · · auanti egli · era auanti · · arti aita |
| f67r2_rueda | it | quitada | rev | ext_med | facil |  | 9/20 | 8.7 ± 0.97 | 11 | 0.581 | [0, 9] | · · · ueleno uccello · · · uero · ueleno ueleno · · oue ueleno · · uelo uelo |
| f67r2_rueda | la_rit | quitada | rev | letra_par | libre | sí | 9/20 | 8.9 ± 1.08 | 11 | 0.581 | [0, 0] | satanam satanam · · · · sancte · etiam · satanam satanam sunt · nobis satanam · · · · |
| f67r2_rueda | la | puesta | fwd | palabra_par | facil | sí | 9/20 | 8.47 ± 1.06 | 10 | 0.581 | [0, 0] | · · · initium · · · · igitur · initio initio dico · anni initio inquit digni · · |
| f67r2_rueda | la | puesta | rev | fin_resto | facil | sí | 9/20 | 8.77 ± 1.17 | 12 | 0.581 | [0, 10] | recipit relinque · · alleluia · · · testis recipit · relictis · · ecce relictis · essent · · |
| f67r2_rueda | osp_xv | quitada | fwd | uno | facil |  | 8/20 | 7.6 ± 0.99 | 10 | 0.581 | [0] | · dudas · · · · · · acad · aradas aradas days · uua aradas · · · asaz |
| f67r2_rueda | osp_med | puesta | fwd | uno | facil |  | 8/20 | 7.53 ± 1.02 | 9 | 0.581 | [0] | · dedes · · · · · · abad · asadas ayades deus · ella ayades · debia · · |
| f67r2_rueda | osp_xv | puesta | fwd | palabra_par | facil |  | 8/20 | 7.57 ± 0.96 | 9 | 0.581 | [0, 11] | · · · · · · · · rios andaua · dadiua sino · hiio dadiua rimero · · daua |
| f67r2_rueda | vec | puesta | fwd | palabra_par | facil |  | 8/20 | 7.7 ± 0.86 | 9 | 0.581 | [0, 11] | · esere · uiuere · · · · ilio · · uiuere · auere essi uiuere · · · uero |
| f67r2_rueda | la_rit | puesta | fwd | uno | facil | sí | 7/20 | 6.63 ± 1.05 | 10 | 0.581 | [0] | · · · · · · · · iesus · initio initio cito · tuus initio iussit · · · |
| f67r2_rueda | osp_xv | puesta | fwd | letra_par | libre |  | 11/20 | 11.33 ± 1.72 | 15 | 0.613 | [0, 0] | recetas uiuas · · · · reuana abreuia acad · abaiar acabar caer · esta acabar · causa · · |
| f67r2_rueda | la | quitada | rev | ext_med | libre |  | 10/20 | 9.77 ± 1.26 | 13 | 0.613 | [0, 0] | · senes tendere tenere attende · · · tuae sedere sedere · stet · est · · · · aere |
| f67r2_rueda | osp_xv | quitada | rev | palabra_par | libre |  | 10/20 | 10.0 ± 1.13 | 12 | 0.613 | [0, 0] | · parar · · tuuiere · · arreada sube · merece parece · pares uee parece · armas · · |
| f67r2_rueda | it | quitada | rev | ext_med | libre | sí | 10/20 | 9.97 ± 1.22 | 12 | 0.613 | [0, 0] | milizia · migliaia · appiglia · · · abbia milizia milizia · · milia alla · cicilia abbia · · |
| f67r2_rueda | osp_xv | quitada | fwd | ini_resto | libre | sí | 10/20 | 9.67 ± 1.32 | 13 | 0.613 | [0, 0] | reuesar andar guardar · · · · · quien · querer quedar caer · usar quedar · causar · · |
| f67r2_rueda | la | puesta | rev | ini_resto | facil | sí | 10/20 | 9.73 ± 0.93 | 11 | 0.613 | [0, 19] | malitia mariam · pariter apparuit · · · domus · · maritus · milium illi maritus · · maius · |
| f67r2_rueda | osp_xv | puesta | fwd | fin_resto | libre |  | 9/20 | 8.9 ± 1.14 | 11 | 0.613 | [0, 0] | · · · · · · · · algo · acabar acabar caer · ella acabar aleiar calla · acad |
| f67r2_rueda | vec | puesta | rev | ext_med | libre |  | 9/20 | 8.97 ± 1.35 | 13 | 0.613 | [0, 0] | · uerso perdere · · · · · nome uedere uedere · uien · ella · · · uere bene |
| f67r2_rueda | vec | quitada | fwd | ini_resto | libre |  | 9/20 | 8.9 ± 1.04 | 12 | 0.613 | [0, 0] | · pesse lesesse · · · · · pene · parere · osse · non · podere · pese pese |
| f67r2_rueda | osp_xv | quitada | fwd | ext_med | facil |  | 9/20 | 8.8 ± 0.83 | 10 | 0.613 | [0, 20] | · · · · · · · · esso · emilio egisto otro · oso egisto espeio · esto esta |
| f67r2_rueda | vec | quitada | fwd | fin_resto | libre | sí | 9/20 | 8.7 ± 1.13 | 11 | 0.613 | [0, 0] | · · ardendo amando · · · · amare · · amando · · uui amando auerano · ardo andare |
| f67r2_rueda | it | puesta | fwd | palabra_par | facil | sí | 9/20 | 8.63 ± 0.98 | 10 | 0.613 | [0, 2] | · · · cicilia · · · · abate cicilia · cicilia gioia · alla cicilia alquante · · caldo |
| f67r2_rueda | la_rit | quitada | rev | ext_med | libre |  | 8/20 | 7.9 ± 1.11 | 11 | 0.613 | [0, 0] | satanam · laudate · · · · · siue · · · suas · etc · sancte eruas · sale |
| f67r2_rueda | la | puesta | fwd | palabra_par | facil |  | 8/20 | 7.63 ± 0.75 | 9 | 0.613 | [0, 0] | · bibat · · · · · · agam · amabat amabat · · illa amabat · magna amat · |
| f67r2_rueda | osp_med | puesta | fwd | letra_par | libre | sí | 11/20 | 10.87 ± 1.48 | 13 | 0.645 | [0, 0] | paraiso · · · · · maestro · agora · acabar acabar usar · abia acabar abogado usado amar · |
| f67r2_rueda | osp_xv | puesta | fwd | palabra_par | libre | sí | 10/20 | 10.13 ± 1.65 | 14 | 0.645 | [0, 0] | · · murieron · · · · palabras armas · abaiar acabar · matar ellas acabar · mandas · arado |
| f67r2_rueda | la | puesta | rev | ext_med | facil | sí | 10/20 | 9.73 ± 0.85 | 12 | 0.645 | [0, 6] | · uenit · · attendis · · · · · uidimus uenimus utetur uiuitur tuum uenimus · tenetur uerus · |
| f67r2_rueda | ca | puesta | rev | ini_resto | libre | sí | 9/20 | 8.97 ± 1.11 | 11 | 0.645 | [0, 0] | · canaria lancauen · miiancant · · · hauia · · canaria · · ells canaria · eguals · maria |
| f67r2_rueda | ca | quitada | fwd | uno | facil |  | 8/20 | 7.87 ± 0.99 | 11 | 0.645 | [0] | · · · anaren · · · · anar · · anaren · · iia anaren aiudar · aren anem |
| f67r2_rueda | osp_med | puesta | fwd | palabra_par | facil |  | 8/20 | 8.07 ± 1.31 | 11 | 0.645 | [0, 19] | · · · deuian · · · · auia deuian · uiuian · · assi uiuian asadas · · unas |
| f67r2_rueda | vec | puesta | fwd | letra_par | libre |  | 10/20 | 10.3 ± 1.32 | 13 | 0.677 | [0, 0] | uederay · · · · · · agresta amar · · amante sale seray fare amante · sauia arte · |
| f67r2_rueda | ca | quitada | rev | letra_par | libre |  | 10/20 | 10.23 ± 1.23 | 13 | 0.677 | [0, 0] | uirtuts uirtut · · desirar · laltre · molt · · uirtut uela · per uirtut stuart · · · |
| f67r2_rueda | ca | puesta | fwd | ext_med | libre | sí | 10/20 | 9.9 ± 0.98 | 13 | 0.677 | [0, 0] | reberen inmen · · uermells · · · armes aberen aberen · · feren error · · · aren ades |
| f67r2_rueda | la | quitada | rev | ini_resto | facil | sí | 10/20 | 9.93 ± 0.93 | 11 | 0.677 | [0, 22] | · gerere perrexit · offerre · · · uere · gerere gerere · gerere cras gerere · carere · · |
| f67r2_rueda | osp_xv | puesta | fwd | ext_med | facil |  | 9/20 | 8.8 ± 0.95 | 11 | 0.677 | [0, 20] | · · · · · · · · esso · emilio egisto otro · esso egisto espeio · esto esta |
| f67r2_rueda | ca | quitada | fwd | fin_resto | facil |  | 9/20 | 8.77 ± 0.92 | 10 | 0.677 | [0, 13] | · · · · · · · · arma · apagar amador · maior iia amador aiudar moria amor · |
| f67r2_rueda | it | quitada | fwd | palabra_par | facil |  | 8/20 | 8.0 ± 1.21 | 11 | 0.677 | [0, 0] | muouere · · · · · · · uita · · uiuere arte auere · uiuere uedeua · · uero |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | facil | sí | 8/20 | 7.87 ± 0.88 | 10 | 0.677 | [0, 8] | · · · tutelam · · · · totam · · tutelam etiam · maria tutelam tacite · · tulo |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | facil |  | 7/20 | 6.8 ± 0.75 | 8 | 0.677 | [0, 9] | · · · oramus · · · · · · · agamus meus · dno agamus animam medio · · |
| f67r2_rueda | osp_med | puesta | rev | letra_par | libre |  | 11/20 | 11.67 ± 1.74 | 15 | 0.710 | [0, 0] | deuedes deuese · · · · · aquesta uete · · deuese dios · aqui deuese desque · deue sede |
| f67r2_rueda | la | quitada | fwd | fin_resto | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.710 | [0, 0] | · rerum aquarum alarum · · · · adam · · alarum quam · · alarum aeneae · · apud |
| f67r2_rueda | la | puesta | fwd | ini_resto | libre | sí | 9/20 | 9.37 ± 1.33 | 13 | 0.710 | [0, 0] | · dicunt · · percussit · securus · eorum · emerent · · · illum · · tuorum erunt eruit |
| f67r2_rueda | vec | puesta | fwd | ext_med | libre | sí | 9/20 | 9.53 ± 1.33 | 12 | 0.710 | [0, 0] | · uedere · · fradello prendi · · parte · · perdere · · illi perdere · reali piere · |
| f67r2_rueda | ca | puesta | fwd | ini_resto | libre | sí | 9/20 | 9.47 ± 1.33 | 12 | 0.710 | [0, 0] | reberen inmen · · uermella · · · amor aberen aberen · · feren error · · · aren · |
| f67r2_rueda | la | quitada | rev | fin_resto | facil | sí | 9/20 | 9.27 ± 1.63 | 13 | 0.710 | [0, 1] | · denuo · · attendit · · · sedit deficit didicit · · desit est · diuisit · desit · |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | libre |  | 8/20 | 7.97 ± 0.87 | 10 | 0.710 | [0, 0] | · · aquarum · · · · altaria tuis · · tuarum suum · iuua tuarum · · · tuum |
| f67r2_rueda | it | puesta | fwd | letra_par | libre | sí | 11/20 | 11.57 ± 1.71 | 17 | 0.742 | [0, 0] | cauallo · · · · · parlare · uenne · uiueua uiueua alla · dell uiueua uentura alcun uiua · |
| f67r2_rueda | ca | puesta | rev | letra_par | libre |  | 10/20 | 10.4 ± 1.45 | 14 | 0.742 | [0, 0] | uirtuts uirtut · · desirers · uentre · molt · · uirtut uenc · mort uirtut stuart · · · |
| f67r2_rueda | ca | puesta | rev | ini_resto | libre |  | 9/20 | 9.1 ± 1.04 | 11 | 0.742 | [0, 0] | · partir parlant partit · · · · itat · · partit · · alli partit · · pant tant |
| f67r2_rueda | osp_med | quitada | fwd | ini_resto | libre |  | 9/20 | 9.5 ± 1.71 | 13 | 0.742 | [0, 0] | deuedes antes uiestes · · · metese · · · nueses · reys redes ido · · regno · · |
| f67r2_rueda | ca | puesta | rev | ext_med | facil |  | 9/20 | 8.9 ± 0.65 | 10 | 0.742 | [0, 9] | · · · · · · · · ulls · · delits dieu · ulls delits aitals uoleu dels fets |
| f67r2_rueda | osp_med | quitada | fwd | ini_resto | facil |  | 9/20 | 9.47 ± 1.06 | 11 | 0.742 | [0, 23] | · · · manana · · · · mana manana manana manana · · non manana · · mana mano |
| f67r2_rueda | vec | puesta | fwd | fin_resto | libre |  | 8/20 | 8.17 ± 0.9 | 10 | 0.742 | [0, 0] | dauanti · cotanto · · · cantar · anci · · auanti · · anni auanti · · · acti |
| f67r2_rueda | ca | quitada | fwd | palabra_par | facil |  | 8/20 | 8.1 ± 0.87 | 10 | 0.742 | [0, 0] | · · · anaren · · · · anar · · anaren · · iia anaren aiudar · aren anem |
| f67r2_rueda | la_rit | puesta | rev | ext_med | libre | sí | 8/20 | 8.07 ± 0.89 | 10 | 0.742 | [0, 0] | cantatur carnis · · apparatus · · · deus cantatur · · · · annus · · aquarum caes · |
| f67r2_rueda | it | quitada | rev | uno | facil | sí | 8/20 | 8.43 ± 1.23 | 11 | 0.742 | [0] | malizia maggio · · abbaglia · · · · malizia milizia · · · alla · · andare maria · |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | facil | sí | 8/20 | 7.87 ± 0.62 | 9 | 0.742 | [0, 2] | · · · · · · · · illum · initio initio oleo · suae initio iussit oliuae · · |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | libre |  | 7/20 | 7.07 ± 0.89 | 9 | 0.742 | [0, 0] | · · · dicere · · · · bene · · dicere · · · dicere deinde omnis · siue |
| f67r2_rueda | la_rit | quitada | fwd | uno | facil |  | 6/20 | 6.23 ± 0.92 | 8 | 0.742 | [0] | · · · · · · · · · · initio initio · · uum initio iussit uiuum · · |
| f67r2_rueda | it | quitada | rev | letra_par | libre | sí | 11/20 | 11.33 ± 1.42 | 14 | 0.774 | [0, 0] | cicilia cicilia · cicilia · cicilia uomini · abbia · cicilia cicilia come · come cicilia · · · · |
| f67r2_rueda | vec | quitada | fwd | letra_par | libre |  | 10/20 | 10.17 ± 1.21 | 13 | 0.774 | [0, 0] | angnoli quante · · · · · adonqua amar · · amante alde · oua amante · altra arte · |
| f67r2_rueda | osp_xv | quitada | fwd | letra_par | facil |  | 9/20 | 9.1 ± 1.01 | 11 | 0.774 | [0, 5] | · dadiua nauidad · · · · · dona · · dadiua uaya · uan dadiua · · daua daua |
| f67r2_rueda | la | quitada | rev | ini_resto | libre | sí | 9/20 | 9.2 ± 1.17 | 11 | 0.774 | [0, 0] | · perdes uertetur · afferte · · · ipse · petere · · · eius · · esset pete aere |
| f67r2_rueda | it | quitada | fwd | ext_med | libre | sí | 9/20 | 9.6 ± 1.5 | 13 | 0.774 | [0, 0] | disidero intero stettero · atterra · · · altro · · · uerro uidero odio · · · · auea |
| f67r2_rueda | vec | puesta | fwd | palabra_par | libre | sí | 9/20 | 9.33 ± 1.07 | 11 | 0.774 | [0, 0] | · · · amante tortelli · potere · orando · · amante dela · ella amante · stata · · |
| f67r2_rueda | vec | quitada | fwd | ext_med | libre | sí | 9/20 | 9.27 ± 1.18 | 13 | 0.774 | [0, 0] | · · conuene · · · · contento pena · potuto · anno · dito · pianti · pono pena |
| f67r2_rueda | la | puesta | fwd | letra_par | facil | sí | 9/20 | 9.27 ± 1.06 | 11 | 0.774 | [0, 1] | · · · · · · · · iesus · initium idipsum otium · autem idipsum iussit · ipsum iesus |
| f67r2_rueda | vec | quitada | rev | fin_resto | libre |  | 8/20 | 8.4 ± 1.02 | 10 | 0.774 | [0, 0] | · merce · · esserti · · · tuli metili mitili · · · una · · uoler meti · |
| f67r2_rueda | ca | quitada | rev | palabra_par | facil |  | 8/20 | 7.97 ± 0.8 | 10 | 0.774 | [0, 12] | · entit · entrar · · · · rete · · entrar · · ell entrar · regne · oner |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | libre | sí | 8/20 | 8.57 ± 1.28 | 11 | 0.774 | [0, 0] | · · cantantur · litaniis · · quatenus · · · tutelam · · annus tutelam · illius · tulo |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | facil |  | 7/20 | 7.0 ± 0.73 | 9 | 0.774 | [0, 16] | · · · · · · · · · · · aequum amen · tuum aequum iustum tamen · meam |
| f67r2_rueda | it | quitada | rev | letra_par | libre |  | 11/20 | 11.37 ± 1.2 | 14 | 0.806 | [0, 0] | · · · · · · essere asciuga uidi · uicini uicini uiso · all uicini ciuili · uiui uiui |
| f67r2_rueda | osp_med | quitada | fwd | letra_par | libre | sí | 11/20 | 11.5 ± 1.63 | 15 | 0.806 | [0, 0] | fagades · · · · · manera · agora · acabar acabar seer · dura acabar auriades senora amar · |
| f67r2_rueda | it | puesta | fwd | ini_resto | facil | sí | 10/20 | 10.27 ± 0.93 | 12 | 0.806 | [0, 16] | · rimando cantando comando · · amante · della · · domando · · accio domando · · dando donna |
| f67r2_rueda | osp_med | quitada | fwd | letra_par | facil |  | 9/20 | 9.03 ± 0.84 | 11 | 0.806 | [0, 0] | dauales dedes · · · · · · · · · ayades ueas · lla ayades aldeas uenga aues · |
| f67r2_rueda | la_rit | puesta | rev | letra_par | libre | sí | 9/20 | 9.47 ± 1.06 | 12 | 0.806 | [0, 0] | satanam satanam · · · · sancte · etiam · satanam satanam sunt · ante satanam · · · · |
| f67r2_rueda | vec | quitada | fwd | ini_resto | libre | sí | 9/20 | 9.5 ± 1.28 | 12 | 0.806 | [0, 0] | uisione · contento · · · niente · bono · · · unde · non · bollire · bone bene |
| f67r2_rueda | osp_med | quitada | fwd | ext_med | libre | sí | 9/20 | 10.03 ± 1.49 | 13 | 0.806 | [0, 0] | detener meter mientes · · · detenia · agora · atener · seer · ende · · · · auer |
| f67r2_rueda | la | quitada | rev | letra_par | facil | sí | 9/20 | 9.4 ± 1.08 | 11 | 0.806 | [0, 1] | · nomine hominis · · · · · · · nihili nomini nonne · sunt nomini · sidone · boni |
| f67r2_rueda | it | puesta | fwd | letra_par | facil | sí | 9/20 | 9.37 ± 0.98 | 12 | 0.806 | [0, 0] | · · · · · · · · accio · amauano amauano fanno · abbia amauano abbiate faccia · abate |
| f67r2_rueda | vec | quitada | fwd | fin_resto | libre |  | 8/20 | 8.3 ± 1.04 | 11 | 0.806 | [0, 0] | · esere perdere peuere · · · · · · · uiuere · · uui uiuere · · uere uero |
| f67r2_rueda | la | quitada | rev | palabra_par | facil | sí | 8/20 | 8.7 ± 1.19 | 11 | 0.806 | [0, 13] | · · purpuram · · · · · redit · peperit · pluam · erit · peperit syriam · uidit |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | facil |  | 7/20 | 7.1 ± 0.83 | 9 | 0.806 | [0, 16] | · · · · · · · · · · initio initio malo · audi initio iussit mater · · |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | facil |  | 7/20 | 7.13 ± 0.81 | 9 | 0.806 | [0, 1] | · · · · · · · · ille · · ibidem deum · uum ibidem iussit · idem · |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | facil | sí | 7/20 | 7.07 ± 0.77 | 9 | 0.806 | [0, 18] | · · · · · · · · aquae · · tutelam arcam · annus tutelam animae · · tulo |
| f67r2_rueda | ca | puesta | fwd | letra_par | libre |  | 10/20 | 10.5 ± 1.2 | 13 | 0.839 | [0, 0] | reberen · · · · · · accepta amat · acabat abatut fent feren · abatut acabat fehia · · |
| f67r2_rueda | osp_med | puesta | fwd | letra_par | libre |  | 10/20 | 11.13 ± 1.56 | 14 | 0.839 | [0, 0] | mataria · · · · · · espante auer · asadas ayades dios daria · ayades acabad diole · · |
| f67r2_rueda | vec | quitada | fwd | ext_med | libre |  | 9/20 | 9.57 ± 1.05 | 12 | 0.839 | [0, 0] | · butiro seruire · · · · · bona · batuto butiro ardo · dis butiro · · · bora |
| f67r2_rueda | osp_med | puesta | fwd | ini_resto | facil |  | 9/20 | 9.43 ± 1.15 | 12 | 0.839 | [0, 11] | · daria · · · · · · para · · podria misa · seer podria pecado · paia paia |
| f67r2_rueda | it | puesta | fwd | ini_resto | libre | sí | 9/20 | 9.6 ± 1.2 | 12 | 0.839 | [0, 0] | · andato guardando · · · fidare · stato · spirito · fatto · alla · · fatta · stato |
| f67r2_rueda | it | quitada | fwd | ini_resto | libre | sí | 9/20 | 9.7 ± 1.29 | 12 | 0.839 | [0, 0] | · andato guardando · · · fidare · stella · spirito · fatto · che · · fatte · stato |
| f67r2_rueda | osp_med | quitada | fwd | ini_resto | libre | sí | 9/20 | 9.73 ± 1.44 | 13 | 0.839 | [0, 0] | dauales ueies queriendo · priessa · · · puede quales · · · tales ello · · · pues · |
| f67r2_rueda | ca | puesta | rev | fin_resto | libre | sí | 8/20 | 8.73 ± 1.15 | 11 | 0.839 | [0, 0] | · metges retretes · · · · · tenia · merexia · mies · ells · · · metia temia |
| f67r2_rueda | osp_med | quitada | rev | fin_resto | libre | sí | 8/20 | 8.9 ± 1.22 | 11 | 0.839 | [0, 0] | enuidia entre entender · · · mentira · dise · · · · enuio iuan · · · ende · |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | facil |  | 7/20 | 7.33 ± 0.87 | 9 | 0.839 | [0, 4] | · domum · domine · · · · feci · · domini · · ille domini · iacob · · |
| f67r2_rueda | la_rit | quitada | rev | uno | facil |  | 6/20 | 6.03 ± 0.71 | 7 | 0.839 | [0] | · domum · domini · · · · tibi · · domini · dicit · domini · · · · |
| f67r2_rueda | it | quitada | fwd | letra_par | libre |  | 10/20 | 10.97 ± 1.54 | 15 | 0.871 | [0, 0] | caualli gigli · · · · taglio intagli · · inizia inizia alla · lei inizia · altri · · |
| f67r2_rueda | osp_med | quitada | fwd | letra_par | libre |  | 10/20 | 11.27 ± 1.63 | 16 | 0.871 | [0, 0] | mataria · · · · · · espante auer · asadas ayades dios daria · ayades acabad diole · · |
| f67r2_rueda | vec | quitada | rev | letra_par | libre |  | 9/20 | 10.47 ± 1.65 | 14 | 0.871 | [0, 0] | · · · · cudisio · · · dise · metere misere muri · per misere sempre · · cime |
| f67r2_rueda | ca | puesta | fwd | ext_med | libre |  | 9/20 | 9.5 ± 0.96 | 12 | 0.871 | [0, 0] | reuelen inmen · · uermells · · · qual · queren · · · ells · · leuas quen ques |
| f67r2_rueda | osp_xv | puesta | fwd | ext_med | libre | sí | 9/20 | 9.9 ± 1.35 | 12 | 0.871 | [0, 0] | · cosas amansar · pensallo · besando · buena · bienes · · helas ella · · hauia · · |
| f67r2_rueda | vec | quitada | rev | palabra_par | libre | sí | 9/20 | 9.67 ± 1.16 | 13 | 0.871 | [0, 0] | · · · · esserti · · paradiso toli · mitili strana · · ogni strana · parte meti · |
| f67r2_rueda | la | quitada | rev | ext_med | facil | sí | 9/20 | 9.37 ± 0.84 | 11 | 0.871 | [0, 2] | peterent pestis respexit · · · · · · peperit peperit · puerum · atque · · alterum · uenit |
| f67r2_rueda | osp_med | puesta | fwd | ini_resto | libre |  | 8/20 | 8.97 ± 1.62 | 13 | 0.871 | [0, 0] | · todas guardar · · · · · · · uieres · rais · ella · · rabia uuas usar |
| f67r2_rueda | la | puesta | rev | fin_resto | libre | sí | 8/20 | 8.7 ± 1.04 | 11 | 0.871 | [0, 0] | · purum purpura · · · · · risit · peperit · plus · illi · · iesus · cupit |
| f67r2_rueda | ca | quitada | fwd | ini_resto | libre | sí | 8/20 | 8.83 ± 1.19 | 11 | 0.871 | [0, 0] | paradis paris iniuries · · · · · terra · trauas · pits · edat · · pietat · · |
| f67r2_rueda | la | quitada | fwd | uno | facil |  | 7/20 | 7.43 ± 0.8 | 9 | 0.871 | [0] | · · · · · · · sequens uasa · · uiuere arte · · uiuere utique · · uero |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | facil |  | 7/20 | 7.13 ± 0.67 | 9 | 0.871 | [0, 17] | · domum · domini · · · · mihi · · domini · dicit · domini · · · soli |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | facil | sí | 7/20 | 7.03 ± 0.55 | 8 | 0.871 | [0, 6] | · · · · · · · · nobis · · titulum iesum · · titulum nomine pluere · tulo |
| f67r2_rueda | ca | quitada | fwd | ext_med | libre |  | 9/20 | 9.97 ± 1.2 | 12 | 0.903 | [0, 0] | reberen · · · · · genero absenta alte aberen aberen · · · era · · · aren aren |
| f67r2_rueda | la | quitada | fwd | ext_med | libre | sí | 9/20 | 10.0 ± 1.61 | 13 | 0.903 | [0, 0] | dimisit metit tristis · · · · · enim · emisit · · misit est · · · erit enim |
| f67r2_rueda | la | puesta | fwd | ext_med | facil | sí | 9/20 | 9.7 ± 1.04 | 12 | 0.903 | [0, 9] | uicinis · · · · · nititur · super · scitis scitis eius · annis scitis · · suis · |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | libre | sí | 7/20 | 7.77 ± 1.02 | 10 | 0.903 | [0, 0] | aeternum signum benignus · · · · · orate · · · · cereum ora · · · · omnes |
| f67r2_rueda | ca | puesta | rev | uno | facil | sí | 7/20 | 7.87 ± 0.92 | 9 | 0.903 | [0] | · metges retretes · · · · · tenia · merexia · · · ells · · · metia temia |
| f67r2_rueda | osp_med | quitada | rev | ext_med | libre | sí | 9/20 | 10.33 ± 1.56 | 14 | 0.935 | [0, 0] | deuedes · repuesta · · · · · omnes · deuedes · diese deuese que · despues · · ueses |
| f67r2_rueda | osp_xv | puesta | fwd | ext_med | libre |  | 8/20 | 9.73 ± 1.59 | 15 | 0.935 | [0, 0] | · · · · renzilla · uezina · todo · tienes · · · hiio · tienes · this taia |
| f67r2_rueda | ca | puesta | rev | ext_med | libre |  | 8/20 | 9.47 ± 1.28 | 12 | 0.935 | [0, 0] | · · infanta · · · · · tres · frares · fent · alli · cruels ament · anas |
| f67r2_rueda | ca | puesta | rev | fin_resto | facil |  | 8/20 | 8.43 ± 0.8 | 10 | 0.935 | [0, 11] | · · · · · · · · feya · corona corona · color ells corona · enyor · poca |
| f67r2_rueda | osp_med | puesta | fwd | ext_med | facil |  | 8/20 | 8.77 ± 0.99 | 11 | 0.935 | [0, 11] | · diria · · · · · abierta · · · queria pisa pelea ella queria · pieca · · |
| f67r2_rueda | vec | puesta | rev | fin_resto | libre |  | 7/20 | 8.1 ± 0.98 | 10 | 0.935 | [0, 0] | · · · · · · · inferno dito ueneno ueneno · uien · illi · · · uedo · |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | libre | sí | 7/20 | 8.03 ± 0.98 | 10 | 0.935 | [0, 0] | · · martyrum · · · · · illum · initio · ergo · tuum · iussit · · iuris |
| f67r2_rueda | la_rit | puesta | rev | uno | facil |  | 6/20 | 6.57 ± 0.84 | 9 | 0.935 | [0] | · domum · domini · · · · tibi · · domini · · ille domini · · · · |
| f67r2_rueda | la_rit | quitada | fwd | uno | facil | sí | 6/20 | 6.87 ± 0.92 | 9 | 0.935 | [0] | · · · · · · · · tomus · · totius tuis · · totius tacite tuorum · · |
| f67r2_rueda | osp_xv | puesta | fwd | letra_par | facil |  | 8/20 | 9.17 ± 1.19 | 11 | 0.968 | [0, 3] | · amador · · · · · · adam · acabar amador · · edad amador · · amor aros |
| f67r2_rueda | ca | quitada | rev | ini_resto | facil |  | 8/20 | 8.8 ± 0.75 | 10 | 0.968 | [0, 9] | · · · · · · · · dura · · demana dret · ell demana tailla ecret · feta |
| f67r2_rueda | osp_med | puesta | fwd | ext_med | libre | sí | 8/20 | 9.4 ± 1.31 | 12 | 0.968 | [0, 0] | · andas uiandas · mandasse · · · libro · llanas · · malas ellos · llenas · · · |
| f67r2_rueda | la_rit | puesta | rev | ext_med | libre |  | 7/20 | 8.27 ± 1.0 | 11 | 0.968 | [0, 0] | seculum secula · · effectum · · · siue · · · · secus ecce · · · sede · |
| f67r2_rueda | vec | puesta | fwd | ext_med | libre |  | 7/20 | 9.3 ± 1.29 | 12 | 0.968 | [0, 0] | · monde andando · · · · · dona · durare · · · ella · · adora · dido |
| f67r2_rueda | la | quitada | fwd | palabra_par | facil |  | 7/20 | 7.33 ± 0.54 | 8 | 0.968 | [0, 7] | · edere · cauere · · · · noui · · uiuere · quare · uiuere · · · uero |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | facil |  | 6/20 | 6.4 ± 0.61 | 8 | 0.968 | [0, 0] | · · · · · · · · · · initio initio · · uum initio iussit uiuum · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | facil |  | 6/20 | 6.5 ± 0.72 | 8 | 0.968 | [0, 0] | · domum · domini · · · · tibi · · domini · dicit · domini · · · · |
| f67r2_rueda | la | puesta | rev | ext_med | libre |  | 8/20 | 10.0 ± 1.26 | 13 | 1.000 | [0, 0] | decipit denuo tendere · attendit · · · tuae · · · · dicit ecce · · · · aere |
| f67r2_rueda | vec | quitada | rev | ext_med | libre |  | 8/20 | 9.67 ± 1.01 | 12 | 1.000 | [0, 0] | · · parlare · · · · · dise falace falace · · · era · sauore · fare fare |
| f67r2_rueda | osp_med | puesta | fwd | ext_med | libre |  | 8/20 | 10.0 ± 1.24 | 12 | 1.000 | [0, 0] | · antes · · centella tiento · · todo · tienes · · · fiio · tienen · tres · |
| f67r2_rueda | ca | puesta | rev | ini_resto | facil |  | 8/20 | 9.03 ± 0.75 | 11 | 1.000 | [0, 18] | · portar · · · · · mortals · · · portat paor · miia portat · maior port · |
| f67r2_rueda | la | puesta | fwd | ext_med | libre | sí | 8/20 | 9.83 ± 1.39 | 13 | 1.000 | [0, 0] | · dicunt · · percussit · securus · eius · emerent · · · tuum · · · erunt eruit |
| f67r2_rueda | la | puesta | fwd | ext_med | libre |  | 7/20 | 9.6 ± 1.25 | 13 | 1.000 | [0, 0] | · opera · · miseriis · · sapiens sunt · · · tria · tuus · · · sara · |
| f67r2_rueda | la | puesta | rev | fin_resto | libre |  | 7/20 | 8.73 ± 1.12 | 11 | 1.000 | [0, 0] | · ueste · · accessit · · · uita uenite uisita · · · illi · · inter · · |
| f67r2_rueda | la | quitada | rev | fin_resto | libre |  | 7/20 | 9.13 ± 1.18 | 11 | 1.000 | [0, 0] | · decem recreas · · · · · ante · dirige · dies · non · · · · sede |
| f67r2_rueda | it | puesta | fwd | ext_med | libre |  | 7/20 | 9.63 ± 0.95 | 11 | 1.000 | [0, 0] | · mondo andando · · · · · modo · mutato · odio · alla · · · · modo |
| f67r2_rueda | ca | puesta | rev | fin_resto | libre |  | 7/20 | 8.5 ± 1.26 | 12 | 1.000 | [0, 0] | galeres · · · · · anaren · raho galera genero · gran · alli · · · · · |
| f67r2_rueda | ca | quitada | rev | ext_med | libre |  | 7/20 | 9.67 ± 1.27 | 13 | 1.000 | [0, 0] | cicilia · tituida · · · · · tots · ciuils · crit · aco · · · · dins |
| f67r2_rueda | osp_med | quitada | fwd | ext_med | libre |  | 7/20 | 9.7 ± 1.42 | 13 | 1.000 | [0, 0] | · · ninguna · · · · · para · plogol · anal · nin · pidiol · · pena |
| f67r2_rueda | la | quitada | rev | uno | facil | sí | 7/20 | 8.4 ± 0.99 | 11 | 1.000 | [0] | · dentes · · attendit · · · dabit dederunt dederit · · · autem · · · dedit · |
| f67r2_rueda | ca | puesta | rev | ext_med | libre | sí | 7/20 | 9.8 ± 1.01 | 12 | 1.000 | [0, 0] | · · uencedor · essencia · · · hauia · cicilia · · · alli · cicilia aquell · · |
| f67r2_rueda | ca | quitada | rev | ext_med | libre | sí | 7/20 | 9.37 ± 1.28 | 12 | 1.000 | [0, 0] | demanaren · requeria · · · · · molt · dauant · dient · amat · · · · gent |
| f67r2_rueda | la | puesta | rev | palabra_par | facil | sí | 7/20 | 8.77 ± 1.12 | 12 | 1.000 | [0, 13] | · · purpuram · · · · · redit · peperit · pluam · ecce · · syriam · uidit |
| f67r2_rueda | la | puesta | rev | uno | facil | sí | 6/20 | 7.97 ± 1.08 | 10 | 1.000 | [0] | · pronus proprium · · · · · · · peperit · parum · tuum · · tuorum · · |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | libre | sí | 6/20 | 8.23 ± 0.96 | 11 | 1.000 | [0, 0] | · · martyrum · · · · · etiam · editio · ergo · illum · · · · eorum |
| f67r2_rueda | it | puesta | fwd | ext_med | libre | sí | 6/20 | 9.7 ± 1.24 | 12 | 1.000 | [0, 0] | · · guastare · restammo · · · prese · presente · · · accio · · partio · · |
