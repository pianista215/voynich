# E128q · Juego de las 3 palabras con k = n (okodar + ytodal → otolor/otodor, ytokar, otardy)

Clave de okodar = W1 (todo el léxico, sustitución con homófonos y ≤ 2 nulos) y ytodal = W2 (1 glifo puede estar mal leído), con la k fija a una letra. Validación = rótulos de prueba que salen palabra (exacta 1, a una letra 0,5). Control: misma búsqueda con la k = cada una de las demás letras (∅ = nulo). El puesto de n entre todas es lo que cuenta.

## ca fwd

n: puesto 1/22 por mejor validación; 7/22 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| **n** | 28 | 9847 | 3.0 | 647 | 0.06571 | 60 | anaua + mana → amaua · mana · amau |
| i | 36 | 11296 | 3.0 | 635 | 0.05621 | 50 | iura + tira → tua · tira · trau |
| c | 38 | 13218 | 3.0 | 711 | 0.05379 | 17 | cccc + cccc → cccc · cccc · cccc |
| ∅ | 27 | 4803 | 3.0 | 180 | 0.03748 | 19 | cccc + cccc → cccc · cccc · cccc |
| t | 29 | 11552 | 2.5 | 964 | 0.08345 | 13 | tant + reals → est · retnt · entar |
| g | 5 | 2267 | 2.5 | 170 | 0.07499 | 1 | gent + sens → est · segnt · entes |
| f | 22 | 7885 | 2.5 | 538 | 0.06823 | 2 | fent + sens → est · sefnt · entes |
| o | 18 | 5448 | 2.5 | 360 | 0.06608 | 4 | obra + ucri → uia · uora · urab |
| d | 33 | 12431 | 2.5 | 772 | 0.0621 | 26 | dies + eren → ens · edes · eesi |
| u | 31 | 11764 | 2.5 | 723 | 0.06146 | 63 | uida + aiuda → iia · aiuda · idaia |
| m | 33 | 12214 | 2.5 | 741 | 0.06067 | 50 | amat + raho → araoa · ram · art |
| e | 29 | 9255 | 2.5 | 515 | 0.05565 | 12 | ells + filla → fas · fels · flsl |
| p | 33 | 13214 | 2.5 | 692 | 0.05237 | 31 | puia + amic → aua · apia · aiau |
| a | 57 | 16338 | 2.5 | 836 | 0.05117 | 55 | amor + proa → par · paor · porm |
| l | 21 | 7412 | 2.5 | 348 | 0.04695 | 20 | leal + bell → bel · blal · bale |
| h | 7 | 2297 | 2.5 | 107 | 0.04658 | 2 | haia + exir → era · ehia · eiaa |
| b | 10 | 4192 | 2.5 | 187 | 0.04461 | 1 | breu + eure → ueu · eubeu · ueure |
| r | 22 | 7871 | 2.5 | 317 | 0.04027 | 63 | eren + tenir → eere · ter · ent |
| y | 2 | 649 | 2.0 | 94 | 0.14484 | 0 | yous + llur → los · lyus · luso |
| s | 7 | 2470 | 2.0 | 200 | 0.08097 | 0 | sera + ueer → era · uesra · eraeu |
| q | 13 | 6272 | 2.0 | 194 | 0.03093 | 0 | qual + qual → ull · quqal · ualuq |
| x | 2 | 473 | 2.0 | 7 | 0.0148 | 0 | xiii + amic → aci · axii · aiii |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 6/22.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| p | 8 | 1 | 0 | 0.0 | 0 | apagar + apagar → apagar · apapar · aparga |
| c | 13 | 1 | 0 | 0.0 | 0 | acabat + acabat → acabat · acacat · acatba |
| a | 108 | 0 | 0 | 0.0 | 0 | laltre + moltes → lolsle · molare · loretm |
| m | 77 | 0 | 0 | 0.0 | 0 | amador + amador → amarar · amamor · amorda |
| u | 38 | 0 | 0 | 0.0 | 0 | auants + gents → aeasas · geauts · aetsng |
| **n** | 96 | 0 | 0 | 0.0 | 0 | anauen + hauem → ahauan ·  ·  |
| f | 17 | 0 | 0 | 0.0 | 0 | afable + quals → auasae · quafle · aulebq |
| t | 18 | 0 | 0 | 0.0 | 0 | eterna + iorns → eoesea · ioetna · eonari |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| r | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| i | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| x | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- anaua + mana → amaua · mana · amau (3.0)
- anaua + mala → amaua · mana · amau (3.0)
- anaua + matar → amaua · mana · amau (3.0)
- anaua + manat → amaua · mana · amau (3.0)
- anaua + manar → amaua · mana · amau (3.0)
- anas + paor → aparas · pans · aps (2.5)
- anas + pare → apaas · pans · aps (2.5)
- anas + part → apatas · pans · aps (2.5)
- anas + papa → apaas · pans · aps (2.5)
- anas + pali → apaas · pans · aps (2.5)
- anas + paor → apara · pans · aps (2.5)
- anas + pare → apaa · pans · aps (2.5)
- anas + part → apata · pans · aps (2.5)
- anas + papa → apaa · pans · aps (2.5)
- anas + pali → apaia · pans · aps (2.5)

## ca rev

