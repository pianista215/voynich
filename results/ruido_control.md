# Control positivo con errores de transcripción (decisión 17)

Homofónico de 30 símbolos, 2000 letras, 20.000 iteraciones × 1024 cadenas (como las campañas), CPU. `clave` = % del texto limpio que descifra bien la clave encontrada. `Δ` = legibilidad − control markov1 (umbral de hallazgo +0,15). `palabras ≥5` = distintas exactas / a una letra (tolerantes) / las que hay de verdad; diccionario SIN el texto de prueba. Con `indel` las palabras se miden sobre el texto limpio (solo cuenta la clave).

| lengua | error | % | semilla | clave | leg | control | Δ | ¿pasa? | word_z (ctrl) | palabras ≥5 exactas / tolerantes / verdad | control: exactas / tolerantes | muestra |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| it | indel | 2 | 0 | 100% | 0.945 | 0.637 | +0.309 | sí | 5.02 (0.31) | 146 / 150 / 149 | 2 / 19 | `cosilietasiamosaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | indel | 2 | 1 | 100% | 0.921 | 0.593 | +0.328 | sí | 2.55 (2.25) | 133 / 141 / 137 | 1 / 17 | `lororicchettaechentelapouertanellaqualeperlodisordinatoloros` |
| it | indel | 2 | 2 | 100% | 0.93 | 0.632 | +0.297 | sí | 4.56 (1.56) | 149 / 162 / 157 | 1 / 25 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteab` |
| it | indel | 5 | 0 | 100% | 0.882 | 0.613 | +0.269 | sí | 5.0 (1.66) | 146 / 150 / 149 | 3 / 19 | `cosilietasiamosaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | indel | 5 | 1 | 100% | 0.846 | 0.536 | +0.310 | sí | 2.56 (2.57) | 136 / 144 / 137 | 1 / 20 | `lororicchetzaechentelapouertanellaqualeperlodisordinatoloros` |
| it | indel | 5 | 2 | 100% | 0.87 | 0.604 | +0.266 | sí | 4.14 (1.37) | 149 / 162 / 157 | 1 / 24 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteab` |
| it | indel | 10 | 0 | 99% | 0.766 | 0.538 | +0.228 | sí | 4.5 (-0.01) | 142 / 152 / 149 | 3 / 20 | `cosilietasiamosaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | indel | 10 | 1 | 100% | 0.756 | 0.51 | +0.246 | sí | 1.64 (1.83) | 136 / 144 / 137 | 1 / 16 | `lororicchetzaechentelapouertanellaqualeperlodisordinatoloros` |
| it | indel | 10 | 2 | 100% | 0.753 | 0.544 | +0.209 | sí | 3.7 (0.37) | 149 / 162 / 157 | 1 / 18 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteab` |
| it | parejas | 2 | 0 | 100% | 0.905 | 0.619 | +0.285 | sí | 6.01 (0.59) | 132 / 156 / 149 | 2 / 20 | `cosilietasiamosaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | parejas | 2 | 1 | 100% | 0.902 | 0.6 | +0.302 | sí | 2.09 (1.81) | 116 / 144 / 137 | 0 / 18 | `lororicchettaechentelaiouertanellaqualeperlodisordinanoloros` |
| it | parejas | 2 | 2 | 100% | 0.87 | 0.582 | +0.288 | sí | 5.04 (0.71) | 132 / 162 / 157 | 2 / 31 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteab` |
| it | parejas | 5 | 0 | 97% | 0.807 | 0.568 | +0.239 | sí | 5.37 (2.71) | 95 / 149 / 149 | 0 / 14 | `cosilietasiasosaniesaluiseruatilodandcilsuonosenelqualeoosin` |
| it | parejas | 5 | 1 | 98% | 0.805 | 0.516 | +0.289 | sí | 1.51 (1.27) | 93 / 144 / 137 | 0 / 14 | `lororicchettaechettelaiouertanellaqualepealodisordinanolorcs` |
| it | parejas | 5 | 2 | 97% | 0.748 | 0.521 | +0.227 | sí | 4.77 (-0.37) | 94 / 153 / 157 | 0 / 24 | `elauerecompassionedegliafflietiecomecheaciasounapersonaseeas` |
| it | parejas | 10 | 0 | 97% | 0.689 | 0.512 | +0.177 | sí | 4.92 (1.08) | 71 / 133 / 149 | 1 / 17 | `cosilieaasiasosaniesaluiseruatilodandcilsuonosenenqualeoosin` |
| it | parejas | 10 | 1 | 95% | 0.626 | 0.413 | +0.213 | sí | 1.63 (-0.56) | 67 / 131 / 137 | 2 / 17 | `lorcricchettaechettelaiouertanellaqualeuealodisordinanclorcs` |
| it | parejas | 10 | 2 | 97% | 0.593 | 0.483 | +0.110 | NO | 4.31 (1.82) | 69 / 145 / 157 | 0 / 28 | `elanerecoiaassmonedegliafflietiecomecheaciasounapersonaseeas` |
| it | sust | 0 | 0 | 100% | 0.975 | 0.668 | +0.307 | sí | 5.5 (0.66) | 146 / 150 / 149 | 2 / 24 | `cosilietasiamosaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | sust | 0 | 1 | 100% | 0.968 | 0.616 | +0.352 | sí | 2.56 (3.2) | 133 / 141 / 137 | 0 / 12 | `lororicchettaechentelapouertanellaqualeperlodisordinatoloros` |
| it | sust | 0 | 2 | 100% | 0.97 | 0.643 | +0.327 | sí | 4.56 (0.88) | 149 / 162 / 157 | 0 / 30 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteab` |
| it | sust | 2 | 0 | 100% | 0.932 | 0.65 | +0.281 | sí | 5.03 (1.54) | 132 / 156 / 149 | 2 / 24 | `cosilietasiamooaniesaluiseruatilodandoilsuonomenelqualecomin` |
| it | sust | 2 | 1 | 99% | 0.904 | 0.565 | +0.339 | sí | 2.42 (1.7) | 119 / 151 / 137 | 0 / 14 | `lororicchettaechentelapouertaneqlaqualeperlodisordinatoloros` |
| it | sust | 2 | 2 | 98% | 0.927 | 0.65 | +0.277 | sí | 4.94 (0.09) | 131 / 164 / 157 | 1 / 23 | `elauerecompassionedegliafflittiecomecheaciascunapersonasteas` |
| it | sust | 5 | 0 | 99% | 0.796 | 0.601 | +0.195 | sí | 4.49 (1.96) | 105 / 149 / 149 | 2 / 17 | `cooilietasiamolaniesaluiseruatilodandoilsuonomenhlqualecomin` |
| it | sust | 5 | 1 | 98% | 0.853 | 0.596 | +0.258 | sí | 2.75 (0.76) | 92 / 150 / 137 | 1 / 19 | `lororiccheinaechentelapouertaneqlaqualeperlodisordinatoloros` |
| it | sust | 5 | 2 | 98% | 0.824 | 0.578 | +0.246 | sí | 4.51 (2.4) | 108 / 165 / 157 | 3 / 32 | `elauerecomppssionedegliafflittiecomecheaciascunapersonasteas` |
| it | sust | 10 | 0 | 95% | 0.709 | 0.534 | +0.175 | sí | 3.23 (1.96) | 56 / 130 / 149 | 4 / 16 | `cooilietaliamoraniesaluiseruatilodandsilsuonomenulaualecomin` |
| it | sust | 10 | 1 | 98% | 0.73 | 0.523 | +0.208 | sí | 2.48 (3.03) | 74 / 146 / 137 | 1 / 20 | `lororiccheueaechentelapoueetanefloqualeperlodisordunatoloros` |
| it | sust | 10 | 2 | 97% | 0.674 | 0.494 | +0.181 | sí | 4.51 (3.34) | 77 / 156 / 157 | 2 / 28 | `elauerecomppssionedllliafflittiecomecheaciascunapersogasteau` |
| la | indel | 2 | 0 | 100% | 0.919 | 0.504 | +0.415 | sí | 3.89 (1.3) | 127 / 143 / 128 | 1 / 14 | `meosamiseriaintellectusaethanetraitaemisericordiasdominiinae` |
| la | indel | 2 | 1 | 99% | 0.894 | 0.52 | +0.374 | sí | 6.32 (1.6) | 122 / 134 / 130 | 0 / 22 | `barbambarbamaaronquoddescenditinorauestimentieiussicutrosher` |
| la | indel | 2 | 2 | 100% | 0.886 | 0.524 | +0.362 | sí | 4.25 (2.12) | 141 / 158 / 146 | 0 / 34 | `ordinemmelchisedechdominusadettristuisconfregitindieiraesuae` |
| la | indel | 5 | 0 | 100% | 0.86 | 0.482 | +0.378 | sí | 3.92 (1.89) | 127 / 143 / 128 | 0 / 15 | `meosamiseriaintellectusaethanetraitaemisericordiasdominiinae` |
| la | indel | 5 | 1 | 99% | 0.819 | 0.472 | +0.347 | sí | 6.24 (0.31) | 121 / 133 / 130 | 0 / 18 | `barbambarbamaaronquoddescenditinorauestimentieiussicutrosher` |
| la | indel | 5 | 2 | 99% | 0.823 | 0.471 | +0.352 | sí | 4.16 (1.8) | 135 / 159 / 146 | 1 / 24 | `ordinemmelchisedechdominusadettristuisconfregitindieiraesuae` |
| la | indel | 10 | 0 | 100% | 0.76 | 0.444 | +0.316 | sí | 3.98 (0.03) | 127 / 143 / 128 | 0 / 19 | `meosamiseriaintellectusaethanetraitaemisericordiasdominiinae` |
| la | indel | 10 | 1 | 98% | 0.7 | 0.45 | +0.250 | sí | 6.84 (0.81) | 112 / 134 / 130 | 0 / 29 | `barbambarbamaaronquoddescenditinorauestimentieiussicutroster` |
| la | indel | 10 | 2 | 99% | 0.7 | 0.44 | +0.260 | sí | 3.73 (0.67) | 135 / 159 / 146 | 0 / 22 | `ordinemmelchisedechdominusadettristuisconfregitindieiraesuae` |
| la | parejas | 2 | 0 | 100% | 0.888 | 0.521 | +0.367 | sí | 3.85 (1.73) | 117 / 155 / 128 | 1 / 14 | `meosamiseriaintellectusaethanetraitaeaisericordiasdominiinae` |
| la | parejas | 2 | 1 | 99% | 0.868 | 0.527 | +0.341 | sí | 6.33 (0.61) | 112 / 145 / 130 | 0 / 27 | `barbambarbamaaronquoddescenditinorauestimentieiussicutrosher` |
| la | parejas | 2 | 2 | 99% | 0.878 | 0.558 | +0.320 | sí | 3.68 (3.84) | 123 / 161 / 146 | 0 / 25 | `ordinemmelchisedechdominusadettristuisconfregitindieiraesuae` |
| la | parejas | 5 | 0 | 100% | 0.801 | 0.492 | +0.309 | sí | 3.29 (1.41) | 104 / 156 / 128 | 1 / 12 | `meosamrseriaintellectusaethanetraitaeaisericordiasdominrinae` |
| la | parejas | 5 | 1 | 99% | 0.789 | 0.502 | +0.288 | sí | 5.87 (0.85) | 99 / 154 / 130 | 2 / 31 | `barbambarbamaaronquoddesuenditinorauestimentieiussicutrosher` |
| la | parejas | 5 | 2 | 99% | 0.771 | 0.499 | +0.272 | sí | 3.76 (-0.33) | 100 / 162 / 146 | 2 / 19 | `ordinemmelchisedechdominusadettristuisconfregitindieiraasuae` |
| la | parejas | 10 | 0 | 99% | 0.636 | 0.426 | +0.209 | sí | 2.47 (-0.01) | 69 / 133 / 128 | 1 / 9 | `meosamrseriaintellectusaeuhanefraitaeaisericordiasdominrinae` |
| la | parejas | 10 | 1 | 93% | 0.662 | 0.458 | +0.204 | sí | 4.45 (0.64) | 58 / 118 / 130 | 2 / 24 | `carcamcarcamaaronqunddesuenditinorauestimentieiussiuutroster` |
| la | parejas | 10 | 2 | 93% | 0.658 | 0.491 | +0.167 | sí | 2.9 (0.56) | 67 / 134 / 146 | 0 / 25 | `ordinemmeiueisadecedominusadestristuisuonfrelitindieiraasuae` |
| la | sust | 0 | 0 | 100% | 0.952 | 0.538 | +0.414 | sí | 3.88 (1.74) | 127 / 143 / 128 | 2 / 15 | `meosamiseriaintellectusaethanetraitaemisericordiasdominiinae` |
| la | sust | 0 | 1 | 99% | 0.931 | 0.552 | +0.379 | sí | 6.32 (1.86) | 122 / 134 / 130 | 3 / 32 | `barbambarbamaaronquoddescenditinorauestimentieiussicutrosher` |
| la | sust | 0 | 2 | 100% | 0.934 | 0.554 | +0.380 | sí | 4.22 (-1.05) | 141 / 158 / 146 | 0 / 30 | `ordinemmelchisedechdominusadettristuisconfregitindieiraesuae` |
| la | sust | 2 | 0 | 100% | 0.912 | 0.55 | +0.361 | sí | 3.87 (1.27) | 119 / 141 / 128 | 1 / 13 | `meosamiseriaintellectusaethanetraitaemisericordiasdominiinae` |
| la | sust | 2 | 1 | 99% | 0.882 | 0.553 | +0.330 | sí | 5.74 (1.98) | 109 / 149 / 130 | 0 / 26 | `barbambarbamaaronquoddescenditiiorauestimentieiussicutrosher` |
| la | sust | 2 | 2 | 99% | 0.878 | 0.547 | +0.331 | sí | 4.02 (2.71) | 124 / 164 / 146 | 0 / 30 | `ordinemmelchisedechdominusadestristuisconfregitindieiraesuae` |
| la | sust | 5 | 0 | 98% | 0.81 | 0.524 | +0.286 | sí | 3.82 (0.75) | 90 / 135 / 128 | 1 / 16 | `melsamiseriainrellectusaeteaneeraitaemisericordipsdominiinae` |
| la | sust | 5 | 1 | 99% | 0.804 | 0.515 | +0.289 | sí | 6.25 (1.0) | 97 / 156 / 130 | 0 / 27 | `barbambarbamaaronquoddescenditiiorauestimentieiussicutrosher` |
| la | sust | 5 | 2 | 98% | 0.805 | 0.529 | +0.276 | sí | 4.3 (0.47) | 97 / 159 / 146 | 0 / 28 | `ordinemmelcmisedecedominusadestristuisconfregitindieiraesuae` |
| la | sust | 10 | 0 | 97% | 0.704 | 0.489 | +0.215 | sí | 4.39 (0.37) | 52 / 125 / 128 | 0 / 15 | `melsamisemiainaelaectusaetuanesraitaepisericordilsdominiinae` |
| la | sust | 10 | 1 | 96% | 0.705 | 0.491 | +0.214 | sí | 4.52 (1.51) | 58 / 148 / 130 | 2 / 26 | `tartamtartamaaronquoddesceiditimosauestimentieiusslcutroster` |
| la | sust | 10 | 2 | 96% | 0.698 | 0.488 | +0.210 | sí | 3.56 (0.51) | 61 / 136 / 146 | 2 / 17 | `ordinemmelcmisedectlominusadettristuisconfregitindieipaesuae` |
