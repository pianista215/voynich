# Registro de verificaciones

Cada hallazgo que supera a su control se somete al escalado: la MISMA clave, sin
re-optimizar, sobre páginas de otras secciones (`scripts/vms verify <job>`).

## #1242 — explore · f105r · verbose · rev · galaicoportugués (gp) · homo — DESCARTADO

- Disparó por palabras: word_z = 4,58 ("deus" ×2, "auia", "quen") frente a −0,59 del control.
  La legibilidad era idéntica a la del control (0,752 vs 0,751) y el texto no se lee
  ("arentendeseiaanendenoseaquenaensena...").
- Verificación en f2r, f26r, f75r, f78r, f103r, f113r, f88r: legibilidad 0,47-0,68 (cae) y
  word_z ≤ 3,1; textos tipo "oserosero...". → sobreajuste a la página.
- Contexto estadístico (explore completo): word_z real media −0,67 sd 1,75 (n=1296);
  control media −0,67 sd 1,80 (n=432). 3 reales con z ≥ 4 frente a 0 controles es lo
  esperable por tener 3× más muestras. Sin señal.

## Conclusión de la campaña `explore` (1728 trabajos, 2026-12-03)

Sustitución mono/homofónica/con nulos × 4 tokenizaciones × 3 direcciones × 9 lenguas ×
4 páginas: **ninguna configuración se lee mejor que un texto sintético con la misma
estructura local del Voynich.** Coherente con la literatura (entropía demasiado baja para
una sustitución simple de una lengua europea).
