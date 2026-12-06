# Hipótesis de los anillos (César que gira por palabra, 1-4 anillos)

Prueba barata antes de buscar claves: un anillo que gira con cada palabra cifra la MISMA palabra de forma distinta según su posición. Métricas por palabra (media de 6 muestras de 400 palabras; Voynich: páginas de exploración y `brutal` con ≥ 250 palabras).

| texto | rep1 % | rep≤5 % | top10 % | TTR | Kasiski %·25 |
|---|---|---|---|---|---|
| **Voynich** (30 páginas) | 0.70 | 3.3 | 18.1 | 0.63 | 3.1 |
| la en claro | 0.21 | 6.3 | 28.6 | 0.54 | 3.1 |
| osp_xv en claro | 0.50 | 7.8 | 25.2 | 0.59 | 3.2 |
| la_rit en claro | 0.04 | 8.2 | 34.4 | 0.58 | 1.8 |
| la · 1 anillo · interior ordenado | 0.00 | 0.0 | 6.0 | 0.94 | 0.0 |
| la · 1 anillo · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.2 | 1.00 | 50.0 |
| la · 1 anillo · interior ordenado · homo | 0.00 | 0.0 | 5.6 | 0.96 | 0.0 |
| la · 1 anillo · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 0.0 |
| la · 1 anillo · interior mezclado | 0.00 | 0.1 | 6.5 | 0.94 | 0.0 |
| la · 1 anillo · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 16.7 |
| la · 1 anillo · interior mezclado · homo | 0.00 | 0.0 | 5.4 | 0.97 | 3.0 |
| la · 1 anillo · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 16.7 |
| la · 2 anillos · interior ordenado | 0.00 | 0.0 | 6.0 | 0.95 | 1.0 |
| la · 2 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 16.7 |
| la · 2 anillos · interior ordenado · homo | 0.00 | 0.0 | 5.8 | 0.96 | 0.0 |
| la · 2 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 0.0 |
| la · 2 anillos · interior mezclado | 0.00 | 0.1 | 6.3 | 0.94 | 0.0 |
| la · 2 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 16.7 |
| la · 2 anillos · interior mezclado · homo | 0.00 | 0.0 | 5.1 | 0.97 | 0.0 |
| la · 2 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 0.0 |
| la · 3 anillos · interior ordenado | 0.00 | 0.0 | 6.6 | 0.93 | 0.0 |
| la · 3 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 16.7 |
| la · 3 anillos · interior ordenado · homo | 0.00 | 0.0 | 5.0 | 0.97 | 0.0 |
| la · 3 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 0.0 |
| la · 3 anillos · interior mezclado | 0.00 | 0.0 | 6.0 | 0.94 | 0.0 |
| la · 3 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 0.0 |
| la · 3 anillos · interior mezclado · homo | 0.00 | 0.0 | 5.1 | 0.97 | 0.0 |
| la · 3 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 0.0 |
| la · 4 anillos · interior ordenado | 0.00 | 0.0 | 6.0 | 0.94 | 0.0 |
| la · 4 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 41.7 |
| la · 4 anillos · interior ordenado · homo | 0.00 | 0.1 | 5.3 | 0.96 | 0.0 |
| la · 4 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 33.3 |
| la · 4 anillos · interior mezclado | 0.00 | 0.0 | 6.4 | 0.94 | 0.8 |
| la · 4 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 16.7 |
| la · 4 anillos · interior mezclado · homo | 0.00 | 0.0 | 5.7 | 0.96 | 1.3 |
| la · 4 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.0 | 1.00 | 0.0 |
| osp_xv · 1 anillo · interior ordenado | 0.04 | 0.0 | 7.1 | 0.91 | 1.6 |
| osp_xv · 1 anillo · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.4 | 1.00 | 33.3 |
| osp_xv · 1 anillo · interior ordenado · homo | 0.00 | 0.1 | 5.8 | 0.95 | 2.0 |
| osp_xv · 1 anillo · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.2 | 1.00 | 16.7 |
| osp_xv · 1 anillo · interior mezclado | 0.00 | 0.0 | 6.4 | 0.91 | 2.3 |
| osp_xv · 1 anillo · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.5 | 1.00 | 25.0 |
| osp_xv · 1 anillo · interior mezclado · homo | 0.00 | 0.1 | 5.4 | 0.96 | 3.4 |
| osp_xv · 1 anillo · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 0.0 |
| osp_xv · 2 anillos · interior ordenado | 0.00 | 0.0 | 7.3 | 0.89 | 2.4 |
| osp_xv · 2 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 33.3 |
| osp_xv · 2 anillos · interior ordenado · homo | 0.00 | 0.1 | 5.7 | 0.95 | 1.0 |
| osp_xv · 2 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.2 | 1.00 | 16.7 |
| osp_xv · 2 anillos · interior mezclado | 0.04 | 0.0 | 6.0 | 0.94 | 1.4 |
| osp_xv · 2 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.4 | 1.00 | 0.0 |
| osp_xv · 2 anillos · interior mezclado · homo | 0.00 | 0.1 | 6.1 | 0.94 | 1.9 |
| osp_xv · 2 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.4 | 1.00 | 0.0 |
| osp_xv · 3 anillos · interior ordenado | 0.00 | 0.0 | 7.1 | 0.90 | 1.0 |
| osp_xv · 3 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 16.7 |
| osp_xv · 3 anillos · interior ordenado · homo | 0.04 | 0.1 | 5.7 | 0.95 | 1.4 |
| osp_xv · 3 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.6 | 1.00 | 33.3 |
| osp_xv · 3 anillos · interior mezclado | 0.00 | 0.1 | 6.5 | 0.93 | 3.8 |
| osp_xv · 3 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 8.3 |
| osp_xv · 3 anillos · interior mezclado · homo | 0.00 | 0.1 | 6.3 | 0.94 | 0.9 |
| osp_xv · 3 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.1 | 1.00 | 0.0 |
| osp_xv · 4 anillos · interior ordenado | 0.00 | 0.3 | 6.6 | 0.92 | 2.8 |
| osp_xv · 4 anillos · interior ordenado · espacio en el anillo | 0.00 | 0.0 | 2.4 | 1.00 | 33.3 |
| osp_xv · 4 anillos · interior ordenado · homo | 0.04 | 0.1 | 5.6 | 0.96 | 3.9 |
| osp_xv · 4 anillos · interior ordenado · homo · espacio en el anillo | 0.00 | 0.0 | 2.5 | 1.00 | 33.3 |
| osp_xv · 4 anillos · interior mezclado | 0.04 | 0.1 | 6.9 | 0.92 | 2.7 |
| osp_xv · 4 anillos · interior mezclado · espacio en el anillo | 0.00 | 0.0 | 2.5 | 1.00 | 8.3 |
| osp_xv · 4 anillos · interior mezclado · homo | 0.00 | 0.1 | 5.9 | 0.95 | 0.7 |
| osp_xv · 4 anillos · interior mezclado · homo · espacio en el anillo | 0.00 | 0.0 | 2.3 | 1.00 | 0.0 |

