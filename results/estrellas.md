# E126c · Estrellas de las recetas: ¿el centro rojo marca algo del párrafo?

216 párrafos en 17 páginas; estrella roja 103, sin rojo 113 (detección automática).

| página | secuencia (R = roja, · = sin rojo) |
|---|---|
| f103r | R·RR··R··RR··R···· |
| f103v | R·RRRRRR·R·R· |
| f104v | R·RR·····RR·R |
| f105r | RR·R·R·R·R |
| f105v | R·RRR·RR·· |
| f106r | R·R·R·R·RR··R· |
| f106v | ·R·RRR··R·R·R·R |
| f107r | R·R·RR·R·R·R·· |
| f107v | R·RRR·R·R·RRR·· |
| f108v | R····R· |
| f112v | ···R·R·R·R·R |
| f113r | ·R·R··R···R·R··· |
| f113v | R·R·R·R·R·R·R·· |
| f114v | ·R···R····R· |
| f115r | R·R·RR·R·R·R· |
| f115v | R·R·R·R·R·R·R |
| f116r | ·R··R· |

Rachas dentro de cada página: 162 (al azar 118.8 ± 6.6; p(menos) = 1.000, p(más) = 0.000).

| medida | sin/con letra alta | real | al azar (media ± desv.) | p | al azar con alternancia (giro) | p |
|---|---|---|---|---|---|---|
| glifos | con | 0.0012 | 0.0009 ± 0.0003 | 0.180 | 0.0009 | 0.124 |
| palabras | con | 0.3251 | 0.3154 ± 0.0044 | 0.018 | 0.3152 | 0.016 |
| alta | con | 0.0110 | 0.0129 ± 0.0095 | 0.470 | 0.0108 | 0.394 |
| largo | con | 1.7164 | 2.2799 ± 1.5251 | 0.572 | 2.1138 | 0.532 |
| glifos | sin | 0.0012 | 0.0010 ± 0.0004 | 0.212 | 0.0009 | 0.164 |
| palabras | sin | 0.3179 | 0.3079 ± 0.0043 | 0.016 | 0.3075 | 0.010 |
| alta | sin | 0.0000 | 0.0000 ± 0.0000 | 1.000 | 0.0000 | 1.000 |
| largo | sin | 1.7164 | 2.1865 ± 1.4519 | 0.584 | 2.1256 | 0.542 |

Bayes ingenuo dejando fuera cada página (`scripts/analisis/estrellas_auc.py`, sin letra alta): AUC 0,596 frente a 0,494 ± 0,054 al azar (p = 0,017).
Sin el primer párrafo de cada página, la divergencia de palabras sigue (p = 0,008). Palabras más propias de párrafos SIN rojo: qokeey (31/70), qokeedy (31/59),
cheey; de los de estrella ROJA: qotar (17/4), okaiin (44/29), aiiin. **Indicio débil, sin confirmar** (ver BITACORA E126c).
