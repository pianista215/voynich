# ¿Las etiquetas aparecen en el texto de su propia página? (2026-12-05)

Reproducir: `.venv/bin/python -I scripts/analisis/etiquetas.py`. Etiquetas = líneas de tipo L en ZL3b (palabras de ≥4 glifos); texto = párrafos, círculos y radios de la página; comparación con 10 páginas de la misma sección y Currier, recortadas a la misma longitud de texto.

| sección | etiquetas (≥4 glifos) | en el texto de SU página | en otras páginas (misma sección y longitud) | razón | variante a 1 glifo: propia / otras |
|---|---|---|---|---|---|
| zodiaco | 314 | 8.9 % | 6.9 % | 1.3× | 23.2 % / 24.2 % |
| farmacéutica | 232 | 6.0 % | 5.0 % | 1.2× | 18.5 % / 16.1 % |
| cosmológica | 177 | 19.8 % | 10.5 % | 1.9× | 30.5 % / 25.6 % |
| astronomía | 128 | 2.3 % | 2.7 % | 0.9× | 21.9 % / 14.1 % |
| biológica | 107 | 17.8 % | 17.4 % | 1.0× | 32.7 % / 33.1 % |
| solo texto | 19 | 15.8 % | 14.5 % | 1.1× | 63.2 % / 42.1 % |
| herbario | 4 | 0.0 % | 0.0 % | 0.0× | 0.0 % / 5.0 % |
| **total** | 981 | 10.4 % | 7.8 % | 1.3× | 25.0 % / 22.5 % |

## Conclusiones

- Relación **débil**: el 10,4 % de las etiquetas aparecen en el texto de su página frente al
  7,8 % esperado (1,3×; ~102 frente a ~77 de 981, z ≈ 2,9). El efecto lo lleva sobre todo la
  sección cosmológica (1,9×); biológica, zodiaco y farmacéutica apenas se separan (1,0-1,3×).
- Las variantes a un glifo no muestran preferencia por la propia página (25 % frente a 22,5 %).
- En un texto que describiera lo dibujado (p.ej. un herbario real) se esperaría una relación
  mucho más fuerte; el herbario casi no tiene etiquetas (4).
- Lectura: no hay una prueba de contenido descriptivo; la ligera asociación es compatible con
  algo de vocabulario temático o con copia local. Apoya poco la idea de que el texto "explique"
  las figuras, lo que encaja con la intuición del usuario de que lo dibujado puede no ser el tema
  (p.ej. un conjuro).