## Lectura

- Una lengua en claro tiene repeticiones inmediatas raras (rep1 < 1 %) pero vocabulario concentrado (top10 25-35 %). El Voynich: rep1 alto y top10 bajo-medio.
- Un anillo que gira por palabra **dispersa** cada palabra frecuente en hasta 24-25 formas: el top10 se hunde, el TTR sube y las repeticiones exactas desaparecen salvo a distancia múltiplo de 25 (Kasiski).
- Si el Voynich fuera así, su rep1/rep≤5 deberían ser ≈ 0 y su Kasiski ≫ 4 %. Ver tabla.

## Variantes de giro más lento (2026-12-06)

### Giro por LÍNEA: % de palabras de la línea L que reaparecen en la misma línea (d=0) o en L+d
```
Voynich {0: np.float64(3.1), 1: np.float64(5.3), 2: np.float64(5.1), 3: np.float64(5.1), 5: np.float64(4.9), 10: np.float64(4.7), 25: np.float64(4.0)}
la {0: np.float64(4.2), 1: np.float64(11.9), 2: np.float64(10.6), 3: np.float64(10.0), 5: np.float64(9.7), 10: np.float64(8.8), 25: np.float64(8.0)}
osp_xv {0: np.float64(4.5), 1: np.float64(9.4), 2: np.float64(7.7), 3: np.float64(6.9), 5: np.float64(6.3), 10: np.float64(6.0), 25: np.float64(5.6)}
```
Un anillo que gira por línea haría casi imposible repetir una palabra en la línea siguiente (salvo d=25). El Voynich decae suave, como una lengua → descartado.

