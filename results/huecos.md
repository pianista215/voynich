# E62 · Huecos de los estudios formales: comprobaciones previas

## 1. Enlace último glifo -> primer glifo de la palabra siguiente (bits, corregido)
- A: dentro de la línea 0.138 (solo centro 0.138; n=9674); al saltar de línea -0.006 (n=1443); centro submuestreado a n=1443: 0.110
- B: dentro de la línea 0.250 (solo centro 0.249; n=20606); al saltar de línea 0.020 (n=2395); centro submuestreado a n=2395: 0.247

## 2. ¿La clave cambia con la posición en la línea? Coincidencia de palabras (misma página, líneas distintas)
Si cada posición usara su tabla, las palabras iguales caerían en la MISMA posición más que en posiciones distintas.
- A, nº de palabra en la línea: dif 0: 9.23‰  dif 1: 8.30‰  dif 2: 8.93‰  dif 3: 8.29‰  dif 4: 8.36‰  dif 5: 8.29‰
- B, nº de palabra en la línea: dif 0: 8.69‰  dif 1: 8.48‰  dif 2: 8.70‰  dif 3: 8.39‰  dif 4: 8.06‰  dif 5: 7.44‰
- A, nº de palabra contando desde el final: dif 0: 9.29‰  dif 1: 8.54‰  dif 2: 7.96‰  dif 3: 7.93‰  dif 4: 8.39‰  dif 5: 8.14‰
- B, nº de palabra contando desde el final: dif 0: 8.57‰  dif 1: 8.75‰  dif 2: 8.57‰  dif 3: 8.36‰  dif 4: 8.63‰  dif 5: 7.53‰

## 3. ¿La clave cambia de una línea a otra? Coincidencia de palabras según distancia en líneas (misma página)
- A: 1:10.56 2:9.82 3:8.60 4:9.17 5:9.58 6:8.57 7:8.29 8:8.01 9:7.92 10:8.22 11:8.13 12:8.04 (‰; una clave cíclica daría picos cada k líneas)
- B: 1:10.32 2:10.16 3:9.27 4:8.77 5:8.89 6:8.76 7:8.88 8:8.82 9:8.20 10:8.61 11:7.78 12:8.27 (‰; una clave cíclica daría picos cada k líneas)

## 4. Interruptor cho/che por página (Parisel 2026)
- páginas 205; reparto de o/(o+e) en 10 tramos: [30, 34, 23, 13, 10, 15, 19, 27, 20, 14]
- por Currier: ?: media 0.31, desv 0.17, n=9; A: media 0.68, desv 0.20, n=113; B: media 0.15, desv 0.12, n=83
- por mano: 1: media 0.68, desv 0.20, n=111; 2: media 0.13, desv 0.12, n=46; 3: media 0.21, desv 0.13, n=31; 4: media 0.34, desv 0.15, n=9; 5: media 0.14, desv 0.06, n=7; None: media 0.21, desv 0.00, n=1
- desviación dentro del mismo bifolio 0.081 (total 0.306); bifolios: 50
- dentro de A: varianza observada 0.0399 / esperada por azar 0.0085
- dentro de B: varianza observada 0.0135 / esperada por azar 0.0035

## 5. Mensaje escondido en una parte: longitud de los canales
- primer glifo de línea: 4130 ([('d', 640), ('y', 607), ('o', 563), ('q', 534), ('s', 426), ('t', 392), ('p', 375), ('sh', 194), ('ch', 141), ('k', 104)])
- último glifo de línea: 4130 ([('y', 1621), ('n', 639), ('m', 631), ('l', 457), ('r', 359), ('s', 139), ('d', 107), ('g', 90)])
- letras altas k/t/p/f: 17986 Counter({'k': 10054, 't': 6022, 'p': 1491, 'f': 419}); bancos ch/sh: 14391 Counter({'ch': 10139, 'sh': 4252})

## 6. Etiquetas del zodiaco (¿calendario, una por día?)
- [('f70v2', 30), ('f70v1', 15), ('f71r', 15), ('f71v', 15), ('f72r1', 15), ('f72r2', 29), ('f72r3', 30), ('f72v3', 30), ('f72v2', 30), ('f72v1', 30), ('f73r', 30), ('f73v', 30)]; total 299, distintas 263; repetidas [('otaly', 5), ('okal', 4), ('okaly', 4), ('oky', 3), ('okeody', 3), ('otaldar', 2), ('okody', 2), ('okeoly', 2), ('okydy', 2), ('okaram', 2), ('otalaiin', 2), ('otaraldy', 2)]
