# E89 · Ideas de un monje del s. XV: lengua de juego, notarikon y sufijos por tema

Script: `scripts/analisis/monje.py`. h1-h2 = cuánto predice cada signo al siguiente (no cambia con la sustitución; E19). Primeros 150,000 signos sin espacios. Repes = palabras repetidas seguidas por 1000. Variedad = palabras distintas en las primeras 10.000.

## Ideas 2 y 5: lengua de juego y notarikon

| texto | h1-h2 | repes/1000 | largo palabra | variedad |
|---|---|---|---|---|
| **Voynich EVA** | **1.53** | **8.4** | **4.99** | **2897** |
| **Voynich glifos** | **1.38** | **8.4** | **4.46** | **2897** |
| **Voynich EVA sin letra alta** | **1.54** | **8.7** | **4.97** | **2844** |
| **Voynich glifos sin letra alta** | **1.38** | **8.7** | **4.44** | **2844** |
| la tal cual | 0.46 | 0.4 | 5.38 | 3486 |
| la jerigonza | 0.59 | 0.4 | 9.55 | 3486 |
| la farfallino | 0.73 | 0.4 | 10.45 | 3486 |
| la notarikon (iniciales) | 0.02 | – | – | – |
| it tal cual | 0.58 | 0.5 | 3.94 | 2723 |
| it jerigonza | 0.72 | 0.5 | 7.10 | 2723 |
| it farfallino | 0.80 | 0.5 | 7.74 | 2723 |
| it notarikon (iniciales) | 0.05 | – | – | – |
| osp_xv tal cual | 0.60 | 2.0 | 4.31 | 2989 |
| osp_xv jerigonza | 0.68 | 2.0 | 7.80 | 2989 |
| osp_xv farfallino | 0.79 | 2.0 | 8.55 | 2989 |
| osp_xv notarikon (iniciales) | 0.04 | – | – | – |
| ca tal cual | 0.57 | 0.7 | 3.78 | 1582 |
| ca jerigonza | 0.68 | 0.7 | 6.70 | 1582 |
| ca farfallino | 0.83 | 0.7 | 7.31 | 1582 |
| ca notarikon (iniciales) | 0.08 | – | – | – |
| fr tal cual | 0.58 | 0.6 | 4.32 | 1679 |
| fr jerigonza | 0.66 | 0.6 | 7.27 | 1679 |
| fr farfallino | 0.80 | 0.6 | 8.34 | 1679 |
| fr notarikon (iniciales) | 0.14 | – | – | – |
| oc tal cual | 0.52 | 0.3 | 4.12 | 2808 |
| oc jerigonza | 0.60 | 0.3 | 7.08 | 2808 |
| oc farfallino | 0.77 | 0.3 | 7.78 | 2808 |
| oc notarikon (iniciales) | 0.07 | – | – | – |
| gmh tal cual | 0.65 | 1.5 | 4.23 | 3004 |
| gmh jerigonza | 0.70 | 1.5 | 6.99 | 3004 |
| gmh farfallino | 0.86 | 1.5 | 7.52 | 3004 |
| gmh notarikon (iniciales) | 0.06 | – | – | – |

Comprobación de las transformaciones (a ojo):
- it jerigonza: `ma poi ch i fui al pie d` → `mapa poipi ch ipi fuipi alpa piepe d`
- it farfallino: `ma poi ch i fui al pie d` → `mafa pofoifi ch ifi fufuifi afal pifiefe d`
- osp_xv jerigonza: `autor conocido fue un iudio conuerso nacido en` → `auputorpo coponopocipidopo fuepe unpu iupudiopo coponuepersopo napacipidopo enpe`
- osp_xv farfallino: `autor conocido fue un iudio conuerso nacido en` → `afaufutofor cofonofocifidofo fufuefe ufun ifiufudifiofo cofonufuefersofo nafacifidofo efen`

## Idea 4: ¿la terminación marca el tema? (Lingua Ignota)

Exceso de información mutua (bits ×1000) entre tema y 2 primeros / 2 últimos signos, sobre la media con los temas barajados entre páginas (200 barajados); entre paréntesis, z. Cociente = final / comienzo: en una lengua el tema va sobre todo en la raíz (cociente < 1); con sufijos por tema, > 1.

| texto | temas (páginas) | comienzo | final | final / comienzo |
|---|---|---|---|---|
| **Voynich A** | H 95, P 16 | 32.5 (17) | 34.4 (16) | 1.06 |
| **Voynich B** | H 32, S 23, B 19 | 70.4 (28) | 43.8 (18) | 0.62 |
| **Voynich A sin letra alta** | H 95, P 16 | 32.1 (19) | 34.6 (16) | 1.08 |
| **Voynich B sin letra alta** | H 32, S 23, B 19 | 70.8 (28) | 43.8 (18) | 0.62 |
| latín (Vulgata: 5 libros) | genesis 40, exodo 40, mateo 40, juan 40, salmos 40 | 128.9 (86) | 81.3 (66) | 0.63 |
| CONTROL latín + sufijo por tema en el 30 % | genesis 40, exodo 40, mateo 40, juan 40, salmos 40 | 128.6 (81) | 632.8 (118) | 4.92 |
| CONTROL latín + sufijo por tema en el 10 % | genesis 40, exodo 40, mateo 40, juan 40, salmos 40 | 128.8 (76) | 264.1 (101) | 2.05 |
| francés (Ménagier, Froissart, La Tour Landry, Villon) | menagier1_p.txt 40, froissart_p.txt 40, tour_landry.txt 40, villon_p.txt 40 | 96.7 (54) | 95.0 (58) | 0.98 |
| neerlandés (Naturen Bloeme, Reynaerde, Elegast) | naturen_bloeme.txt 40, reynaerde.txt 40, elegast.txt 25 | 88.2 (47) | 74.4 (49) | 0.84 |
