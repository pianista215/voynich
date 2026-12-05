# ¿Autocopia o lengua? (líneas de ~7 palabras, páginas de ~24 líneas)

k = desplazamiento de línea (k=-1 la línea anterior). Valores en % de palabras (≥3 símbolos).

## Variante a UN símbolo de distancia (no idéntica) en la línea i+k

| texto | k=-3 | k=-2 | k=-1 | k=+1 | k=+2 | k=+3 | lejos | cerca/lejos |
|---|---|---|---|---|---|---|---|---|
| Voynich Currier A    | 10.8 | 12.3 | 13.7 | 13.4 | 12.1 | 10.6 |  7.3 | 1.86 |
| Voynich Currier B    | 17.3 | 16.7 | 18.1 | 17.8 | 16.3 | 16.9 | 11.3 | 1.59 |
| la                   |  2.4 |  2.5 |  2.4 |  2.3 |  2.5 |  2.4 |  1.8 | 1.28 |
| osp_med              |  3.8 |  3.8 |  4.0 |  4.0 |  3.6 |  3.8 |  3.1 | 1.28 |
| osp_xv               |  1.9 |  1.8 |  2.2 |  2.2 |  1.8 |  1.9 |  1.7 | 1.30 |
| ca                   |  4.6 |  4.6 |  4.5 |  4.7 |  4.7 |  4.5 |  4.3 | 1.07 |
| gp                   |  3.6 |  4.2 |  4.3 |  4.1 |  3.9 |  3.5 |  3.1 | 1.37 |
| gl_pt_xv             |  3.1 |  3.1 |  3.1 |  3.1 |  3.2 |  3.2 |  3.0 | 1.03 |
| it                   |  2.3 |  2.9 |  2.4 |  2.3 |  2.9 |  2.3 |  2.0 | 1.18 |
| enm                  |  4.1 |  4.4 |  4.9 |  5.0 |  4.6 |  4.0 |  3.8 | 1.31 |
| gmh                  |  6.8 |  6.5 |  8.4 |  8.4 |  6.3 |  6.8 |  6.6 | 1.28 |

## Palabra IDÉNTICA en la línea i+k

| texto | k=-3 | k=-2 | k=-1 | k=+1 | k=+2 | k=+3 | lejos | cerca/lejos |
|---|---|---|---|---|---|---|---|---|
| Voynich Currier A    |  3.7 |  4.3 |  5.0 |  4.7 |  4.4 |  3.4 |  2.4 | 2.01 |
| Voynich Currier B    |  5.4 |  5.9 |  6.0 |  5.9 |  5.8 |  5.2 |  2.7 | 2.23 |
| la                   |  3.1 |  2.9 |  2.5 |  2.5 |  2.9 |  3.1 |  1.0 | 2.47 |
| osp_med              |  7.3 |  7.5 |  7.4 |  7.4 |  7.5 |  7.2 |  4.4 | 1.67 |
| osp_xv               |  4.6 |  4.9 |  5.3 |  5.3 |  5.0 |  4.6 |  3.4 | 1.53 |
| ca                   |  4.3 |  4.1 |  3.7 |  3.7 |  4.1 |  4.3 |  2.4 | 1.56 |
| gp                   |  4.6 |  4.2 |  4.0 |  4.0 |  4.2 |  4.6 |  3.6 | 1.12 |
| gl_pt_xv             |  2.5 |  2.5 |  2.1 |  2.1 |  2.5 |  2.5 |  1.6 | 1.33 |
| it                   |  3.6 |  3.2 |  3.2 |  3.2 |  3.2 |  3.6 |  2.5 | 1.25 |
| enm                  |  6.7 |  7.2 |  7.6 |  7.6 |  7.1 |  6.8 |  4.3 | 1.75 |
| gmh                  |  5.8 |  5.6 |  5.8 |  5.7 |  5.6 |  5.9 |  4.2 | 1.35 |

**Cómo leerlo:** en una lengua, `cerca/lejos` es bajo (perfil casi plano). La autocopia predice `cerca/lejos` claramente mayor en las variantes a un símbolo. (No se mide la dirección anterior→siguiente: esta estadística es simétrica por construcción.)

## Interpretación (2026-12-05)

- **Variantes a un glifo**: el 11-18 % de las palabras del Voynich tienen una variante a un
  solo símbolo en una línea vecina, frente al 2-8 % en las lenguas reales (3-6×). Parte se
  debe a que su vocabulario es "denso" (alfabeto pequeño, palabras formulaicas: incluso en
  páginas lejanas hay un 7-11 %), pero la **concentración en la misma página** (cerca/lejos
  1,6-1,9) supera a todas las lenguas (1,03-1,37).
- **Repeticiones exactas**: comportamiento dentro del rango de las lenguas (latín 2,47).
- **Lectura**: compatible con la autocopia de Timm & Schinner (copiar y modificar palabras
  de la misma página), pero también con un vocabulario propio de cada página (p.ej. el
  nombre de la planta y sus variantes). La dirección de la copia (de lo anterior a lo
  siguiente) no se puede medir con esta estadística, que es simétrica.
