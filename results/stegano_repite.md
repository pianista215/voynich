# E76 · Steganographia: repetición de los casos altos con más semillas

Original: real con la semilla 0 del solver y controles con la semilla 1. Aquí: real con semillas 0, 1 y 2; wshuf y markov con 2, 3 y 4.

| configuración | real (semillas 0/1/2) | wshuf (2/3/4) | markov (2/3/4) | real − mejor control (peor caso) | texto (semilla 1) |
|---|---|---|---|---|---|
| todas/linea/0/A/fr | 0.964 / 0.963 / 0.789 | 0.464 / 0.487 / 0.467 | 0.951 / 0.779 / 0.796 | -0.162 | `zotesondenmnissenseneensoundonmoncorseouunendecmisseseuuresiesmuonesouuresorsoun` |
| todas/parrafo/0/A/gl_pt_xv | 0.948 / 0.909 / 0.948 | 0.441 / 0.449 / 0.46 | 0.761 / 0.753 / 0.812 | 0.097 | `qodauostemcsiuresuesaesrosstoscosnoetiraarosseceosanososseuesseerieucsoserosseer` |
| todas/parrafo/1/A/gmh | 0.827 / 0.827 / 0.827 | 0.358 / 0.331 / 0.371 | 0.694 / 0.701 / 0.711 | 0.116 | `iranarallegeniigennisanisralleauthanuiallnengenhtuuierttinenerinalleenualnstanka` |
| todas/linea/1/A/gmh | 0.837 / 0.837 / 0.837 | 0.356 / 0.322 / 0.36 | 0.688 / 0.668 / 0.676 | 0.149 | `iranarallegeniigennisanisralleauthangtriiralleheaninanalleerttinenerinalleenihal` |
| todas/linea/0/A/la | 0.767 / 0.721 / 0.717 | 0.344 / 0.353 / 0.379 | 0.609 / 0.637 / 0.629 | 0.08 | `fiuatindesmnitrentenaenrilndinmintiotaillnendetmittatelloerietmlinerilloeriotiln` |
| todas/parrafo/1/B/fr | 0.925 / 0.799 / 0.801 | 0.45 / 0.467 / 0.496 | 0.864 / 0.742 / 0.738 | -0.065 | `asouurafdastbiestiafasietoseeastieststnpdntanataniesttppieaplacestiecestasoyonst` |