### Giro por PÁRRAFO (marca <%> de la transcripción): repetición entre líneas a distancia 1-4
```
párrafos 319 páginas 30
mismo párrafo  5.8 % (n=27922)
cruzando párr. 4.7 % (n=24028)
```
Cruzar la frontera de párrafo baja poco (cambio de tema/receta), no a ≈ 0 → descartado.

### Giro DISPARADO POR UN GLIFO (la palabra que lo contiene ordena girar): repetición a distancia 1-10 dentro del mismo segmento frente a cruzando un disparo
```
glifo  %palabras-disparo  rep_mismo_segmento%  rep_cruzando%  cociente
cth      1.1     0.70     0.43   0.62
ckh      1.8     0.69     0.48   0.70
cph      0.4     0.69     0.57   0.82
cfh      0.1     0.66     0.65   0.98
ch      27.7     0.78     0.64   0.81
sh      10.8     0.73     0.62   0.85
k       30.6     0.74     0.71   0.97
t       17.0     0.78     0.61   0.78
p        5.4     0.77     0.38   0.50
f        1.1     0.70     0.50   0.73
q       16.8     0.68     0.77   1.14
o       54.9     1.02     0.70   0.69
a       43.3     0.91     0.65   0.71
i       22.4     0.71     0.68   0.95
n       18.7     0.67     0.71   1.06
r       19.8     0.84     0.59   0.71
l       26.8     0.74     0.63   0.86
d       32.1     0.81     0.67   0.82
y       42.9     0.78     0.70   0.90
e       42.7     0.91     0.70   0.77
s       15.2     0.76     0.60   0.79
m        3.0     0.72     0.42   0.59
g        0.2     0.68     0.59   0.87
```
Con un disparador real el cociente sería ≈ 0. El mínimo es 0,50 (p, inicio de párrafo) → ningún glifo actúa como orden de giro.

## Conclusión

- Anillo(s) que giran por palabra, línea, párrafo o por un glifo-disparador: **descartados** como capa única (el Voynich repite palabras exactas cerca y lejos; los anillos dispersan cada palabra en hasta 24-25 formas: top10 ~6 %, TTR ~0,94, repeticiones ≈ 0).
- Giro por PÁGINA = una sustitución fija por página → ya lo cubren todas las campañas (cada página se resuelve con su propia clave).
- Variante de las "derivaciones elegantes" (25 símbolos base; el giro solo elige la grafía/variante, no la letra) = **homofónico**: el modo `homo` lo resuelve sea cual sea la regla de elección de variante (campañas brutal, aprendido, cribs...). El top10 del Voynich (18 %) por debajo de las lenguas (25-35 %) es compatible con algo de homofonía.
- Ataque si hiciera falta: enumerar paso k (1-24) y nº de anillos n (1-4), clases = índice de palabra, recocido sobre el anillo exterior σ y los n interiores (`pos: wordidx:K` ya cubre 1 anillo con alfabeto mezclado: control positivo 100 %; campaña `posicional_progresivo` en cola).

