# ¿Un texto de fórmulas (conjuro) reproduce las rarezas del Voynich? (2026-12-05)

Reproducir: `.venv/bin/python -I scripts/analisis/conjuro.py`. Corpus ritual: letanías, exorcismos y bendiciones latinas de Wikisource (`data/raw/corpus/la_rit/`, 142 kB).

| texto | palabras | misma palabra seguida % | variante a 1 letra seguida % | hapax % | h1-h2 letras | variante a 1 en línea vecina % | cerca/lejos |
|---|---|---|---|---|---|---|---|
| latín en prosa (Vulgata/Kempis) | 20000 | 0.19 | 0.6 | 58 | 0.47 | 3.6 | 1.25 |
| latín RITUAL (letanías, exorcismos, bendiciones) | 20000 | 1.95 | 0.6 | 61 | 0.46 | 1.5 | 1.21 |
| VOYNICH (primeras palabras) | 20000 | 0.85 | 4.0 | 72 | 1.46 | 14.3 | 1.83 |
| VOYNICH (todo) | 38219 | 0.78 | 3.6 | 71 | 1.50 | 13.7 | 1.72 |

## Conclusiones

- **La repetición SÍ la explica un texto de fórmulas**: el latín ritual repite palabras seguidas
  incluso más que el Voynich (1,95 % frente a 0,78 %; la prosa 0,19 %).
- **Las variantes casi iguales y el exceso de predictibilidad, NO**: el ritual en escritura
  normal se comporta como la prosa (variante seguida 0,6 % frente a 3,6 %; h1-h2 0,46 frente a
  1,50). Esas rarezas vienen de CÓMO está escrito, no del tipo de contenido.
- Síntesis que encaja con todo lo medido: **texto de fórmulas escrito con un sistema verboso
  con variantes** (una misma letra con grupos de glifos alternativos → variantes casi iguales y
  baja entropía; las fórmulas → repetición).
- Consecuencia: se añade `la_rit` (modelo entrenado con latín ritual) como lengua candidata.
