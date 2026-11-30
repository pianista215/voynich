# CLAUDE.md — Proyecto Voynich

Guía persistente del proyecto. **Léela entera antes de tocar nada**: aquí está el plan,
las decisiones tomadas (y por qué) y el estado de cada fase. Actualiza la tabla de estado
al terminar cada paso.

## Objetivo

Intentar descifrar el Manuscrito Voynich (MS 408, Beinecke) con una búsqueda local,
reanudable y acelerada por GPU (RTX 3080 Ti, 12 GB), probando **lenguas candidatas de
1400-1500** y **algoritmos de cifrado conocidos en esa época** sobre unas pocas páginas
"sosas", ignorando los espacios del manuscrito.

## Hipótesis y decisiones del usuario (no re-litigar)

1. **Transcripción**: ZL (Zandbergen-Landini) v3b en IVTFF/EVA de voynich.nu
   (`data/raw/voynich/ZL3b-n.txt`). Takahashi (`IT2a-n.txt`) como respaldo.
2. **Espacios ignorados**: cada página se procesa como una cadena continua. El usuario
   sospecha que algunos glifos representan espacios; por eso los modelos de lengua también
   se entrenan **sin espacios** y el modo `homonull` permite mapear glifos a "nulo"
   (equivale a separador de palabra o a nulo, porque los espacios no puntúan).
3. **Texto invertido**: se prueba la página en orden normal (`fwd`), invertida entera
   (`rev`) y con cada palabra invertida (`wordrev`). Las palabras clave se buscan también
   invertidas.
4. **Páginas de exploración "sosas", centrales**: NO f1r, NO f116v (todo el mundo las ha
   probado), ni herbario, ni astronomía/zodiaco, ni f57v/f49v. Elegidas: **f58r, f58v**
   (Currier A) y **f105r, f111r** (recetas, Currier B). Ver `config/pages.yaml`.
5. **Escalado**: si algo sale en las sosas, se aplica **la misma clave sin re-optimizar**
   a páginas grandes de otras secciones (`vms verify <job>`). Si la legibilidad aguanta →
   candidato serio; si cae → sobreajuste.
6. **Lenguas** (9 modelos): latín medieval (`la`), castellano antiguo s. XIII-XIV
   (`osp_med`), español s. XV (`osp_xv`), catalán antiguo (`ca`), galaicoportugués
   (`gp`), gallego/portugués s. XV (`gl_pt_xv`), italiano antiguo (`it`), inglés medio
   (`enm`; "inglés antiguo" en 1400-1500 es inglés medio), alemán medio/temprano nuevo
   alto alemán (`gmh`). 20-30 palabras clave por lengua en `config/languages.yaml`.
7. **Venvs**: el `.venv` (2,9 GB) está en el repo porque el disco del home tiene espacio
   (64 GB libres). Si falta espacio, moverlo a `/media/pianista/Disco Viejo/ai`
   (NTFS + espacio en la ruta: usar symlink).
8. **Tests**: nunca los ejecuta Claude; se da el comando al usuario.

## Advertencias realistas

- El Voynich tiene entropía condicional de 2º orden muy baja (h2 ≈ 2,2-2,4 bits) frente a
  ~3 bits del latín/italiano. La sustitución monoalfabética simple está prácticamente
  descartada por la literatura; un polialfabético (Alberti) *subiría* la entropía. Lo que
  mejor encaja son cifrados **verbosos** (una letra = varios glifos) → por eso la
  **tokenización** es un eje de búsqueda (`voynich/tokenize.py`: `eva`, `glyph`,
  `glyph_i`, `verbose`).
- Con homófonos y nulos, el optimizador puede "inventar" lengua en cualquier texto. Por
  eso **cada configuración tiene un control**: la misma página con los tokens barajados
  (`control=shuffle`). Solo cuenta lo que supera claramente a su control.
- Palabras de 1-2 letras aparecen por azar en texto continuo; `word_z` solo usa >= 3 y
  `long_hits` cuenta las de >= 4.

## Arquitectura

```
config/languages.yaml   lenguas, fuentes de corpus, palabras clave
config/pages.yaml       páginas de exploración y de verificación
config/search.yaml      parámetros del motor, umbrales de hallazgo, campañas
voynich/ivtff.py        parser IVTFF/EVA (alternativas [a:b] -> primera, @NNN; -> ?)
voynich/tokenize.py     esquemas de tokenización + direcciones (fwd/rev/wordrev)
voynich/langmodel.py    normalización medieval (24 letras, i=j, u=v) + cuadrigramas
voynich/scoring.py      índice de legibilidad y palabras clave
voynich/ciphers/        referencia CPU: sustitución generalizada, transposiciones
voynich/gpu/kernels.cu  kernel CUDA: 1 hilo = 1 cadena de recocido simulado
voynich/gpu/engine.py   lotes GPU (CuPy RawModule), checkpoints atómicos
voynich/search.py       cola de trabajos SQLite, ejecución, hallazgos, verificación
voynich/selftest.py     control positivo (cifra texto conocido y lo recupera)
voynich/cli.py          CLI (`scripts/vms`)
data/raw/               descargas (no versionado)
data/lang/<id>/         model.npz (cuadrigramas), corpus.txt, top_words.txt, stats.json
state/                  search.db + ckpt/batch.npz (no versionado)
results/                hallazgos exportados (versionado)
```

