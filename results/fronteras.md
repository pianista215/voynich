# ¿Dependencia entre palabras a través del espacio?

MI = información mutua (bits) último símbolo de una palabra → primero de la siguiente. `barajado` = mismo cálculo con las palabras desordenadas dentro de cada línea (sesgo de muestra). `exceso` = MI − barajado. `/dentro` = exceso relativo a la MI entre símbolos vecinos dentro de palabra.

| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |
|---|---|---|---|---|---|---|
| Voynich Currier A · eva | 9168 | 0.156 | 0.030 | **0.126** | 1.572 | **0.08** |
| Voynich Currier A · glyph | 9168 | 0.176 | 0.037 | **0.139** | 1.389 | **0.10** |
| Voynich Currier B · eva | 20924 | 0.250 | 0.014 | **0.236** | 1.775 | **0.13** |
| Voynich Currier B · glyph | 20924 | 0.263 | 0.022 | **0.240** | 1.622 | **0.15** |
| la (letras, líneas de 9 palabras) | 35555 | 0.031 | 0.009 | **0.021** | 0.655 | **0.03** |
| la_rit (letras, líneas de 9 palabras) | 12120 | 0.083 | 0.033 | **0.051** | 0.654 | **0.08** |
| osp_xv (letras, líneas de 9 palabras) | 35555 | 0.036 | 0.010 | **0.026** | 0.845 | **0.03** |
| it (letras, líneas de 9 palabras) | 35555 | 0.102 | 0.008 | **0.094** | 0.797 | **0.12** |
| fr (letras, líneas de 9 palabras) | 35555 | 0.106 | 0.014 | **0.091** | 0.808 | **0.11** |
| gmh (letras, líneas de 9 palabras) | 35555 | 0.066 | 0.011 | **0.056** | 1.016 | **0.05** |
| enm (letras, líneas de 9 palabras) | 35555 | 0.068 | 0.015 | **0.053** | 0.877 | **0.06** |

### Lenguas troceadas en SÍLABAS (cada sílaba = una "palabra"; líneas de 9 sílabas)

| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |
|---|---|---|---|---|---|---|
| la (sílabas) | 27205 | 0.331 | 0.016 | **0.314** | 0.724 | **0.43** |
| la_rit (sílabas) | 26304 | 0.319 | 0.021 | **0.298** | 0.703 | **0.42** |
| osp_xv (sílabas) | 23170 | 0.260 | 0.017 | **0.244** | 0.904 | **0.27** |
| it (sílabas) | 22335 | 0.400 | 0.019 | **0.381** | 0.824 | **0.46** |
| fr (sílabas) | 20083 | 0.326 | 0.022 | **0.304** | 0.898 | **0.34** |
| ca (sílabas) | 19118 | 0.181 | 0.020 | **0.160** | 0.964 | **0.17** |