### ¿Parecidas o idénticas por casualidad tras girar? (pregunta del usuario, 2026-12-06)
```
Voynich (30 págs)        idénticas  3.26 %   variante a 1 glifo 12.21 %
la      en claro          idénticas  6.35 %   variante a 1 glifo  3.80 %   pares 'rotación exacta' en el claro 0.0000 %
la      1 anillo(s) ord   idénticas  0.00 %   variante a 1 glifo  2.05 %
la      1 anillo(s) mez   idénticas  0.00 %   variante a 1 glifo  0.84 %
la      2 anillo(s) ord   idénticas  0.00 %   variante a 1 glifo  1.84 %
la      2 anillo(s) mez   idénticas  0.00 %   variante a 1 glifo  1.50 %
la      4 anillo(s) ord   idénticas  0.00 %   variante a 1 glifo  1.38 %
la      4 anillo(s) mez   idénticas  0.00 %   variante a 1 glifo  1.75 %
osp_xv  en claro          idénticas  5.93 %   variante a 1 glifo 10.99 %   pares 'rotación exacta' en el claro 0.0308 %
osp_xv  1 anillo(s) ord   idénticas  0.25 %   variante a 1 glifo  3.84 %
osp_xv  1 anillo(s) mez   idénticas  0.17 %   variante a 1 glifo  3.51 %
osp_xv  2 anillo(s) ord   idénticas  0.13 %   variante a 1 glifo  3.59 %
osp_xv  2 anillo(s) mez   idénticas  0.04 %   variante a 1 glifo  3.84 %
osp_xv  4 anillo(s) ord   idénticas  0.04 %   variante a 1 glifo  4.09 %
osp_xv  4 anillo(s) mez   idénticas  0.08 %   variante a 1 glifo  4.18 %
```
Las coincidencias por giro existen pero son rarísimas: en el claro, pares de palabras cercanas que sean rotación exacta una de otra 0-0,03 %. Con anillos: idénticas ≤ 0,25 % (Voynich 3,3 %, ×13-80) y variantes a 1 glifo 0,8-4,2 % (Voynich 12,2 %, ×3-15). La casualidad no alcanza para explicar el Voynich.

### Con textos repetitivos (objeción del usuario: la Celestina es más variada que un texto médico o un salmo)

| texto | idénticas % | variante 1 glifo % | top10 % | TTR |
|---|---|---|---|---|
| **Voynich** (tal cual) | 3.26 | 12.21 | 18.2 | 0.63 |
| latín ritual en claro | 2.29 | 3.48 | 18.9 | 0.70 |
| latín ritual · 1 anillo(s) · ordenado | 0.03 | 1.85 | 5.2 | 0.96 |
| latín ritual · 1 anillo(s) · mezclado | 0.19 | 1.97 | 5.4 | 0.96 |
| latín ritual · 2 anillo(s) · ordenado | 0.00 | 1.91 | 5.3 | 0.96 |
| latín ritual · 2 anillo(s) · mezclado | 0.13 | 1.85 | 5.3 | 0.96 |
| latín ritual · 4 anillo(s) · ordenado | 0.03 | 1.69 | 5.2 | 0.96 |
| latín ritual · 4 anillo(s) · mezclado | 0.06 | 1.60 | 5.2 | 0.96 |
| Voynich COMO CLARO · 1 anillo(s) · ordenado | 0.04 | 0.94 | 4.9 | 0.95 |
| Voynich COMO CLARO · 1 anillo(s) · mezclado | 0.06 | 0.92 | 4.9 | 0.95 |
| Voynich COMO CLARO · 2 anillo(s) · ordenado | 0.05 | 0.96 | 4.8 | 0.95 |
| Voynich COMO CLARO · 2 anillo(s) · mezclado | 0.04 | 0.99 | 4.9 | 0.95 |
| Voynich COMO CLARO · 4 anillo(s) · ordenado | 0.07 | 0.95 | 4.9 | 0.95 |
| Voynich COMO CLARO · 4 anillo(s) · mezclado | 0.05 | 1.06 | 5.0 | 0.95 |

- El latín ritual en claro se parece MÁS al Voynich que la novela en concentración de vocabulario (top10 18,9 % vs 18,2 %): el género importa, el usuario tenía razón en eso.
- Pero tras un anillo, hasta el texto más repetitivo posible (el propio Voynich como claro) queda en idénticas 0,04-0,07 %, variantes ~1 %, top10 ~5 %, TTR 0,95. El anillo borra la repetición sea cual sea el texto de partida → la conclusión no depende del corpus.