n: puesto 14/20 por mejor validación; 14/20 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| ∅ | 42 | 11332 | 3.0 | 674 | 0.05948 | 45 | cccc + cccc → cccc · cccc · cccc |
| e | 58 | 21834 | 3.0 | 1167 | 0.05345 | 84 | alte + ells → ats · ales · tals |
| i | 52 | 17767 | 3.0 | 907 | 0.05105 | 77 | uiii + iura → iiii · iia · aui |
| c | 20 | 6385 | 3.0 | 310 | 0.04855 | 28 | cccc + cccc → cccc · cccc · cccc |
| g | 3 | 1378 | 2.5 | 177 | 0.12845 | 1 | ueig + axis → uas · uegs · iues |
| p | 7 | 2564 | 2.5 | 196 | 0.07644 | 8 | papa + amar → apara · par · pra |
| r | 37 | 10946 | 2.5 | 634 | 0.05792 | 76 | llur + ells → les · llrs · ulls |
| l | 25 | 9870 | 2.5 | 523 | 0.05299 | 81 | uull + qual → ull · uull · luul |
| b | 3 | 1477 | 2.5 | 73 | 0.04942 | 9 | rebe + dret → edee · bet · tre |
| a | 111 | 39531 | 2.5 | 1952 | 0.04938 | 178 | alba + rebe → are · alae · bale |
| m | 15 | 5196 | 2.5 | 251 | 0.04831 | 3 | cama + qual → acala · mal · cla |
| u | 39 | 11588 | 2.5 | 549 | 0.04738 | 51 | amaua + amaua → amaua · auaua · amaua |
| s | 67 | 27879 | 2.5 | 1200 | 0.04304 | 10 | cors + hora → cha · cosa · rcoa |
| **n** | 30 | 10776 | 2.5 | 452 | 0.04195 | 18 | mana + meus → amaua · naus · smua |
| t | 36 | 16674 | 2.5 | 692 | 0.0415 | 68 | uent + deus → uns · uets · nues |
| d | 15 | 4090 | 2.5 | 168 | 0.04108 | 16 | tada + amar → atara · dar · tra |
| o | 11 | 3747 | 2.5 | 92 | 0.02455 | 1 | repo + emps → res · reos · pres |
| x | 9 | 2995 | 2.0 | 110 | 0.03673 | 0 | puix + uist → pit · puxt · iput |
| h | 10 | 2957 | 2.0 | 38 | 0.01285 | 0 | duch + iura → dir · duhra · acdur |
| y | 3 | 1307 | 2.0 | 6 | 0.00459 | 0 | quey + ueer → que · quyer · reque |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 3/20.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| e | 167 | 1 | 0 | 0.0 | 0 | correr + iorns → crirnr · coerns · srconr |
| r | 60 | 1 | 0 | 0.0 | 0 | doloro + plors → doloro · dorors · sldoro |
| **n** | 52 | 1 | 0 | 0.0 | 0 | demana + perant → damana · denant · tmdena |
| c | 4 | 0 | 0 | 0.0 | 0 | offici + offen → oioiei · ofcien · nfofei |
| u | 107 | 0 | 0 | 0.0 | 0 | estaua + estaua → eataua · esuaua · atesua |
| a | 291 | 0 | 0 | 0.0 | 0 | honrar + donas → hrnrar · hoaras · snhoar |
| i | 64 | 0 | 0 | 0.0 | 0 | partit + faria → ptrtit · paitia · arpait |
| x | 13 | 0 | 0 | 0.0 | 0 | enaixi + anima → eiaimi · enxima · aaenmi |
| d | 97 | 0 | 0 | 0.0 | 0 | donada + donas → dadasa ·  ·  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- mana + meus → amaua · naus · smua (2.5)
- mana + claus → amaua · naus · smua (2.5)
- mana + naus → amaua · naus · smua (2.5)
- mana + naus → anaua · naus · smua (2.5)
- iorn + uols → ius · ions · rios (2.5)
- iorn + moros → ims · ions · rios (2.5)
- iorn + morts → ims · ions · rios (2.5)
- iorn + lurs → ils · ions · rios (2.5)
- dien + ones → dos · dins · edis (2.5)
- ioan + uols → ius · ions · aios (2.5)
- torn + iorns → tis · tons · rtos (2.5)
- torn + ious → tis · tons · rtos (2.5)
- torn + ions → tis · tons · rtos (2.5)
- carn + hauem → che · canem · mrcae (2.5)
- carn + uert → cut · cant · rcat (2.5)

## it fwd

n: puesto 16/20 por mejor validación; 17/20 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| a | 59 | 26191 | 3.0 | 2312 | 0.08827 | 350 | ardi + uide → uei · uadi · udir |
| u | 79 | 38168 | 3.0 | 3022 | 0.07918 | 323 | uari + coro → coi · curi · cria |
| z | 1 | 366 | 2.5 | 97 | 0.26503 | 7 | zima + animo → aia · azma · amai |
| r | 30 | 13007 | 2.5 | 1623 | 0.12478 | 46 | riua + gira → gia · grua · guai |
| g | 10 | 5172 | 2.5 | 620 | 0.11988 | 9 | gira + mare → aia · magra · araim |
| t | 17 | 7986 | 2.5 | 847 | 0.10606 | 11 | tira + aere → aia · atra · arai |
| d | 43 | 22431 | 2.5 | 2086 | 0.093 | 25 | dura + apri → pia · apdra · praua |
| c | 33 | 16687 | 2.5 | 1497 | 0.08971 | 38 | ciel + uita → ual · ucel · ueli |
| l | 28 | 12609 | 2.5 | 1066 | 0.08454 | 17 | lume + auea → aue · alme · ameu |
| p | 32 | 16683 | 2.5 | 1383 | 0.0829 | 56 | pien + auea → uan · aupen · uenia |
| f | 27 | 14160 | 2.5 | 1146 | 0.08093 | 13 | fier + uide → uer · ufer · ueri |
| s | 39 | 20130 | 2.5 | 1540 | 0.0765 | 75 | sien + auea → uan · ausen · uenia |
| o | 31 | 11858 | 2.5 | 887 | 0.0748 | 88 | orme + parmi → pie · pome · pmer |
| ∅ | 8 | 2790 | 2.5 | 205 | 0.07348 | 2 | uuoi + uuol → uului · uoi · uoi |
| m | 67 | 36856 | 2.5 | 2514 | 0.06821 | 49 | amara + amara → amara · amama · amara |
| **n** | 33 | 17853 | 2.5 | 1207 | 0.06761 | 19 | nude + onde → oue · onde · odeu |
| e | 28 | 12708 | 2.5 | 853 | 0.06712 | 68 | esta + sott → sta · seta · stas |
| i | 26 | 10622 | 2.5 | 533 | 0.05018 | 49 | uiua + suoi → usuau · sui · usa |
| q | 4 | 1810 | 2.0 | 140 | 0.07735 | 0 | qual + dura → dal · dqal · dalu |
| b | 8 | 4581 | 2.0 | 215 | 0.04693 | 0 | bene + bene → bee · bbne · bnee |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 18/20.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| e | 25 | 1 | 0 | 0.0 | 0 | membra + camera → mamama · camera · marabc |
| o | 116 | 1 | 0 | 0.0 | 0 | popolo + popolo → popopo · popolo · poloop |
| u | 457 | 0 | 0 | 0.0 | 0 | auanti + dante → adaeai ·  ·  |
| t | 62 | 0 | 0 | 0.0 | 0 | eterna + fiera → eieaea · fietna · einarf |
| m | 490 | 0 | 0 | 0.0 | 0 | amante + dante → adaeae ·  ·  |
| a | 49 | 0 | 0 | 0.0 | 0 | caccia + lascio → cacoca · lacaia · caiacl |
| l | 161 | 0 | 0 | 0.0 | 0 | eletto + dritto → ereteo · drelto · ertotd |
| i | 137 | 0 | 0 | 0.0 | 0 | uiuere + paura → uauaue · pauire · uareep |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| f | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| r | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| **n** | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- nude + onde → oue · onde · odeu (2.5)
- nude + onda → oue · onde · odeu (2.5)
- nude + oura → oue · onde · odeu (2.5)
- note + uoci → uie · unte · uteo (2.5)
- note + uoti → uie · unte · uteo (2.5)
- nate + sali → sie · snte · stea (2.5)
- nate + saui → sie · snte · stea (2.5)
- nate + uani → uie · unte · utea (2.5)
- nate + sani → sie · snte · stea (2.5)
- nate + stati → sie · snte · stea (2.5)
- nate + uoti → uie · unte · utea (2.5)
- nate + uari → uie · unte · utea (2.5)
- nate + usati → uie · unte · utea (2.5)
- nuto + uita → uuo · unto · utou (2.5)
- nuto + uuol → uuo · unto · utou (2.5)

## it rev

