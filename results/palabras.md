# E69 · Estadística a nivel de palabra: Voynich frente a las lenguas

Trozos de 10000 palabras (Voynich: solo líneas de párrafo; `,` cuenta como espacio). Media (± desv. entre trozos).
tipos = palabras distintas; hapax = fracción de tipos que salen una vez; top10/top100 = fracción del texto cubierta por las
10/100 más frecuentes; rep1 = palabra igual a la anterior; rep2-5 = palabra que ya salió 2-5 posiciones antes;
mi = información mutua entre palabras consecutivas (bits) menos la del texto barajado.

| texto | trozos | tipos | hapax | top10 | top100 | rep1 | rep2-5 | mi |
|---|---|---|---|---|---|---|---|---|
| **Voynich A** | 1 | 2975 | 0.693 | 0.167 | 0.466 | 0.008 | 0.037 | 0.089 |
| **Voynich B** | 2 | 2566 | 0.682 | 0.163 | 0.516 | 0.009 | 0.038 | 0.131 |
| la | 5 | 2892 | 0.638 | 0.202 | 0.465 | 0.001 | 0.044 | 0.345 |
| osp_med | 5 | 2089 | 0.596 | 0.275 | 0.589 | 0.000 | 0.062 | 0.475 |
| osp_xv | 5 | 3393 | 0.692 | 0.217 | 0.472 | 0.005 | 0.056 | 0.271 |
| ca | 5 | 1762 | 0.558 | 0.307 | 0.618 | 0.001 | 0.050 | 0.622 |
| gp | 5 | 1888 | 0.582 | 0.250 | 0.562 | 0.001 | 0.038 | 0.829 |
| gl_pt_xv | 5 | 3453 | 0.720 | 0.189 | 0.441 | 0.001 | 0.025 | 0.112 |
| it | 5 | 2500 | 0.635 | 0.222 | 0.521 | 0.001 | 0.035 | 0.326 |
| enm | 5 | 1955 | 0.560 | 0.225 | 0.587 | 0.001 | 0.056 | 0.451 |
| gmh | 5 | 2345 | 0.637 | 0.234 | 0.577 | 0.001 | 0.042 | 0.321 |
| la_rit | 2 | 3164 | 0.664 | 0.192 | 0.429 | 0.020 | 0.098 | 0.854 |
| fr | 5 | 2045 | 0.595 | 0.251 | 0.600 | 0.001 | 0.060 | 0.594 |
| oc | 5 | 2563 | 0.651 | 0.212 | 0.528 | 0.001 | 0.043 | 0.354 |
| dum | 5 | 2422 | 0.595 | 0.197 | 0.499 | 0.001 | 0.035 | 0.266 |
| la_abr | 5 | 4482 | 0.767 | 0.154 | 0.350 | 0.001 | 0.038 | 0.187 |
| fr_abr | 5 | 3552 | 0.765 | 0.226 | 0.475 | 0.001 | 0.044 | 0.252 |
