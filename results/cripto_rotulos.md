# E129 · Anillos por pares/impares y por posición: criptograma sobre rótulos (ideas del usuario 2027-01-01)

Solucionador de criptogramas con poda (haz de 300, el rótulo con menos candidatos primero): nº de rótulos que son palabra EXACTA del léxico, frente a colecciones markov1 con los mismos largos resueltas igual. Control positivo (f67r2, la): sustitución simple y anillos fáciles recuperan 17-20/20; anillos libres a medias; con TERMINACIÓN inventa lecturas (13-15 'palabras', 0-2 verdaderas): ahí no cuenta como señal.

157 pruebas; p ≤ 0,05 en 10 (por azar ≈ 7.9); p ≤ 0,01 en 0 (≈ 1.6).

| colección | lengua | letra alta | sentido | horario | anillo | term. | exactas | nulos | máx nulo | p | giros | lecturas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f67r2_rueda | osp_med | puesta | rev | ext_med | libre |  | 14/20 | 9.97 ± 1.02 | 12 | 0.032 | [0, 0] | casadas casar passada pasada · · · · sera · casada casada cras casas assi casada · auras cada para |
| f67r2_rueda | it | quitada | rev | ext_med | libre |  | 12/20 | 9.6 ± 1.08 | 11 | 0.032 | [0, 0] | · uenne uendere uenere accende · · · come · uedere uenere · · era uenere uenire · uere aere |
| f67r2_rueda | osp_xv | puesta | rev | palabra_par | libre |  | 12/20 | 9.27 ± 1.09 | 11 | 0.032 | [0, 0] | · · murmura · · · · senores rara · camara donoso · dolor assi donoso raposa senor cura todo |
| f67r2_rueda | osp_xv | quitada | fwd | fin_resto | libre |  | 12/20 | 8.73 ± 1.09 | 11 | 0.032 | [0, 0] | · dudas · aradas · · · · alas · aradas aradas mais · uua aradas auiuas malla amas acad |
| f67r2_rueda | osp_med | puesta | rev | uno | facil |  | 12/20 | 8.07 ± 1.15 | 11 | 0.032 | [0] | casadas casas · · · · · · saca · casada casada cras casas assi casada · arcas casa caca |
| f67r2_rueda | osp_xv | puesta | rev | uno | facil |  | 11/20 | 7.77 ± 0.99 | 10 | 0.032 | [0] | paladar pasos · · · espada · · sera · pasada pasada pias · ella pasada · · pasa capa |
| f67r2_rueda | osp_med | puesta | fwd | fin_resto | libre |  | 11/20 | 8.63 ± 1.11 | 10 | 0.032 | [0, 0] | · dedes · · · · · · ante · asadas ayades ueas · ella ayades aldeas uenga aues auer |
| f67r2_rueda | la | quitada | rev | uno | facil |  | 10/20 | 7.77 ± 0.88 | 9 | 0.032 | [0] | · domum · · · · · · siti · didici domini duos donis · domini diuini istos · fodi |
| f67r2_rueda | la_rit | quitada | rev | letra_par | libre |  | 10/20 | 8.07 ± 0.63 | 9 | 0.032 | [0, 0] | · dicere · · · · pluere · sine · · dicere deus · ora dicere terrae omnis · fide |
| f67r2_rueda | ca | puesta | fwd | uno | facil |  | 10/20 | 7.47 ± 0.99 | 9 | 0.032 | [0] | · · · anaren · · · · anau · · anaren · uaien miia anaren aiudar uenia auen anem |
| f67r2_rueda | la | puesta | fwd | palabra_par | libre |  | 12/20 | 9.7 ± 1.22 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere illa uiuere · fruar · uero |
| f67r2_rueda | la | quitada | fwd | palabra_par | libre |  | 12/20 | 9.4 ± 1.11 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere · uiuere inquit fruar · uero |
| f67r2_rueda | it | puesta | rev | ini_resto | libre |  | 12/20 | 8.97 ± 1.33 | 12 | 0.065 | [0, 0] | · · uendere uenere attender · · · fede · uedere uenere · · anni uenere femine arder uere aere |
| f67r2_rueda | la | puesta | rev | uno | facil |  | 10/20 | 7.63 ± 1.05 | 10 | 0.065 | [0] | · domum · · · · · · sagi · didici domini duos donis anni domini diuini · · fodi |
| f67r2_rueda | vec | quitada | fwd | uno | facil |  | 10/20 | 7.37 ± 0.91 | 10 | 0.065 | [0] | · esere · uiuere · · · · uiua · · uiuere arme autre ttu uiuere · · uare uero |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | libre |  | 9/20 | 7.07 ± 0.85 | 9 | 0.065 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · est facias · eruas · · |
| f67r2_rueda | it | puesta | rev | palabra_par | libre |  | 12/20 | 9.6 ± 1.38 | 12 | 0.097 | [0, 0] | · · disdire · · · · allotta rege · uedere coloro udir color ella coloro debole ancor · poco |
| f67r2_rueda | it | puesta | rev | ext_med | libre |  | 12/20 | 9.6 ± 1.08 | 12 | 0.097 | [0, 0] | · uenne uendere uenere attender · · · nome · uedere uenere · uelen ella uenere · · uere aere |
| f67r2_rueda | osp_xv | quitada | rev | ext_med | libre |  | 12/20 | 9.67 ± 1.11 | 12 | 0.097 | [0, 0] | paladar passo passada pasada · · · · sera · pasada pasada pias · ali pasada · atras · para |
| f67r2_rueda | osp_med | puesta | rev | ini_resto | libre |  | 12/20 | 9.47 ± 1.18 | 12 | 0.097 | [0, 0] | casadas · passara pasada · · · · para · casada casada · casar assi casada raposa · cara para |
| f67r2_rueda | it | puesta | fwd | fin_resto | libre |  | 11/20 | 8.7 ± 1.24 | 12 | 0.097 | [0, 0] | dauanti · attenti auanti · · · · amar · · auanti · tanti anni auanti animal · atti alto |
| f67r2_rueda | it | puesta | fwd | uno | facil |  | 10/20 | 7.7 ± 1.07 | 10 | 0.097 | [0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | libre |  | 9/20 | 7.33 ± 0.87 | 9 | 0.097 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · esse facias · eruas · · |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | libre |  | 9/20 | 7.17 ± 1.1 | 11 | 0.097 | [0, 0] | aeterne migne · · · · regnat · uiam eterne · · ante · ora · · anima · ueni |
| f67r2_rueda | it | quitada | fwd | ext_med | libre |  | 12/20 | 9.7 ± 1.27 | 12 | 0.129 | [0, 0] | beuendo auendo andando auendo · · · auuenia agio · · auendo odio · una auendo · · ando ando |
| f67r2_rueda | ca | quitada | rev | palabra_par | libre |  | 12/20 | 9.67 ± 1.35 | 13 | 0.129 | [0, 0] | · entrat · · offerta · · entrame tela · · entrar · entra ell entrar tailla egona feta oner |
| f67r2_rueda | it | quitada | rev | ini_resto | libre |  | 11/20 | 9.03 ± 1.17 | 12 | 0.129 | [0, 0] | · · tennero tenero auuenne · · · cose · tenere tenere · · ell tenere fedele esser · aere |
| f67r2_rueda | osp_xv | puesta | rev | ini_resto | libre |  | 11/20 | 8.83 ± 1.37 | 12 | 0.129 | [0, 0] | paladar pasos passado pasado · · · · toda · pasada pasada · · alla pasada · andad · para |
| f67r2_rueda | ca | quitada | fwd | fin_resto | libre |  | 11/20 | 8.93 ± 1.12 | 11 | 0.129 | [0, 0] | · · · anauen aquells · · · anar · · anauen · uaien iia anauen aiudar uenia auen ades |
| f67r2_rueda | osp_xv | quitada | rev | uno | facil |  | 10/20 | 7.77 ± 1.26 | 10 | 0.129 | [0] | paredes parar · · · · · arreada sabe · · parece pias pares · parece · ambas pase · |
| f67r2_rueda | osp_xv | puesta | rev | letra_par | libre |  | 13/20 | 11.47 ± 1.2 | 15 | 0.161 | [0, 0] | paredes parar · · · · africa afrenta sabe · · parece para pares abre parece tendre ambas pase · |
| f67r2_rueda | la | puesta | rev | letra_par | libre |  | 12/20 | 10.73 ± 1.06 | 14 | 0.161 | [0, 0] | dominis domum · · · · fructu similis mihi · diuini domini deus · sume domini · · domi fodi |
| f67r2_rueda | it | quitada | rev | palabra_par | libre |  | 12/20 | 9.7 ± 1.37 | 12 | 0.161 | [0, 0] | · · disdire · · · · allotta rege · uedere coloro udir color ell coloro debole ancor · poco |
| f67r2_rueda | la | puesta | fwd | ini_resto | libre |  | 10/20 | 8.53 ± 1.23 | 12 | 0.161 | [0, 0] | uirilis estis amittit · · · · · enim · eritis eritis uias uilis illi eritis · · · · |
| f67r2_rueda | vec | puesta | fwd | ini_resto | libre |  | 10/20 | 8.27 ± 1.09 | 10 | 0.161 | [0, 0] | · danino honiini · · · · · dreo · danino danino onto · osse danino · · dono dona |
| f67r2_rueda | vec | quitada | rev | uno | facil |  | 9/20 | 7.07 ± 1.06 | 9 | 0.161 | [0] | · · · · · · · · late · uedere uolere uuol · all uolere legale · uole doue |
| f67r2_rueda | ca | puesta | fwd | palabra_par | libre |  | 11/20 | 9.4 ± 1.25 | 12 | 0.194 | [0, 0] | · · · anaren · · · · amic · acabat anaren cort tauen iiii anaren aiudar terra · anem |
| f67r2_rueda | la | quitada | rev | palabra_par | libre |  | 11/20 | 9.6 ± 1.23 | 12 | 0.226 | [0, 0] | · · · · attende · · aeterna · · sedere latere stes legem hii latere · abram sese male |
| f67r2_rueda | it | quitada | fwd | palabra_par | libre |  | 11/20 | 9.53 ± 1.18 | 12 | 0.226 | [0, 0] | · · · · uenimmo · · innanzi uuol · uiueua auanti lima santi uuo auanti · stati · aita |
| f67r2_rueda | osp_xv | puesta | rev | ext_med | libre |  | 11/20 | 9.6 ± 1.2 | 12 | 0.226 | [0, 0] | celadas · · · arreglar · llegar · otro celada calado · creo · alla · hazelo arreo ceuo · |
| f67r2_rueda | it | puesta | rev | fin_resto | libre |  | 10/20 | 8.43 ± 1.2 | 11 | 0.226 | [0, 0] | · uista disdice · · · · · care uiuere uedere · udir · alla · · aprir uice uiue |
| f67r2_rueda | osp_xv | puesta | fwd | ini_resto | libre |  | 10/20 | 8.6 ± 1.14 | 11 | 0.226 | [0, 0] | · essas · · pensallo · · · usan uieias uienes · · helas ella · ulises hasta unas · |
| f67r2_rueda | it | puesta | rev | letra_par | libre |  | 12/20 | 10.87 ± 1.59 | 14 | 0.258 | [0, 0] | · uiuere · · · · numero auuerra doue · uedere uiuere uomo · arca uiuere uerace · uide uiue |
| f67r2_rueda | ca | quitada | fwd | ini_resto | libre |  | 10/20 | 8.73 ± 1.41 | 13 | 0.258 | [0, 0] | manaren tauen · · aquella · · · anar · · anauen · taren era anauen · tenia aren · |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | libre |  | 9/20 | 7.83 ± 1.04 | 10 | 0.258 | [0, 0] | · domum · domine accoliti · · · sint · · domini · dicit ille domini · · post · |
| f67r2_rueda | vec | puesta | rev | uno | facil |  | 9/20 | 7.5 ± 1.23 | 10 | 0.258 | [0] | · · · · · · · · lece · uedere uolere uuol · ella uolere legale · uole doue |
| f67r2_rueda | osp_xv | quitada | fwd | letra_par | libre |  | 13/20 | 11.47 ± 1.63 | 15 | 0.290 | [0, 0] | tenemos dedos · · · acorde redoma · assi · acabar amador roer remos mas amador · roias · aros |
| f67r2_rueda | ca | quitada | fwd | palabra_par | libre |  | 11/20 | 9.93 ± 0.96 | 12 | 0.290 | [0, 0] | · · · anaren · · · · amat · acabat anaren tant tauen iia anaren aiudar terra · anem |
| f67r2_rueda | la | quitada | rev | ini_resto | libre |  | 10/20 | 8.97 ± 1.22 | 13 | 0.290 | [0, 0] | · praua fratres · · · · · iste · petere praebe pure · · praebe deuote patre · prae |
| f67r2_rueda | la_rit | puesta | rev | letra_par | libre |  | 10/20 | 8.83 ± 1.1 | 11 | 0.290 | [0, 0] | · dicere · · · · pluere · ille · · dicere deus · fiat dicere terrae filii · fide |
| f67r2_rueda | vec | quitada | rev | palabra_par | libre |  | 10/20 | 8.9 ± 1.16 | 11 | 0.290 | [0, 0] | · · · · esserti · · ascolta tati · mitili sicomo · · all sicomo · autin meti uiso |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | libre |  | 9/20 | 8.13 ± 1.02 | 11 | 0.290 | [0, 0] | · · · · · · · monitum iesu · initio initio uero filio · initio iussit finem · · |
| f67r2_rueda | la | puesta | fwd | fin_resto | libre |  | 10/20 | 8.87 ± 1.02 | 11 | 0.323 | [0, 0] | · bibat · · · · · · ante · amabat amabat · · tuum amabat audiam manum amat adam |
| f67r2_rueda | osp_xv | quitada | rev | ini_resto | libre |  | 10/20 | 9.0 ± 1.21 | 12 | 0.323 | [0, 0] | · casas passada pasada · · · · para · casada casada · · uee casada · · cada para |
| f67r2_rueda | ca | puesta | fwd | fin_resto | libre |  | 10/20 | 8.93 ± 1.29 | 12 | 0.323 | [0, 0] | · · · acabat · · · · anar · acabat acabat tant · miia acabat aiudar tanta · amat |
| f67r2_rueda | osp_med | puesta | rev | fin_resto | libre |  | 10/20 | 8.53 ± 1.33 | 11 | 0.323 | [0, 0] | · mando · · arrancar · · · cada · macada manana · malas alli manana · andas maca · |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | libre |  | 9/20 | 8.1 ± 0.91 | 10 | 0.323 | [0, 0] | bonorum eorum aquarum · · · · · tuae · · tuorum · eorum ora tuorum · · · tuum |
| f67r2_rueda | it | quitada | rev | uno | facil |  | 9/20 | 7.9 ± 1.19 | 10 | 0.323 | [0] | · · · · accende · · · naue · uedere uenere · uelen all uenere debole · uene · |
| f67r2_rueda | osp_med | quitada | fwd | uno | facil |  | 9/20 | 8.03 ± 0.98 | 11 | 0.323 | [0] | dauales dedes · · · · · · · · · ayades ueas · lla ayades aldeas uenga aues · |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | libre |  | 8/20 | 7.13 ± 0.85 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · tuum ibidem iussit · idem item |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | libre |  | 8/20 | 7.07 ± 1.0 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · uum ibidem iussit · idem item |
| f67r2_rueda | la_rit | puesta | fwd | uno | facil |  | 7/20 | 6.03 ± 0.87 | 8 | 0.323 | [0] | · · · agamus · · · · · · · agamus suis · anna agamus animam supra · · |
| f67r2_rueda | la | quitada | fwd | ini_resto | libre |  | 10/20 | 8.97 ± 1.17 | 11 | 0.355 | [0, 0] | · ostio amittit · · · · · iram · initio initio cito · tua initio iussit circa · · |
| f67r2_rueda | osp_xv | quitada | fwd | ext_med | libre |  | 10/20 | 9.2 ± 1.38 | 13 | 0.355 | [0, 0] | galanes · alegres · · · · albarda · alabes llagas · seas sanas una · · seria · leer |
| f67r2_rueda | osp_xv | quitada | fwd | ini_resto | libre |  | 10/20 | 8.87 ± 1.23 | 12 | 0.355 | [0, 0] | galanes tales · · · · talega · leal llaues llagas · uees uanas una · · ueela · · |
| f67r2_rueda | la | puesta | fwd | uno | facil |  | 8/20 | 7.23 ± 0.72 | 9 | 0.355 | [0] | · bibat · · · · · · agam · amabat amabat · · illa amabat · magna amat · |
| f67r2_rueda | vec | puesta | fwd | uno | facil |  | 8/20 | 7.23 ± 1.05 | 10 | 0.355 | [0] | dauanti · · · · · cantar · · · · auanti stri santi anni auanti · stadi · · |
| f67r2_rueda | la | quitada | rev | letra_par | libre |  | 12/20 | 11.2 ± 1.35 | 14 | 0.387 | [0, 0] | · domum · · · · libitu similis tibi · didici domini dabo dixit sex domini dilexi · · fodi |
| f67r2_rueda | osp_xv | quitada | rev | fin_resto | libre |  | 10/20 | 8.8 ± 1.22 | 11 | 0.387 | [0, 0] | posadas · · · essotro · brotar · mato posada parado · · pasar asi · · autor pomo · |
| f67r2_rueda | vec | puesta | rev | palabra_par | libre |  | 10/20 | 8.97 ± 1.35 | 11 | 0.387 | [0, 0] | · · · · · · · ascolta dise · uedere sicomo · · illi sicomo metile autin unde uiso |
| f67r2_rueda | vec | quitada | fwd | palabra_par | libre |  | 10/20 | 9.17 ± 0.93 | 11 | 0.387 | [0, 0] | qiiilli · · amante · · figlia · iiii · · auanti illi santi lli auanti · stata · · |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | libre |  | 8/20 | 7.23 ± 0.99 | 9 | 0.387 | [0, 0] | · editio · · · · · · erat · editio editio cito · iuua editio · circa · · |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | libre |  | 8/20 | 7.1 ± 0.91 | 9 | 0.387 | [0, 0] | · domum · domini · · · · tibi · · domini · dicit ecce domini · · · soli |
| f67r2_rueda | it | quitada | fwd | ini_resto | libre |  | 10/20 | 9.03 ± 1.38 | 11 | 0.419 | [0, 0] | diuieto tosto coteste · · · · · caro · · cristo atto · per cristo · · coto coto |
| f67r2_rueda | it | quitada | fwd | fin_resto | libre |  | 10/20 | 9.1 ± 1.08 | 11 | 0.419 | [0, 0] | dauanti · attenti auanti · · · · amar · · auanti · tanti · auanti animal · atti alto |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | libre |  | 9/20 | 8.27 ± 0.96 | 10 | 0.419 | [0, 0] | · · · · · · · monitum · · initio initio uero filio tuum initio iussit finem · · |
| f67r2_rueda | it | puesta | rev | uno | facil |  | 9/20 | 7.97 ± 1.49 | 11 | 0.419 | [0] | · · · · attender · · · naue · uedere uenere · uelen alla uenere debole · uene · |
| f67r2_rueda | ca | puesta | rev | uno | facil |  | 8/20 | 7.47 ± 0.72 | 9 | 0.419 | [0] | · · · · · · · · lica · manaua manaua · · iiii manaua naixia · mala fama |
| f67r2_rueda | osp_xv | quitada | rev | letra_par | libre |  | 12/20 | 11.0 ± 1.39 | 15 | 0.452 | [0, 0] | sonauas · · · · · senora · para sonaua sacaua solana sino · con solana cadena · sopa cosa |
| f67r2_rueda | osp_xv | quitada | fwd | palabra_par | libre |  | 10/20 | 9.57 ± 1.09 | 12 | 0.452 | [0, 0] | · · · · · · · officio amar · acabar iuicio refr uieio uua iuicio auisar uisto · · |
| f67r2_rueda | ca | quitada | rev | fin_resto | libre |  | 10/20 | 9.27 ± 1.15 | 11 | 0.452 | [0, 0] | demanar deuia · · · · · · part denant dauant deuant dies · ama deuant · apres · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | libre |  | 9/20 | 8.1 ± 1.04 | 10 | 0.452 | [0, 0] | · domum · domine immunde · · · ante · · domini · dicit · domini deinde · tuae · |
| f67r2_rueda | osp_xv | puesta | rev | fin_resto | libre |  | 9/20 | 8.53 ± 1.12 | 12 | 0.452 | [0, 0] | celadas · · · arreglar · llegar · uano celada calado · creo · alla · · · ceuo · |
| f67r2_rueda | vec | puesta | rev | ini_resto | libre |  | 9/20 | 8.23 ± 1.26 | 11 | 0.452 | [0, 0] | · · lassato · · · · · dona · basaua basaua brat · illi basaua tauola · · casa |
| f67r2_rueda | la | puesta | fwd | letra_par | libre |  | 11/20 | 10.43 ± 1.63 | 14 | 0.484 | [0, 0] | similis · · · mittitur · · ancilla iram · initio initio uiuo uilis · initio inquit uirga · · |
| f67r2_rueda | ca | quitada | fwd | letra_par | libre |  | 11/20 | 10.37 ± 1.45 | 13 | 0.484 | [0, 0] | parades · · · · · tament · amat · acabat abatut text tades dia abatut aiudat terra · · |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | libre |  | 9/20 | 8.47 ± 1.12 | 11 | 0.484 | [0, 0] | benedic · · · · · · imperii alia · · agamus fias · dni agamus animae filii · · |
| f67r2_rueda | la | quitada | fwd | letra_par | libre |  | 11/20 | 10.67 ± 1.45 | 14 | 0.516 | [0, 0] | milites · · · · · · ancilla iram · initio initio uero uitis tua initio iussit uerba · · |
| f67r2_rueda | la | puesta | rev | palabra_par | libre |  | 10/20 | 9.33 ± 1.22 | 12 | 0.516 | [0, 0] | · · recreas · · · preces aeterna · · gerere latere · legem suum latere · abram · male |
| f67r2_rueda | ca | puesta | rev | palabra_par | libre |  | 10/20 | 9.27 ± 1.36 | 12 | 0.516 | [0, 0] | · tornar · · · · claros tornant pero · doloro tornen drap · ells tornen · temor · · |
| f67r2_rueda | osp_med | puesta | rev | palabra_par | libre |  | 10/20 | 9.7 ± 1.35 | 13 | 0.516 | [0, 0] | · · · · fiiuelos · · senales pero · goloso manana · malas ella manana · solas · fama |
| f67r2_rueda | vec | puesta | fwd | palabra_par | libre |  | 9/20 | 8.8 ± 1.14 | 12 | 0.516 | [0, 0] | · · · · temanzza · · aprenda elio · · esente onze sente illi esente · stata · · |
| f67r2_rueda | ca | puesta | fwd | ini_resto | libre |  | 9/20 | 8.63 ± 1.02 | 10 | 0.516 | [0, 0] | · grans cantant · · · · · puia coerns poetes · unes ueles alli · · · pans · |
| f67r2_rueda | la | quitada | fwd | ext_med | libre |  | 10/20 | 9.8 ± 1.14 | 13 | 0.548 | [0, 0] | · uiuit tribuit · · · · · eius · exibit exiuit sint · est exiuit · · erit enim |
| f67r2_rueda | osp_xv | puesta | fwd | palabra_par | libre |  | 10/20 | 9.6 ± 1.14 | 12 | 0.548 | [0, 0] | · · · · · · · officio amar · acabar iuicio refr uieio ella iuicio aleiar uisto · · |
| f67r2_rueda | osp_med | puesta | fwd | palabra_par | libre |  | 10/20 | 9.53 ± 1.12 | 11 | 0.548 | [0, 0] | · · · · · · · sepades auia · acabar amador amor casar assi amador asadas cosas · · |
| f67r2_rueda | la | puesta | rev | ini_resto | libre |  | 9/20 | 8.6 ± 1.11 | 11 | 0.548 | [0, 0] | · praua fratres · · · · · esse · petere praebe pure · tuum praebe · · · prae |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.548 | [0, 0] | generis · · · · · · imperii tuis · · totius fias · mari totius tacite filii · · |
| f67r2_rueda | it | puesta | fwd | ini_resto | libre |  | 9/20 | 8.67 ± 1.14 | 11 | 0.548 | [0, 0] | · festa poteste · · · · · · purita durera · stea · alla · · stata dota dato |
| f67r2_rueda | it | quitada | rev | fin_resto | libre |  | 9/20 | 8.7 ± 1.24 | 12 | 0.548 | [0, 0] | pensoso pesci testeso · arresti · stesso · suoi · · · · penso una · · · pesi · |
| f67r2_rueda | ca | quitada | rev | ini_resto | libre |  | 9/20 | 8.63 ± 1.17 | 11 | 0.548 | [0, 0] | · partir parlaua partia · · · · tant · · partit plau · ell partit · · · tant |
| f67r2_rueda | it | quitada | fwd | uno | facil |  | 8/20 | 7.7 ± 1.22 | 11 | 0.548 | [0] | muouere · · · · · · · uita · · uiuere arte auere · uiuere uedeua · · uero |
| f67r2_rueda | osp_xv | puesta | fwd | uno | facil |  | 8/20 | 7.7 ± 1.29 | 12 | 0.548 | [0] | · dudas · · · · · · acad · aradas aradas days · ella aradas · · · asaz |
| f67r2_rueda | ca | quitada | rev | uno | facil |  | 8/20 | 7.8 ± 1.08 | 11 | 0.548 | [0] | · · armaren · · · · · enga · · armada apre · nuu armada manaua negre · · |
| f67r2_rueda | it | puesta | fwd | letra_par | libre |  | 11/20 | 10.77 ± 1.23 | 14 | 0.581 | [0, 0] | dauanti · · · · · · innanzi · · inizia idiota stea santi anni idiota inizio stati ista · |
| f67r2_rueda | vec | puesta | rev | letra_par | libre |  | 11/20 | 10.53 ± 1.36 | 13 | 0.581 | [0, 0] | · · dolente · anzoleta · uenuto · sole · uedere uolere · uoles ella uolere legale · uose · |
| f67r2_rueda | it | puesta | fwd | palabra_par | libre |  | 10/20 | 9.83 ± 1.21 | 13 | 0.581 | [0, 0] | · · istette · · · · innanzi · · uiueua auanti stea santi elli auanti · stati · aita |
| f67r2_rueda | vec | quitada | rev | ini_resto | libre |  | 9/20 | 8.67 ± 1.16 | 12 | 0.581 | [0, 0] | · · lassato · · · · · dona · basaua basaua brat · xtt basaua sancta · · casa |
| f67r2_rueda | osp_xv | quitada | fwd | uno | facil |  | 8/20 | 7.6 ± 0.99 | 10 | 0.581 | [0] | · dudas · · · · · · acad · aradas aradas days · uua aradas · · · asaz |
| f67r2_rueda | osp_med | puesta | fwd | uno | facil |  | 8/20 | 7.53 ± 1.02 | 9 | 0.581 | [0] | · dedes · · · · · · abad · asadas ayades deus · ella ayades · debia · · |
| f67r2_rueda | osp_xv | puesta | fwd | letra_par | libre |  | 11/20 | 11.33 ± 1.72 | 15 | 0.613 | [0, 0] | recetas uiuas · · · · reuana abreuia acad · abaiar acabar caer · esta acabar · causa · · |
| f67r2_rueda | la | quitada | rev | ext_med | libre |  | 10/20 | 9.77 ± 1.26 | 13 | 0.613 | [0, 0] | · senes tendere tenere attende · · · tuae sedere sedere · stet · est · · · · aere |
| f67r2_rueda | osp_xv | quitada | rev | palabra_par | libre |  | 10/20 | 10.0 ± 1.13 | 12 | 0.613 | [0, 0] | · parar · · tuuiere · · arreada sube · merece parece · pares uee parece · armas · · |
| f67r2_rueda | osp_xv | puesta | fwd | fin_resto | libre |  | 9/20 | 8.9 ± 1.14 | 11 | 0.613 | [0, 0] | · · · · · · · · algo · acabar acabar caer · ella acabar aleiar calla · acad |
| f67r2_rueda | vec | puesta | rev | ext_med | libre |  | 9/20 | 8.97 ± 1.35 | 13 | 0.613 | [0, 0] | · uerso perdere · · · · · nome uedere uedere · uien · ella · · · uere bene |
| f67r2_rueda | vec | quitada | fwd | ini_resto | libre |  | 9/20 | 8.9 ± 1.04 | 12 | 0.613 | [0, 0] | · pesse lesesse · · · · · pene · parere · osse · non · podere · pese pese |
| f67r2_rueda | la_rit | quitada | rev | ext_med | libre |  | 8/20 | 7.9 ± 1.11 | 11 | 0.613 | [0, 0] | satanam · laudate · · · · · siue · · · suas · etc · sancte eruas · sale |
| f67r2_rueda | ca | quitada | fwd | uno | facil |  | 8/20 | 7.87 ± 0.99 | 11 | 0.645 | [0] | · · · anaren · · · · anar · · anaren · · iia anaren aiudar · aren anem |
| f67r2_rueda | vec | puesta | fwd | letra_par | libre |  | 10/20 | 10.3 ± 1.32 | 13 | 0.677 | [0, 0] | uederay · · · · · · agresta amar · · amante sale seray fare amante · sauia arte · |
| f67r2_rueda | ca | quitada | rev | letra_par | libre |  | 10/20 | 10.23 ± 1.23 | 13 | 0.677 | [0, 0] | uirtuts uirtut · · desirar · laltre · molt · · uirtut uela · per uirtut stuart · · · |
| f67r2_rueda | osp_med | puesta | rev | letra_par | libre |  | 11/20 | 11.67 ± 1.74 | 15 | 0.710 | [0, 0] | deuedes deuese · · · · · aquesta uete · · deuese dios · aqui deuese desque · deue sede |
| f67r2_rueda | la | quitada | fwd | fin_resto | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.710 | [0, 0] | · rerum aquarum alarum · · · · adam · · alarum quam · · alarum aeneae · · apud |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | libre |  | 8/20 | 7.97 ± 0.87 | 10 | 0.710 | [0, 0] | · · aquarum · · · · altaria tuis · · tuarum suum · iuua tuarum · · · tuum |
| f67r2_rueda | ca | puesta | rev | letra_par | libre |  | 10/20 | 10.4 ± 1.45 | 14 | 0.742 | [0, 0] | uirtuts uirtut · · desirers · uentre · molt · · uirtut uenc · mort uirtut stuart · · · |
| f67r2_rueda | ca | puesta | rev | ini_resto | libre |  | 9/20 | 9.1 ± 1.04 | 11 | 0.742 | [0, 0] | · partir parlant partit · · · · itat · · partit · · alli partit · · pant tant |
| f67r2_rueda | vec | puesta | fwd | fin_resto | libre |  | 8/20 | 8.17 ± 0.9 | 10 | 0.742 | [0, 0] | dauanti · cotanto · · · cantar · anci · · auanti · · anni auanti · · · acti |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | libre |  | 7/20 | 7.07 ± 0.89 | 9 | 0.742 | [0, 0] | · · · dicere · · · · bene · · dicere · · · dicere deinde omnis · siue |
| f67r2_rueda | la_rit | quitada | fwd | uno | facil |  | 6/20 | 6.23 ± 0.92 | 8 | 0.742 | [0] | · · · · · · · · · · initio initio · · uum initio iussit uiuum · · |
| f67r2_rueda | vec | quitada | fwd | letra_par | libre |  | 10/20 | 10.17 ± 1.21 | 13 | 0.774 | [0, 0] | angnoli quante · · · · · adonqua amar · · amante alde · oua amante · altra arte · |
| f67r2_rueda | vec | quitada | rev | fin_resto | libre |  | 8/20 | 8.4 ± 1.02 | 10 | 0.774 | [0, 0] | · merce · · esserti · · · tuli metili mitili · · · una · · uoler meti · |
| f67r2_rueda | it | quitada | rev | letra_par | libre |  | 11/20 | 11.37 ± 1.2 | 14 | 0.806 | [0, 0] | · · · · · · essere asciuga uidi · uicini uicini uiso · all uicini ciuili · uiui uiui |
| f67r2_rueda | vec | quitada | fwd | fin_resto | libre |  | 8/20 | 8.3 ± 1.04 | 11 | 0.806 | [0, 0] | · esere perdere peuere · · · · · · · uiuere · · uui uiuere · · uere uero |
| f67r2_rueda | ca | puesta | fwd | letra_par | libre |  | 10/20 | 10.5 ± 1.2 | 13 | 0.839 | [0, 0] | reberen · · · · · · accepta amat · acabat abatut fent feren · abatut acabat fehia · · |
| f67r2_rueda | osp_med | puesta | fwd | letra_par | libre |  | 10/20 | 11.13 ± 1.56 | 14 | 0.839 | [0, 0] | mataria · · · · · · espante auer · asadas ayades dios daria · ayades acabad diole · · |
| f67r2_rueda | vec | quitada | fwd | ext_med | libre |  | 9/20 | 9.57 ± 1.05 | 12 | 0.839 | [0, 0] | · butiro seruire · · · · · bona · batuto butiro ardo · dis butiro · · · bora |
| f67r2_rueda | la_rit | quitada | rev | uno | facil |  | 6/20 | 6.03 ± 0.71 | 7 | 0.839 | [0] | · domum · domini · · · · tibi · · domini · dicit · domini · · · · |
| f67r2_rueda | it | quitada | fwd | letra_par | libre |  | 10/20 | 10.97 ± 1.54 | 15 | 0.871 | [0, 0] | caualli gigli · · · · taglio intagli · · inizia inizia alla · lei inizia · altri · · |
| f67r2_rueda | vec | quitada | rev | letra_par | libre |  | 9/20 | 10.47 ± 1.65 | 14 | 0.871 | [0, 0] | · · · · cudisio · · · dise · metere misere muri · per misere sempre · · cime |
| f67r2_rueda | ca | puesta | fwd | ext_med | libre |  | 9/20 | 9.5 ± 0.96 | 12 | 0.871 | [0, 0] | reuelen inmen · · uermells · · · qual · queren · · · ells · · leuas quen ques |
| f67r2_rueda | osp_med | puesta | fwd | ini_resto | libre |  | 8/20 | 8.97 ± 1.62 | 13 | 0.871 | [0, 0] | · todas guardar · · · · · · · uieres · rais · ella · · rabia uuas usar |
| f67r2_rueda | la | quitada | fwd | uno | facil |  | 7/20 | 7.43 ± 0.8 | 9 | 0.871 | [0] | · · · · · · · sequens uasa · · uiuere arte · · uiuere utique · · uero |
| f67r2_rueda | ca | quitada | fwd | ext_med | libre |  | 9/20 | 9.97 ± 1.2 | 12 | 0.903 | [0, 0] | reberen · · · · · genero absenta alte aberen aberen · · · era · · · aren aren |
| f67r2_rueda | osp_xv | puesta | fwd | ext_med | libre |  | 8/20 | 9.73 ± 1.59 | 15 | 0.935 | [0, 0] | · · · · renzilla · uezina · todo · tienes · · · hiio · tienes · this taia |
| f67r2_rueda | ca | puesta | rev | ext_med | libre |  | 8/20 | 9.47 ± 1.28 | 12 | 0.935 | [0, 0] | · · infanta · · · · · tres · frares · fent · alli · cruels ament · anas |
| f67r2_rueda | vec | puesta | rev | fin_resto | libre |  | 7/20 | 8.1 ± 0.98 | 10 | 0.935 | [0, 0] | · · · · · · · inferno dito ueneno ueneno · uien · illi · · · uedo · |
| f67r2_rueda | la_rit | puesta | rev | uno | facil |  | 6/20 | 6.57 ± 0.84 | 9 | 0.935 | [0] | · domum · domini · · · · tibi · · domini · · ille domini · · · · |
| f67r2_rueda | la_rit | puesta | rev | ext_med | libre |  | 7/20 | 8.27 ± 1.0 | 11 | 0.968 | [0, 0] | seculum secula · · effectum · · · siue · · · · secus ecce · · · sede · |
| f67r2_rueda | vec | puesta | fwd | ext_med | libre |  | 7/20 | 9.3 ± 1.29 | 12 | 0.968 | [0, 0] | · monde andando · · · · · dona · durare · · · ella · · adora · dido |
| f67r2_rueda | la | puesta | rev | ext_med | libre |  | 8/20 | 10.0 ± 1.26 | 13 | 1.000 | [0, 0] | decipit denuo tendere · attendit · · · tuae · · · · dicit ecce · · · · aere |
| f67r2_rueda | vec | quitada | rev | ext_med | libre |  | 8/20 | 9.67 ± 1.01 | 12 | 1.000 | [0, 0] | · · parlare · · · · · dise falace falace · · · era · sauore · fare fare |
| f67r2_rueda | osp_med | puesta | fwd | ext_med | libre |  | 8/20 | 10.0 ± 1.24 | 12 | 1.000 | [0, 0] | · antes · · centella tiento · · todo · tienes · · · fiio · tienen · tres · |
| f67r2_rueda | la | puesta | fwd | ext_med | libre |  | 7/20 | 9.6 ± 1.25 | 13 | 1.000 | [0, 0] | · opera · · miseriis · · sapiens sunt · · · tria · tuus · · · sara · |
| f67r2_rueda | la | puesta | rev | fin_resto | libre |  | 7/20 | 8.73 ± 1.12 | 11 | 1.000 | [0, 0] | · ueste · · accessit · · · uita uenite uisita · · · illi · · inter · · |
| f67r2_rueda | la | quitada | rev | fin_resto | libre |  | 7/20 | 9.13 ± 1.18 | 11 | 1.000 | [0, 0] | · decem recreas · · · · · ante · dirige · dies · non · · · · sede |
| f67r2_rueda | it | puesta | fwd | ext_med | libre |  | 7/20 | 9.63 ± 0.95 | 11 | 1.000 | [0, 0] | · mondo andando · · · · · modo · mutato · odio · alla · · · · modo |
| f67r2_rueda | ca | puesta | rev | fin_resto | libre |  | 7/20 | 8.5 ± 1.26 | 12 | 1.000 | [0, 0] | galeres · · · · · anaren · raho galera genero · gran · alli · · · · · |
| f67r2_rueda | ca | quitada | rev | ext_med | libre |  | 7/20 | 9.67 ± 1.27 | 13 | 1.000 | [0, 0] | cicilia · tituida · · · · · tots · ciuils · crit · aco · · · · dins |