n: puesto 9/19 por mejor validación; 7/19 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| u | 52 | 19630 | 3.0 | 1516 | 0.07723 | 103 | amaua + amara → amara · auara · amara |
| m | 29 | 12096 | 3.0 | 869 | 0.07184 | 40 | fama + usar → auara · mar · fra |
| d | 48 | 22564 | 3.0 | 1488 | 0.06595 | 202 | uada + dura → auara · dara · aura |
| i | 100 | 58325 | 3.0 | 2050 | 0.03515 | 120 | agli + gelo → ago · agio · lago |
| a | 111 | 69731 | 3.0 | 1865 | 0.02675 | 130 | stea + quei → sei · stai · esti |
| p | 9 | 4870 | 2.5 | 442 | 0.09076 | 36 | dopo + leone → odono · pone · edno |
| r | 86 | 34929 | 2.5 | 2662 | 0.07621 | 239 | amara + amara → amara · arara · amara |
| z | 4 | 2716 | 2.5 | 167 | 0.06149 | 22 | sanz + uenia → sui · sazia · ansai |
| **n** | 68 | 32771 | 2.5 | 1943 | 0.05929 | 129 | uene + miei → emeie · nei · uie |
| t | 78 | 32114 | 2.5 | 1887 | 0.05876 | 69 | nata + menato → amata · tato · onta |
| g | 18 | 8820 | 2.5 | 518 | 0.05873 | 34 | rege + grida → erede · geda · arde |
| c | 43 | 17626 | 2.5 | 963 | 0.05464 | 57 | poco + fuor → oforo · cor · pro |
| l | 57 | 27605 | 2.5 | 1283 | 0.04648 | 78 | uele + miei → emeie · lei · uie |
| s | 42 | 12985 | 2.5 | 593 | 0.04567 | 49 | uisi + dura → idiai · sia · uai |
| b | 6 | 2651 | 2.5 | 113 | 0.04263 | 6 | tebe + fier → efere · ber · tre |
| ∅ | 30 | 13862 | 2.5 | 530 | 0.03823 | 31 | uiii + uita → iiti · uita · aiuti |
| o | 109 | 65259 | 2.5 | 2001 | 0.03066 | 94 | alto + lati → ali · aloi · tali |
| e | 111 | 69551 | 2.5 | 1950 | 0.02804 | 81 | onde + uidi → odi · onei · doni |
| k | 1 | 1099 | 2.0 | 3 | 0.00273 | 0 | mark + arno → man · makno · orman |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 5/19.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| l | 358 | 1 | 0 | 0.0 | 0 | fedele + fedele → fedele · felele · edfele |
| t | 1663 | 1 | 0 | 0.0 | 0 | leuata + reame → larama · letame · eulema |
| r | 1312 | 1 | 0 | 0.0 | 0 | tenere + genti → tenete · tereti · intete |
| c | 376 | 1 | 0 | 0.0 | 0 | radici + madre → rimiri · racire · edrari |
| **n** | 270 | 1 | 0 | 0.0 | 0 | uomini + comune → uicini · uonine · emuoni |
| s | 569 | 1 | 0 | 0.0 | 0 | riposo + dicono → rodono · risono · oprino |
| u | 491 | 1 | 0 | 0.0 | 0 | riceue + fiera → recere · riuera · acrire |
| m | 90 | 1 | 0 | 0.0 | 0 | madama + madama → madama · mamama · admama |
| g | 127 | 1 | 0 | 0.0 | 0 | parigi + rapina → pirini · pagina · arpani |
| a | 141 | 0 | 0 | 0.0 | 0 | intrar + altrui → irarur · inarui · itinur |
| o | 101 | 0 | 0 | 0.0 | 0 | uegnon + genti → ungntn · ueonti · iguetn |
| e | 88 | 0 | 0 | 0.0 | 0 | correr + forte → crfrtr · coerte · ercotr |
| d | 107 | 0 | 0 | 0.0 | 0 | strada + uerace → sauaca · stdace · erstca |
| i | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| k | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- uene + miei → emeie · nei · uie (2.5)
- uene + duro → edee · neo · oue (2.5)
- uene + puoi → epeie · nei · uie (2.5)
- uene + muto → emee · neo · oue (2.5)
- uene + lupo → elee · neo · oue (2.5)
- uene + furo → efee · neo · oue (2.5)
- uene + suso → esee · neo · oue (2.5)
- uene + muro → emee · neo · oue (2.5)
- uene + puro → epee · neo · oue (2.5)
- uene + muso → emee · neo · oue (2.5)
- uene + luci → eleie · nei · uie (2.5)
- uene + lupi → eleie · nei · uie (2.5)
- uene + lumi → eleie · nei · uie (2.5)
- uene + auro → eaee · neo · oue (2.5)
- uene + curo → ecee · neo · oue (2.5)

## la fwd

n: puesto 12/21 por mejor validación; 14/21 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| u | 38 | 12253 | 3.0 | 555 | 0.0453 | 80 | uera + pueri → pia · pura · prae |
| f | 11 | 3948 | 2.5 | 282 | 0.07143 | 2 | fert + agri → ait · afrt · arte |
| p | 13 | 4442 | 2.5 | 281 | 0.06326 | 6 | puer + essem → sur · esper · serue |
| l | 15 | 4152 | 2.5 | 256 | 0.06166 | 9 | leua + sicut → ita · silua · iuaes |
| m | 32 | 9981 | 2.5 | 602 | 0.06031 | 31 | amat + ista → aiata · iam · ait |
| d | 28 | 9031 | 2.5 | 493 | 0.05459 | 44 | deum + suum → sem · sdum · sume |
| t | 17 | 6223 | 2.5 | 325 | 0.05223 | 15 | tuum + istud → sum · istum · sumui |
| c | 8 | 2970 | 2.5 | 125 | 0.04209 | 6 | cain + data → dan · dcin · dina |
| s | 43 | 14137 | 2.5 | 558 | 0.03947 | 3 | suam + serua → eum · sesam · eamus |
| a | 35 | 10879 | 2.5 | 416 | 0.03824 | 28 | arte + ista → ire · iate · iter |
| i | 56 | 16222 | 2.5 | 477 | 0.0294 | 26 | igne + sinu → sue · sine · sneg |
| **n** | 20 | 5546 | 2.5 | 161 | 0.02903 | 1 | unum + iuda → uiuum · iunm · uim |
| e | 29 | 9415 | 2.5 | 253 | 0.02687 | 2 | ergo + lege → leo · lego · lgor |
| o | 37 | 10173 | 2.5 | 208 | 0.02045 | 1 | orta + morte → mea · mota · mtar |
| q | 11 | 4852 | 2.0 | 237 | 0.04885 | 0 | quod + amor → aud · aqod · aodu |
| h | 10 | 3435 | 2.0 | 104 | 0.03028 | 0 | haec + haec → hac · hhec · heca |
| b | 8 | 2180 | 2.0 | 59 | 0.02706 | 0 | bona + sunt → sta · sbna · snao |
| r | 12 | 3787 | 2.0 | 102 | 0.02693 | 0 | raro + dare → deo · drro · droa |
| g | 6 | 1989 | 2.0 | 50 | 0.02514 | 0 | gens + haec → aes · hagns · anseh |
| z | 1 | 369 | 2.0 | 5 | 0.01355 | 0 | zara + uiri → uia · uzra · uraa |
| ∅ | 4 | 804 | 2.0 | 10 | 0.01244 | 0 | uult + alta → uuau · aut · utla |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 4/21.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| u | 122 | 1 | 0 | 0.0 | 0 | rursus + paruum → rarmrs · paruus · raussp |
| m | 83 | 1 | 0 | 0.0 | 0 | amator + clamor → alatar · clamor · alortc |
| b | 61 | 1 | 0 | 0.0 | 0 | ibique + tribus → irisie · tribue · irueqt |
| **n** | 240 | 1 | 0 | 0.0 | 0 | initio + initio → initio · ininio · inioti |
| r | 25 | 1 | 0 | 0.0 | 0 | erexit + fuerit → euetet · fuerit · euitxf |
| o | 171 | 0 | 0 | 0.0 | 0 | populo + populo → popupo · popolo · poloup |
| g | 149 | 0 | 0 | 0.0 | 0 | igitur + primus → irisir · prigur · irurtp |
| i | 204 | 0 | 0 | 0.0 | 0 | uiuere + uideri → uiueue · uiuire · uireeu |
| t | 57 | 0 | 0 | 0.0 | 0 | etenim + plene → eleeem · pletim · elimnp |
| a | 11 | 0 | 0 | 0.0 | 0 | mambre + timore → mimeme · timare · mirebt |
| l | 108 | 0 | 0 | 0.0 | 0 | elegit + magis → eaeset · maelit · eaitgm |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| f | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- unum + iuda → uiuum · iunm · uim (2.5)

