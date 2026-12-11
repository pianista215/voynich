# Auditoría de cobertura (2026-12-11 21:06)

## 1. Pendientes sin modelo de lengua
- ninguno ✅

## 2. Estados incoherentes
- 'done' sin resultado: 0 ✅
- resultados con NaN: 6 ❌ [66804, 66984, 75099, 82991, 83031, 129686]
- 'running' ahora: {'cpu': 16, 'gpu': 16} (≤ 16 por trabajador = 1 lote)

## 3. Reales sin control encolado (nunca podrían ser hallazgo)
- ninguno ✅

## 4. Cobertura de lenguas por campaña
- alberti: faltan oc, dum
- alberti_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- anagram: faltan fr, oc, dum
- anagram_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, oc, dum
- anagram_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- anillos: faltan fr, oc, dum
- anillos_brutal: faltan oc, dum
- anillos_brutal_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- anillos_espacio: faltan oc, dum
- anillos_espacio_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- anillos_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, oc, dum
- anillos_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- aprendido: faltan oc, dum
- aprendido_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- brutal: faltan fr, oc, dum
- brutal_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, oc, dum
- brutal_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- comun: faltan oc, dum
- comun_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- cribs: faltan oc, dum
- cribs_anagram: faltan oc, dum
- cribs_anagram_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- cribs_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- explore: faltan oc, dum
- explore_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- multi: faltan fr, oc, dum
- multi_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, oc, dum
- multi_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- posicional: faltan fr, oc, dum
- posicional_fr: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, oc, dum
- posicional_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- posicional_progresivo: faltan oc, dum
- posicional_progresivo_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- pum: faltan oc, dum
- pum_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- slots: faltan oc, dum
- slots_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr
- transp: faltan oc, dum
- transp_nuevas: faltan la, osp_med, osp_xv, ca, gp, gl_pt_xv, it, enm, gmh, la_rit, fr

## 5. Casi hallazgos (≥ mitad de un umbral, word_z ≥ 1): 364
Para revisión manual: no son hallazgos, pero así no se pierde nada por un umbral.

