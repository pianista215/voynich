# E129 · Anillos por pares/impares y por posición: criptograma sobre rótulos (ideas del usuario 2027-01-01)

Solucionador de criptogramas con poda (haz de 300, el rótulo con menos candidatos primero): nº de rótulos que son palabra EXACTA del léxico, frente a colecciones markov1 con los mismos largos resueltas igual. Control positivo (f67r2, la): sustitución simple y anillos fáciles recuperan 17-20/20; anillos libres a medias; con TERMINACIÓN inventa lecturas (13-15 'palabras', 0-2 verdaderas): ahí no cuenta como señal.

52 pruebas; p ≤ 0,05 en 2 (por azar ≈ 2.6); p ≤ 0,01 en 0 (≈ 0.5).

| colección | lengua | letra alta | sentido | horario | anillo | term. | exactas | nulos | máx nulo | p | giros | lecturas |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f67r2_rueda | la | quitada | rev | uno | facil |  | 10/20 | 7.77 ± 0.88 | 9 | 0.032 | [0] | · domum · · · · · · siti · didici domini duos donis · domini diuini istos · fodi |
| f67r2_rueda | la_rit | quitada | rev | letra_par | libre |  | 10/20 | 8.07 ± 0.63 | 9 | 0.032 | [0, 0] | · dicere · · · · pluere · sine · · dicere deus · ora dicere terrae omnis · fide |
| f67r2_rueda | la | puesta | fwd | palabra_par | libre |  | 12/20 | 9.7 ± 1.22 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere illa uiuere · fruar · uero |
| f67r2_rueda | la | quitada | fwd | palabra_par | libre |  | 12/20 | 9.4 ± 1.11 | 12 | 0.065 | [0, 0] | · edere amittit reuera · · · · iram · initia uiuere mira fuere · uiuere inquit fruar · uero |
| f67r2_rueda | la | puesta | rev | uno | facil |  | 10/20 | 7.63 ± 1.05 | 10 | 0.065 | [0] | · domum · · · · · · sagi · didici domini duos donis anni domini diuini · · fodi |
| f67r2_rueda | la_rit | quitada | rev | fin_resto | libre |  | 9/20 | 7.07 ± 0.85 | 9 | 0.065 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · est facias · eruas · · |
| f67r2_rueda | it | puesta | fwd | uno | facil |  | 10/20 | 7.7 ± 1.07 | 10 | 0.097 | [0] | sementa tutta istette · · · · · · · · eletta stea senta anni eletta · stati esta · |
| f67r2_rueda | la_rit | puesta | rev | fin_resto | libre |  | 9/20 | 7.33 ± 0.87 | 9 | 0.097 | [0, 0] | · facta · · · · glacie · deus · filius facias fias · esse facias · eruas · · |
| f67r2_rueda | la_rit | quitada | fwd | ini_resto | libre |  | 9/20 | 7.17 ± 1.1 | 11 | 0.097 | [0, 0] | aeterne migne · · · · regnat · uiam eterne · · ante · ora · · anima · ueni |
| f67r2_rueda | la | puesta | rev | letra_par | libre |  | 12/20 | 10.73 ± 1.06 | 14 | 0.161 | [0, 0] | dominis domum · · · · fructu similis mihi · diuini domini deus · sume domini · · domi fodi |
| f67r2_rueda | la | puesta | fwd | ini_resto | libre |  | 10/20 | 8.53 ± 1.23 | 12 | 0.161 | [0, 0] | uirilis estis amittit · · · · · enim · eritis eritis uias uilis illi eritis · · · · |
| f67r2_rueda | la | quitada | rev | palabra_par | libre |  | 11/20 | 9.6 ± 1.23 | 12 | 0.226 | [0, 0] | · · · · attende · · aeterna · · sedere latere stes legem hii latere · abram sese male |
| f67r2_rueda | la_rit | puesta | rev | palabra_par | libre |  | 9/20 | 7.83 ± 1.04 | 10 | 0.258 | [0, 0] | · domum · domine accoliti · · · sint · · domini · dicit ille domini · · post · |
| f67r2_rueda | la | quitada | rev | ini_resto | libre |  | 10/20 | 8.97 ± 1.22 | 13 | 0.290 | [0, 0] | · praua fratres · · · · · iste · petere praebe pure · · praebe deuote patre · prae |
| f67r2_rueda | la_rit | puesta | rev | letra_par | libre |  | 10/20 | 8.83 ± 1.1 | 11 | 0.290 | [0, 0] | · dicere · · · · pluere · ille · · dicere deus · fiat dicere terrae filii · fide |
| f67r2_rueda | la_rit | quitada | fwd | palabra_par | libre |  | 9/20 | 8.13 ± 1.02 | 11 | 0.290 | [0, 0] | · · · · · · · monitum iesu · initio initio uero filio · initio iussit finem · · |
| f67r2_rueda | la | puesta | fwd | fin_resto | libre |  | 10/20 | 8.87 ± 1.02 | 11 | 0.323 | [0, 0] | · bibat · · · · · · ante · amabat amabat · · tuum amabat audiam manum amat adam |
| f67r2_rueda | la_rit | quitada | fwd | ext_med | libre |  | 9/20 | 8.1 ± 0.91 | 10 | 0.323 | [0, 0] | bonorum eorum aquarum · · · · · tuae · · tuorum · eorum ora tuorum · · · tuum |
| f67r2_rueda | la_rit | puesta | fwd | fin_resto | libre |  | 8/20 | 7.13 ± 0.85 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · tuum ibidem iussit · idem item |
| f67r2_rueda | la_rit | quitada | fwd | fin_resto | libre |  | 8/20 | 7.07 ± 1.0 | 9 | 0.323 | [0, 0] | · · · · · · · · iesu · · ibidem deum · uum ibidem iussit · idem item |
| f67r2_rueda | la_rit | puesta | fwd | uno | facil |  | 7/20 | 6.03 ± 0.87 | 8 | 0.323 | [0] | · · · agamus · · · · · · · agamus suis · anna agamus animam supra · · |
| f67r2_rueda | la | quitada | fwd | ini_resto | libre |  | 10/20 | 8.97 ± 1.17 | 11 | 0.355 | [0, 0] | · ostio amittit · · · · · iram · initio initio cito · tua initio iussit circa · · |
| f67r2_rueda | la | puesta | fwd | uno | facil |  | 8/20 | 7.23 ± 0.72 | 9 | 0.355 | [0] | · bibat · · · · · · agam · amabat amabat · · illa amabat · magna amat · |
| f67r2_rueda | la | quitada | rev | letra_par | libre |  | 12/20 | 11.2 ± 1.35 | 14 | 0.387 | [0, 0] | · domum · · · · libitu similis tibi · didici domini dabo dixit sex domini dilexi · · fodi |
| f67r2_rueda | la_rit | puesta | fwd | ini_resto | libre |  | 8/20 | 7.23 ± 0.99 | 9 | 0.387 | [0, 0] | · editio · · · · · · erat · editio editio cito · iuua editio · circa · · |
| f67r2_rueda | la_rit | puesta | rev | ini_resto | libre |  | 8/20 | 7.1 ± 0.91 | 9 | 0.387 | [0, 0] | · domum · domini · · · · tibi · · domini · dicit ecce domini · · · soli |
| f67r2_rueda | la_rit | puesta | fwd | palabra_par | libre |  | 9/20 | 8.27 ± 0.96 | 10 | 0.419 | [0, 0] | · · · · · · · monitum · · initio initio uero filio tuum initio iussit finem · · |
| f67r2_rueda | la_rit | quitada | rev | palabra_par | libre |  | 9/20 | 8.1 ± 1.04 | 10 | 0.452 | [0, 0] | · domum · domine immunde · · · ante · · domini · dicit · domini deinde · tuae · |
| f67r2_rueda | la | puesta | fwd | letra_par | libre |  | 11/20 | 10.43 ± 1.63 | 14 | 0.484 | [0, 0] | similis · · · mittitur · · ancilla iram · initio initio uiuo uilis · initio inquit uirga · · |
| f67r2_rueda | la_rit | quitada | fwd | letra_par | libre |  | 9/20 | 8.47 ± 1.12 | 11 | 0.484 | [0, 0] | benedic · · · · · · imperii alia · · agamus fias · dni agamus animae filii · · |
| f67r2_rueda | la | quitada | fwd | letra_par | libre |  | 11/20 | 10.67 ± 1.45 | 14 | 0.516 | [0, 0] | milites · · · · · · ancilla iram · initio initio uero uitis tua initio iussit uerba · · |
| f67r2_rueda | la | puesta | rev | palabra_par | libre |  | 10/20 | 9.33 ± 1.22 | 12 | 0.516 | [0, 0] | · · recreas · · · preces aeterna · · gerere latere · legem suum latere · abram · male |
| f67r2_rueda | la | quitada | fwd | ext_med | libre |  | 10/20 | 9.8 ± 1.14 | 13 | 0.548 | [0, 0] | · uiuit tribuit · · · · · eius · exibit exiuit sint · est exiuit · · erit enim |
| f67r2_rueda | la | puesta | rev | ini_resto | libre |  | 9/20 | 8.6 ± 1.11 | 11 | 0.548 | [0, 0] | · praua fratres · · · · · esse · petere praebe pure · tuum praebe · · · prae |
| f67r2_rueda | la_rit | puesta | fwd | letra_par | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.548 | [0, 0] | generis · · · · · · imperii tuis · · totius fias · mari totius tacite filii · · |
| f67r2_rueda | it | puesta | fwd | letra_par | libre |  | 11/20 | 10.77 ± 1.23 | 14 | 0.581 | [0, 0] | dauanti · · · · · · innanzi · · inizia idiota stea santi anni idiota inizio stati ista · |
| f67r2_rueda | it | puesta | fwd | palabra_par | libre |  | 10/20 | 9.83 ± 1.21 | 13 | 0.581 | [0, 0] | · · istette · · · · innanzi · · uiueua auanti stea santi elli auanti · stati · aita |
| f67r2_rueda | la | quitada | rev | ext_med | libre |  | 10/20 | 9.77 ± 1.26 | 13 | 0.613 | [0, 0] | · senes tendere tenere attende · · · tuae sedere sedere · stet · est · · · · aere |
| f67r2_rueda | la_rit | quitada | rev | ext_med | libre |  | 8/20 | 7.9 ± 1.11 | 11 | 0.613 | [0, 0] | satanam · laudate · · · · · siue · · · suas · etc · sancte eruas · sale |
| f67r2_rueda | la | quitada | fwd | fin_resto | libre |  | 9/20 | 8.9 ± 1.16 | 11 | 0.710 | [0, 0] | · rerum aquarum alarum · · · · adam · · alarum quam · · alarum aeneae · · apud |
| f67r2_rueda | la_rit | puesta | fwd | ext_med | libre |  | 8/20 | 7.97 ± 0.87 | 10 | 0.710 | [0, 0] | · · aquarum · · · · altaria tuis · · tuarum suum · iuua tuarum · · · tuum |
| f67r2_rueda | la_rit | quitada | rev | ini_resto | libre |  | 7/20 | 7.07 ± 0.89 | 9 | 0.742 | [0, 0] | · · · dicere · · · · bene · · dicere · · · dicere deinde omnis · siue |
| f67r2_rueda | la_rit | quitada | fwd | uno | facil |  | 6/20 | 6.23 ± 0.92 | 8 | 0.742 | [0] | · · · · · · · · · · initio initio · · uum initio iussit uiuum · · |
| f67r2_rueda | la_rit | quitada | rev | uno | facil |  | 6/20 | 6.03 ± 0.71 | 7 | 0.839 | [0] | · domum · domini · · · · tibi · · domini · dicit · domini · · · · |
| f67r2_rueda | la | quitada | fwd | uno | facil |  | 7/20 | 7.43 ± 0.8 | 9 | 0.871 | [0] | · · · · · · · sequens uasa · · uiuere arte · · uiuere utique · · uero |
| f67r2_rueda | la_rit | puesta | rev | uno | facil |  | 6/20 | 6.57 ± 0.84 | 9 | 0.935 | [0] | · domum · domini · · · · tibi · · domini · · ille domini · · · · |
| f67r2_rueda | la_rit | puesta | rev | ext_med | libre |  | 7/20 | 8.27 ± 1.0 | 11 | 0.968 | [0, 0] | seculum secula · · effectum · · · siue · · · · secus ecce · · · sede · |
| f67r2_rueda | la | puesta | rev | ext_med | libre |  | 8/20 | 10.0 ± 1.26 | 13 | 1.000 | [0, 0] | decipit denuo tendere · attendit · · · tuae · · · · dicit ecce · · · · aere |
| f67r2_rueda | la | puesta | fwd | ext_med | libre |  | 7/20 | 9.6 ± 1.25 | 13 | 1.000 | [0, 0] | · opera · · miseriis · · sapiens sunt · · · tria · tuus · · · sara · |
| f67r2_rueda | la | puesta | rev | fin_resto | libre |  | 7/20 | 8.73 ± 1.12 | 11 | 1.000 | [0, 0] | · ueste · · accessit · · · uita uenite uisita · · · illi · · inter · · |
| f67r2_rueda | la | quitada | rev | fin_resto | libre |  | 7/20 | 9.13 ± 1.18 | 11 | 1.000 | [0, 0] | · decem recreas · · · · · ante · dirige · dies · non · · · · sede |
| f67r2_rueda | it | puesta | fwd | ext_med | libre |  | 7/20 | 9.63 ± 0.95 | 11 | 1.000 | [0, 0] | · mondo andando · · · · · modo · mutato · odio · alla · · · · modo |