## la rev

n: puesto 8/19 por mejor validación; 8/19 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| p | 3 | 1012 | 2.5 | 84 | 0.083 | 1 | saepe + dare → sedere · sapere · esare |
| ∅ | 6 | 1266 | 2.5 | 102 | 0.08057 | 2 | alii + cuius → aiciui · alius · salui |
| r | 50 | 12879 | 2.5 | 679 | 0.05272 | 98 | uere + dura → edere · urera · aure |
| u | 22 | 5346 | 2.5 | 273 | 0.05107 | 20 | usus + sumus → susus · usus · suus |
| m | 36 | 11542 | 2.5 | 571 | 0.04947 | 41 | suam + pure → spe · sume · asue |
| l | 21 | 6244 | 2.5 | 295 | 0.04725 | 34 | uolo + sunt → osoo · lot · tuo |
| s | 52 | 21075 | 2.5 | 909 | 0.04313 | 13 | dies + simon → deo · dison · nedio |
| **n** | 35 | 10381 | 2.5 | 412 | 0.03969 | 23 | domini + nobis → dimisi · donis · mdosi |
| a | 51 | 17660 | 2.5 | 579 | 0.03279 | 20 | uita + arte → uae · uiae · tuie |
| i | 56 | 18804 | 2.5 | 536 | 0.0285 | 4 | alii + scias → asa · alias · siala |
| t | 36 | 11416 | 2.5 | 321 | 0.02812 | 7 | sint + uita → sua · sita · nsia |
| e | 80 | 28295 | 2.5 | 738 | 0.02608 | 6 | arte + notam → ana · aream · mtara |
| b | 13 | 4014 | 2.5 | 90 | 0.02242 | 1 | moab + aran → man · mobn · amon |
| d | 19 | 5690 | 2.0 | 206 | 0.0362 | 0 | quid + uias → qua · qudas · siqua |
| h | 6 | 1963 | 2.0 | 60 | 0.03057 | 0 | mihi + hinc → iini · hinc · cmni |
| o | 49 | 16331 | 2.0 | 417 | 0.02553 | 0 | opto + rete → ore · opoe · tope |
| c | 17 | 6222 | 2.0 | 123 | 0.01977 | 0 | haec + manu → heu · hacu · ehau |
| g | 9 | 2498 | 2.0 | 43 | 0.01721 | 0 | lege + alta → eete · lgeta · alte |
| x | 3 | 1030 | 2.0 | 7 | 0.0068 | 0 | dixi + dici → didici · dxici · idci |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 6/19.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| r | 903 | 2 | 6 | 0.00664 | 0 | genere + tenere → genere · gerere · engere |
| t | 163 | 1 | 0 | 0.0 | 0 | parata + parte → parata · patate · erpata |
| i | 276 | 1 | 0 | 0.0 | 0 | stetit + statim → stetit · stitim · mestit |
| a | 214 | 1 | 0 | 0.0 | 0 | aeneae + pensat → aeneae · aeaeat · tnaeae |
| d | 41 | 1 | 0 | 0.0 | 0 | recede + recede → recede · redede · ecrede |
| **n** | 271 | 1 | 0 | 0.0 | 0 | nemini + humili → nihili · nenili · imneli |
| u | 242 | 0 | 0 | 0.0 | 0 | summum + summum → smsmum · suumum · mmsuum |
| e | 133 | 0 | 0 | 0.0 | 0 | posses + essem → pseses · poesem · mspoes |
| l | 46 | 0 | 0 | 0.0 | 0 | humili + summum → hisiui · hulium · mmhuui |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| x | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- domini + nobis → dimisi · donis · mdosi (2.5)
- domini + foris → dimisi · donis · mdosi (2.5)
- domini + modis → dimisi · donis · mdosi (2.5)
- domini + bonis → dimisi · donis · mdosi (2.5)
- domini + nimis → dimisi · donis · mdosi (2.5)
- domini + oris → dimisi · donis · mdosi (2.5)
- domini + uobis → dimisi · donis · mdosi (2.5)
- domini + ponis → dimisi · donis · mdosi (2.5)
- domini + domus → dimisi · donis · mdosi (2.5)
- domini + solis → dimisi · donis · mdosi (2.5)
- domini + domos → dimisi · donis · mdosi (2.5)
- uana + mari → amara · unari · iura (2.5)
- uana + mari → amara · nari · iura (2.5)
- sana + beati → abata · nati · ista (2.5)
- sana + nati → aata · nati · ista (2.5)

## la_rit fwd

n: puesto 12/19 por mejor validación; 12/19 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| s | 11 | 1389 | 2.5 | 41 | 0.02952 | 3 | suum + unus → uum · usum · uumu |
| e | 6 | 476 | 2.5 | 10 | 0.02101 | 3 | eius + meum → mis · meus · musi |
| i | 20 | 1984 | 2.0 | 97 | 0.04889 | 0 | uiuis + tuos → utuu · tuis · utsi |
| f | 4 | 399 | 2.0 | 12 | 0.03008 | 0 | fons + uoce → uos · ufns · unso |
| t | 10 | 1300 | 2.0 | 36 | 0.02769 | 0 | tuae + tuae → tue · ttae · taeu |
| q | 8 | 1247 | 2.0 | 33 | 0.02646 | 0 | quas + iuua → uas · iuqas · uasui |
| h | 5 | 513 | 2.0 | 10 | 0.01949 | 0 | hanc + hanc → hac · hhnc · hnca |
| u | 8 | 796 | 2.0 | 11 | 0.01382 | 0 | unus + deum → dns · duus · dusn |
| d | 5 | 555 | 2.0 | 6 | 0.01081 | 0 | deum + iuua → iam · idum · iume |
| a | 6 | 581 | 2.0 | 5 | 0.00861 | 0 | audi + sunt → sui · sadi · sdiu |
| m | 5 | 489 | 2.0 | 4 | 0.00818 | 0 | meum + iuua → iam · imum · iume |
| **n** | 8 | 1122 | 2.0 | 7 | 0.00624 | 0 | unum + fili → uiuum · fiunm · uimf |
| o | 7 | 431 | 2.0 | 1 | 0.00232 | 0 | omne + sint → ite · sione · inems |
| b | 2 | 187 | 1.5 | 0 | 0.0 | 0 | bona + omne → mea · ombna · mnaoo |
| p | 1 | 79 | 1.5 | 0 | 0.0 | 0 | post + esse → eet · epst · esto |
| l | 1 | 45 | 1.0 | 0 | 0.0 | 0 | loco + bona → bao · blco · bcoo |
| c | 1 | 53 | 1.0 | 0 | 0.0 | 0 | cede + meum → mme · mcde · mdee |
| x | 1 | 107 | 1.0 | 0 | 0.0 | 0 | xiii + fili → ii · fixii · iiiif |
| g | 2 | 59 | 1.0 | 0 | 0.0 | 0 | igitur + igitur → igitir · igigur · igurti |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 6/19.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| o | 31 | 0 | 0 | 0.0 | 0 | populo + paule → papepo · papolo · paloup |
| g | 22 | 0 | 0 | 0.0 | 0 | igitur + adiuua → idiair · adigur · idurta |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| a | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| f | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| **n** | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| u | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| i | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| x | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

