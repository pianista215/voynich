# CLAUDE.md — Proyecto Voynich

Guía persistente del proyecto. **Léela entera antes de tocar nada**: aquí está el plan,
las decisiones tomadas (y por qué) y el estado de cada fase. Actualiza la tabla de estado
al terminar cada paso.

**Conversaciones de diseño: `docs/CONVERSACIONES.md`** (hipótesis del usuario, respuestas y
decisiones). **Bitácora: `docs/BITACORA.md`** — cada experimento con su pregunta, método, comando,
resultado, conclusión y commit, más las trampas conocidas y lo descartado. **Todo
experimento nuevo se registra allí** (petición del usuario: no volver sobre nuestros pasos y
poder replicar). Tras cada campaña: `scripts/vms refind && scripts/vms export` (CSV por
campaña en `results/campanas/` y `results/manifest_datos.json` con sha256 de los datos).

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
   Añadido 2026-12-05: **latín ritual** (`la_rit`: letanías, exorcismos, bendiciones) por la
   hipótesis del "conjuro" del usuario (E25). Añadido 2026-12-06: **francés medio** (`fr`: Le Ménagier
   de Paris h. 1393 —recetas y remedios—, Froissart, Chevalier de La Tour Landry; 2,0 M letras; los
   apóstrofes se tratan como separador, `l'ame` → `lame` en el texto continuo) (E37). Añadidos 2026-12-07:
   **occitano** (`oc`: trovadores + Libre de Memorias 1389-1390, Wikisource multilingüe `lang: mul`; 198 k letras)
   y **neerlandés medio** (`dum`: Der Naturen Bloeme de Maerlant —historia natural—, Reynaerde, Elegast; 521 k
   letras) (E45).
   Añadidas 2026-12-25 (E97, zona de Flandes): **neerlandés del s. XV** (`nl_xv`), **bajo alemán medio** de la Hansa (`gml`, con recetarios
   médicos) y **picardo** (`pcd`). Corpus de OCR de archive.org limpiado por `scripts/corpus_flandes.py` (el bruto en `data/raw/ia/`). Campañas gemelas
   `<c>_flandes`. OJO: el control positivo `multi` solo funciona en latín (96 %); en dum/fr/gmh/nl_xv/gml/pcd ~13-20 %: ahí `multi` sin señal NO descarta.
   Añadido 2026-12-28 (E115): **checo antiguo** (`cs_old`: Dalimil, Alexandreida, Hradec, Štítný, Hus, Chelčický; 402 k letras; grafía de DÍGRAFOS de h. 1400,
   č→cz ř→rz š→ss ž→z v→w, `scripts/corpus_checo.py`). Campañas gemelas `<c>_checo` (16, incluidas las desaparcadas). `multi` también falla (8-26 %).
   Añadidos 2026-12-28 (E116): **alemán del sur del s. XV** (`fnhd`: Narrenschiff 1499, Wittenwiler, Teufels Netz, Buch der Natur, Wolkenstein; 1,03 M letras) y
   **véneto antiguo** (`vec`: recetario s. XIV, Trattati, Lio Mazor, Giustinian; 277 k), `scripts/corpus_sur.py` (2º filtro antiguo/moderno). Gemelas `<c>_sur`.
7. **Venvs**: el `.venv` (2,9 GB) está en el repo porque el disco del home tiene espacio
   (64 GB libres). Si falta espacio, moverlo a `/media/pianista/Disco Viejo/ai`
   (NTFS + espacio en la ruta: usar symlink).
8. **Tests**: nunca los ejecuta Claude; se da el comando al usuario.
9. **GPU conservadora** (la 3080 Ti tiene ~5 años): `config/search.yaml: gpu_safety`
   con ciclo de trabajo 60 %, pausa a 72 °C y reanudación a 62 °C, y tope blando de 250 W
   (`voynich/gpu/safety.py`, vía NVML, sin sudo). Tope duro opcional (lo pone el usuario):
   `sudo nvidia-smi -pl 250` (se pierde al reiniciar). No subir estos valores sin preguntar.
   Si NVML no puede leer la temperatura (p.ej. "Driver/library version mismatch" tras
   actualizar el driver sin reiniciar), el guardián baja solo a `blind_duty_cycle: 0.5`.
   (Ocurrió el 2026-12-03: el usuario debe reiniciar el equipo para recuperar la lectura.)
10. **Variantes pedidas el 2026-12-03**: (a) letras cambiadas de orden → puntuador de
   anagramas por palabra; (b) un glifo = varias letras según las posibilidades de cada
   lengua → unidades multiletra; (c) **backtracking/poda en vez de fuerza bruta** → árbol
   con poda (beam search) + recocido; (d) César y derivados → galería para revisar a ojo
   (`vms eyeball`), porque su espacio de claves es diminuto.

11. **El Voynich TIENE contenido** (decisión del usuario 2026-12-09): la hipótesis del sinsentido / texto generado queda
   DESECHADA; no proponerla ni gastar cálculo en ella.
