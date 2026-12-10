# E63 · Prueba de Kasiski (¿clave que cambia con la posición?)

E63 · Prueba de Kasiski: ¿puede el Voynich llevar una clave que cambia con la POSICIÓN (Alberti, Vigenère, César progresivo)?
Con una clave de periodo p, dos trozos iguales del cifrado aparecen sobre todo a distancias múltiplo de p. Se miran los
pares de palabras iguales (>= 3 símbolos) de la misma página y se compara su distancia con la de un control: las mismas
palabras barajadas dentro de la página. Control positivo: latín con alfabeto mezclado + desplazamiento periódico.

- CONTROL POSITIVO latín, periodo 3 por simbolo: pares 744; veces lo esperado en distancias múltiplo de p: 2:1.00 3:2.99 4:1.01 5:1.10 6:3.02 7:0.94 8:1.02 9:3.03 10:1.02 11:1.07 12:3.09 13:1.10 14:0.81 15:3.41 16:0.90 17:0.86 18:3.26 19:0.84 20:1.18 21:2.87 22:1.00 23:0.90 24:3.14 · máximo z 39.7 (p=3)
- CONTROL POSITIVO latín, periodo 7 por simbolo: pares 300; veces lo esperado en distancias múltiplo de p: 2:0.93 3:0.99 4:0.91 5:1.09 6:0.85 7:7.19 8:1.20 9:0.95 10:0.93 11:1.03 12:0.58 13:0.79 14:6.69 15:0.79 16:1.27 17:0.61 18:0.86 19:0.77 20:0.90 21:7.38 22:0.65 23:0.79 24:0.47 · máximo z 41.7 (p=7)
- CONTROL POSITIVO latín, periodo 24 por simbolo: pares 97; veces lo esperado en distancias múltiplo de p: 2:1.96 3:3.00 4:3.84 5:1.09 6:5.86 7:0.52 8:7.92 9:2.40 10:2.18 11:1.32 12:11.52 13:0.26 14:0.90 15:3.33 16:6.83 17:0.87 18:4.86 19:0.64 20:4.33 21:1.58 22:2.42 23:0.00 24:24.05 · máximo z 52.4 (p=24)
- CONTROL POSITIVO latín, periodo 24 por palabra: pares 81; veces lo esperado en distancias múltiplo de p: 2:1.98 3:3.01 4:3.93 5:0.13 6:5.98 7:0.00 8:7.54 9:2.38 10:0.25 11:0.00 12:11.97 13:0.00 14:0.00 15:0.21 16:6.89 17:0.00 18:4.83 19:0.00 20:0.54 21:0.00 22:0.00 23:0.00 24:25.21 · máximo z 41.9 (p=24)
- Voynich A, eva, por símbolo: pares 4235; veces lo esperado en distancias múltiplo de p: 2:0.99 3:0.99 4:1.01 5:0.94 6:0.97 7:0.97 8:0.96 9:0.95 10:1.00 11:1.01 12:1.03 13:0.95 14:0.97 15:0.89 16:1.01 17:0.92 18:0.87 19:1.00 20:1.07 21:1.08 22:0.94 23:0.99 24:1.06 · máximo z 1.2 (p=21)
- Voynich A, glyph, por símbolo: pares 3957; veces lo esperado en distancias múltiplo de p: 2:1.02 3:1.04 4:1.02 5:0.99 6:1.04 7:0.96 8:1.02 9:1.04 10:0.97 11:1.02 12:0.99 13:1.07 14:0.95 15:1.03 16:1.06 17:1.02 18:0.99 19:0.92 20:1.04 21:1.03 22:1.07 23:0.92 24:1.05 · máximo z 1.8 (p=3)
- Voynich A, verbose, por símbolo: pares 1183; veces lo esperado en distancias múltiplo de p: 2:0.96 3:0.93 4:0.98 5:0.98 6:0.87 7:0.93 8:0.90 9:0.88 10:0.97 11:1.07 12:0.84 13:0.88 14:0.82 15:0.99 16:0.78 17:1.07 18:0.77 19:0.98 20:0.96 21:0.88 22:1.05 23:0.88 24:0.66 · máximo z 0.8 (p=11)
- Voynich A, por palabra: pares 4235; veces lo esperado en distancias múltiplo de p: 2:1.01 3:1.00 4:1.00 5:1.01 6:1.01 7:0.95 8:1.02 9:0.97 10:1.01 11:0.98 12:1.00 13:1.01 14:0.94 15:0.94 16:1.01 17:0.93 18:0.98 19:0.98 20:0.93 21:0.86 22:0.96 23:1.02 24:1.03 · máximo z 0.9 (p=2)
- Voynich B, eva, por símbolo: pares 24455; veces lo esperado en distancias múltiplo de p: 2:1.01 3:1.02 4:1.01 5:1.02 6:1.04 7:1.03 8:1.02 9:1.04 10:1.02 11:1.00 12:1.02 13:1.01 14:1.08 15:1.02 16:1.01 17:0.98 18:1.03 19:1.00 20:1.03 21:1.05 22:0.99 23:1.02 24:1.04 · máximo z 3.4 (p=14)
- Voynich B, glyph, por símbolo: pares 24412; veces lo esperado en distancias múltiplo de p: 2:1.01 3:1.01 4:1.01 5:1.01 6:1.03 7:1.00 8:1.00 9:1.03 10:1.04 11:1.02 12:1.02 13:0.98 14:0.98 15:1.03 16:0.99 17:0.98 18:1.02 19:1.01 20:1.07 21:1.02 22:1.04 23:1.03 24:1.03 · máximo z 2.8 (p=20)
- Voynich B, verbose, por símbolo: pares 19839; veces lo esperado en distancias múltiplo de p: 2:1.01 3:0.99 4:1.02 5:1.01 6:0.97 7:1.02 8:1.03 9:0.97 10:1.01 11:0.96 12:0.96 13:1.02 14:1.04 15:1.02 16:1.02 17:0.98 18:0.96 19:1.02 20:1.00 21:1.00 22:0.98 23:0.99 24:0.97 · máximo z 2.4 (p=2)
- Voynich B, por palabra: pares 24455; veces lo esperado en distancias múltiplo de p: 2:1.00 3:0.98 4:1.01 5:1.01 6:0.97 7:0.97 8:0.99 9:0.96 10:1.03 11:1.00 12:0.97 13:1.02 14:0.95 15:1.00 16:0.97 17:0.99 18:0.95 19:1.00 20:1.02 21:0.93 22:1.01 23:0.96 24:1.00 · máximo z 1.2 (p=10)

