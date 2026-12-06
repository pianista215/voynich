# Auditoría de cobertura (2026-12-06 16:28)

## 1. Pendientes sin modelo de lengua
- ninguno ✅

## 2. Estados incoherentes
- 'done' sin resultado: 0 ✅
- resultados con NaN: 5 ❌ [66804, 66984, 75099, 82991, 83031]
- 'running' ahora: {'cpu': 16, 'gpu': 16} (≤ 16 por trabajador = 1 lote)

## 3. Reales sin control encolado (nunca podrían ser hallazgo)
- ninguno ✅

## 4. Cobertura de lenguas por campaña
- alberti: todas ✅
- anagram: faltan fr
- anagram_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit
- anillos: faltan fr
- anillos_brutal: todas ✅
- anillos_espacio: todas ✅
- anillos_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit
- aprendido: todas ✅
- brutal: faltan fr
- brutal_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit
- comun: todas ✅
- cribs: todas ✅
- cribs_anagram: todas ✅
- explore: todas ✅
- multi: faltan fr
- multi_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit
- posicional: faltan fr
- posicional_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit
- posicional_progresivo: todas ✅
- pum: todas ✅
- slots: todas ✅
- transp: todas ✅

## 5. Casi hallazgos (≥ mitad de un umbral, word_z ≥ 1): 158
Para revisión manual: no son hallazgos, pero así no se pierde nada por un umbral.