13. **Campañas aparcadas** (aprobado 2026-12-10): `alberti`, `posicional_progresivo(_nuevas)`, `anillos_brutal` (Kasiski, E63) y `comun`
   (cubierta por E56/E60): `jobs.status='aparcado'`. No replanificar ni relanzar sin preguntar; se recuperan con `UPDATE ... 'pending'`.
   **2026-12-27 (usuario: "Recupera todas las campañas que se puedan ejecutar y no hayamos lanzado sobre la gpu")**: desaparcadas `alberti`, `comun`,
   `posicional_progresivo(_nuevas)` (13.724 trabajos) + gemelas nuevas `alberti_flandes`, `comun_flandes`, `posicional_progresivo_flandes` (3.564), en el relevo
   como `gpu|desaparcadas_gpu` detrás de Flandes (~130 h de GPU). `anillos_brutal` (solo CPU) SIGUE aparcada. Copia previa: `state/backups/search_antes_desaparcar_20261227.db`.
15. **Revisar SIEMPRE antes de lanzar** (usuario 2026-12-20, E79): recuento independiente de la puntuación, control positivo con varias semillas
   y el largo real, y mirar los primeros resultados. Lo que su control no recupera NO se cuenta como descartado.
14. **NUNCA asumir que el manuscrito está bien ordenado** (usuario 2026-12-12): hay bifolios cambiados. Las pruebas de
   continuidad o secuencia entre párrafos/páginas deben ser independientes del orden (todas las parejas) o limitarse a lo seguro
   (líneas y párrafos dentro de la misma página).
16. **La letra alta inicial de párrafo (p/t/k/f, "mayúscula") puede no significar nada** (usuario 2026-12-20; E71b, E87): todo experimento nuevo se hace
   CON y SIN ella, y se informa de las dos versiones. Para quitarla: `quita` en `formulas.py`/`arranques.py`; `VMS_LIMPIO=1` la quita junto con otras manías del escriba.
17. **La transcripción de glifos PUEDE TENER ERRORES** (usuario 2026-12-23): "podemos estar leyendo homlre en lugar de hombre y desecharlo".
   No fiarse de ningún glifo concreto: los transcriptores pueden confundir glifos parecidos (a/o, e/c, r/s, ch/ee, k/t, el número de `i` en
   `aiin`/`aiiin`, espacios y medios espacios). Todo encaje estructural o por diccionario debe TOLERAR al menos un glifo mal leído (K ≥ 1) y,
   donde se pueda, usar las lecturas alternativas de ZL (`[a:b]`) y la transcripción de Takahashi (IT2a) como variantes. Un encaje que falla
   por un solo glifo NO cuenta como descartado; informar también del resultado tolerante.
   **También la SEGMENTACIÓN** (usuario 2026-12-30): lo que tomamos por un glifo pueden ser dos y dos pueden ser uno → ser "permisivos": los alineamientos
   admiten 1 glifo → 2 letras y 2 glifos → 1 letra (`VMS_PERMISIVO=1` en `scripts/analisis/rotulos.py`, E128f), con control positivo con ligaduras y glifos partidos.
12. **Tres ataques nuevos a la cola** (usuario 2026-12-09): (a) cada palabra = 1-2 letras, clave única para todo el
   manuscrito (E54, `voynich/pareja.py`); (b) grupo final = terminación abreviada (E51); (c) primera palabra de cada
   página de herbario = nombre de planta. Cada uno con su control positivo antes de gastar horas.

## Advertencias realistas

- El Voynich tiene entropía condicional de 2º orden muy baja (h2 ≈ 2,2-2,4 bits) frente a
  ~3 bits del latín/italiano. La sustitución monoalfabética simple está prácticamente
  descartada por la literatura; un polialfabético (Alberti) *subiría* la entropía. Lo que
  mejor encaja son cifrados **verbosos** (una letra = varios glifos) → por eso la
  **tokenización** es un eje de búsqueda (`voynich/tokenize.py`: `eva`, `glyph`,
  `glyph_i`, `verbose`).
- Con homófonos y nulos, el optimizador puede "inventar" lengua en cualquier texto. Por
  eso **cada configuración tiene un control `markov1`**: texto sintético con las mismas
  transiciones glifo→glifo que la página. Solo cuenta lo que supera claramente a su
  control. (Barajar sin más NO sirve: el Voynich siempre gana +0,5 por su estructura local.)
- **Nunca usar umbrales absolutos**: el homofónico alcanza legibilidad ~1 incluso en texto
  sintético.
- El Voynich **repite palabras enteras**; contar apariciones de palabras clave da falsos
  positivos ("ella" ×27). `word_z` cuenta palabras clave DISTINTAS presentes frente a las
  esperadas por azar (solo >= 3 letras); `long_hits` = distintas de >= 4 letras.
- Sin penalización KL el homofónico colapsa a 3-4 letras ("etisitis...") para inflar
  cuadrigramas. `engine.kl_weight: 2.0` lo evita sin perjudicar soluciones reales.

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
results/hallazgos/      ARCHIVO PERMANENTE: un .md por hallazgo (configuración, clave legible,
                        transcripción EVA, texto descifrado, controles, verificación, JSON para
                        recuperarlo sin la DB) + INDEX.md. Nunca se borra: los que caen se marcan
                        "retirado"; `vms verdict <id> descartado "nota"` anota el veredicto manual
