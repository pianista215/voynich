# Ley de Zipf por familia de cifrado (2026-12-05)

Reproducir: `.venv/bin/python -I scripts/analisis/zipf_familias.py` (latín ~38.000 palabras cifrado con cada familia; Voynich completo ZL3b).

| texto | pendiente Zipf | hapax % | top-10 % | tipos |
|---|---|---|---|---|
| latín en claro | -0.85 | 57 | 18 | 7698 |
| sustitución simple | -0.85 | 57 | 18 | 7698 |
| verboso (letra -> grupo fijo) | -0.86 | 57 | 18 | 7635 |
| desplazamiento por posición en la palabra | -0.85 | 57 | 18 | 7698 |
| César progresivo en el texto | -0.68 | 77 | 3 | 20943 |
| Vigenère periodo 5 | -0.70 | 69 | 10 | 13836 |
| homófonos por palabra (4 variantes) | -0.78 | 56 | 12 | 8046 |
| mono escribiendo (letras al azar + espacios) | -1.02 | 94 | 13 | 20888 |
| VOYNICH (palabras con sus espacios) | -0.93 | 71 | 12 | 8544 |

## Conclusiones

1. **Zipf es barato**: un "mono escribiendo" (letras al azar con las frecuencias del Voynich y
   espacios al azar) también da una pendiente de Zipf (−1,02). Cumplir Zipf NO demuestra que
   haya lengua; un texto generado (autocopia) o una lengua inventada usada para escribir
   contenido real también lo cumplirían.
2. Lo que sí distingue es el resto del perfil: el mono produce casi todo palabras únicas
   (94 % hapax); el Voynich (71 %) está mucho más cerca de una lengua (57 %) y tiene un
   vocabulario de tamaño parecido (8.544 tipos frente a 7.698 en el mismo número de palabras).
3. **Zipf sí discrimina familias de cifrado**: los que conservan la identidad de cada palabra
   (sustitución simple, verboso, desplazamiento por posición dentro de la palabra) mantienen
   Zipf EXACTO; los que cambian la misma palabra en cada aparición (César progresivo en el
   texto, Vigenère) lo rompen (pendiente −0,68/−0,70, top-10 del 18 % al 3-10 %, vocabulario
   ×2-3). Segundo argumento independiente (además de la entropía, `results/entropia.md`)
   contra el César progresivo y los polialfabéticos, y a favor de sistemas que conservan la
   palabra.
4. El exceso de hapax del Voynich (71 % frente a 57 %) encaja con variantes de una misma
   palabra (ver `results/autocopia.md`): grafías alternativas de un verboso o autocopia.
