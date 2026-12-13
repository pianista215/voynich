# E71e · Sensibilidad de la prueba de "clave por clase" (nulo: barajar etiquetas dentro de la página)

200 permutaciones dentro de cada página. JS medio entre clases (glifos sin la 1.ª palabra de cada línea).

## 1) Voynich real

| sección | clase | clases | JS real | JS nulo | z | p |
|---|---|---|---|---|---|---|
| B | línea en párrafo 0..4,5+ | 6 (2478 líneas) | 0.0073 | 0.0017±0.0002 | +29.3 | 0.000 |
| B | línea en párrafo 1..4,5+ (sin 1.ª) | 5 (1999 líneas) | 0.0018 | 0.0020±0.0002 | -0.9 | 0.780 |
| B | línea en página 0..9,10+ (sin 1.ª de párrafo) | 10 (1999 líneas) | 0.0039 | 0.0034±0.0004 | +1.3 | 0.120 |
| B | mayúscula p/t/k/f/otra (nulo: párrafos) | 5 (2478 líneas) | 0.0062 | 0.0050±0.0008 | +1.4 | 0.095 |
| B | mayúscula, sin 1.ª línea (nulo: párrafos) | 5 (1999 líneas) | 0.0067 | 0.0061±0.0011 | +0.6 | 0.310 |
| B | inicial de la línea (sin 1.ª de párrafo) | 10 (1955 líneas) | 0.0042 | 0.0038±0.0004 | +1.0 | 0.125 |
| A | línea en párrafo 0..4,5+ | 6 (1557 líneas) | 0.0109 | 0.0022±0.0003 | +32.4 | 0.000 |
| A | línea en párrafo 1..4,5+ (sin 1.ª) | 5 (1323 líneas) | 0.0027 | 0.0022±0.0003 | +1.6 | 0.065 |
| A | línea en página 0..9,10+ (sin 1.ª de párrafo) | 10 (1323 líneas) | 0.0041 | 0.0039±0.0004 | +0.6 | 0.250 |
| A | mayúscula p/t/k/f/otra (nulo: párrafos) | 5 (1557 líneas) | 0.0042 | 0.0043±0.0004 | -0.4 | 0.670 |
| A | mayúscula, sin 1.ª línea (nulo: párrafos) | 5 (1323 líneas) | 0.0050 | 0.0051±0.0006 | -0.1 | 0.550 |
| A | inicial de la línea (sin 1.ª de párrafo) | 8 (1273 líneas) | 0.0064 | 0.0064±0.0006 | -0.0 | 0.495 |

## 2) Curva de sensibilidad: clave distinta inyectada en UNA clase del propio Voynich

A las líneas de UNA clase (2.ª línea de párrafo, mayúscula `t`, línea 2 de página, inicial `o`) se les aplican m
intercambios de glifos elegidos entre los 12 más frecuentes (o entre los raros, rango 13-25). Mediana de z en 10
repeticiones (50 permutaciones cada una). m=0 = sin tocar. Detectable si sube claramente sobre m=0 (≥ 3 por encima).

| sección | clase (clase alterada) | glifos | m=0 | m=1 | m=2 | m=3 | m=4 | m=6 |
|---|---|---|---|---|---|---|---|---|
| B | línea en párrafo 1..4,5+ (sin 1.ª) (1) | frecuentes | -1.0 | +5.8 | +36.0 | +50.6 | +69.5 | +62.4 |
| B | línea en párrafo 1..4,5+ (sin 1.ª) (1) | raros 13-25 | -1.0 | +0.6 | +16.1 | +46.7 | +46.8 | +58.1 |
| B | mayúscula p/t/k/f/otra (nulo: párrafos) (t) | frecuentes | +1.5 | +4.4 | +7.0 | +9.8 | +16.0 | +14.3 |
| B | mayúscula p/t/k/f/otra (nulo: párrafos) (t) | raros 13-25 | +1.3 | +3.6 | +9.5 | +7.1 | +13.3 | +15.3 |
| B | línea en página 0..9,10+ (sin 1.ª de párrafo) (2) | frecuentes | +1.4 | +10.2 | +18.6 | +18.6 | +24.5 | +40.3 |
| B | línea en página 0..9,10+ (sin 1.ª de párrafo) (2) | raros 13-25 | +1.7 | +3.8 | +3.3 | +9.9 | +14.4 | +27.6 |
| B | inicial de la línea (sin 1.ª de párrafo) (o) | frecuentes | +1.0 | +2.5 | +7.8 | +11.4 | +22.4 | +28.6 |
| B | inicial de la línea (sin 1.ª de párrafo) (o) | raros 13-25 | +1.0 | +6.4 | +4.6 | +13.7 | +13.5 | +20.1 |
| A | línea en párrafo 1..4,5+ (sin 1.ª) (1) | frecuentes | +1.3 | +6.8 | +30.8 | +46.6 | +50.5 | +57.5 |
| A | línea en párrafo 1..4,5+ (sin 1.ª) (1) | raros 13-25 | +1.6 | +2.8 | +12.6 | +23.7 | +28.0 | +47.2 |
| A | mayúscula p/t/k/f/otra (nulo: párrafos) (t) | frecuentes | -0.4 | +1.5 | +5.5 | +7.6 | +7.4 | +8.3 |
| A | mayúscula p/t/k/f/otra (nulo: párrafos) (t) | raros 13-25 | -0.6 | +1.2 | +3.3 | +5.7 | +6.3 | +7.8 |
| A | línea en página 0..9,10+ (sin 1.ª de párrafo) (2) | frecuentes | +0.6 | +3.6 | +7.4 | +25.1 | +21.7 | +34.2 |
| A | línea en página 0..9,10+ (sin 1.ª de párrafo) (2) | raros 13-25 | +0.5 | +2.7 | +3.3 | +11.7 | +13.5 | +20.2 |
| A | inicial de la línea (sin 1.ª de párrafo) (o) | frecuentes | -0.2 | +0.4 | +4.2 | +10.7 | +15.9 | +29.8 |
| A | inicial de la línea (sin 1.ª de párrafo) (o) | raros 13-25 | -0.2 | +1.5 | +3.5 | +5.4 | +8.2 | +16.0 |