## Clave reiniciada en cada línea y periodos largos

- CONTROL POSITIVO latín, desplazamiento por posición en la línea: 26.55 veces lo esperado (z 37.3, pares 124)
- Voynich A, eva, misma posición (símbolo) en la línea: 1.07 veces lo esperado (z 0.7, pares 3246)
- Voynich A, glyph, misma posición (símbolo) en la línea: 1.12 veces lo esperado (z 1.0, pares 3033)
- Voynich A, verbose, misma posición (símbolo) en la línea: 0.91 veces lo esperado (z -0.6, pares 913)
- Voynich A, misma posición (palabra) en la línea: 1.09 veces lo esperado (z 1.0, pares 913)
- Voynich A, periodos 2-100 en palabras: máximo 1.80 (p=90); una clave de periodo p daría ~p
- Voynich B, eva, misma posición (símbolo) en la línea: 1.26 veces lo esperado (z 5.5, pares 20825)
- Voynich B, glyph, misma posición (símbolo) en la línea: 1.15 veces lo esperado (z 3.0, pares 20786)
- Voynich B, verbose, misma posición (símbolo) en la línea: 1.21 veces lo esperado (z 5.1, pares 17295)
- Voynich B, misma posición (palabra) en la línea: 1.13 veces lo esperado (z 4.9, pares 17295)
- Voynich B, periodos 2-100 en palabras: máximo 1.08 (p=52); una clave de periodo p daría ~p
