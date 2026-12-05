# Auditoría de cobertura (2026-12-06 00:39)

## 1. Pendientes sin modelo de lengua
- ninguno ✅

## 2. Estados incoherentes
- 'done' sin resultado: 0 ✅
- resultados con NaN: 0 ✅
- 'running' ahora: {'cpu': 16, 'gpu': 16} (≤ 16 por trabajador = 1 lote)

## 3. Reales sin control encolado (nunca podrían ser hallazgo)
- ninguno ✅

## 4. Cobertura de lenguas por campaña
- alberti: todas ✅
- anagram: todas ✅
- aprendido: todas ✅
- brutal: todas ✅
- cribs: todas ✅
- cribs_anagram: todas ✅
- explore: todas ✅
- multi: todas ✅
- posicional: todas ✅
- posicional_progresivo: todas ✅
- pum: todas ✅
- slots: todas ✅
- transp: todas ✅

## 5. Casi hallazgos (≥ mitad de un umbral, word_z ≥ 1): 30
Para revisión manual: no son hallazgos, pero así no se pierde nada por un umbral.

| job | campaña | página | esquema | dir | lengua | modo | pos/crib | ΔL | Δwz | wz | largas | inicio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #1242 | explore | f105r | verbose | rev | gp | homo p1 | none/none | +0.001 | +5.2 | 4.6 | 3 | `arentendeseiaanendenoseaquenaensenaereseoseuaendesenaseoaelnaseaueeere` |
| #1085 | explore | f105r | glyph_i | fwd | la | homo p1 | none/none | +0.024 | +4.0 | 4.2 | 3 | `erterulametiameteratuiiasereosseruitaereretatuisaiauiareretutameteruis` |
| #53 | explore | f58r | eva | fwd | gp | homo p1 | none/none | +0.005 | +4.0 | 2.7 | 3 | `serosenmaasemosaeuerenosaosemosenasenaeuenadenndasedenerossaenosserose` |
| #1569 | explore | f111r | glyph_i | fwd | gp | homonull p1 | none/none | +0.004 | +4.0 | 2.4 | 2 | `suourentenequequerauesetatesteenteanonentearentesaoseaoseadeeteraoseao` |
| #1570 | explore | f111r | glyph_i | rev | gp | homonull p1 | none/none | +0.010 | +3.8 | 2.2 | 3 | `aracanaaradrastaunrancasountaradoenaatancaroernosnrataenoiaatamanounca` |
| #854 | explore | f58v | verbose | rev | gmh | mono p1 | none/none | +0.097 | +2.9 | 2.4 | 0 | `pmgpdigdacherfengarkspsedilertermenswesengenkrwesgtosewisderimurzurser` |
| #979 | explore | f105r | glyph | wordrev | la | homo p1 | none/none | +0.038 | +3.5 | 2.8 | 3 | `ummeueraosaeetinummetinaeeestautmeuetummeareesummeariueteetraeaaeesumm` |
| #15877 | cribs | f111r | glyph | fwd | osp_xv | homo p1 | none/s=y | +0.038 | +3.2 | 3.1 | 3 | `suesurontonoeemuemuerauelostateesteonteanenortearoeenteesaeseeaeseeado` |
| #855 | explore | f58v | verbose | wordrev | gmh | mono p1 | none/none | +0.088 | +2.6 | 2.1 | 0 | `masienubxnbxnstynigxstxstxnbotxnwolbiwasfntarkbfndenwargltseltonaparse` |
| #15543 | cribs | f58v | glyph | rev | osp_med | homo p1 | none/k=e | +0.084 | +2.6 | 1.0 | 0 | `oenosooadosalasenuesentoslnriroreadonenesenenentraaerentosentrinaaeros` |
| #601 | explore | f58v | glyph | fwd | gl_pt_xv | mono p1 | none/none | +0.048 | +2.7 | 1.8 | 2 | `posqomtaoberrioberritofesaabenabesobesobesderridernontyerripernacopeso` |
| #378 | explore | f58r | verbose | rev | gp | homo p1 | none/none | +0.006 | +3.1 | 3.2 | 2 | `seasosensedosenauaeeraaessesousssaeonaosstasemuiserseusosseuseuueauuae` |
| #15707 | cribs | f105r | glyph | fwd | osp_med | homo p1 | none/k=e | +0.044 | +2.6 | 1.5 | 4 | `essiuetoreraelleradessiedollledetesdnessiollueessietaueualldeleolletes` |
| #1169 | explore | f105r | glyph_i | fwd | enm | homo p1 | none/none | +0.001 | +3.0 | 1.9 | 2 | `erhereieresterederedettehereohneretheererehehatheteeterereseherehereth` |
| #1065 | explore | f105r | glyph | fwd | enm | homonull p1 | none/none | +0.043 | +2.5 | 2.0 | 2 | `enherierestterenenenttteherehenttheenerehehatthetettereneshereherthert` |
| #998 | explore | f105r | glyph | rev | osp_xv | mono p1 | none/none | +0.016 | +2.7 | 1.4 | 4 | `utoladiolahiiorendiialahiiolaureluboladoraeladolacrelurentadolahiiorel` |
| #2177 | multi | f105r | glyph_i | rev | osp_xv | multinull p1 | none/none | +0.056 | +2.2 | 1.4 | 5 | `sedearesestaresentaseralaguseresentareseseserareseparesemosaseserarese` |
| #461 | explore | f58v | eva | fwd | osp_xv | homo p1 | none/none | +0.044 | +2.2 | 1.4 | 2 | `mantrauaroacesseacessearapenoocesocenacenacendessedessasarressemessola` |
| #843 | explore | f58v | verbose | wordrev | enm | mono p1 | none/none | +0.032 | +2.3 | 1.0 | 2 | `losaenimknmknstznadkstkstknmytknbycmabospntorfmpnhenbordctsectynogorse` |
| #1521 | explore | f111r | glyph_i | fwd | la | homonull p1 | none/none | +0.011 | +2.4 | 1.8 | 2 | `tuesuteruerenncuicuitauitesuauituieruiareresuiateruitaetiaetiameesuita` |
| #23654 | brutal | f86v5 | glyph | rev | la | homo p1 | none/none | +0.039 | +2.1 | 2.7 | 5 | `amaliaeetinamesamietaessetaaenteraamisuaestaaneeraessemiuirbeeetiamiee` |
| #1002 | explore | f105r | glyph | rev | osp_xv | homo p1 | none/none | +0.035 | +2.0 | 1.4 | 5 | `atolediolediiosendiielediioleaselacoledoseeledolerselasentedolediiosel` |
| #1089 | explore | f105r | glyph_i | fwd | la | homonull p1 | none/none | +0.000 | +2.3 | 4.2 | 3 | `erterulametiameteratuiiaseresseruitaereretatuisaiauiareretutameteruise` |
| #379 | explore | f58r | verbose | wordrev | gp | homo p1 | none/none | +0.010 | +2.2 | 2.3 | 3 | `enamosasmauaseesaosmasaouaesaerderaurealeosoesesesaesaenasorasonaderee` |
| #859 | explore | f58v | verbose | wordrev | gmh | homo p1 | none/none | +0.005 | +2.2 | 2.3 | 2 | `teneeieneineinsaienensenseineseireingerenniseinnnideireinisneiseierein` |
| #23378 | brutal | f76r | apr_todo | rev | gp | homo p1 | none/none | +0.016 | +2.0 | 4.3 | 3 | `enoiedenouerianteusscaentiaaaiireaeuensuunsensuantaarensianaensatenone` |
| #23502 | brutal | f85r1 | glyph | rev | gl_pt_xv | homonull p1 | none/none | +0.011 | +2.0 | 1.3 | 4 | `osedeuedeosecueraseralraradeodaramenosedenosemuseereremenoamosaoosmuer` |
| #17046 | aprendido | f105r | apr_todo | rev | gmh | mono p1 | none/none | +0.091 | +1.0 | 1.3 | 0 | `esdudoifdmdengekdurdungenizudodegenefxleczfftsbzudstunubencluwencektsu` |
| #15728 | cribs | f105r | glyph | rev | osp_xv | homo p1 | none/t=e | +0.077 | +0.5 | 1.1 | 3 | `ecoearloeaellonsurllaeaelloeaenseedoearonasearoeadnseensucaroeaellonse` |
| #15843 | cribs | f111r | glyph | rev | la | homo p1 | none/k=et | +0.096 | +0.3 | 1.3 | 4 | `raetentateraetermtaunttacumtatntauiounttaeterisireranttauntaetissetiiu` |

**Problemas de cobertura: 0**