## la_rit rev

n: puesto 14/16 por mejor validación; 14/16 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| m | 14 | 1600 | 2.5 | 73 | 0.04562 | 1 | suum + audi → sui · sumi · usui |
| s | 18 | 2297 | 2.5 | 55 | 0.02394 | 2 | nisi + tibi → inibi · sibi · inbi |
| a | 10 | 1025 | 2.5 | 4 | 0.0039 | 1 | uita + uitam → uum · uiam · tuim |
| u | 5 | 404 | 2.0 | 6 | 0.01485 | 0 | iesus + iesu → isisus · iusu · eius |
| ∅ | 4 | 310 | 2.0 | 4 | 0.0129 | 0 | filii + fili → filii · fiii · ilfii |
| d | 4 | 366 | 2.0 | 4 | 0.01093 | 0 | cede + deus → eeue · deus · scue |
| h | 3 | 294 | 2.0 | 3 | 0.0102 | 0 | mihi + domino → idini · hino · omni |
| e | 17 | 1732 | 2.0 | 17 | 0.00982 | 0 | tuae + tuum → tam · tuem · atum |
| c | 10 | 1191 | 2.0 | 10 | 0.0084 | 0 | nunc + omne → noe · nuce · nnue |
| t | 5 | 557 | 2.0 | 3 | 0.00539 | 0 | sint + uitam → sua · sitam · mnsia |
| o | 9 | 702 | 2.0 | 2 | 0.00285 | 0 | uero + uerum → uum · ueom · ruem |
| i | 14 | 1289 | 1.5 | 0 | 0.0 | 0 | audi + iuxta → ait · auita · adaut |
| l | 3 | 249 | 1.5 | 0 | 0.0 | 0 | fili + audi → fiidi · flidi · ifdi |
| **n** | 5 | 344 | 1.5 | 0 | 0.0 | 0 | amen + meum → a · amnm · meam |
| b | 6 | 580 | 1.5 | 0 | 0.0 | 0 | tibi + tibi → tiibi · tbibi · itbi |
| r | 2 | 57 | 1.0 | 0 | 0.0 | 0 | habere + habere → hebere · harere · ebhare |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 1/16.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| **n** | 20 | 0 | 0 | 0.0 | 0 | domini + domini → dimini · donini · imdoni |
| a | 10 | 0 | 0 | 0.0 | 0 | animam + animam → amamam · anamam · mianam |
| r | 20 | 0 | 0 | 0.0 | 0 | habere + libera → hebere · harera · abhare |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| i | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| u | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

## osp_med fwd

n: puesto 17/21 por mejor validación; 13/21 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| a | 56 | 15902 | 3.0 | 688 | 0.04326 | 59 | asno + usan → uno · uano · unos |
| d | 34 | 10363 | 2.5 | 800 | 0.0772 | 20 | dire + cura → cae · cdre · crei |
| r | 20 | 6848 | 2.5 | 512 | 0.07477 | 58 | rais + mala → mas · mris · misa |
| s | 26 | 8235 | 2.5 | 576 | 0.06995 | 34 | sean + usan → uen · usan · uane |
| b | 5 | 1772 | 2.5 | 123 | 0.06941 | 10 | buen + sabe → aun · saben · aenus |
| f | 21 | 6672 | 2.5 | 461 | 0.06909 | 18 | fare + casa → cae · cfre · crea |
| o | 17 | 5229 | 2.5 | 353 | 0.06751 | 10 | oido + tira → tio · todo · tdoi |
| u | 27 | 8474 | 2.5 | 565 | 0.06667 | 61 | suso + iesu → sesos · iesu · seoi |
| l | 16 | 5205 | 2.5 | 302 | 0.05802 | 28 | loor + mora → mar · mlor · moro |
| e | 35 | 9403 | 2.5 | 520 | 0.0553 | 27 | este + uiste → uee · uete · utes |
| m | 34 | 11774 | 2.5 | 581 | 0.04935 | 19 | amada + mala → amada · mama · amad |
| c | 29 | 9768 | 2.5 | 385 | 0.03941 | 32 | caer + sabe → ser · scer · sera |
| g | 8 | 2776 | 2.5 | 106 | 0.03818 | 1 | gula + real → eua · regla · elaur |
| i | 18 | 5751 | 2.5 | 218 | 0.03791 | 9 | iues + dura → das · dies · desu |
| t | 20 | 6593 | 2.5 | 202 | 0.03064 | 10 | tira + otro → oia · otra · orai |
| p | 23 | 7627 | 2.0 | 420 | 0.05507 | 0 | poco + loor → oro · lopco · ocool |
| **n** | 4 | 1208 | 2.0 | 51 | 0.04222 | 0 | nada + sabe → sea · snda · sdaa |
| h | 1 | 279 | 2.0 | 9 | 0.03226 | 0 | hora + loco → loa · lhra · lrao |
| q | 3 | 1251 | 2.0 | 37 | 0.02958 | 0 | qual + suyo → sol · sqal · salu |
| y | 9 | 3526 | 2.0 | 89 | 0.02524 | 0 | yase + casa → cae · cyse · csea |
| ∅ | 7 | 586 | 2.0 | 4 | 0.00683 | 0 | llama + alma → lalala · alma · lamaa |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 20/21.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| c | 10 | 1 | 0 | 0.0 | 0 | acabar + acabar → acabar · acacar · acarba |
| u | 17 | 1 | 0 | 0.0 | 0 | iuisio + ouiste → iuisio · ouiuio · iuioso |
| m | 25 | 0 | 0 | 0.0 | 0 | amador + todos → aoasar · toamor · aoordt |
| i | 21 | 0 | 0 | 0.0 | 0 | ningun + sigue → ningnn · siniun · niungs |
| y | 35 | 0 | 0 | 0.0 | 0 | ayades + poder → aoadas · poayes · aoesdp |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| f | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| a | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| r | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| **n** | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

## osp_med rev

