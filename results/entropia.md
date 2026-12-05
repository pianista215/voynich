# Perfil de entropía: qué familias de cifrado son compatibles con el Voynich (2026-12-05)

Reproducir: `.venv/bin/python -I scripts/analisis/entropia_familias.py` (latín real cifrado
con cada familia, 60.000 letras; Voynich completo, ZL3b).
h1 = entropía de un símbolo; h2 = entropía condicionada al anterior; **h1-h2 = cuánto
"predice" un símbolo al siguiente** (es invariante a cualquier sustitución).

| texto | h1 | h2 | h1-h2 | símbolos |
|---|---|---|---|---|
| latín en claro | 3.93 | 3.48 | 0.45 | 23 |
| sustitución simple (César, mono...) | 3.93 | 3.48 | 0.45 | 23 |
| transposición columnar (clave de 7) | 3.93 | 3.92 | 0.01 | 23 |
| Vigenère periodo 5 | 4.49 | 4.23 | 0.27 | 24 |
| César progresivo (K=1) | 4.58 | 4.53 | 0.06 | 24 |
| autoclave (letra anterior) | 4.50 | 4.29 | 0.21 | 24 |
| Polybius 5x5 (letra -> 2 símbolos) | 3.13 | 1.93 | 1.20 | 10 |
| verboso (letra -> grupo fijo de 1-3 glifos) | 3.88 | 2.25 | 1.63 | 20 |
| **VOYNICH (EVA, letra a letra)** | 3.86 | 2.36 | **1.50** | 25 |
| VOYNICH (glifos reales: ch, sh, cth...) | 3.88 | 2.54 | 1.34 | 31 |

Con nuestras agrupaciones de glifos el Voynich nunca llega al perfil de una lengua (0,45):

| tokenización | h1 | h2 | h1-h2 | símbolos |
|---|---|---|---|---|
| eva | 3.86 | 2.36 | 1.50 | 25 |
| glyph | 3.88 | 2.54 | 1.34 | 31 |
| glyph_i | 3.98 | 2.75 | 1.22 | 37 |
| verbose | 4.42 | 3.40 | 1.02 | 43 |

## Conclusiones

1. Los cifrados de "todo o nada" sencillos (transposición, Vigenère/Alberti, César progresivo,
   autoclave) **aplanan** el texto (h1-h2 → 0-0,3). El Voynich es lo contrario: **más
   predecible que cualquier lengua** (1,50). Quedan prácticamente descartados como capa
   única, también el César progresivo en el texto o por palabra.
2. El perfil del Voynich coincide casi exactamente con un **cifrado verboso** (cada letra ->
   grupo fijo de 1-3 glifos: 3,88 / 2,25 / 1,63) o tipo Polybius.
3. Ninguna de nuestras agrupaciones alcanza el perfil de lengua: si es verboso, **aún no
   tenemos la agrupación correcta**, y con la agrupación equivocada la sustitución no tiene
   "pistas" (es justo un caso de "todo o nada"). Siguiente ataque: inferir la agrupación con
   una medida invariante a la sustitución (cuando la agrupación es la buena, el perfil salta
   al de una lengua) y solo entonces resolver la sustitución.
