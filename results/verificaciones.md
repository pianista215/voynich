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

## #24250 (brutal · f103r · apr_todo · rev · gp · multi) — casi hallazgo, 2026-12-06
- Legibilidad 0,813 frente a 0,43 de sus controles (+0,38), pero word_z 1,4 (< 2: no pasa el filtro).
- Texto: "amosadaqueeronqueamosenqueacosaqueerosadadaqueeradaqueentamara…": "que" ×140 en una página.
- `vms verify 24250` en f103v, f104r, f105v, f106r, f111v, f112r: la legibilidad AGUANTA (0,66-0,74)
  pero word_z −0,7…0,9 y "que" ×93-117 por página.
- **Veredicto: artefacto.** Las unidades multiletra ("que", "era", "amar", "ada") forman una sopa de
  sílabas gallegoportuguesas que imita los cuadrigramas; aguanta en otras páginas porque las páginas
  Currier B comparten estadística de glifos, no porque haya lengua. Sin palabras clave por encima del azar.

## #131773 y #131777 · oc · f105r · `pum_nuevas` (2026-12-11)
- Transposición `nth:2:0` + mono (131773: glyph, legibilidad 0,236 frente a control 0,080; 131777: 0,445 frente a 0,281). word_z 2,3,
  ninguna palabra clave de ≥ 4 letras; descifrado "anlusiesilasuesllplauesantrrepeuet…".
- `vms verify` con la misma clave en f2r, f26r, f75r, f78r, f103r, f113r, f88r: legibilidad −0,54…+0,21, word_z ≤ 2,1.
- **Veredicto: descartados (sobreajuste a una página).**