n: puesto 7/20 por mejor validación; 7/20 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| ∅ | 3 | 763 | 2.5 | 64 | 0.08388 | 1 | cree + oreia → ereie · ceia · arcie |
| d | 35 | 9936 | 2.5 | 675 | 0.06793 | 78 | cada + locano → alana · dano · ocna |
| y | 7 | 3234 | 2.5 | 217 | 0.0671 | 21 | saya + fase → aasa · yase · essa |
| p | 9 | 2573 | 2.5 | 169 | 0.06568 | 8 | sopo + saca → ooco · poca · asco |
| r | 54 | 17933 | 2.5 | 1172 | 0.06535 | 80 | para + grado → pagada · prado · opda |
| c | 28 | 7977 | 2.5 | 500 | 0.06268 | 39 | saca + este → asaa · cae · esa |
| **n** | 50 | 18007 | 2.5 | 999 | 0.05548 | 130 | bien + fizo → beo · bino · ebio |
| m | 18 | 5673 | 2.5 | 310 | 0.05464 | 24 | fama + lana → alana · mana · afna |
| l | 20 | 7333 | 2.5 | 354 | 0.04827 | 16 | mala + grado → amada · lado · omda |
| u | 33 | 9295 | 2.5 | 411 | 0.04422 | 12 | daua + lana → alana · uana · adna |
| s | 44 | 15398 | 2.5 | 623 | 0.04046 | 43 | dias + diste → dat · diste · eadit |
| a | 112 | 39464 | 2.5 | 1583 | 0.04011 | 71 | alma + como → amo · alao · malo |
| g | 15 | 4085 | 2.5 | 162 | 0.03966 | 2 | paga + lana → alana · gana · apna |
| b | 7 | 1966 | 2.5 | 68 | 0.03459 | 10 | lobo + poca → opoco · boca · alco |
| o | 104 | 36724 | 2.5 | 1025 | 0.02791 | 61 | digo + oios → dos · dios · gdis |
| e | 57 | 19658 | 2.5 | 525 | 0.02671 | 28 | ante + uete → aue · anee · tane |
| i | 22 | 5228 | 2.5 | 127 | 0.02429 | 21 | ansi + casa → aca · ania · sana |
| z | 2 | 875 | 2.0 | 28 | 0.032 | 0 | diez + dios → des · dizs · edis |
| t | 17 | 6276 | 2.0 | 144 | 0.02294 | 0 | sant + uanas → sus · sats · nsas |
| x | 3 | 1043 | 2.0 | 2 | 0.00192 | 0 | dexe + reir → ereie · dxeir · rdie |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 1/20.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| **n** | 150 | 2 | 2 | 0.01333 | 0 | manana + manana → manana · manana · anmana |
| a | 172 | 1 | 0 | 0.0 | 0 | entrar + antes → erarer · enares · stener |
| s | 177 | 1 | 0 | 0.0 | 0 | goloso + goloso → goloso · gososo · olgoso |
| e | 424 | 1 | 0 | 0.0 | 0 | querer + querer → qrerer · querer · requer |
| l | 46 | 1 | 0 | 0.0 | 0 | dixele + uilesa → deuese · dilesa · axdise |
| r | 378 | 1 | 0 | 0.0 | 0 | tomara + romano → tamana · torano · omtona |
| d | 365 | 1 | 0 | 0.0 | 0 | penada + ganado → pagada · pedado · onpeda |
| i | 40 | 1 | 0 | 0.0 | 0 | nauaia + dauid → nauaia · naiaid · dunaia |
| u | 269 | 1 | 0 | 0.0 | 0 | pasaua + usado → pasada · pauado · ospada |
| o | 223 | 0 | 0 | 0.0 | 0 | uersos + merced → usmses · ueosed · druees |
| c | 31 | 0 | 0 | 0.0 | 0 | urraca + grand → uagana · urcand · drurna |
| b | 24 | 0 | 0 | 0.0 | 0 | estaba + estas → eaeasa ·  ·  |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| x | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Estricto, mejores parejas con k = n:

- manana + manana → manana · manana · anmana (2)
- manana + tamana → manana · manana · anmana (2)

Mejores parejas con k = n:

- bien + fizo → beo · bino · ebio (2.5)
- bien + fiio → beo · bino · ebio (2.5)
- bien + digo → beo · bino · ebio (2.5)
- bien + fiso → beo · bino · ebio (2.5)
- bien + cielo → beo · bino · ebio (2.5)
- bien + creo → beo · bino · ebio (2.5)
- bien + uino → beo · bino · ebio (2.5)
- bien + dixo → beo · bino · ebio (2.5)
- bien + riso → beo · bino · ebio (2.5)
- bien + miedo → beo · bino · ebio (2.5)
- bien + uieio → beo · bino · ebio (2.5)
- bien + uido → beo · bino · ebio (2.5)
- bien + rico → beo · bino · ebio (2.5)
- bien + pico → beo · bino · ebio (2.5)
- bien + fino → beo · bino · ebio (2.5)

## osp_xv fwd

n: puesto 2/23 por mejor validación; 2/23 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| a | 45 | 14016 | 3.0 | 630 | 0.04495 | 19 | asno + usar → uso · uano · unos |
| **n** | 7 | 2417 | 2.5 | 217 | 0.08978 | 14 | eneas + sera → esees · senas · esas |
| d | 34 | 10735 | 2.5 | 812 | 0.07564 | 26 | dias + mudar → uis · mudas · uasim |
| e | 25 | 7488 | 2.5 | 494 | 0.06597 | 39 | este + usar → use · uete · utes |
| u | 29 | 10236 | 2.5 | 674 | 0.06585 | 93 | unas + unto → uos · uuas · uasn |
| b | 10 | 3071 | 2.5 | 198 | 0.06447 | 8 | bien + auia → uan · auben · uenia |
| s | 32 | 10464 | 2.5 | 647 | 0.06183 | 33 | asaz + alas → alaa · alas · alza |
| r | 21 | 6704 | 2.5 | 371 | 0.05534 | 20 | roer + poco → por · prer · pero |
| h | 21 | 6082 | 2.5 | 316 | 0.05196 | 15 | hare + cada → cae · chre · crea |
| m | 36 | 13233 | 2.5 | 611 | 0.04617 | 21 | amada + cada → acaa · cama · acad |
| l | 24 | 8028 | 2.5 | 336 | 0.04185 | 31 | leon + pero → pon · plon · pone |
| c | 34 | 12052 | 2.5 | 474 | 0.03933 | 12 | crio + nadie → aro · nacio · aiorn |
| i | 43 | 14457 | 2.5 | 466 | 0.03223 | 18 | uiuos + cosa → uuau · uis · uso |
| t | 21 | 6967 | 2.5 | 211 | 0.03029 | 3 | tane + seays → ese · setne · eneas |
| o | 16 | 3630 | 2.5 | 97 | 0.02672 | 2 | oydo + leydo → loo · lodo · ldoy |
| y | 9 | 4608 | 2.5 | 122 | 0.02648 | 17 | yran + areu → aun · ayan · aanr |
| z | 1 | 322 | 2.0 | 32 | 0.09938 | 0 | zeus + deia → das · dzus · duse |
| f | 13 | 3878 | 2.0 | 205 | 0.05286 | 0 | fino + roias → oso · rofno · onoir |
| p | 26 | 9084 | 2.0 | 389 | 0.04282 | 0 | poco + lobo → loo · lpco · lcoo |
| k | 1 | 482 | 2.0 | 18 | 0.03734 | 0 | kane + cada → cae · ckne · cnea |
| q | 5 | 2510 | 2.0 | 69 | 0.02749 | 0 | qual + cuya → cal · cqal · calu |
| g | 8 | 3032 | 2.0 | 55 | 0.01814 | 0 | gran + otra → tan · otgan · tanro |
| ∅ | 11 | 968 | 2.0 | 9 | 0.0093 | 0 | lleue + salen → lalle · salue · lauees |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 3/23.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| i | 54 | 1 | 0 | 0.0 | 0 | titulo + estilo → tstuto · estilo · tsloue |
| c | 16 | 1 | 0 | 0.0 | 0 | acabar + flacas → alabar · flacar · alarbf |
| **n** | 47 | 1 | 0 | 0.0 | 0 | eneida + rienda → eieaea · rienda · eidair |
| u | 24 | 1 | 0 | 0.0 | 0 | iuicio + uicio → iuicio ·  ·  |
| p | 54 | 0 | 0 | 0.0 | 0 | aparte + cierto → aiarae · ciapte · aiterc |
| a | 17 | 0 | 0 | 0.0 | 0 | dadiua + podido → dododa · podaua · douaip |
| m | 113 | 0 | 0 | 0.0 | 0 | amarga + claros → alaraa · clamga · algarc |
| f | 40 | 0 | 0 | 0.0 | 0 | efecto + cierto → eieceo · ciefto · eitocc |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| r | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| k | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- eneas + sera → esees · senas · esas (2.5)
- eneas + semp → esees · senas · esas (2.5)
- eneas + seso → eseoes · senas · esas (2.5)
- eneas + senal → eseles · senas · esas (2.5)
- eneas + sepas → eseses · senas · esas (2.5)
- eneas + seas → eseses · senas · esas (2.5)
- eneas + seas → esees · senas · esas (2.5)
- eneas + seys → eseses · senas · esas (2.5)
- eneas + seda → esees · senas · esas (2.5)
- eneas + sepa → esees · senas · esas (2.5)
- eneas + seras → eseses · senas · esas (2.5)
- eneas + sean → esees · senas · esas (2.5)
- eneas + seco → eseoes · senas · esas (2.5)
- eneas + senas → eseses · senas · esas (2.5)