| job | campaña | página | esquema | dir | lengua | modo | pos/crib | ΔL | Δwz | wz | largas | inicio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #67378 | anillos_espacio | f111r | eva | rev | gp | mono p4 | esp:alt:e3/none | +0.562 | +3.3 | 3.3 | 0 | `omaunpaomarenfunnimhihengmerynagameerdsinawfsfrmeera` |
| #113327 | transp_nuevas | f58r | glyph_i | rev | dum | homo p1 | none/none | +0.432 | +3.4 | 2.2 | 6 | `tdeuenreneneenienutertenesinenererennueeneeneestteineleneeennodenenesn` |
| #66670 | anillos_espacio | f105r | eva | rev | gl_pt_xv | mono p2 | esp:alt/none | +0.618 | +1.2 | 1.2 | 0 | `khubiksxmyfgydannkcklltahiunaiftahztuhnahztahounaiunwbghztahylltunahin` |
| #126360 | anillos_brutal_nuevas | f108r | glyph | rev | dum | homo p1 | alt/none | +0.508 | +2.3 | 2.1 | 4 | `hareinwaeruninerheereurerahersiineiheerwurrreraheerwurreiheerenurerahe` |
| #122820 | anillos_nuevas | f111r | eva | rev | dum | homo p1 | alt:e3/none | +0.548 | +1.8 | 1.2 | 3 | `harefwareharensinesiinreeresinefwarherrerfwwarenheethehasiinresineurre` |
| #60962 | anillos | f105r | glyph | rev | osp_med | mono p3 | alt:e2/none | +0.505 | +1.7 | 1.6 | 3 | `elosadiosafiiondiiasafiiosaensecosadonasadosansenladosafiionsaesenedaa` |
| #65318 | anillos_espacio | f58r | eva | rev | enm | mono p3 | esp:alt:e3/none | +0.316 | +3.6 | 3.4 | 1 | `uwhaninsonzdrrmwmeaunaunztmfmfmeg` |
| #67486 | anillos_espacio | f111r | eva | rev | enm | mono p4 | esp:alt:e3/none | +0.234 | +4.3 | 4.3 | 0 | `ykmspkfykmkoesheeabtatoebolfzmgbgollfhwqmgitwtfollfg` |
| #126492 | anillos_brutal_nuevas | f108r | eva | rev | dum | homo p2 | odo/none | +0.524 | +1.1 | 1.0 | 2 | `daerinwarenqninreurrerherenurensiinraurrennheeerenurrenheeraurrerahere` |
| #64001 | anillos | f111r | eva | fwd | osp_xv | homo p4 | alt:e3/none | +0.336 | +2.6 | 2.6 | 3 | `euideuidenbienellauilauildauileeebiabillebilenbilandnenbiladellabillea` |
| #47618 | anillos_brutal | f108r | glyph | rev | gl_pt_xv | mono p4 | alt/none | +0.356 | +2.4 | 1.8 | 3 | `peradedeumpederaoutraotranoumersoutmsouttranoutrsoutrsottranotranoutms` |
| #34702 | anillos | f105r | glyph | rev | osp_xv | homo p1 | alt/none | +0.533 | +0.4 | 2.5 | 0 | `charauenenhrranenueenenhrraraparepparaunanrenharasarecnenunharaueenare` |
| #123924 | anillos_brutal_nuevas | f86v6 | glyph | rev | oc | homo p4 | alt/none | +0.229 | +3.3 | 3.3 | 0 | `delesedeusarsenedeautresatrsenedeneesseraluraesssedeesseesesserseesess` |
| #29689 | explore | f111r | glyph | fwd | la_rit | homo p1 | none/none | +0.017 | +5.3 | 6.3 | 2 | `uiinitatiataeedisdisteisuanieissuisatisetitalisetaeetissueiusseiussera` |
| #67398 | anillos_espacio | f111r | eva | rev | gl_pt_xv | mono p2 | esp:alt:e3/none | +0.439 | +0.9 | 1.3 | 0 | `xhwnahoxhwzmscessandadmsbaowzyxbxaoowinuyxpknkwaoowxsfnapaogpqogaesffn` |
| #61249 | anillos | f105r | glyph | fwd | gp | mono p3 | alt:e2/none | +0.388 | +1.4 | 1.1 | 5 | `assitanoyreduurepassirpouuurxanasxlassiouutrassianetrtquuxrurouurnassi` |
| #63929 | anillos | f111r | eva | fwd | osp_xv | mono p2 | alt:e3/none | +0.383 | +1.4 | 1.2 | 1 | `emiunmicosdiosomirmircamirlondiadirredirosdirasusoydiracodirreauerraue` |
| #1242 | explore | f105r | verbose | rev | gp | homo p1 | none/none | +0.001 | +5.2 | 4.6 | 3 | `arentendeseiaanendenoseaquenaensenaereseoseuaendesenaseoaelnaseaueeere` |
| #49421 | anillos_brutal | f111v | eva | fwd | la | homo p1 | alt/none | +0.365 | +1.5 | 1.8 | 2 | `erquaeterraquqeuaenedhneeraeeneenzdhnerramquareernraquareeradhrquaaeaa` |
| #67038 | anillos_espacio | f111r | glyph | rev | gl_pt_xv | mono p2 | esp:alt:e3/none | +0.422 | +0.9 | 1.0 | 2 | `mqhrdqcmqhuyndannxhynuiwhmlpqiwwhrclgdrdhiwwhqiwhlquwqiaseerquyanrseer` |
| #130107 | pum_nuevas | f58r | eva | wordrev | dum | homo p1 | none/none | +0.170 | +3.4 | 2.4 | 4 | `ttieeduleereeeeeieineeeeseereeestedrdneretedneetisenleeneennteeereenes` |
| #114359 | transp_nuevas | f111r | glyph | rev | dum | homo p1 | none/none | +0.174 | +3.3 | 3.7 | 5 | `teneeeerneneetenennenneneeateernreseeensneneeennnilrreneelnnneeeeeennn` |
| #41517 | anillos_brutal | f103v | eva | fwd | osp_xv | homo p4 | alt/none | +0.304 | +1.8 | 1.9 | 1 | `quedenuedesefueedefuessefuessedellauessdeeefuesllndesdedeedelladesefue` |
| #66274 | anillos_espacio | f105r | glyph | rev | gp | mono p2 | esp:alt/none | +0.232 | +2.5 | 1.8 | 0 | `womqanrwfneerfimzzuemddqueseotckozlkszeozlkozbseotsehmzlkozfyykseoztee` |
| #61010 | anillos | f105r | glyph | rev | osp_med | homo p3 | alt:e2/none | +0.048 | +4.3 | 2.9 | 3 | `ecaraclaraellallacllaraellaraellreparacalalracararllrellacacaraellallr` |
| #113818 | transp_nuevas | f105r | glyph | fwd | dum | homo p1 | none/none | +0.134 | +3.4 | 1.2 | 5 | `tmeteeneeetedeeennettedeedtnreeehieteoeunneteeueslteeneeeeeierseneemee` |
| #131627 | pum_nuevas | f105r | glyph | wordrev | dum | homo p1 | none/none | +0.005 | +4.6 | 3.1 | 6 | `teerheeeneeeteeseedesneenteeeeltesetteemetenneeeinneetuseeeseneeekeeee` |
| #46630 | anillos_brutal | f107v | glyph | rev | la | homo p2 | odo/none | +0.407 | +0.6 | 1.2 | 0 | `aamneabbanabbramnonabrbagrrenonnarteernonterranooenaramnonaraaneooenza` |
| #60314 | anillos | f58v | eva | rev | gp | homo p1 | alt:e2/none | +0.229 | +2.3 | 2.4 | 3 | `inadeideusqrrhwgranfrenasdeuiarhrwrarhfdananenaananfrrraenasdenasrhnrr` |
| #124680 | anillos_brutal_nuevas | f104r | glyph | rev | dum | homo p1 | alt/none | +0.274 | +1.9 | 1.9 | 3 | `allenenyyrarallererharetenyraralleidrrreqrallenzrerallenenyyreretlerde` |
| #38574 | anillos_brutal | f85r1 | eva | rev | la_rit | mono p3 | alt/none | +0.250 | +2.1 | 2.6 | 2 | `romaedeaerodetuomtustutuaerastuieroeaeromidoeteteiermmsirommsrrommidet` |
| #112518 | explore_nuevas | f105r | glyph_i | rev | dum | homo p1 | none/none | +0.003 | +4.6 | 1.8 | 5 | `edeneuenemenesdenemeneenenedeneteneenetenennenenesdetenemeneneeenenete` |
| #62014 | anillos | f105r | eva | rev | osp_xv | mono p2 | alt:e4/none | +0.146 | +3.0 | 2.2 | 2 | `adenosuenotuuefisuuonotuuenoafinapenosefoinosenorfinafidosenotuuefinoa` |
| #35958 | anillos | f111r | eva | rev | ca | homo p4 | alt/none | +0.153 | +2.9 | 3.1 | 1 | `tantquanttantacuaiquuarnaracuanquaitrnaraquuantataratttaquuaraquantaan` |
| #127032 | anillos_brutal_nuevas | f112r | glyph | rev | oc | homo p2 | odo/none | +0.325 | +1.2 | 3.3 | 0 | `araperrmaiaauuriiddariiudddcrmaisauutidddaagwwidrirdamauiiddiarmnaraam` |
| #49422 | anillos_brutal | f111v | eva | rev | la | homo p1 | alt/none | +0.333 | +1.0 | 1.3 | 0 | `gennenterraecceararecenetraaraneeenrprqmerprerdeeeenarmeqrrraecenetrrr` |
| #24402 | brutal | f103v | glyph | rev | gmh | homonull p1 | none/none | +0.036 | +4.0 | 1.5 | 3 | `edeschheuietederstididenscheintischenetidenichediensenschetestestieiid` |
| #46189 | anillos_brutal | f107r | glyph | fwd | la_rit | homo p2 | odo/none | +0.117 | +3.1 | 3.7 | 2 | `fuerithararcltiiaisicutrrcatiinawalitiltraacaaccwtitndackaianillehanca` |
| #130914 | pum_nuevas | f58v | eva | rev | oc | homo p1 | none/none | +0.021 | +4.1 | 3.1 | 2 | `erateetslensetoneuaiseuamiaenetlieiusnotrauerauaaualissuauetlauilimass` |
| #24250 | brutal | f103r | apr_todo | rev | gp | multi p1 | none/none | +0.382 | +0.4 | 1.4 | 3 | `amosadaqueeronqueamosenqueacosaqueerosadadaqueeradaqueentamaraquedenen` |

**Problemas de cobertura: 6**