### Modelo de cifrado (un kernel cubre casi todo)

`clave[token] -> letra (0..23) o NULO (24)`, y con `period > 1`:
`letra = (clave[token] + shift[i % period]) mod 24`.

| modo / parámetro | cubre |
|---|---|
| `mono` (biyectivo, swaps) | monoalfabético, César, Atbash (subcasos) |
| `homo` (reasignación + swaps) | homofónico (nomencladores italianos s. XV) |
| `homonull` | homofónico + hasta 3 tipos de glifo nulos/separadores (≤25 % del texto) |
| `period` 2..7 | polialfabético periódico: disco de Alberti (1467), Vigenère/Trithemius con alfabeto mezclado |
| `transp` | transposición previa: `rail:K`, `col:W` (columnar clave identidad), `brev:B` (inversión por bloques) |
| tokenización `verbose` | cifrado verboso (grupos `qo`, `aiin`, `dy`, `ch`... = 1 letra) |

Pendiente (fases futuras): abreviaturas latinas, nomencladores con palabras-código,
transposición columnar con clave no trivial, anagramas por palabra.

### Puntuación

- `legibility = (media_log10_cuadrigramas - suelo) / (techo - suelo)`: suelo = letras de la
  lengua barajadas, techo = texto real no visto (10 % final del corpus). 0 ≈ galimatías,
  1 ≈ texto real. Comparable entre lenguas.
- **Cuadrigramas con probabilidad CONJUNTA y suelo bajo para no vistos.** No usar
  condicional add-k: un contexto no visto recibe 1/24 y el optimizador fabrica galimatías
  de letras raras (bug real detectado por el control positivo el 2026-11-30).
- Hallazgo (`config/search.yaml: findings`): legibilidad ≥ control + 0,15, o ≥ 0,85, o
  (word_z ≥ 4 y ≥ 3 palabras clave de ≥ 4 letras).

### Reanudación

- Cola en `state/search.db` (`jobs`: pending/running/done). Semillas deterministas por
  hash de la configuración.
- El lote en curso se guarda en `state/ckpt/batch.npz` cada 60 s y al pulsar Ctrl+C
  (escritura atómica tmp + rename). Al relanzar `vms search`, si hay trabajos `running` y
  checkpoint, se retoma exactamente; si no hay checkpoint vuelven a `pending`.
- Cada lanzamiento de kernel dura ~0,5 s (parada casi inmediata).

## Comandos

```bash
scripts/vms fetch [--lang la ca ...]   # transcripción + corpus (idempotente)
scripts/vms build-lang [--lang ...]    # n-gramas, techo/suelo, validación de palabras clave
scripts/vms stats [--folio f58r --show]
scripts/vms selftest --lang la --mode homo --nsym 30     # control positivo GPU
scripts/vms plan explore               # encola campaña (explore | alberti | transp)
scripts/vms search [--campaign explore]  # ejecuta/retoma; Ctrl+C guarda y sale
scripts/vms status
scripts/vms report --top 20 --text [--by legibility|delta]
scripts/vms findings
scripts/vms verify <job_id> [--folio f2r f75r]
```

Tests (los ejecuta el usuario): `.venv/bin/pytest -q tests/`

## Fases y estado

| # | Fase | Estado |
|---|---|---|
| 0 | Esqueleto, venv (CuPy cuda12x + ctk), CLAUDE.md | ✅ |
| 1 | Transcripción ZL3b descargada y parseada (227 págs, 194.645 glifos, h2=2,37) | ✅ |
| 2 | Páginas de exploración elegidas y verificadas (1805-3281 glifos) | ✅ |
| 3 | Corpus y modelos de las 9 lenguas | ver `vms build-lang` |
| 4 | Índice de legibilidad + palabras clave (normal e invertidas) | ✅ |
| 5 | Algoritmos: mono, homo, nulos, Alberti/Vigenère, transposiciones | ✅ (kernel + CPU ref) |
| 6 | Motor GPU reanudable (SQLite + checkpoints) | ✅ |
| 7 | Controles positivos OK: mono 100 %, homo30 99,7 %, homo40 98 %, Alberti p2/p3 100 % | ✅ |
| 8 | Campaña `explore` | pendiente |
| 9 | Campañas `alberti`, `transp` | pendiente |
| 10 | Verificación de hallazgos en páginas grandes | pendiente |

## Notas de corpus

- Gutenberg (gutenberg.org) devuelve 503 a clientes automáticos: usar el mirror
  `http://mirrors.xmission.com/gutenberg` (ya configurado en `fetch.py`).
- La Celestina (Gutenberg 1619) conserva la ortografía antigua ("vn", "fuesse", "diuision").
- Alemán: Bibliotheca Augustana se mudó a `www.tha.de/~harsch/germanica/`.
- YAML: `no` sin comillas se lee como `False`; las palabras clave `"no"` van entre comillas.