## osp_xv rev

n: puesto 4/20 por mejor validación; 3/20 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| o | 118 | 43171 | 3.0 | 1095 | 0.02536 | 120 | usos + esso → sesos · oso · uos |
| i | 15 | 2846 | 2.5 | 224 | 0.07871 | 4 | alli + malos → amo · alios · slalo |
| c | 16 | 4605 | 2.5 | 232 | 0.05038 | 11 | poco + puta → ooto · cota · apto |
| **n** | 44 | 17983 | 2.5 | 887 | 0.04932 | 70 | uean + dias → uas · uens · aues |
| d | 31 | 9373 | 2.5 | 422 | 0.04502 | 27 | nada + nada → aada · dada · anda |
| ∅ | 7 | 1613 | 2.5 | 70 | 0.0434 | 5 | mill + mill → mlll · mil · mil |
| s | 34 | 13383 | 2.5 | 524 | 0.03915 | 1 | pues + ruego → pro · puso · epuo |
| r | 50 | 17250 | 2.5 | 656 | 0.03803 | 19 | para + sido → pasada · prado · opda |
| m | 20 | 6971 | 2.5 | 247 | 0.03543 | 1 | como + ocho → ocoho · moho · ocho |
| z | 16 | 5785 | 2.5 | 178 | 0.03077 | 1 | laza + usaba → alaba · zaba · alba |
| a | 135 | 47406 | 2.5 | 1413 | 0.02981 | 92 | obra + pero → oro · obao · robo |
| e | 59 | 21667 | 2.5 | 540 | 0.02492 | 40 | ayre + pero → aro · ayeo · rayo |
| l | 23 | 10073 | 2.5 | 226 | 0.02244 | 20 | solo + esto → osoo · loo · oso |
| b | 11 | 3209 | 2.5 | 47 | 0.01465 | 2 | lobo + rota → oroto · bota · alto |
| p | 4 | 1605 | 2.0 | 72 | 0.04486 | 0 | semp + uemos → sus · seps · mses |
| y | 11 | 5318 | 2.0 | 196 | 0.03686 | 0 | uaya + para → aara · uyara · aura |
| g | 12 | 4266 | 2.0 | 156 | 0.03657 | 0 | paga + mata → amata · pgata · apta |
| u | 31 | 9617 | 2.0 | 310 | 0.03223 | 0 | breue + mena → beene · buena · arbne |
| t | 20 | 8289 | 2.0 | 173 | 0.02087 | 0 | mata + nada → amada · tada · amda |
| x | 6 | 2241 | 2.0 | 12 | 0.00535 | 0 | baxa + pero → baara · bxaro · obra |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 1/20.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| **n** | 138 | 2 | 3 | 0.02174 | 0 | manana + manana → manana · manana · anmana |
| e | 489 | 1 | 0 | 0.0 | 0 | tienen + cierto → tncntn · tiento · oetitn |
| c | 149 | 1 | 0 | 0.0 | 0 | merece + carece → merece · mecece · ermece |
| r | 157 | 1 | 0 | 0.0 | 0 | camara + camara → camara · carara · amcara |
| d | 285 | 1 | 0 | 0.0 | 0 | danada + dando → danada · dadado · ondada |
| s | 27 | 1 | 0 | 0.0 | 0 | dicese + cielo → decele · diselo · ocdile |
| a | 391 | 0 | 0 | 0.0 | 0 | falsas + falta → fsfsts · faasta · alfats |
| o | 145 | 0 | 0 | 0.0 | 0 | uersos + desde → usdsds · ueosde · erueds |
| i | 94 | 0 | 0 | 0.0 | 0 | sofrir + cobrar → srcrar · soirar · rfsoar |
| l | 17 | 0 | 0 | 0.0 | 0 | escala + espana → eaeana · eslana · acesna |
| u | 55 | 0 | 0 | 0.0 | 0 | estaua + espana → eaeana · esuana · atesna |
| b | 29 | 0 | 0 | 0.0 | 0 | estaba + espana → eaeana · esbana · atesna |
| m | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| t | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| x | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Estricto, mejores parejas con k = n:

- manana + manana → manana · manana · anmana (2)
- manana + danada → manada · manada · anmada (2)
- manana + casada → manada · manada · anmada (2)

Mejores parejas con k = n:

- uean + dias → uas · uens · aues (2.5)
- uean + unas → uas · uens · aues (2.5)
- uean + alas → uas · uens · aues (2.5)
- uean + seays → uas · uens · aues (2.5)
- uean + tras → uas · uens · aues (2.5)
- uean + eras → ues · uens · aues (2.5)
- uean + sepas → usa · uenas · sauea (2.5)
- uean + amas → uas · uens · aues (2.5)
- uean + seas → uas · uens · aues (2.5)
- uean + seas → usa · uenas · sauea (2.5)
- uean + ueras → uua · uenas · sauea (2.5)
- uean + ayas → uas · uens · aues (2.5)
- uean + uees → uas · uens · aues (2.5)
- uean + seys → uas · uens · aues (2.5)
- uean + seras → usa · uenas · sauea (2.5)

## vec fwd