| job | campaña | página | esquema | dir | lengua | modo | pos/crib | ΔL | Δwz | wz | largas | inicio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #67378 | anillos_espacio | f111r | eva | rev | gp | mono p4 | esp:alt:e3/none | +0.562 | +3.3 | 3.3 | 0 | `omaunpaomarenfunnimhihengmerynagameerdsinawfsfrmeera` |
| #66670 | anillos_espacio | f105r | eva | rev | gl_pt_xv | mono p2 | esp:alt/none | +0.618 | +1.2 | 1.2 | 0 | `khubiksxmyfgydannkcklltahiunaiftahztuhnahztahounaiunwbghztahylltunahin` |
| #60962 | anillos | f105r | glyph | rev | osp_med | mono p3 | alt:e2/none | +0.505 | +1.7 | 1.6 | 3 | `elosadiosafiiondiiasafiiosaensecosadonasadosansenladosafiionsaesenedaa` |
| #65318 | anillos_espacio | f58r | eva | rev | enm | mono p3 | esp:alt:e3/none | +0.316 | +3.6 | 3.4 | 1 | `uwhaninsonzdrrmwmeaunaunztmfmfmeg` |
| #67486 | anillos_espacio | f111r | eva | rev | enm | mono p4 | esp:alt:e3/none | +0.234 | +4.3 | 4.3 | 0 | `ykmspkfykmkoesheeabtatoebolfzmgbgollfhwqmgitwtfollfg` |
| #64001 | anillos | f111r | eva | fwd | osp_xv | homo p4 | alt:e3/none | +0.336 | +2.6 | 2.6 | 3 | `euideuidenbienellauilauildauileeebiabillebilenbilandnenbiladellabillea` |
| #34702 | anillos | f105r | glyph | rev | osp_xv | homo p1 | alt/none | +0.533 | +0.4 | 2.5 | 0 | `charauenenhrranenueenenhrraraparepparaunanrenharasarecnenunharaueenare` |
| #13079 | posicional | f105r | glyph | rev | la | mono p1 | word:free/none | +0.182 | +3.7 | 1.8 | 3 | `ehqciuaqcitamersouamicitamecierecuaeoiuedisciueoinbsoereoriueoitamersc` |
| #29689 | explore | f111r | glyph | fwd | la_rit | homo p1 | none/none | +0.017 | +5.3 | 6.3 | 2 | `uiinitatiataeedisdisteisuanieissuisatisetitalisetaeetissueiusseiussera` |
| #67398 | anillos_espacio | f111r | eva | rev | gl_pt_xv | mono p2 | esp:alt:e3/none | +0.439 | +0.9 | 1.3 | 0 | `xhwnahoxhwzmscessandadmsbaowzyxbxaoowinuyxpknkwaoowxsfnapaogpqogaesffn` |
| #61249 | anillos | f105r | glyph | fwd | gp | mono p3 | alt:e2/none | +0.388 | +1.4 | 1.1 | 5 | `assitanoyreduurepassirpouuurxanasxlassiouutrassianetrtquuxrurouurnassi` |
| #63929 | anillos | f111r | eva | fwd | osp_xv | mono p2 | alt:e3/none | +0.383 | +1.4 | 1.2 | 1 | `emiunmicosdiosomirmircamirlondiadirredirosdirasusoydiracodirreauerraue` |
| #1242 | explore | f105r | verbose | rev | gp | homo p1 | none/none | +0.001 | +5.2 | 4.6 | 3 | `arentendeseiaanendenoseaquenaensenaereseoseuaendesenaseoaelnaseaueeere` |
| #67038 | anillos_espacio | f111r | glyph | rev | gl_pt_xv | mono p2 | esp:alt:e3/none | +0.422 | +0.9 | 1.0 | 2 | `mqhrdqcmqhuyndannxhynuiwhmlpqiwwhrclgdrdhiwwhqiwhlquwqiaseerquyanrseer` |
| #66274 | anillos_espacio | f105r | glyph | rev | gp | mono p2 | esp:alt/none | +0.232 | +2.5 | 1.8 | 0 | `womqanrwfneerfimzzuemddqueseotckozlkszeozlkozbseotsehmzlkozfyykseoztee` |
| #61010 | anillos | f105r | glyph | rev | osp_med | homo p3 | alt:e2/none | +0.048 | +4.3 | 2.9 | 3 | `ecaraclaraellallacllaraellaraellreparacalalracararllrellacacaraellallr` |
| #13586 | posicional | f105r | glyph_i | rev | gp | mono p1 | word:free/none | +0.135 | +3.3 | 4.2 | 4 | `eceiateiarenorpaiareiaenoimaeiadenaoxadeiadfoienoruadeiarenoioeuimnela` |
| #14210 | posicional | f111r | glyph | rev | osp_xv | mono p1 | word:free/none | +0.326 | +1.4 | 1.9 | 5 | `tonoiaalotonoblaadiamazilaaliaadifiiamanerasucosqiamasiaanasenuarunoia` |
| #60314 | anillos | f58v | eva | rev | gp | homo p1 | alt:e2/none | +0.229 | +2.3 | 2.4 | 3 | `inadeideusqrrhwgranfrenasdeuiarhrwrarhfdananenaananfrrraenasdenasrhnrr` |
| #62014 | anillos | f105r | eva | rev | osp_xv | mono p2 | alt:e4/none | +0.146 | +3.0 | 2.2 | 2 | `adenosuenotuuefisuuonotuuenoafinapenosefoinosenorfinafidosenotuuefinoa` |
| #35958 | anillos | f111r | eva | rev | ca | homo p4 | alt/none | +0.153 | +2.9 | 3.1 | 1 | `tantquanttantacuaiquuarnaracuanquaitrnaraquuantataratttaquuaraquantaan` |
| #24402 | brutal | f103v | glyph | rev | gmh | homonull p1 | none/none | +0.036 | +4.0 | 1.5 | 3 | `edeschheuietederstididenscheintischenetidenichediensenschetestestieiid` |
| #13625 | posicional | f105r | glyph_i | rev | gl_pt_xv | mono p1 | word:free/none | +0.266 | +1.6 | 3.1 | 4 | `emotepotetoranmetetoteeratqnotedoreatmdoteufateranaedotetorateeitqrepe` |
| #24250 | brutal | f103r | apr_todo | rev | gp | multi p1 | none/none | +0.382 | +0.4 | 1.4 | 3 | `amosadaqueeronqueamosenqueacosaqueerosadadaqueeradaqueentamaraquedenen` |
| #1085 | explore | f105r | glyph_i | fwd | la | homo p1 | none/none | +0.024 | +4.0 | 4.2 | 3 | `erterulametiameteratuiiasereosseruitaereretatuisaiauiareretutameteruis` |
| #35946 | anillos | f111r | eva | rev | ca | homo p2 | alt/none | +0.258 | +1.6 | 1.6 | 1 | `tantgranttantatrargrramnemetrangrartmnemegrrantatamatttagrramegrantaan` |
| #36194 | anillos | f111r | eva | rev | la_rit | homo p3 | alt/none | +0.172 | +2.5 | 1.9 | 1 | `tuaeaquaetuaeaqueaqquraaraaquaaquetraaraaqquaetrrrtetuaqquraaquatrrarr` |
| #57437 | anillos | f58r | glyph | fwd | gp | homo p1 | alt:e3/none | +0.206 | +2.1 | 2.9 | 2 | `benrenraterrarararaenereeragranenenabennogroraraenenreenrennennaranara` |
| #62442 | anillos | f105r | eva | rev | it | homo p2 | alt:e3/none | +0.078 | +3.4 | 4.6 | 3 | `esomenuomesuuonssenuuemesuuomeensmecomenonesmenomernsmenssesenomesuuon` |
| #24170 | brutal | f103r | glyph | rev | enm | homo p1 | none/none | +0.100 | +3.1 | 2.7 | 4 | `tnesterestheiuehteeenesteeahtnestheisteeresteerestheiteeresthandderest` |
| #60937 | anillos | f105r | glyph | fwd | osp_med | mono p1 | alt:e2/none | +0.364 | +0.5 | 1.8 | 2 | `assimaldiasrebbafeuassinuqooononynfolnffwqoomnassinyrzazqbbononqoonynf` |
| #62650 | anillos | f105r | eva | rev | gmh | homo p3 | alt:e4/none | +0.049 | +3.6 | 1.2 | 2 | `eineninneninnnsseninnneninnnenesseeineninsnseninennsseesseninineninnns` |
| #29473 | posicional | f111r | eva | rev | la_rit | mono p1 | word:free/none | +0.102 | +3.1 | 1.5 | 1 | `ankutaecuankudiaemtarontexoiaectaemwncoxotarotuderdirurytaronetaeterit` |
| #72041 | anillos_fr | f58v | glyph | fwd | fr | homo p3 | alt:e2/none | +0.142 | +2.7 | 3.0 | 0 | `lescelleetelleetelleleeeseetetetesetesetescelleceltetllelleleltecelese` |
| #53 | explore | f58r | eva | fwd | gp | homo p1 | none/none | +0.005 | +4.0 | 2.7 | 3 | `serosenmaasemosaeuerenosaosemosenasenaeuenadenndasedenerossaenosserose` |
| #67134 | anillos_espacio | f111r | glyph | rev | gmh | mono p1 | esp:alt:e3/none | +0.303 | +1.0 | 1.0 | 1 | `kzysczfkzyredbtddksedhueaczgtueeabszqmbmaueeatueazrdracwffbrecnbwffbgb` |
| #1569 | explore | f111r | glyph_i | fwd | gp | homonull p1 | none/none | +0.004 | +4.0 | 2.4 | 2 | `suourentenequequerauesetatesteenteanonentearentesaoseaoseadeeteraoseao` |
| #62197 | anillos | f105r | eva | fwd | gp | mono p2 | alt:e2/none | +0.234 | +1.7 | 2.7 | 4 | `assimaltnepoonetassintooondalasdrassioomnassialemnmdoodnonoonlassieumn` |
| #61914 | anillos | f105r | eva | rev | osp_med | mono p2 | alt:e3/none | +0.218 | +1.8 | 1.9 | 2 | `ylosadiosafiionudiiasafiiosaynsycosadonasadosansynuladosafiionsaysynyd` |
| #65113 | anillos_espacio | f58r | eva | fwd | osp_xv | mono p1 | esp:alt/none | +0.095 | +2.9 | 3.5 | 2 | `olzbklxulpqmukwaonmruxefpxefraefrufksrucsrmcaefcsrftxieufrxelstxestksr` |

**Problemas de cobertura: 5**
