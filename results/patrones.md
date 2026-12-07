# Ataque por patrón de repeticiones (palabras más largas)

Esquema `glyph`, 12 palabras de ≥ 13 glifos. Coincidencias = tramos del texto continuo de la lengua (sin espacios, pueden cruzar palabras) con el MISMO patrón de repeticiones (sustitución biyectiva). `barajado` = misma palabra con sus glifos desordenados (control).

| palabra | glifos | la | la_rit | osp_med | osp_xv | ca | gp | gl_pt_xv | it | fr | enm | gmh |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `syoraiinykeeoloctheody` | 20 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `ytyokeeodysyolcheey` | 18 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `dteodoiinsaroqoches` | 18 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `okeedydchschysotchdy` | 17 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `yteychkeeodypchedpy` | 17 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `daiinotaldordaim` | 16 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `shdydchdchschsyotchdy` | 16 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `chdyolchyykchyykedy` | 16 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `otydaiinotaldair` | 16 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `zepchydcaopchordy` | 15 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `qokysaiinodaiin` | 15 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| `qodarchctaikhyor` | 15 | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 1 (0) | 1 (0) | 0 (0) | 0 (0) | 2 (0) | 0 (1) |

Entre paréntesis, el control barajado. Corpus: 0,3-2 M letras por lengua.

## Coherencia conjunta (glifos comunes → misma letra)

- **la**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **la_rit**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **osp_med**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **osp_xv**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **ca**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **gp**: palabras con coincidencia 1/12; máximo coherente a la vez: **1** · `qodarchctaikhyor`→"cegodarpoisqued"
- **gl_pt_xv**: palabras con coincidencia 1/12; máximo coherente a la vez: **1** · `qodarchctaikhyor`→"yshuprebulodasp"
- **it**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **fr**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —
- **enm**: palabras con coincidencia 1/12; máximo coherente a la vez: **1** · `qodarchctaikhyor`→"heblisfulmaydei"
- **gmh**: palabras con coincidencia 0/12; máximo coherente a la vez: **0** · —

## Palabras de 9-11 glifos (150 más frecuentes): coincidencias reales vs barajadas

| lengua | coincidencias reales | barajadas (media) | cociente | palabras con ≥ 1 coincidencia |
|---|---|---|---|---|
| la | 121372 | 182782 | **0.66** | 139/150 |
| la_rit | 18842 | 26734 | **0.70** | 123/150 |
| osp_med | 84946 | 133885 | **0.63** | 137/150 |
| osp_xv | 72452 | 115144 | **0.63** | 138/150 |
| ca | 71684 | 105595 | **0.68** | 135/150 |
| gp | 69663 | 93470 | **0.75** | 136/150 |
| gl_pt_xv | 97982 | 119819 | **0.82** | 134/150 |
| it | 172602 | 226811 | **0.76** | 143/150 |
| fr | 331661 | 472723 | **0.70** | 144/150 |
| enm | 187613 | 246097 | **0.76** | 142/150 |
| gmh | 63191 | 94982 | **0.67** | 133/150 |
