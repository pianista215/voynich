# ¿Dependencia entre palabras a través del espacio?

MI = información mutua (bits) último símbolo de una palabra → primero de la siguiente. `barajado` = mismo cálculo con las palabras desordenadas dentro de cada línea (sesgo de muestra). `exceso` = MI − barajado. `/dentro` = exceso relativo a la MI entre símbolos vecinos dentro de palabra.

| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |
|---|---|---|---|---|---|---|
| Voynich Currier A · eva | 9693 | 0.146 | 0.027 | **0.120** | 1.585 | **0.08** |
| Voynich Currier A · glyph | 9693 | 0.166 | 0.037 | **0.129** | 1.403 | **0.09** |
| Voynich Currier B · eva | 21149 | 0.246 | 0.019 | **0.228** | 1.779 | **0.13** |
| Voynich Currier B · glyph | 21149 | 0.259 | 0.019 | **0.240** | 1.627 | **0.15** |
| la (letras, líneas de 9 palabras) | 35555 | 0.031 | 0.009 | **0.022** | 0.655 | **0.03** |
| la_rit (letras, líneas de 9 palabras) | 12120 | 0.083 | 0.029 | **0.054** | 0.654 | **0.08** |
| osp_xv (letras, líneas de 9 palabras) | 35555 | 0.036 | 0.010 | **0.026** | 0.845 | **0.03** |
| it (letras, líneas de 9 palabras) | 35555 | 0.102 | 0.009 | **0.093** | 0.797 | **0.12** |
| fr (letras, líneas de 9 palabras) | 35555 | 0.106 | 0.015 | **0.091** | 0.808 | **0.11** |
| gmh (letras, líneas de 9 palabras) | 35555 | 0.066 | 0.011 | **0.056** | 1.016 | **0.05** |
| enm (letras, líneas de 9 palabras) | 35555 | 0.068 | 0.014 | **0.054** | 0.877 | **0.06** |

### Lenguas troceadas en SÍLABAS (cada sílaba = una "palabra"; líneas de 9 sílabas)

| texto | pares | MI frontera | barajado | exceso | MI dentro | exceso/dentro |
|---|---|---|---|---|---|---|
| la (sílabas) | 27205 | 0.331 | 0.016 | **0.315** | 0.724 | **0.44** |
| la_rit (sílabas) | 26304 | 0.319 | 0.019 | **0.300** | 0.703 | **0.43** |
| osp_xv (sílabas) | 23170 | 0.260 | 0.016 | **0.244** | 0.904 | **0.27** |
| it (sílabas) | 22335 | 0.400 | 0.023 | **0.378** | 0.824 | **0.46** |
| fr (sílabas) | 20083 | 0.326 | 0.023 | **0.303** | 0.898 | **0.34** |
| ca (sílabas) | 19118 | 0.181 | 0.020 | **0.161** | 0.964 | **0.17** |