results/*.html          páginas para consultar en el navegador: palabras_repetidas.html (30 más frecuentes y seguidas) y
                        combinaciones_repetidas.html (2, 3 y 4 palabras). Las genera scripts/analisis/{repetidas,frases}.py
results/verificaciones.md  análisis manual de cada hallazgo
results/eyeball/        galerías César y derivados; results/espacios_*.md prueba glifo-espacio
results/campanas/       CSV por campaña (configuración, métricas, clave, inicio del descifrado)
results/manifest_datos.json  sha256 de transcripción/corpus/modelos, commit, versiones, GPU
docs/BITACORA.md        bitácora de experimentos (leer antes de proponer algo "nuevo")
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
| `multi` / `multinull` | **un glifo = varias letras**: cada lengua tiene 39 unidades (dígrafos y abreviaturas: `qu`, `ll`, `ny`, `lh`, `nh`, `sch`, `th`, `-us`, `-rum`, `con-`...) en `languages.yaml: units` + bigramas frecuentes del corpus |
| `scorer: anagram` | **letras cambiadas de orden dentro de cada palabra** (anagrama, ordenadas, rotadas): cada palabra descifrada se busca como bolsa de letras (firma Zobrist aditiva) en el diccionario. Usa las fronteras de palabra del manuscrito (WB=255) |
| `strategy: beam+sa` | **backtracking con poda** (beam search, Nuhn et al. 2013): asigna glifos en el orden que antes completa ventanas de 4, puntúa ramas parciales en GPU, conserva 1024 (máx. 12 hijos por rama); la mitad de las cadenas de recocido parten de sus ramas |
| `pos: text:K` / `wordidx:K` | **cifrados posicionales caseros**: César progresivo en el texto (letra i desplazada K·i) o por palabra (palabra j desplazada K·j), sobre alfabeto mezclado; desplazamientos fijos |
| `pos: word:free` | desplazamiento libre según la posición DENTRO de la palabra (0..6, 7+): produciría la estructura rígida por posición de los glifos del Voynich |
| `pos: slots` | un alfabeto para letra inicial / medio / final / palabra de una letra (homofónico sobre glifo×posición) |
| `transp: ckey:/dec:/snake:/nth:/wdrop:` | **"todo o nada"**: columnar con palabra clave, decimación, bustrófedon, nulos en posiciones fijas, primer/último glifo nulo (se enumeran enteros con `vms pum scan`) |
| esquema `apr_*` | agrupación verbosa aprendida (`config/learned_schemes.yaml`): operaciones merge/drop por palabra |
| `strategy: rings` | **anillos** (idea del usuario): César con alfabeto interior ORDENADO que gira k pasos por palabra; 1-4 anillos alternos (`pos: alt`, `period` = nº de anillos) o cuentakilómetros (`pos: odo`); `alt:eM` gira cada M palabras (Alberti: cada 3-4); `mono`/`homo` (derivaciones). Backtracking por palabras con poda guiado por diccionario (`voynich/rings.py`, `voynich/cpu/rings.cpp`), solo CPU; k, desfases y k2 se ramifican dentro del árbol. `pos: esp:…` = anillo de 25 con ESPACIO cifrado y huecos del manuscrito falsos (`rings.stream_attack`, dos fases) |
| `vms eyeball` | César, Atbash, afín (a·x+b mod 24) y Vigenère con las palabras clave, sobre letras EVA: galería en `results/eyeball/<folio>.md` para revisar a ojo |

El desplazamiento se generalizó: `letra = (clave[token] + shift[clase[i]]) mod 24`, con
`clase[i]` calculada en el host (`ciphers/positional.py`; `i % periodo` para Alberti) y
hasta 24 clases (`MAXP=24`); desplazamientos libres o fijos (`shift_free`).

Tabla de unidades (kernel y CPU): `0..23` letra · `24` nulo · `25..63` multiletra
(`[len, l0, l1, l2]`).

Pendiente (fases futuras): nomencladores con palabras-código, transposición columnar con
clave no trivial, abreviaturas con signos de suspensión que borran letras.

### Puntuación

- `legibility = (media_log10_cuadrigramas - suelo) / (techo - suelo)`: suelo = letras de la
  lengua barajadas, techo = texto real no visto (10 % final del corpus). 0 ≈ galimatías,
  1 ≈ texto real. Comparable entre lenguas.
- **Cuadrigramas con probabilidad CONJUNTA y suelo bajo para no vistos.** No usar
  condicional add-k: un contexto no visto recibe 1/24 y el optimizador fabrica galimatías
  de letras raras (bug real detectado por el control positivo el 2026-11-30).
- `legibility` incluye las penalizaciones KL (misma función objetivo que la GPU).
- **KL de bigramas** (`engine.kl2_weight: 2.0`): con unidades multiletra, sin ella el
  optimizador fabrica sílabas frecuentes en bucle ("eriteratisent...") que puntúan MÁS que el
  texto real (control positivo multi: 13 % → 90-96 % al añadirla). La campaña `explore` la
  tiene a 0 porque se lanzó antes (coherencia interna).
- Criterio de palabras: además de superar al control, `word_z` ≥ 3 en términos absolutos
  (un control muy negativo inflaba la diferencia).
- **Todo hallazgo exige `word_z` ≥ 2** (`min_word_z_any`): un texto auténtico de 2000 letras
  da SIEMPRE ≥ 2,4 en las 9 lenguas; los bucles de sílabas ("seraseraser...") que engañan a
  los cuadrigramas dan word_z negativo. Con multiletra hacen falta **3 controles**
  (`controls_n: 3`), se compara con el mejor y los hallazgos se recalculan enteros.
- Prueba glifo-como-espacio (`vms spaces`): ningún glifo da palabras con aspecto de lengua;
  la repetición ("qokeedy qokeedy") está en la secuencia de glifos, no en los espacios; los
  espacios originales son la segmentación más parecida a una lengua.
- Hallazgo (`config/search.yaml: findings`), siempre frente al control: legibilidad ≥
  control + 0,15, o (word_z ≥ control + 4 y ≥ 3 palabras clave distintas de ≥ 4 letras).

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
scripts/vms refind                     # recalcula hallazgos y actualiza results/hallazgos/
scripts/vms verdict <id> descartado "motivo"   # veredicto manual permanente
scripts/vms spaces [--section A|B]     # ¿qué glifo funciona como espacio?
scripts/vms selfcite                   # ¿autocopia o lengua? variantes en líneas vecinas
scripts/vms spaces --faltan            # espacios originales + glifo separador extra / conjunción pegada
scripts/vms export                     # CSV por campaña + manifiesto de datos (versionables)
scripts/vms pum learn [--section A|B]  # aprende una agrupación verbosa (-> config/learned_schemes.yaml)
scripts/vms pum scan                   # "todo o nada": enumera familias y encola la campaña pum
scripts/vms eyeball [--folio f58r]     # galería César/Atbash/afín/Vigenère para revisar a ojo
scripts/vms selftest --lang la --mode multi --nsym 40 --strategy beam+sa
scripts/vms selftest --lang la --mode homo --scorer anagram
scripts/vms selftest --lang la --mode mono --pos text:1      # posicionales: text:K | wordidx:K | word:free | slots
.venv/bin/python -c "from voynich import rings; rings.selftest('la_rit', 4)"   # anillos: control positivo
.venv/bin/python -c "from voynich import rings; rings.stream_selftest('la', 2)"  # anillos con espacio cifrado
```

Tests (los ejecuta el usuario): `.venv/bin/pytest -q tests/`

## Fases y estado

| # | Fase | Estado |
|---|---|---|
| 0 | Esqueleto, venv (CuPy cuda12x + ctk), CLAUDE.md | ✅ |
| 1 | Transcripción ZL3b descargada y parseada (227 págs, 194.645 glifos, h2=2,37) | ✅ |
| 2 | Páginas de exploración elegidas y verificadas (1805-3281 glifos) | ✅ |
| 3 | Corpus y modelos de las 9 lenguas (300k-1,1M letras cada una) | ✅ |
| 4 | Índice de legibilidad + palabras clave (normal e invertidas) | ✅ |
| 5 | Algoritmos: mono, homo, nulos, Alberti/Vigenère, transposiciones | ✅ (kernel + CPU ref) |
| 6 | Motor GPU reanudable (SQLite + checkpoints) | ✅ |
| 7 | Controles positivos OK (con KL): mono 100 %, homo30 99,7 %, homo40 99,9 %, homonull 99,7 %, Alberti p3 100 % | ✅ |
| 8 | Campaña `explore` (1728 trabajos) | ✅ 2026-12-03. 1 hallazgo (#1242, gp) **descartado** en la verificación por sobreajuste; sin señal. Ver `results/verificaciones.md` |
| 8b | Controles positivos nuevos: árbol solo mono 100 % (0,3 s); multi sa 90 %, multi beam+sa 96 %; anagrama mono/homo 100 % | ✅ |
| 8c | Galería César y derivados (`vms eyeball`, 5814 candidatos/página): nada destaca (mejor z ≈ 3, lo esperable por azar) | ✅ |
| 9 | Campañas `multi` (1080 con 3 controles) y `anagram` (1296) | en curso desde 2026-12-05 (reanudadas tras reiniciar; temperatura legible de nuevo). 0 hallazgos vigentes (10 archivados y descartados) |
| 10 | Verificación de hallazgos en páginas grandes | automática en `results/hallazgos/` |
| 11 | Velocidad: puntuación incremental implementada y validada (misma puntuación) pero **más lenta** en esta GPU (mono 77 s vs 34 s; Alberti p3 390 s vs 100 s): el recorrido secuencial completo gana. Desactivada (`JobSpec.allow_inc=False`). No reintentar sin otra idea | ✅ descartado |
| 12 | Autocopia (`vms selfcite`, `results/autocopia.md`): variantes a un glifo en líneas vecinas 11-18 % (lenguas 2-8 %), concentración en la página cerca/lejos 1,6-1,9 (lenguas ≤ 1,37); repeticiones exactas como en una lengua. Compatible con autocopia o con vocabulario propio de cada página | ✅ |
| 13 | Cifrados posicionales (idea del usuario 2026-12-05): controles positivos César progresivo texto 100 %, por palabra 100 %, posición en palabra 100 %, alfabetos por posición 98,8 % | ✅ |
| 14 | `vms spaces --faltan`: con `ch` como espacio extra las longitudes parecen de lengua (0,026) pero la repetición no baja; `s`, `t`, `k` tienen perfil de conjunción pegada | ✅ |
| 15 | Cribs de conjunción (`s`/`t`/`k` = et/e/y/and/und congelado en la clave): campañas `cribs` (660) y `cribs_anagram` (528) | encoladas |
| 16 | Perfil de entropía (`results/entropia.md`): los "todo o nada" sencillos aplanan el texto; el Voynich es más predecible que una lengua → descartados como capa única; encaja con verboso | ✅ |
| 17 | Agrupación verbosa aprendida `apr_todo` (`vms pum learn`): nulos a/h/i/e + fusiones qo/ol/or/ok; campaña `aprendido` (720) | encolada |
| 18 | "Todo o nada" de álgebra sencilla (`vms pum scan`): enumeración exhaustiva por página; la huella no discrimina (exceso de orden); 3 mejores por familia → campaña `pum` (5760) | encolada |
| 19 | Campaña **`brutal`** (decisión del usuario: atacar a fondo las páginas poco estudiadas): 26 páginas Currier B (`pages.yaml: sosas_ampliadas`) × glyph/apr_todo × fwd/rev × homo/homonull/multi × 9 lenguas, 2 controles (5616) | encolada |
| 21 | Trabajador CPU (E26): mismo kernel con g++/OpenMP, controles positivos en CPU homo 100 %, multi beam+sa 96 % (igual que GPU). Corre a la vez que la GPU sobre la misma cola (+~45 % de ritmo) | ✅ en marcha |
| 22 | Anillos (E28-E30): estadística en contra (repetición), pero solvers implementados. Espacios = orden de girar: backtracking por diccionario, controles 100 % (1-4 anillos alt, odo, cada 1-4 palabras). Espacio CIFRADO con huecos falsos (anillo de 25): ataque en dos fases (anillo por puntuación invariante al giro + árbol/recocido; después paso/desfases), ~80 % de controles al 100 %. Campañas `anillos` (10880), `anillos_espacio` (2880), `anillos_brutal` (20800) al FINAL de la cola CPU (programador que espera a la cadena CPU y no arranca si hay `state/EMERGENCIA`) | encoladas |
| 23 | **Clave común** (pregunta del usuario 2026-12-06): hasta ahora una clave POR PÁGINA. Campaña `comun` (1440): una sola clave para páginas virtuales (`pages.yaml: combos`, líneas intercaladas de 8-22 páginas, ~4000 glifos): `C_recetas1`, `C_recetas2` (validación cruzada) y `C_farmaciaA`; verbose/apr_todo/glyph_i/glyph × homo/homonull/mono. Cola: `brutal` → `comun` → resto | encolada |
| 24 | Cola reordenada por duración (2026-12-06): explore(la_rit) → anillos_espacio → anillos → cribs_anagram → posicional → anillos_brutal → multi → anagram → slots → comun → alberti → posicional_progresivo → transp → brutal (resto) → pum | en curso |
| 25 | Francés medio `fr` (E37): corpus desde el espacio "Page" (ns 104) de fr.wikisource; todas las campañas replanificadas (+7772 trabajos); cola reordenada por duración | en curso |
| 26 | Occitano y neerlandés medio (E45): campañas gemelas `<c>_nuevas` (langs [oc, dum]) de las 17 campañas (+20312 trabajos), PRIORIZADAS delante de todo lo pendiente para alinear todos los algoritmos en las 13 lenguas; `twin_langs()` evita duplicados al replanificar cualquier original | en curso |
| 20 | Cola repriorizada (2026-12-05, criterio: lo que más apoyan los datos primero): `cribs` → `aprendido` → `brutal` → `slots` → `posicional` → `cribs_anagram` → resto de `multi` y `anagram` → `alberti` → `transp` → `pum` → `posicional_progresivo`. Lanzada con `scripts/cola.sh ...` (commit + push tras cada campaña) + `scripts/autosave.sh` (commit + push horario) | en curso |

## Operativa de la cola (importante)

- **El usuario quiere commit + push continuo** de todo lo que se procesa (resultados, archivo de
  hallazgos, documentación). Lanzar la cola con `scripts/cola.sh <campañas...>` (commit + push
  tras cada campaña) y `scripts/autosave.sh` (commit + push cada hora). El usuario avisa
  cuando quiere parar por la noche: SIGINT al python de `vms search` (checkpoint), matar
  `cola.sh` y `autosave.sh` por PID, commit + push.
- **Orden de la cola = duración estimada, la más corta primero** (decisión del usuario 2026-12-06: "si algo
  se comprueba en 30 minutos y otra cosa necesita 7 días, deja el de 7 días al final"). Estimar con los
  s/trabajo medidos en la DB (lotes: max(finished) − started) por campaña y trabajador; la CPU suma ~37 %.
  Las campañas solo-CPU (anillos) van en la misma lista: el trabajador GPU las salta. Al añadir campañas,
  reordenar (parar cadenas → SIGINT con checkpoint → relanzar con el nuevo orden; los lotes a medias se
  retoman en la primera campaña de la lista, sea cual sea).
- **Dos trabajadores a la vez (desde 2026-12-05): GPU y CPU.** El trabajador CPU ejecuta el MISMO
  kernel (`voynich/gpu/kernels.cu`) compilado con g++/OpenMP (`voynich/cpu/`: `cuda_shim.h`,
  `kernels_cpu.cpp`, `backend.py`; se compila solo en `state/build/` cuando cambia el kernel).
  `scripts/vms search --cpu --threads 22` o `WORKER=cpu THREADS=22 scripts/cola.sh <campañas>`.
  La reserva de trabajos es atómica (`BEGIN IMMEDIATE`, columna `jobs.worker`; NULL = gpu) y cada
  uno tiene su checkpoint (`batch.npz` / `batch_cpu.npz`), así que pueden recorrer la MISMA lista.
  Los commits de `cola.sh`/`autosave.sh` van serializados con `flock state/git.lock`.
  Nunca dos trabajadores del MISMO tipo a la vez. Al parar por la noche: parar los dos.
- **Temperaturas (petición del usuario: "no quedarme sin PC")**: el trabajador CPU tiene su guardián
  (`config/search.yaml: cpu_safety`, Ryzen 9 5900X Tjmax 90 °C: pausa a 82 °C, reanuda a 72 °C; a plena
  carga ronda 73-74 °C). Además `scripts/vigia.py` (segundo plano) registra CPU/GPU/NVMe en
  `state/temps.log` y, con 3 lecturas seguidas ≥ CPU 88 / GPU 80 / NVMe 70 °C, mata las cadenas y
  hace SIGINT a las búsquedas (checkpoint) dejando `state/EMERGENCIA`. También anota avisos de
  sincronización (trabajos 'running' sin proceso vivo, > 1 lote por trabajador, 'done' sin resultado).
  Parada nocturna: cadenas `cola.sh` (GPU y CPU) → SIGINT a los dos `vms search` → `autosave.sh` y
  `vigia.py` → refind/export → commit + push. Comprobar después que no queda nada 'running' sin checkpoint.
  Si hay un programador en espera (`while kill -0 <pid cola CPU>; ...; cola.sh anillos ...`), matarlo
  ANTES que la cadena CPU (si no, lanzaría los anillos al ver la cadena muerta). Las campañas de anillos
  no tienen checkpoint (trabajos de segundos): al parar, sus 'running' vuelven a 'pending' al relanzar.
- **No perder posibilidades** (petición del usuario): `.venv/bin/python scripts/auditoria.py` →
  `results/auditoria.md`: pendientes sin modelo de lengua, estados incoherentes, reales sin control,
  cobertura de lenguas por campaña y "casi hallazgos" (≥ mitad de un umbral) para revisión manual.
  Ejecutarla al parar cada noche y tras añadir lenguas/campañas. **Al añadir una lengua, replanificar
  TODAS las campañas** (`vms plan <c>`, `vms pum scan`: INSERT OR IGNORE, solo entra lo nuevo).
  2026-12-05: `la_rit` faltaba en 7 campañas → replanificadas (+3472 trabajos; `pum` además añade
  candidatos nuevos porque la huella media de las lenguas cambió con `la_rit`). Los 192 de
  `explore` (la_rit) NO están en las colas en marcha: lanzar `scripts/cola.sh explore` al acabar.
- Para reordenar una cadena encadenada en segundo plano: matar PRIMERO el bash de la cadena y
  después su `tail --pid` (si se mata solo el `tail`, la cadena lanza la siguiente campaña en
  paralelo).
- Mover trabajos de campaña en la DB: actualizar `campaign` y el prefijo de `jkey` a la vez.
- `pgrep -f <texto>` también coincide con la propia línea de comandos si contiene ese texto:
  matar por PID tras listar con `ps -eo pid,ppid,args`.

- **Tercera cola, `scripts/cola_texto.sh`** (desde 2026-12-09): ataques de clave única sobre todo el manuscrito (E54-E56),
  CPU, 8 hilos con nice. Parada nocturna: matar por PID `cola_texto.sh` y su `scripts/pareja.py`/`termin.py` (reanudable
  sin checkpoint). El vigía no la mata, pero se para sola si aparece `state/EMERGENCIA`.
- **Cuarta cola, `scripts/cola_nuevos.sh`** (2026-12-10): palabra = número (E61), mensaje en una parte (E67), glifos nulos (E60), lenguas
  abreviadas/sin vocales (E64), clave por bifolio (E65) y corte cruzado (E66). Igual que la tercera:
  reanudable; para parar, matar por PID el bash y después su `numeros.py`/`nulos.py`.
- **Quinta cola, `scripts/cola_fusion.sh`** (2026-12-12, aprobada por el usuario): ataques de clave única (E61, E54) con ALFABETO
  REDUCIDO (`VMS_FUSION="k=t,ch=sh,l=r,a=o,e+"`, glifos que se comportan como variantes según E69; resultados en `*_fus.jsonl`).
  Espera a que acabe la cuarta cola. Al parar: matar su bash por PID (y su python si ya arrancó); al reanudar, relanzarla.
- **Sexta cola, `scripts/cola_frase.sh`** (2026-12-12): E70, frase probable que CRECE (`scripts/frase.py`; control positivo: rescata
  claves que el solver libre no encuentra). Espera a la quinta. Parar y reanudar igual que la quinta.
- **Séptima cola, `scripts/cola_bolsa.sh`** (2026-12-13): E72, "bolsa de palabras" (clave única sin mirar el orden de las palabras,
  `scripts/bolsa.py`). Espera a que acabe la TERCERA (cola_texto) y la OCTAVA (cola_limpio). Parar y reanudar igual que la quinta.
- **Octava cola, `scripts/cola_limpio.sh`** (2026-12-19): E73, ataques de clave única sobre el texto LIMPIO, sin las manías del escriba
  (`VMS_LIMPIO=1`, `voynich/limpia.py`; resultados en `*_lim.jsonl`). Espera a la tercera y va antes que la séptima. Al reanudar, lanzarla
  ANTES que `cola_bolsa.sh`.

- **RELEVO AUTOMÁTICO, `scripts/relevo.sh`** (usuario 2026-12-24: "si la CPU o la GPU se quedan sin trabajo, ir lanzando siguientes"): cada 5 min
  recorre `config/relevo.txt` (trabajos APROBADOS, por prioridad) y lanza el primero de cada tipo cuyo recurso esté libre (GPU: nada la usa;
  CPU: carga < 12 y < 72 °C), que no esté en marcha y no haya terminado.
  **Cortos antes que largos** (usuario 2026-12-24: "prioriza siempre los algoritmos cortos sobre los largos"): las cadenas largas (`cpu_larga`, el KL2) son
  relleno; los trabajos finitos `cpu` corren UNO A LA VEZ por encima de ellas (< 80 °C), del más corto al más largo, sin esperar a que acaben. Campo 6 = requisito. Log `state/relevo.log` (avisa si la GPU queda libre sin nada aprobado).
  **Al aprobar algo nuevo, añadirlo a `config/relevo.txt`.** Parada nocturna: matar `relevo.sh` el PRIMERO. Al reanudar: lanzarlo el último.
- **Tras el KL2 (aprobado 2026-12-24, en `config/relevo.txt`, los lanza el relevo al quedar libre la CPU)**: `scripts/cola_tolerante.sh` (recuento
  tolerante de todos los resultados, espera sola a que no quede KL2), `scripts/cola_bisagra_sm.sh` (E84 sin letra alta, ~3 h) y `scripts/cola_fusx.sh`
  (E94, alfabeto ampliado con y sin letra alta, ~13 h). Variables: `VMS_SIN_MAYUS=1` (solo quita la letra alta; sufijo `_sm`, también en `numeros.py`),
  `VMS_FUSION_SUF` (sufijo propio para otra fusión: `_fusx`). Parar: matar su bash y su python por PID.
  También `scripts/cola_familias.sh` (E95, ~30 min, 4 procesos) y `scripts/cola_familias_neg.sh` (E95b, control negativo con texto sintético tipo B), antes que E84b.
- **Lenguas de Flandes (E97, aprobado 2026-12-25)**: `flandes_gpu` y `flandes_cpu` en `config/relevo.txt` (cadenas `cola.sh` con las 13 gemelas
  `<c>_flandes`, ~570 h), delante de `kl2_*`: arrancan solas cuando no queda ningún trabajo KL2 sin empezar (`scripts/sin_pendientes.py kl2 --solo-pending`).
  Parada y reanudación como cualquier `cola.sh` (misma lista: ver la línea en `config/relevo.txt`).
- **Checo antiguo + alemán del sur + véneto (E115, E116, 2026-12-28)**: `checo_gpu` y `checo_cpu` en `config/relevo.txt` (cadenas `cola.sh` con las 32 `<c>_checo` y `<c>_sur` intercaladas, ~80-90 h), detrás de Flandes y
  DELANTE de `desaparcadas_gpu`. Parada y reanudación como cualquier `cola.sh` (misma lista: ver la línea en `config/relevo.txt`).
- **Nomenclátor (E105, 2026-12-26)**: `scripts/cola_nomen.sh` (CPU 6 hilos, nice; reanudable en `results/nomen.jsonl`), en el relevo como `cpu|nomen`.
  Parar: matar su bash y su python por PID. Al terminar deja `state/nomen.ok`. Sin letra alta: `cpu|nomen_sm` (`scripts/cola_nomen_sm.sh`, ~23 h, detrás de E120; `results/nomen_sm.jsonl`, deja `state/nomen_sm.ok`).
- **Sílaba por partes (E112, 2026-12-27)**: `scripts/cola_silaba.sh` (CPU 6 hilos, nice; reanudable en `results/silaba*.jsonl`), en el relevo como `cpu|silaba`
  con requisito `state/nomen.ok` (el usuario: esperar a que acabe el nomenclátor). Parar: matar su bash y su python por PID. Al terminar deja `state/silaba.ok`.
- **Cifra agrupada (E117, 2026-12-28)**: `scripts/cola_agrupada.sh` (CPU 6 hilos, nice; reanudable en `results/agrupada*.jsonl`), en el relevo como `cpu|agrupada`
  detrás de la sílaba por partes (requisito `state/nomen.ok`). Parar: matar su bash y su python por PID. Al terminar deja `state/agrupada.ok`.
- **Recargas de pluma (E118) y cifra apilada (E119), 2026-12-28**: `cpu|recargas` (`scripts/cola_recargas.sh`, ~20 min, 9 y 56 páginas, tras el nomenclátor; deja `state/recargas.ok`) y
  `cpu|apilada` (`scripts/cola_apilada.sh`, CPU 6 hilos, nice, reanudable en `results/agrupada_apilada*.jsonl`; requisito `state/agrupada.ok`; deja `state/apilada.ok`).
  Parar: matar su bash y su python por PID.
- **Capas apiladas (E120), 2026-12-29**: `cpu|e120` (`scripts/cola_e120.sh`, CPU 6 hilos, nice, reanudable en `results/agrupada_e120*.jsonl`; requisito `state/apilada.ok`;
  deja `state/e120.ok`). `scripts/agrupada.py` hace VALIDACIÓN CRUZADA por defecto (clave con el 80 %, lee el 20 % apartado; `--sin-cv` la quita). Parar: matar su bash y su python por PID.
- **Cifra de selector (E121), 2026-12-29**: `cpu|selector1` (`scripts/cola_selector.sh 1`, ~12 h, detrás de E119 y delante de E120; deja `state/selector1.ok`) y
  `cpu|selector2` (`scripts/cola_selector.sh 2`, >100 h, detrás de E120; deja `state/selector.ok`; empieza por glifos RAROS de inicio/fin y la cifra AGRUPADA/abreviadas dentro de los trocitos, ~25 h). CPU 6 hilos, nice, reanudable en `results/selector*.jsonl`. Parar: matar su bash y su python por PID.
- **E67 bis y contracción (E124), 2026-12-30**: `cpu|parte_bis` (`scripts/cola_parte_bis.sh`, ~2 h, deja `state/parte_bis.ok`), `cpu|contraccion1`
  (`scripts/cola_contraccion.sh 1`, ~2,5 h, deja `state/contraccion1.ok`) detrás de la sílaba por partes, y `cpu|contraccion2` (`... 2`, ~12 h, detrás de la tanda 1 del
  selector; deja `state/contraccion.ok`). Reanudables (`results/parte_bis.jsonl`, `results/pareja*.jsonl`). Parar: matar su bash y su python por PID.
- **Todo script nuevo de CPU lleva `CpuGuard(cfg, aux=True)`** (aux: reanuda a 78 °C, no a 72; encima del KL2 la CPU no baja de ~77 y se quedaba pausado para siempre) (2026-12-24: `ruido_control.py` no lo tenía y con 8 hilos + GPU mantuvo la CPU a 84-86 °C).
- **Repetición del fallo KL2 (2026-12-24, aprobada)**: `cola.sh` GPU y CPU (THREADS=22) con 6.598 trabajos reencolados en 19 campañas
  (posicional_fr … brutal, de la más corta a la más larga; ~140 h). Parada y reanudación como cualquier `cola.sh` (misma lista).
- **Decimotercera cola, `scripts/cola_ruido.sh`** (2026-12-24, E92, aprobada): control positivo con errores de transcripción
  (`scripts/analisis/ruido_control.py`, CPU 8 hilos, ~6-7 h). ESPERA SOLA a que acabe `cola_fragmentos.sh`. Reanudable; parar: matar su bash y su python por PID.
- **Duodécima cola, `scripts/cola_fragmentos.sh`** (2026-12-22, E91): frases conocidas con abreviaturas contra todo el texto. Aprobada por el usuario (2026-12-23): lanzarla AL FINAL de la cola (cuando acaben `pum` y la Steganographia y se hayan repetido sus dos casos altos). NO se lanzó a mano al acabar `pum` (17:23) y la máquina estuvo 6 h parada: **toda cola aprobada para "después de X" lleva un programador automático que espera a X**, nunca "a mano" (usuario 2026-12-23: "sé proactivo"). Al reanudar, lanzarla la primera.
- **Undécima cola, `scripts/cola_macaronico.sh`** (2026-12-22, E90): PREPARADA, SIN LANZAR (poco valor: ver E90). Modelos `mx_*` de `voynich/macaronico.py`.
- **Novena cola, `scripts/cola_ocultos.sh`** (2026-12-20): Bacon (terminada) y Steganographia (E76/E78). **Décima, `scripts/cola_bisagra.sh`**: E84, `daiin` fijada.
  No esperan a ninguna otra. Parar y reanudar igual que la quinta.

## Notas de corpus

- Muchas obras de Wikisource están **transcluidas desde el espacio "Página"** del DjVu
  (`<pages index=...>`): hay que descargar ese espacio (`ns: 102` en ca, `106` en pt,
  `108` en it). `fetch.py` pide el wikitexto en lotes de 50 páginas (`prop=revisions`);
  `action=parse` página a página es lentísimo.
- gl_pt_xv (D. Duarte) viene de OCR: errores tipo "corn"=com, "bern"=bem. Tolerable.
- Palabras clave ajustadas a las grafías reales de cada corpus (p.ej. "muyto", "assy").

- Gutenberg (gutenberg.org) devuelve 503 a clientes automáticos: usar el mirror
  `http://mirrors.xmission.com/gutenberg` (ya configurado en `fetch.py`).
- La Celestina (Gutenberg 1619) conserva la ortografía antigua ("vn", "fuesse", "diuision").
- Alemán: Bibliotheca Augustana se mudó a `www.tha.de/~harsch/germanica/`.
- YAML: `no` sin comillas se lee como `False`; las palabras clave `"no"` van entre comillas.
