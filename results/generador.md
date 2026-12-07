# ¿Un generador de 2 glifos reproduce el vocabulario?

| texto (8000 palabras) | top10 real | top10 sintético | cociente | rep≤5 real | rep≤5 sint. | cociente | TTR real / sint. |
|---|---|---|---|---|---|---|---|
| Voynich Currier A | 16.7 | 18.7 | **0.89** | 4.1 | 2.7 | **1.50** | 0.34 / 0.35 |
| Voynich Currier B | 17.5 | 19.3 | **0.91** | 5.3 | 3.0 | **1.77** | 0.27 / 0.29 |
| la | 16.7 | 14.1 | **1.18** | 2.4 | 2.3 | **1.05** | 0.30 / 0.56 |
| la_rit | 18.1 | 12.1 | **1.50** | 4.4 | 1.4 | **3.19** | 0.29 / 0.59 |
| osp_xv | 23.6 | 19.5 | **1.21** | 5.2 | 2.5 | **2.08** | 0.27 / 0.44 |
| it | 24.3 | 22.5 | **1.08** | 3.7 | 3.6 | **1.02** | 0.29 / 0.42 |
| fr | 26.6 | 22.1 | **1.20** | 5.8 | 3.8 | **1.53** | 0.18 / 0.42 |
| gmh | 20.9 | 16.4 | **1.28** | 3.8 | 2.2 | **1.76** | 0.25 / 0.39 |
| enm | 26.4 | 20.1 | **1.32** | 6.3 | 3.0 | **2.14** | 0.17 / 0.40 |
| ca | 28.8 | 25.1 | **1.15** | 4.7 | 4.7 | **1.01** | 0.20 / 0.35 |

### Lenguas cifradas con esquemas verbosos (cada letra -> grupo de 1-3 glifos de 20; vocales con 2-3 variantes)

| texto | top10 real | top10 sint. | cociente | TTR real / sint. | cociente TTR |
|---|---|---|---|---|---|
| la · verboso | 16.7 | 16.7 | 1.00 | 0.30 / 0.63 | **0.48** |
| la · verboso+homo | 11.2 | 9.1 | 1.23 | 0.62 / 0.72 | **0.86** |
| la · verboso+homo por posición | 16.7 | 14.1 | 1.18 | 0.30 / 0.67 | **0.45** |
| it · verboso | 25.6 | 16.9 | 1.52 | 0.29 / 0.50 | **0.58** |
| it · verboso+homo | 14.6 | 12.6 | 1.16 | 0.50 / 0.60 | **0.84** |
| it · verboso+homo por posición | 24.3 | 16.7 | 1.45 | 0.29 / 0.54 | **0.54** |
| fr · verboso | 26.6 | 15.8 | 1.69 | 0.18 / 0.51 | **0.36** |
| fr · verboso+homo | 15.0 | 14.9 | 1.01 | 0.43 / 0.61 | **0.70** |
| fr · verboso+homo por posición | 26.6 | 17.1 | 1.56 | 0.18 / 0.56 | **0.32** |
| osp_xv · verboso | 23.6 | 18.7 | 1.26 | 0.27 / 0.51 | **0.54** |
| osp_xv · verboso+homo | 9.6 | 12.5 | 0.77 | 0.49 / 0.63 | **0.79** |
| osp_xv · verboso+homo por posición | 23.6 | 13.4 | 1.76 | 0.27 / 0.61 | **0.45** |

Cociente TTR real/sintético: lenguas en claro 0,42-0,74 (hay léxico); Voynich 0,93-0,97 (no se nota léxico).

### ¿Cada "palabra" = una SÍLABA? (lenguas troceadas en sílabas aproximadas)

| texto (8000 unidades) | longitud media | top10 real | top10 sint. | TTR real / sint. | cociente TTR |
|---|---|---|---|---|---|
| Voynich Currier A (palabras) | 5.0 | 16.7 | 18.7 | 0.34 / 0.35 | **0.99** |
| Voynich Currier B (palabras) | 5.0 | 17.5 | 19.3 | 0.27 / 0.29 | **0.95** |
| la (sílabas) | 2.6 | 16.2 | 16.0 | 0.10 / 0.12 | **0.81** |
| la_rit (sílabas) | 2.6 | 18.2 | 18.0 | 0.10 / 0.12 | **0.84** |
| it (sílabas) | 2.4 | 22.0 | 22.1 | 0.11 / 0.12 | **0.90** |
| osp_xv (sílabas) | 2.5 | 24.3 | 23.0 | 0.09 / 0.11 | **0.89** |
| fr (sílabas) | 2.9 | 26.4 | 25.4 | 0.11 / 0.18 | **0.62** |
| ca (sílabas) | 2.5 | 28.0 | 27.1 | 0.10 / 0.12 | **0.85** |