n: puesto 20/21 por mejor validación; 11/21 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| ∅ | 5 | 641 | 3.0 | 59 | 0.09204 | 3 | iiii + iiii → iiii · iiii · iiii |
| i | 21 | 5844 | 3.0 | 261 | 0.04466 | 28 | iiii + iiii → iiii · iiii · iiii |
| h | 4 | 1042 | 2.5 | 136 | 0.13052 | 2 | homo + cosi → cio · chmo · cmoo |
| a | 28 | 6514 | 2.5 | 839 | 0.1288 | 92 | aqua + doue → dea · daua · duaq |
| t | 19 | 6078 | 2.5 | 766 | 0.12603 | 67 | toli + elli → eii · etli · elio |
| b | 8 | 3001 | 2.5 | 361 | 0.12029 | 5 | bati + sale → sei · sbti · stia |
| p | 19 | 6224 | 2.5 | 704 | 0.11311 | 34 | pura + auer → aua · apra · arau |
| e | 6 | 1728 | 2.5 | 195 | 0.11285 | 30 | esso + passi → pio · peso · psos |
| c | 29 | 8692 | 2.5 | 966 | 0.11114 | 16 | core + dire → doe · dcre · dreo |
| s | 25 | 7856 | 2.5 | 771 | 0.09814 | 21 | suso + rosa → ouo · rosso · osour |
| f | 31 | 10106 | 2.5 | 941 | 0.09311 | 5 | fati + sale → sei · sfti · stia |
| l | 13 | 3735 | 2.5 | 346 | 0.09264 | 1 | lito + uien → uno · ulto · utoi |
| u | 61 | 17276 | 2.5 | 1540 | 0.08914 | 112 | uili + toli → tii · tuli · tlii |
| g | 4 | 1302 | 2.5 | 110 | 0.08449 | 2 | gura + auer → aua · agra · arau |
| m | 36 | 12180 | 2.5 | 968 | 0.07947 | 40 | meti + sera → sai · smti · stie |
| o | 31 | 7296 | 2.5 | 285 | 0.03906 | 56 | onto + tuti → tio · toto · tton |
| r | 9 | 1932 | 2.0 | 334 | 0.17288 | 0 | rixo + dire → deo · drxo · dxoi |
| z | 3 | 822 | 2.0 | 117 | 0.14234 | 0 | zoua + dole → dea · dzua · duao |
| d | 32 | 10150 | 2.0 | 1234 | 0.12158 | 0 | dire + dire → ee · dre · rei |
| **n** | 7 | 1799 | 2.0 | 198 | 0.11006 | 0 | noce + dole → doe · dnce · dceo |
| q | 4 | 1082 | 2.0 | 51 | 0.04713 | 0 | quan + suso → son · sqan · sanu |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 17/21.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| m | 178 | 0 | 0 | 0.0 | 0 | amante + quarto → auanae · quamte · autenq |
| u | 178 | 0 | 0 | 0.0 | 0 | auante + quarto → auanae · quaute · autenq |
| i | 52 | 0 | 0 | 0.0 | 0 | uiuere + auere → uaueue ·  ·  |
| t | 21 | 0 | 0 | 0.0 | 0 | eterna + auere → euerea · auetna · eunara |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| f | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| r | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| l | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| s | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| b | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| a | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| q | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| **n** | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| h | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| z | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

## vec rev

n: puesto 12/17 por mejor validación; 11/17 por fracción de parejas ≥ 2.

| k = | W1 | parejas | mejor | ≥ 2 | fracción ≥ 2 | ≥ 2,5 | mejor pareja (okodar + ytodal → otolor · ytokar · otardy) |
|---|---|---|---|---|---|---|---|
| ∅ | 7 | 706 | 3.0 | 103 | 0.14589 | 21 | iiii + fini → iiii · iiii · iiii |
| d | 30 | 8374 | 3.0 | 849 | 0.10139 | 141 | uada + fuora → auara · dara · aura |
| i | 61 | 21781 | 3.0 | 907 | 0.04164 | 61 | iiii + iiii → iiii · iiii · iiii |
| t | 35 | 10091 | 2.5 | 851 | 0.08433 | 82 | coto + coto → ooto · toto · octo |
| s | 18 | 4780 | 2.5 | 369 | 0.0772 | 33 | casa + acti → acaia · sai · cia |
| c | 12 | 3443 | 2.5 | 252 | 0.07319 | 7 | poco + fior → oporo · cor · pro |
| g | 9 | 2993 | 2.5 | 190 | 0.06348 | 21 | uaga + ouero → auara · garo · oura |
| a | 70 | 27568 | 2.5 | 1597 | 0.05793 | 30 | ulta + altri → uai · ulai · tuli |
| l | 40 | 10601 | 2.5 | 577 | 0.05443 | 50 | uili + suso → isii · lio · oui |
| u | 14 | 2990 | 2.5 | 151 | 0.0505 | 2 | daua + mare → amara · uare · edra |
| o | 87 | 30516 | 2.5 | 1509 | 0.04945 | 60 | suso + tuti → sti · suoi · ssui |
| **n** | 41 | 12134 | 2.5 | 572 | 0.04714 | 50 | bene + sera → esere · nera · abre |
| r | 48 | 11440 | 2.5 | 506 | 0.04423 | 15 | star + tati → sai · stri · asti |
| e | 80 | 30976 | 2.5 | 1275 | 0.04116 | 38 | onde + modo → omo · oneo · dono |
| m | 18 | 3516 | 2.5 | 139 | 0.03953 | 4 | como + fior → ocoro · mor · cro |
| y | 4 | 1334 | 2.0 | 16 | 0.01199 | 0 | asay + usare → aue · asye · aase |
| p | 3 | 458 | 2.0 | 3 | 0.00655 | 0 | tropo + ardo → tooo · trpo · tro |

ESTRICTO (sin glifos nulos, solo palabras exactas de ≥ 3 letras): n puesto 6/17.

| k = | parejas | exactas (máx. 3) | ≥ 2 | fracción ≥ 2 | 3/3 | mejor pareja |
|---|---|---|---|---|---|---|
| r | 370 | 1 | 0 | 0.0 | 0 | peuere + auere → peuere · perere · eupere |
| i | 24 | 1 | 0 | 0.0 | 0 | bataia + stato → basata · baiato · otbata |
| l | 145 | 1 | 0 | 0.0 | 0 | mitili + mitige → mitigi · milige · etmigi |
| u | 62 | 1 | 0 | 0.0 | 0 | receue + deueua → receue · reueua · acreue |
| t | 15 | 0 | 0 | 0.0 | 0 | comete + coxere → cecere · cotere · emcore |
| **n** | 86 | 0 | 0 | 0.0 | 0 | uatene + maxena → uemene · uanena · atuane |
| m | 83 | 0 | 0 | 0.0 | 0 | inseme + insema → ieseme · inmema · asinme |
| s | 7 | 0 | 0 | 0.0 | 0 | ascoso + ancora → aocoro · assora · acasro |
| e | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| d | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| o | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| g | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| c | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| a | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| y | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| ∅ | 0 | -1 | 0 | 0.0 | 0 |  +  →  |
| p | 0 | -1 | 0 | 0.0 | 0 |  +  →  |

Mejores parejas con k = n:

- bene + sera → esere · nera · abre (2.5)
- pene + sera → esere · nera · apre (2.5)
- uene + sera → esere · nera · aure (2.5)
- uene + cusi → ecee · nei · iue (2.5)
- uene + cusi → eueie · nei · uie (2.5)
- uene + tuti → eueie · nei · uie (2.5)
- uene + tuti → etee · nei · iue (2.5)
- uene + curi → eueie · nei · uie (2.5)
- uene + curi → ecee · nei · iue (2.5)
- uene + fuzi → eueie · nei · uie (2.5)
- uene + fuzi → efee · nei · iue (2.5)
- uene + miei → eueie · nei · uie (2.5)
- uene + miei → emee · nei · iue (2.5)
- uene + tuli → etee · nei · iue (2.5)
- uene + tuli → eueie · nei · uie (2.5)

