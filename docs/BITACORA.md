# Bitácora de investigación — Manuscrito Voynich

Registro cronológico de **todo lo probado, por qué, cómo reproducirlo y qué salió**, para no
volver sobre nuestros pasos y poder replicar los resultados. Complementa a `CLAUDE.md`
(decisiones y estado) y a `results/` (datos).

- Datos y entorno exactos: `results/manifest_datos.json` (sha256 de transcripción, corpus y
  modelos; commit; versiones; GPU). Regenerar: `scripts/vms export`.
- Resultados por campaña (una fila por trabajo, configuración completa + clave + inicio del
  descifrado): `results/campanas/<campaña>.csv`.
- Hallazgos (aunque luego se descarten): `results/hallazgos/INDEX.md` y un `.md` por hallazgo.
- Análisis manual de hallazgos: `results/verificaciones.md`.

---

## Cómo replicar desde cero

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # CuPy cuda12x[ctk]
scripts/vms fetch            # transcripción ZL3b (voynich.nu) + corpus de las 9 lenguas
scripts/vms build-lang       # cuadrigramas, unidades multiletra, tabla de anagramas
# comprobar que los sha256 coinciden con results/manifest_datos.json
scripts/vms selftest --lang la --mode homo --nsym 30        # el motor recupera texto conocido
for c in explore multi anagram cribs cribs_anagram posicional slots alberti transp; do
  scripts/vms plan $c && scripts/vms search --campaign $c
done
scripts/vms refind && scripts/vms export
```
Las semillas son deterministas (hash de la configuración del trabajo): misma configuración +
mismos datos → mismo resultado. Parámetros de cada campaña en `config/search.yaml`.

---

## Experimentos (orden cronológico)

### E0 · Transcripción y páginas (2026-11-30) — commit `120ca1d`
- ZL3b (Zandbergen-Landini, IVTFF/EVA). 227 páginas, 194.645 glifos, h2 = 2,37 bits
  (texto continuo); coincide con la literatura → parseo correcto (`vms stats`).
- Páginas "sosas" elegidas por el usuario: f58r, f58v (Currier A), f105r, f111r (B).

### E1 · Primer control positivo: bug del modelo de lengua (2026-11-30) — `120ca1d`
- Pregunta: ¿el motor recupera un cifrado conocido? (`vms selftest`)
- Resultado inicial: las cadenas con inicio aleatorio NUNCA convergían; el "descifrado" estaba
  lleno de z/w/k/q. **Causa**: cuadrigramas condicionales con suavizado add-k: un contexto no
  visto recibe 1/24, mejor que muchas combinaciones reales.
- **Arreglo**: probabilidad CONJUNTA con suelo bajo. Después: mono 100 %, homo30 99,7 %,
  Alberti p2/p3 100 %. **No volver a usar condicionales add-k.**

### E2 · Controles débiles y colapso homofónico (2026-11-30) — `9165d17`
- Lote de prueba: todo salía "hallazgo". (a) El control barajado es demasiado débil: el
  Voynich siempre le gana +0,5 por su estructura local. (b) El homofónico con nulos colapsaba
  a 3-4 letras ("setietisitis...", legibilidad 1,12 > texto real).
- **Arreglos**: control `markov1` (texto sintético con las mismas transiciones glifo→glifo) y
  penalización KL de frecuencias de letras (`kl_weight 2`). Tras ello el control empata con el
  real: el optimizador "inventa" lengua con cualquier texto de estructura Voynich.

### E3 · Palabras clave y repetición (2026-11-30) — `9165d17`
- "ella" ×27 daba word_z = 14,6: el Voynich repite palabras enteras.
- **Arreglo**: word_z cuenta palabras clave DISTINTAS frente a lo esperado por azar; los
  hallazgos se miden siempre frente al control, nunca con umbrales absolutos.

### E4 · Corpus (2026-11-30) — `9165d17`
- Gutenberg da 503 a clientes automáticos → mirror xmission. Wikisource: muchas obras están
  transcluidas desde el espacio "Página" (ns 102/106/108) → se descarga ese espacio en lotes.
  YAML: `no`/`on` sin comillas son booleanos. Tamaños: 300k-1,1M letras por lengua.

### E5 · Campaña `explore` (2026-11-30 → 12-03) — `c5a9ca4` · `results/campanas/explore.csv`
- Sustitución mono / homofónica / con nulos × tokenizaciones eva, glyph, glyph_i, verbose ×
  direcciones fwd, rev, wordrev × 9 lenguas × 4 páginas = 1728 trabajos.
- **Resultado: ninguna configuración se lee mejor que su control.** Un hallazgo (#1242, gp,
  palabras "deus", "auia", "quen") **descartado**: con la misma clave, la legibilidad cae en
  otras 7 páginas; word_z real y de control tienen la misma distribución (media −0,67).

### E6 · Protección de la GPU (2026-11-30) — `9165d17`, `c5a9ca4`, `158bad7`
- Ciclo de trabajo 60 %, pausa a 72 °C, tope blando 250 W (NVML). Si NVML falla (driver
  actualizado sin reiniciar, 2026-12-03) baja a 50 %. Bug de carrera en el descanso corregido.

### E7 · Un glifo = varias letras (2026-12-03) — `d32eb0a`
- Unidades multiletra por lengua (dígrafos y abreviaturas: qu, ll, ny, lh, nh, sch, th, -us,
  -rum, con-...) + bigramas frecuentes del corpus, 39 por lengua.
- Primer control positivo: 13 %. El optimizador fabricaba sílabas frecuentes en bucle
  ("eriteratisent...") que puntúan MÁS que el texto real.
- **Arreglo**: KL de bigramas (`kl2_weight 2`). Control positivo: 90 % (recocido), 96 %
  (árbol + recocido).

### E8 · Letras cambiadas de orden: anagramas por palabra (2026-12-03) — `d32eb0a`
- Firma de cada palabra independiente del orden (Zobrist aditivo) buscada en el diccionario.
  Control positivo (letras barajadas dentro de cada palabra): 100 % (mono y homo).

### E9 · Backtracking con poda (beam search) (2026-12-03) — `d32eb0a`
- Árbol de claves parciales, orden de asignación que completa ventanas de 4 cuanto antes,
  1024 ramas, máx. 12 hijos por rama. Solo, resuelve un monoalfabético al 100 % en 0,3 s.

### E10 · César y derivados a ojo (2026-12-03) — `d32eb0a` · `results/eyeball/`
- Afín (incl. César, Atbash) y Vigenère con palabras clave, sobre letras EVA, 3 direcciones,
  9 lenguas: 5814 candidatos/página. **Nada destaca** (mejor z ≈ 3, lo esperable por azar).

### E11 · ¿Un glifo hace de espacio? (sustituyendo los espacios) (2026-12-03) — `b91ad75` · `results/espacios_glyph.md`
- Ningún glifo da palabras con aspecto de lengua. La repetición de palabras seguidas
  (0,4-0,8 %) no baja con ningún separador: **está en la secuencia de glifos**. Los espacios
  originales son la segmentación más parecida a una lengua.

### E12 · Falsos positivos de `multi` y criterio word_z (2026-12-03) — `6d87f2a`, `21f67ee`
- 7 "hallazgos" eran bucles de sílabas ganando a un control por suerte del optimizador.
  **Arreglos**: 3 controles por configuración (se compara con el mejor); todo hallazgo exige
  word_z ≥ 2 (un texto auténtico de 2000 letras da SIEMPRE ≥ 2,4 en las 9 lenguas; los
  bucles dan negativo). Hallazgos recalculados enteros cada vez.

### E13 · Archivo permanente de hallazgos (2026-12-03) — `21f67ee` · `results/hallazgos/`
- Un `.md` por hallazgo con configuración, clave legible, transcripción EVA, descifrado,
  controles, verificación y JSON. Nunca se borran; veredictos manuales (`vms verdict`).
  10 hallazgos archivados, los 10 descartados.

### E14 · ¿Autocopia o lengua? (2026-12-05) — `9565052` · `results/autocopia.md`
- Variantes a un glifo en líneas vecinas: 11-18 % en el Voynich, 2-8 % en las lenguas;
  concentración en la página (cerca/lejos 1,6-1,9 frente a ≤ 1,37). Repeticiones exactas
  como en una lengua. Compatible con autocopia (Timm & Schinner 2020) o con vocabulario propio
  de cada página. (La dirección de la copia no es medible con esta estadística simétrica.)

### E15 · Puntuación incremental (2026-12-05) — `278a932`
- Recalcular solo lo que toca el glifo cambiado. Validada (misma puntuación) pero **más
  lenta** en esta GPU (mono 77 s vs 34 s; Alberti p3 390 s vs 100 s). Desactivada.
  No reintentar sin otra idea.

### E16 · Cifrados posicionales caseros (idea del usuario, 2026-12-05) — `047b85c`
- Motivación: cada glifo del Voynich tiene posiciones casi fijas en la palabra; un cifrado
  que dependa de la posición lo produciría. Variantes: César progresivo en el texto (letra i
  desplazada K·i), por palabra (palabra j desplazada K·j), desplazamiento libre según la
  posición dentro de la palabra, alfabetos por posición (inicial/medio/final).
- Controles positivos: 100 %, 100 %, 100 %, 98,8 %. Campañas `posicional` (4212) y `slots` (540).

### E17 · ¿Faltan espacios? (2026-12-05) — `42d5b98` · `results/espacios_faltan.md`
- Espacios originales + un glifo como separador extra: con `ch` la distribución de
  longitudes pasa a ser la de una lengua (0,026; lenguas 0,005-0,049; Voynich tal cual
  0,058), pero la repetición no baja (sube a 1,0 %).
- Conjunción pegada (glifo inicial/final separado como palabra): `s` (5,9 %, variedad del
  siguiente 0,37), `t` (2,8 %, 0,37) y `k` (3,4 %, 0,30) tienen perfil de conjunción
  (en las lenguas: 3-7 % y 0,25-0,5). `o` e `y` (los candidatos clásicos) no.

### E18 · Cribs de conjunción (2026-12-05) — este commit
- Hipótesis: `s`, `t` o `k` ES la conjunción de la lengua (`languages.yaml: conj`: et, e, y,
  and, und). Se congela en la clave (`frozen_tok` en el kernel) y se busca el resto.
  Campañas `cribs` (660, texto continuo, árbol + recocido) y `cribs_anagram` (528, anagramas
  con la conjunción separada de la palabra). Comprobado que el crib queda fijo tras la búsqueda.

### E19 · ¿Cifrado de "todo o nada"? Perfil de entropía por familia (2026-12-05) · `results/entropia.md`
- Pregunta del usuario: ¿y si el cifrado no da pistas parciales y solo sale con la clave exacta?
  Nuestros métodos (recocido, árbol) necesitan que media clave dé medio texto; con la parte
  "estructural" de la clave (periodo, K, transposición) se enumera todo.
- Medida invariante a la sustitución: h1-h2 (cuánto predice un símbolo al siguiente). Latín
  0,45; transposición 0,01; Vigenère 0,27; César progresivo 0,06; autoclave 0,21;
  **Voynich 1,50**; verboso simulado 1,63; Polybius 1,20.
- **Conclusión**: los "todo o nada" sencillos aplanan el texto y el Voynich es más predecible
  que cualquier lengua → descartados como capa única (incluido el César progresivo). El perfil
  encaja con un cifrado **verboso**; ninguna de nuestras 4 agrupaciones llega al perfil de
  lengua (máx. `verbose` 1,02), así que la agrupación correcta, si existe, está por encontrar.

### E20 · Agrupación verbosa aprendida (2026-12-05) · `results/agrupacion_aprendida.md`, `config/learned_schemes.yaml`
- Fusiones sucesivas de pares de glifos y/o glifos declarados nulos, eligiendo en cada paso lo
  que más acerca la huella invariante (d12 = h1-h2, d23 = h2-h3) a la de las lenguas a la misma
  longitud. Reproducir: `scripts/vms pum learn` (~5 min, CPU).
- Resultado (todo el manuscrito): D 1,10 → 0,10 en 23 pasos. Los 4 primeros declaran NULOS
  `a`, `h`, `i`, `e` (relleno predecible: minims, la `h` de ch/sh, la `e` de ee); luego fusiona
  `qo`, `ol`, `or`, `ok`... Esquema `apr_todo`: `qokeedy` → `qok d y`, `daiin` → `dn`.
- **No es prueba** (quitar glifos predecibles reduce la predictibilidad casi por definición):
  es una agrupación candidata. Examen real: campaña `aprendido` (720 trabajos, GPU, 3 controles).

### E21 · Cifrados de "todo o nada" de álgebra sencilla (2026-12-05) · `results/pum/`, `voynich/pum.py`
- Petición del usuario: cubrir los cifrados en los que no sabes si te acercas hasta que aciertas
  la parte estructural ("pum"). Familias enumeradas ENTERAS por página: columnar con palabra
  clave (anchos 2-8, ~47.000 claves), decimación, bustrófedon, rail fence, columnar, nulos en
  posiciones fijas, primer/último glifo de palabra nulo. Reproducir: `scripts/vms pum scan` (1 min).
- La huella invariante **no discrimina en el Voynich**: el texto de partida tiene EXCESO de orden
  (D identidad 1,26-1,61) y casi cualquier desorden lo acerca a una lengua por casualidad (p.ej.
  quitar 1 de cada 2-3 glifos: D 0,01-0,27). La prueba "pum" solo puede darla la sustitución:
  los 3 mejores candidatos de cada familia × página × tokenización (eva, glyph) × 9 lenguas ×
  mono/homo → campaña `pum` (5760 trabajos con controles).
- Cola reordenada: el César progresivo (texto/palabra), descartado por E19, pasa al final como
  `posicional_progresivo` (3888 trabajos movidos en la DB, mismas claves).

### E22 · Ley de Zipf por familia de cifrado (2026-12-05) · `results/zipf.md`
- Pregunta del usuario: si fuera inventado, ¿cómo cumple Zipf? ¿Hay cifrados que la conserven?
- Zipf es barato: letras y espacios al azar ya dan pendiente −1,02 → no prueba que haya lengua.
- Discrimina familias: conservan Zipf exacto los cifrados que mantienen la identidad de la
  palabra (simple, verboso, posición dentro de la palabra: −0,85, 57 % hapax); lo rompen los
  que cambian la misma palabra en cada aparición (César progresivo −0,68, Vigenère −0,70,
  vocabulario ×2-3). Voynich: −0,93, 71 % hapax, 8.544 tipos (latín 7.698) → compatible con
  sistemas que conservan la palabra; segundo argumento contra progresivos/polialfabéticos.

### E23 · Ataque brutal a las páginas poco estudiadas (2026-12-05)
- Decisión del usuario: priorizar las páginas menos exploradas frente a herbario y astronomía.
  26 páginas Currier B (recetas casi completas + f66r, f76r, rosetas) × {glyph, apr_todo} ×
  {fwd, rev} × {homo, homonull, multi} × 9 lenguas, árbol + recocido, 2 controles → campaña
  `brutal` (5616 trabajos), detrás de `aprendido` en la cola.

### E24 · Etiquetas frente al texto de su página (2026-12-05) · `results/etiquetas.md`
- ¿El nombre junto a cada figura aparece en el texto de su página? 981 etiquetas (≥4 glifos):
  10,4 % en su página frente a 7,8 % en páginas comparables (1,3×, z ≈ 2,9), casi todo por la
  sección cosmológica (1,9×). Relación débil: no hay prueba de texto descriptivo de las figuras;
  compatible con algo de vocabulario temático o copia local, y con la idea del usuario de que lo
  dibujado puede no ser el tema.
- (El parser IVTFF ahora conserva el tipo de cada línea en `Page.items`: P, L, C, R.)

### E25 · ¿Conjuro / texto de fórmulas? (idea del usuario, 2026-12-05) · `results/conjuro.md`
- Corpus de latín ritual (letanías, exorcismos, bendiciones; Wikisource, 142 kB) frente a prosa
  y Voynich. La repetición de palabras seguidas SÍ la explica un texto de fórmulas (ritual
  1,95 %, Voynich 0,78 %, prosa 0,19 %). Las variantes casi iguales (Voynich 3,6 % seguidas,
  13,7 % en línea vecina; ritual 0,6 % / 1,5 %) y el exceso de predictibilidad (1,50 frente a
  0,46) NO: vienen del sistema de escritura.
- Síntesis: texto de fórmulas + sistema verboso con variantes. Nueva lengua candidata `la_rit`
  (modelo entrenado con latín ritual, crib "et"), añadida a cribs, aprendido, brutal, slots,
  posicional y cribs_anagram.

---

### E26 · ¿Compensa la GPU frente a la CPU? (2026-12-05) · `scripts/bench/cpu_anneal.c`
- **Pregunta** (usuario): ¿hay ganancia real con CUDA frente a la CPU de 12 núcleos / 24 hilos?
- **Método**: misma unidad de trabajo = una ventana de cuadrigrama puntuada (iters × longitud × cadenas).
  GPU medida con la campaña `cribs` real (720 trabajos, 3,03e13 ventanas en 3895 s de reloj, ciclo 60 %,
  incluye beam, controles, KL1+KL2 y refind/export). CPU: bucle de recocido equivalente en C
  (`gcc -O3 -march=native -fopenmp`, sin KL2 → favorable a la CPU).
- **Resultado**: GPU 7,8e9 ventanas/s al 60 % (≈ 13e9 estimado al 100 %). CPU 0,61e9 con 1 hilo,
  6,7e9 con 12, 8,7e9 con 24.
- **Conclusión**: con el perfil conservador la GPU rinde **como la CPU entera**; al 100 % sería ~1,5-2×.
  La ganancia es modesta porque el kernel es de 1 hilo = 1 cadena con accesos aleatorios a la tabla de
  cuadrigramas (1,3 MB, no cabe en memoria compartida): limitado por memoria, no por cálculo. Ventaja
  práctica: la CPU queda libre para los análisis. Mejoras posibles si hiciera falta: varios trabajos por
  lanzamiento para llenar la GPU, cuadrigramas en fp16/texturas, o ejecutar CPU y GPU a la vez (casi 2×).
- **Hecho (mismo día)**: trabajador CPU con el MISMO kernel compilado por g++/OpenMP (`voynich/cpu/`),
  sin duplicar lógica. Controles positivos en CPU: homo nsym 30 100 % (28 s, 12 hilos), multi beam+sa
  96 % (32 s) — idénticos a la GPU. En producción (`aprendido`): lote de 16 trabajos ~280 s en CPU
  (22 hilos) frente a ~125 s en GPU → la CPU añade ~45 % (en el banco sintético parecía 1:1; el lote
  real lleva KL2, beam y textos cortos). La VRAM no es el límite (12 GB sobran; la tabla ocupa 1,3 MB):
  lo es la latencia de los accesos aleatorios.

### E27 · Cuello de botella en la evaluación de hallazgos (2026-12-06)
- Síntoma: GPU al 0 % y ~31 W entre lotes de `brutal`. Causa: `evaluate_findings` (tras CADA lote, en los
  dos trabajadores) usa subconsultas correlacionadas sin índice: 12,4 s × 2 por lote con 33.000 trabajos
  (crece con la DB) → la GPU esperaba ~25 s de cada ~70.
- Arreglo: índice `jobs_ctl(campaign, page, lang, mode, scheme, period, control)` → 0,03 s. Sin reiniciar.
  Tras el arreglo la GPU solo descansa lo que marca su ciclo de trabajo (60 %).

### E28 · Hipótesis de los anillos (idea del usuario, 2026-12-06) · `results/anillos.md`
- **Pregunta**: ¿disco tipo César (glifos fuera, abc… + espacio dentro) que gira un paso por palabra, con
  hasta 4 anillos? Clave = posición inicial; parece intratable por combinatoria.
- **Método** (CPU, segundos, antes de gastar GPU): simular el cifrado con 1-4 anillos (interior ordenado o
  mezclado, con/sin variantes homofónicas, con/sin espacio en el anillo) sobre latín y castellano s. XV y
  medir repetición de palabras (rep1, rep≤5), concentración (top10), TTR y Kasiski por palabras (periodo 25).
  Luego variantes de giro lento: por línea, por párrafo (`<%>`) y disparado por cada glifo.
  `scripts/analisis/anillos.py`, `anillos_lineas.py`, `anillos_parrafos.py`, `anillos_disparo.py`.
- **Resultado**: Voynich rep≤5 3,3 %, top10 18 %, TTR 0,63; lenguas 6-8 %, 25-34 %, 0,54-0,59; anillos por
  palabra 0,0-0,3 %, 2-7 %, 0,89-1,00 (cualquier nº de anillos). Línea siguiente 5,3 % (sin desplome);
  cruzar párrafo 4,7 % vs 5,8 %; ningún glifo-disparador (cociente mínimo 0,50, haría falta ≈ 0).
- **Conclusión**: descartado como capa única a cualquier granularidad más fina que la página. Por página =
  sustitución por página (ya cubierta). "Derivaciones elegantes" (el giro elige grafía, no letra) =
  homofónico (`homo`, ya en todas las campañas). No se lanza campaña GPU específica.
- **Coincidencias por giro** (pregunta del usuario: ¿palabras parecidas porque "encajan" tras girar 1-3
  pasos?): `anillos_parecidas.py`. Pares cercanos que son rotación exacta en el claro 0-0,03 %; cifrado con
  anillos: idénticas ≤ 0,25 % y variantes a 1 glifo 0,8-4,2 %, frente a 3,3 % y 12,2 % del Voynich.
- **Con textos repetitivos** (objeción: la novela es más variada que un recetario/salmo):
  `anillos_repetitivo.py`. Latín ritual en claro top10 18,9 % (≈ Voynich 18,2 %: el género sí importa);
  cifrado con 1-4 anillos → 5 %. Incluso el propio Voynich usado como claro queda en idénticas 0,04-0,07 %,
  top10 ~5 %, TTR 0,95. El anillo borra la repetición con independencia del texto de partida.

### E29 · Solver de anillos por diccionario (petición del usuario, 2026-12-06) · `voynich/rings.py`
- **Pregunta**: aunque la estadística (E28) lo desfavorece, probarlo con un backtracking que acepte ramas
  cuyas palabras salgan del diccionario y descarte combinaciones raras.
- **Método**: letra(g, j) = (pos[g] + k·j + off[j mod n] + k2·(j div 24)) mod 24, interior ordenado (modelo
  literal del usuario: "abc…z" en el anillo). Beam por palabras (4096 ramas, 16 hijos por rama tomando las
  palabras del diccionario consistentes más frecuentes; palabra desconocida = −5). Diccionario: 5000 formas
  más frecuentes del corpus. k, desfases y k2 se ramifican la primera vez que hacen falta. Con anillos
  alternos se recorren primero las palabras del anillo 0 (fijan k y glifos) y luego las demás (el orden es
  libre en el árbol): sin eso, n=2 daba 28 %; con eso 100 %.
- **Controles positivos**: 100 % en n=1-4 alt y n=2 odo (la, la_rit, osp_xv), ~2 s por página de 300
  palabras. `rings.selftest(lang, n, odo)`. Test: `test_rings_roundtrip`.
- **Piloto** (f105r, glyph, mono, la_rit/osp_xv, n=1-2): la puntuación del haz es PEOR en el texto real
  (−1165…−1200) que en sus controles markov1 (−1085…−1147); legibilidad negativa en todos. Coherente con E28.
- **Campañas**: `anillos` (explore, 3200) y `anillos_brutal` (26 páginas, 20800), al final de la cola CPU.

### E30 · Anillo con ESPACIO cifrado y huecos falsos; giro cada M palabras (2026-12-06)
- **Pregunta** (usuario): ¿cómo se descifra si el espacio está en el anillo? Respuesta: el lector va glifo a
  glifo y gira al leer el glifo-espacio (que cambia en cada palabra). Si además dejara hueco visible, el
  último glifo de cada palabra rotaría por todos; en el Voynich el 92 % de las palabras acaban en 5 glifos
  (y 40 %, n 18 %, r 16 %, l 14 %, o 3 %) → con hueco visible, descartado. Queda: espacio cifrado y huecos
  falsos (la sospecha original del usuario). Añadido también "gira cada M palabras" (Alberti: cada 3-4).
- **Método** (`rings.stream_attack`): (1) FASE 1 sin conocer k/anillos/M: dentro de una palabra todos los
  glifos llevan el mismo giro → cada ventana de 4 glifos se puntúa por su PATRÓN DE DIFERENCIAS de posición
  en el anillo, D[d1,d2,d3] = log10 Σ_s P4(s, s+d1, …) (cuadrigramas con espacio, `data/lang/*/quad25.npy`).
  Árbol con poda (glifos por frecuencia, 2000 ramas) + recocido (T0 40, 12 arranques, 8 desde el árbol).
  (2) FASE 2: con el anillo, prueba los 25 giros globales y resuelve paso, desfases y segmentación con el
  beam por posición (estilo Viterbi) y el diccionario.
- **Trampas encontradas**: tope global de candidatos que impedía probar palabras > 4 letras (4 % → 100 %);
  `restype` de ctypes sin declarar (las puntuaciones float llegaban como int basura); "mejor giro" (max)
  en vez de patrón de diferencias (suma): paisaje accidentado, el recocido no bajaba de −5,15 (verdad −4,36);
  temperatura demasiado baja (T0 2 → 40); fase 2 premiaba ramas paradas en p = 0 (penalizar lo no leído).
- **Controles positivos**: fase 1 recupera el anillo entero en 8/10 textos (la, la_rit, osp_xv, osp_med,
  gmh, it, ca, enm sí; un osp_xv y un gp no: la verdad puntúa mejor pero ni un haz de 10000 la alcanza).
  Ataque completo 100 % con n = 1-4 alt, odo, cada 2-3 palabras cuando la fase 1 acierta. ~4-10 s/página.
  Modo palabras con `alt:eM`: 100 % (cada 3).
- **Voynich (humo, f105r, la_rit)**: espacio cifrado → tiras larguísimas sin espacios; cada 3 palabras →
  "tuum ita … aqua …" entre galimatías. Campañas: `anillos` +7680 (alt:e2/e3/e4), `anillos_espacio` 2880.

### E31 · Casi hallazgo #24250 de `brutal` (2026-12-06) · `results/verificaciones.md`
- f103r, apr_todo, rev, gp, multi: legibilidad 0,81 vs 0,43 de los controles, word_z 1,4. Verificado en 6
  páginas: legibilidad aguanta (0,66-0,74) pero word_z ≤ 0,9 y "que" ~100 veces por página → artefacto de
  sílabas multiletra. Lección: en multiletra, que la legibilidad aguante en otras páginas Currier B NO basta
  (comparten estadística); el criterio de palabras distintas (word_z ≥ 2) es el que separa.

### E32 · Clave común a un grupo de páginas (2026-12-06) · campaña `comun`
- **Pregunta** (usuario): "varios símbolos = una letra, pero igual para todo el manuscrito, ¿lo hemos
  atacado?". Los grupos fijos (verbose, apr_todo) sí; pero cada página se resolvía con SU clave y solo
  después se comprobaba en otras (`verify`). Nunca se había optimizado UNA clave para muchas páginas.
- **Método**: páginas virtuales (`search._add_combos`, `pages.yaml: combos`): líneas intercaladas de todas
  las páginas del grupo hasta ~4000 glifos (el motor admite 4096 símbolos). Grupos: C_recetas1
  (f103r-f106v), C_recetas2 (f107r-f116r, muestra independiente para validación cruzada), C_farmaciaA
  (farmacia + f58r/v). Esquemas verbose/apr_todo/glyph_i/glyph (1930-4062 símbolos), modos homo/homonull/
  mono, 10 lenguas, fwd/rev, 2 controles, 40000 iteraciones, beam+sa. 1440 trabajos, tras `brutal`.
- Señal esperada si fuera real: la misma lengua y claves parecidas en C_recetas1 y C_recetas2.

### E33 · Claves-palabra ("amor", "deus"…) y cuadrado de Polibio (idea del usuario, 2026-12-06)
- **Algoritmos de la época con palabra clave**: alfabeto mezclado por clave (caso particular de mono/homo;
  inútil como atajo sin saber el orden del "alfabeto" de glifos), polialfabético con clave (Bellaso 1553;
  cubierto por `alberti`, desplazamientos libres, periodos 2-7), columnar con clave (cubierto por `pum`:
  todas las permutaciones 2-8) y Polibio con clave.
- **Polibio** (`scripts/analisis/polibio.py`, `results/polibio.md`): cada letra = par fila/columna. Voynich:
  50 % de palabras de longitud par (Polibio: 100 %), 212-339 tipos de par (Polibio: 22-25 incluso con el
  desfase equivocado), h1 5,5-6,2 bits (letras 3,9). **Descartado**; no cabría además en el motor (64 símbolos).
- **¿La clave hallada es una palabra?** (`scripts/analisis/claves_periodicas.py`, automático en
  `resumen_campana.py` para period > 1): desplazamientos → letras con 24 giros × 2 sentidos × rotaciones
  contra 64.955 formas de 2-7 letras. Control positivo: recupera amor/deus/dios/maria. **Azar**: una clave
  aleatoria coincide con alguna palabra el 97-100 % de las veces con 2-4 letras, 33 % con 5, 2 % con 6, 0 %
  con 7 → una clave corta NO es indicio por sí sola; solo si aparece más en reales que en controles o si
  tiene ≥ 6 letras. Se aplicará a `alberti` al terminar.

### E34 · Caída en cadena por los hallazgos de anillos (2026-12-06)
- `anillos_espacio` produjo 7 "hallazgos" con legibilidad NEGATIVA (−0,34…−0,98) "mejor" que un control aún
  peor (−1,04), sobre 33-90 letras descifradas de toda una página: artefactos. Al archivarlos,
  `archive._render` falló (la clave de anillos son posiciones con 255 = sin asignar) → `vms search` se caía
  en `evaluate_findings` y la cadena SALTABA EN SILENCIO a la siguiente campaña (`anillos_espacio`,
  `anillos` y `cribs_anagram` quedaron a medias; ningún resultado perdido).
- Arreglos: criterios de cordura en `findings` (`min_legibility_abs: 0.0`, `min_plain_len: 200`);
  `archive` tolera claves de anillos (sin lectura con espacios ni verify); vigía avisa de Tracebacks en
  `state/search_*.log` recientes; timeout SQLite 30 → 120 s (un "database is locked" antiguo en
  `aprendido` al crear el índice E27). Cadenas relanzadas con lo pendiente primero.
- Lección: TODO criterio relativo necesita un suelo de cordura; y una cadena no debe avanzar en silencio.

### E35 · Galería de revisión humana (petición del usuario, 2026-12-06) · `results/revision/`
- Preocupación del usuario: que un descifrado CERCANO (legible a medias) quede fuera por los umbrales.
  Nada se borra (todo está en la DB y en `results/campanas/*.csv`); los criterios solo marcan "hallazgos".
- Nuevo criterio pensado para el ojo, independiente de los cuadrigramas: COBERTURA = % de letras que se
  trocean en palabras reales de ≥ 4 letras de la lengua (programación dinámica, léxico de 20.000 formas),
  frente a sus controles. Calibración: latín real 87 %, letras barajadas 8 %, latín con 30 % de letras
  erróneas 21 % (un descifrado a medias SÍ destaca). `scripts/analisis/revision.py <campaña>`.
- Resultado (7 campañas): Δcob medio entre −2,8 y +2,5 pt; los mejores son bucles de palabras frecuentes
  ("QUER AQUE QUERA…", "NONO NONO", "EINN EINN", "UNDE ALLEN"), no frases. Se revisará cada campaña al acabar.

### E36 · Guardián térmico también en los anillos (2026-12-06)
- La CPU llegó a 83 °C (umbral de pausa 82) durante `anillos`: `rings.run` (ThreadPool + ctypes) no pasaba
  por `CpuGuard`. Añadido el mismo protocolo (pausa a `cpu_safety.max_temp`, reanuda a `resume_temp`)
  antes de cada tanda de 88 trabajos (~25 s). Pico puntual: 79 °C un minuto después. Cadena CPU relanzada.

### E37 · Francés medio (`fr`) (sugerencia del usuario, 2026-12-06)
- Lengua de cultura (corte, medicina, alquimia) en 1400-1500; faltaba. Apóstrofes: `normalize_words` los
  trata como separador (`l'ame` → `l ame`); como los espacios se ignoran, en el texto continuo da `lame`.
- Corpus (fr.wikisource, transcluido desde "Page", ns 104): Le Ménagier de Paris t. 1 (h. 1393, tratado
  doméstico con recetas; el t. 2 no está transcrito), Froissart (Buchon 1835, 300 págs) y Livre du Chevalier
  de La Tour Landry (1371-72). Villon descartado: la edición es sobre todo comentario moderno. 477.090
  palabras, 2.040.804 letras; techo −4,243, suelo −6,479. Palabras clave fuera del top-300: eaue, herbe.
- Trampas: (1) primera descarga vacía (transclusión) → ns 104; (2) la caché de `fetch` se identifica por el
  NOMBRE de la fuente: para re-descargar sin borrar, renombrar la fuente (los ficheros vacíos antiguos
  quedan en data/raw/corpus/fr/, sin uso).
- Replanificadas todas las campañas (+7772 trabajos, de ellos 316 candidatos nuevos de `pum` para otras
  lenguas); cola reordenada por duración (los restos en francés de campañas acabadas van primero).
- Petición del usuario: pasar por el francés lo YA procesado cuanto antes. Las campañas a medio procesar
  (posicional, multi, anagram, anillos, brutal) cogían el francés al final (orden por id) → sus trabajos `fr`
  pendientes se movieron a campañas gemelas `<c>_fr` (misma configuración, `langs: [fr]`; campaign + prefijo
  de jkey). `plan_campaign` salta `fr` en una campaña si existe su `<c>_fr` (sin duplicados). Orden: rápidas
  (cribs_anagram, anillos_espacio, cribs, aprendido, explore) → posicional_fr, anillos_fr, anagram_fr,
  multi_fr, brutal_fr (~1,3 h en total) → resto por duración.

### E38 · Balance del francés y control "palabras barajadas" para los anillos (2026-12-06)
- **Francés en lo ya procesado** (ΔL medio fr / resto, puesto del francés): posicional +0,103 / +0,031
  (1.º de 10; 10 de 24 con ΔL ≥ 0,15 pero NINGUNO con word_z ≥ 2), brutal −0,001 / −0,010 (1.º),
  anagram −0,039 / −0,042 (3.º), anillos −0,170 / −0,138 (9.º), multi −0,039 / +0,004 (10.º). Mejores de
  brutal_fr: "… TAILLEUR … TUEE … AILES … TUES …" (sopa de terminaciones). El francés tiende a quedar
  arriba en homofónico/posicional (ortografía con mucha `e` y terminaciones repetidas), sin palabras.
- **7 "hallazgos" de anillos (modo palabra)**: bucles del diccionario ("ALLI … ALLI …", "CELLE CELLE",
  "RARA RARA", "TANT QUANT TANTA"). Causa: el solver fuerza palabras del diccionario y el Voynich REPITE
  palabras enteras; el control markov1 (glifo a glifo) no repite palabras → control injusto para este
  método. Nuevo control `wshuf` (mismas palabras del Voynich en orden aleatorio; `extra_controls` en las
  campañas de anillos, +19008 trabajos): un giro real se rompe al desordenar; la mera repetición no.
  Los hallazgos de anillos quedan pendientes de superar también a `wshuf`.
- **Primer veredicto (#72729, anillos_fr, f111r, 3 anillos, cada 4 palabras)**: real 0,52 · wshuf 0,33-0,35 ·
  markov 0,09-0,11 · real invertido −0,11 → la repetición de palabras explica casi todo; queda +0,17.
  **Verificación nueva `rings.verify`** (misma clave en otras páginas probando los ≤ 384 arranques del
  disco; lo mismo con páginas de palabras barajadas): f111v, f112r, f105r, f58r, f103r → real = barajado
  (Δ −0,004…−0,006). La clave no capta el orden de las palabras → artefacto de repetición/agrupación local.
  `archive` incluye ya esta verificación en todo hallazgo de anillos.

### E39 · `posicional`: ventaja sistemática sobre markov1 → control de palabras barajadas (2026-12-06)
- `posicional` (desplazamiento libre según la posición dentro de la palabra, mono): ΔL medio +0,058, real
  > control en el 74 %, 43 con ΔL ≥ 0,15, en TODAS las lenguas (primera campaña así). Pero word_z ≥ 2 solo
  2 % y cobertura de palabras +1,5 pt. Hallazgo #13625 (f105r, glyph_i, rev, gl_pt_xv): "DOTE … TETO …
  DOTE …"; verify: f2r −0,93, f26r −0,44, recetas 0,17-0,23, word_z ≤ 1,8 → artefacto.
- Causa probable: los glifos del Voynich tienen posiciones casi fijas dentro de la palabra; el modelo
  posicional lo aprovecha y markov1 solo reproduce parte de esa estructura → control injusto para este
  método (como en los anillos, E38). Añadido `extra_controls: [wshuf]` (palabras intactas, orden aleatorio)
  a posicional, posicional_fr, slots y posicional_progresivo (+2112 trabajos). posicional se recalcula ya.
- **Resultado con wshuf** (224 reales): vs markov1 +0,056 (73 %), vs wshuf **+0,067 (77 %)**, vs el mejor
  **+0,043 (65 %, 29 ≥ 0,15)**; wshuf − markov = −0,011. El barajado NO explica la ventaja: depende del
  ORDEN de las palabras. Igual en las 10 lenguas → más probable una propiedad del Voynich (dependencia
  entre palabras vecinas / efectos de línea) que un descifrado. Siguiente prueba: control `lshuf` (barajar
  solo DENTRO de cada línea; conserva qué palabras van juntas y el orden de líneas): si la ventaja cae,
  depende del orden exacto de vecinas; si no, de estructura a mayor escala (líneas/párrafos).

### E40 · ¿Escrito en espejo? (sensación del usuario, 2026-12-07)
- Ya cubierto: `rev` (página entera de derecha a izquierda = escritura en espejo) en 16 de 22 campañas;
  `wordrev` (cada palabra invertida) en `explore`. La FORMA en espejo de los glifos no importa: la
  sustitución trata cada glifo como un símbolo; los glifos compuestos se agrupan ANTES de invertir.
  `anagram`/`cribs_anagram` no necesitan `rev` (bolsa de letras por palabra).
- Huecos cerrados: `rev` añadido a `transp` (+3168) y `pum` (+3520); `wordrev` a `comun` (+396) y a `pum`
  (+3520). Ejemplo del usuario "roidufrance" → "ecnarfudior" = `rev` (texto entero invertido); `wordrev`
  daría "iorudecnarf" (cada palabra invertida, orden normal).
  (Espejo "por línea" —cada línea de derecha a izquierda, líneas de arriba abajo— difiere de `rev` solo en
  las uniones de línea: efecto despreciable con cuadrigramas.) Cola reordenada por duración.

### E41 · ¿Hay léxico en el Voynich? Hipótesis "cada palabra = una sílaba" (2026-12-07)
Análisis de CPU (segundos), a partir de lo asentado (predecibilidad, palabras rígidas, variantes a 1 glifo,
orden de palabras relevante en `posicional`). `scripts/analisis/fronteras.py`, `familias.py`, `generador.py`.
- **Dependencia a través del espacio** (MI último glifo → primero de la siguiente, menos barajado por línea):
  Voynich B 0,24 bits, A 0,13; lenguas (palabras) 0,02-0,09 (it/fr las más altas); sílabas de las lenguas
  0,16-0,38. Relativa a la MI dentro de palabra: Voynich 0,08-0,15 ≈ it/fr (0,11-0,12).
- **Familias de variantes a 1 glifo**: agrupar fusiona el 44-47 % de los tipos del Voynich (lenguas 11-26 %),
  pero un Markov-2 sintético del Voynich ya fusiona 37-40 %: la mayor parte sale de la estructura de glifos.
- **Huella del léxico** (TTR real / TTR de un generador Markov-2 de glifos con las mismas transiciones): lenguas
  0,42-0,74 (el léxico repite palabras más que el azar); **Voynich 0,95-0,99 (ninguna huella)**. Cifrados
  verbosos deterministas de una lengua: 0,33-0,59 (la huella sobrevive); verboso con homófonos al azar
  0,72-0,86 pero TTR 0,43-0,62 (≫ Voynich 0,27-0,34). Ningún verboso "palabra → palabra cifrada" encaja.
- **Sílabas como unidades**: cociente 0,81-0,90, top10 16-28 % (Voynich 17 %), dependencia entre unidades
  0,16-0,38 bits (Voynich 0,13-0,24) → encajan; TTR 0,10 (Voynich 0,27-0,34) → haría falta ~3 grafías por
  sílaba, lo que casa con las variantes a 1 glifo. Estructura de palabra prefijo-raíz-sufijo ~ ataque-núcleo-coda.
- **Hipótesis nueva**: "silabario verboso homofónico": cada palabra del Voynich = una SÍLABA escrita con un
  grupo de glifos (con 2-3 variantes). Explica a la vez: ausencia de léxico, dependencia entre "palabras",
  variantes, baja entropía y estructura rígida. Siguiente: solver palabra-tipo → sílaba (homofónico de
  alfabeto grande) con modelo de sílabas, control positivo sintético y controles Markov-2/wshuf.

### E42 · Ataque por patrón de repeticiones a las palabras más largas (idea del usuario, 2026-12-07)
- `scripts/analisis/patrones.py`, `results/patrones.md`. Isomorfos (sustitución biyectiva) buscados en el
  TEXTO CONTINUO de 11 lenguas (sin espacios: el tramo puede cruzar palabras, por si los espacios engañan).
- Las palabras más largas (15-20 glifos) son hápax con pinta de varias pegadas (`daiinotaldordaim` = daiin
  otal dor daim). Coincidencias: prácticamente 0 en todas las lenguas — pero el control barajado también:
  con ≥ 15 glifos cualquier patrón es demasiado específico (sin poder discriminante).
- Con las 150 palabras de 9-11 glifos más frecuentes: coincidencias reales / barajadas = **0,63-0,82 en las 11
  lenguas** (< 1): los patrones de repetición del Voynich (glifos dobles ii/ee, finales que repiten el inicio)
  encajan PEOR con cualquier lengua que los mismos glifos al azar. Con sustitución simple sería > 1.
- Conclusión: vía cerrada para sustitución simple/homofónica débil (coherente con todo lo anterior); no
  aplicable al silabario (E41: una palabra larga sería una sílaba ornamentada o varias pegadas).

### E43 · La ventaja de `posicional` era un artefacto de DIRECCIÓN de los controles (2026-12-07)
- Con los tres controles (markov1, wshuf, lshuf): real vs mejor control +0,038 (62 %) en conjunto, pero
  separando por dirección: **fwd −0,024 (33 %)** y **rev +0,100 (90 %)**. Los controles se generaban SOLO en
  `fwd`; los reales `rev` se comparaban con controles no invertidos. Con un modelo que depende de la posición
  dentro de la palabra, invertir convierte el FINAL de palabra del Voynich (92 % en 5 glifos) en la posición 0,
  muy restringida, que el modelo aprovecha y que los controles fwd no tienen. En fwd (comparación justa) lo
  real pierde. Trampa adicional: una consulta con alias SQL mal emparejado dio "Δ +0,000" (revisado a mano).
- Arreglo: `controls_all_dirs: true` (controles también en cada dirección) en posicional, posicional_fr,
  slots y posicional_progresivo (+4344 trabajos); `evaluate_findings` empareja por dirección cuando existen
  controles de esa dirección. Para modelos sin posición (sustitución, homofónico) la asimetría es despreciable.
- **Lección**: el control debe compartir TODA transformación del real que interactúe con el modelo (dirección,
  orden de palabras, estructura por posición).
- **Veredicto final** (controles de la MISMA dirección): fwd ΔL −0,024 (33 % > 0, 0 con ≥ 0,15, n=120); rev
  +0,005 (59 %, 0 con ≥ 0,15, n=117; antes +0,100 frente a controles fwd). 0 hallazgos. `posicional` sin señal.

### E44 · Solver "palabra = sílaba": identificabilidad (2026-12-07, en curso) · `voynich/syllab.py`
- Homofónico de alfabeto grande (tipo de palabra → sílaba), recocido incremental en C++ (`cpu/syllab.cpp`).
  Control positivo: latín real (20.000 sílabas, 1054 tipos) cifrado con un silabario inventado.
- Solo bigramas de sílabas: acierto 7 %; la clave hallada puntúa MEJOR que la verdadera (−2,03 vs −2,07):
  modelo insuficiente. + cuadrigramas de LETRAS sobre el texto pegado: (1) sin centrar, el optimizador prefiere
  sílabas cortas (0,3 %); (2) centrados en el techo: el texto "suena" a latín ("quibus non est quis sum") pero
  acierto 8 % y la clave falsa puntúa −1,40 frente a −2,00 de la verdadera: con homófonos libres el optimizador
  fabrica un latín MÁS típico que el real → NO identificable.
- **Biyectivo** (cada tipo una sílaba distinta): la verdadera puntúa mejor (−2,00 vs −2,64) → el modelo SÍ
  identifica; falla la búsqueda (12 %, óptimo local). Búsqueda ×7 (40 M pasos, 33 min): sin mejora (10 %,
  −2,62). Solo los tipos más frecuentes (resto desconocido): top-60 15,5 %, top-150 4,5 %.
- **Conclusión**: el control positivo NO funciona con recocido; no se lanza sobre el Voynich (un solver que no
  recupera un texto conocido no puede dar veredicto). Para retomarlo haría falta otro método de búsqueda para
  alfabetos de miles de símbolos (muestreo de Gibbs / EM bayesiano tipo Ravi & Knight, con prior que controle la
  homofonía) y/o fijar los homófonos a priori con las familias de variantes (E41). Queda en "Pendiente / ideas".
- Implicación: si el Voynich fuera un silabario con homófonos libres, ni siquiera con el texto entero se podría
  confirmar por este método; hay que restringir la homofonía (p.ej. agrupar a priori las variantes a 1 glifo
  en familias, E41, y resolver biyectivo sobre familias).

### E45 · Occitano y neerlandés medio en todas las campañas, priorizados (2026-12-07)
- Petición del usuario: añadir las dos lenguas, pasar por ellas todo lo ya hecho y priorizarlas.
- Corpus: `oc` (Wikisource multilingüe, `lang: mul` añadido a fetch; 168 textos: trovadores de los s. XII-XIII
  + Libre de Memorias 1389-1390 + Querimònia/costumbres; excluidos los gascones de los s. XVI-XIX): 48.086
  palabras, 198.032 letras, techo −4,379 suelo −6,164. `dum` (nl.wikisource: Der Naturen Bloeme, Reynaerde,
  Karel ende Elegast; Rijmbijbel y Esmoreit/Gloriant vacíos): 116.724 palabras, 521.214 letras, techo −4,017.
  Palabras clave del neerlandés en forma normalizada (van → uan, sijn → siin).
- Campañas gemelas `<c>_nuevas` (langs [oc, dum]) de las 17 campañas base, +20.312 trabajos (10.156 por lengua),
  delante de todo lo pendiente. `search.twin_langs(name)` generaliza la exclusión de E37 (`_fr`) a cualquier
  gemela; `vms pum scan --campaign`. Fetch: opción `titles`/`prefixes` explícitos.
- Trampa: `anillos_espacio_nuevas` cayó al arrancar: 22 hilos generaban a la vez `quad25.npy` de la lengua nueva
  y uno lo leyó a medio escribir → `rings.quad25`/`diff25` con cerrojo y escritura atómica (tmp + rename).
- Trampa 2: `cribs_anagram_nuevas` cayó en los dos trabajadores: la palabra clave occitana "joi" tenía una J (el
  alfabeto normalizado no la tiene; i=j) y `evaluate_anagram` hace `to_ids` de las palabras clave → KeyError.
  Corregido a "ioi"; comprobadas TODAS las palabras clave y unidades de las 13 lenguas (unidades `dum` ij/ver →
  ii/uer en la configuración, el modelo ya las normalizaba). Lección: validar palabras clave al añadir lengua.
- **Primer balance** (6 campañas): 0 hallazgos; neerlandés medio en la zona media/baja; occitano 1.º en `cribs`
  (+0,055) y `aprendido`, pero sus mejores (f111r rev) eran sopa de sílabas ("DEUER el DAUER sen AIRS…") con
  word_z negativo. Sospecha: el corpus occitano era el más pequeño (198 k letras) → modelo escaso → controles muy
  bajos → Δ inflado.
- **Corpus occitano ampliado** (petición del usuario): +67 textos de Wikisource (Peirol, Lo Dalfin, Pèire Rotgièr,
  crónica del s. XV de Arnaud Esquerrier…) + Raynouard, *Choix des poésies originales des troubadours* t. 2-5
  (archive.org, OCR; líneas con pinta de francés —notas del editor— filtradas: 4464 de 54318). 753.923 palabras,
  **2.911.287 letras** (×15); techo −4,157, suelo −6,181. `quad25` del occitano regenerado (el antiguo apartado como
  quad25.old.npy). Los 4520 trabajos occitanos ya hechos vuelven a pendientes (checkpoint de la GPU con occitano
  antiguo apartado como batch_antes_oc_ampliado.npz) y se repiten con el modelo nuevo, primero en la cola.
- **Balance con el occitano grande** (7 campañas): ya no destaca en `explore` (12.º), `aprendido` (8.º) ni anillos
  (10.º-13.º). SÍ queda 1.º en las de ANAGRAMAS: cribs_anagram +0,025 (79 % > 0; antes 12.º), anagram +0,021 (72 %),
  cribs +0,026 (69 %), mientras el resto de lenguas pierde. Pero Δ pequeños (+0,06-0,09 los mejores), solo palabras
  cortas y frecuentes (per, tan, mas, que, dieus, sos) y texto sin sentido ("arue arue tees iuse…"). Explicación: el
  corpus ampliado es casi todo poesía de trovadores (Raynouard) con muchas palabras cortas repetidas; el puntuador
  de anagramas (bolsas de letras por palabra) encaja más fácil con ese vocabulario. Efecto técnico, no señal.
  Neerlandés medio: zona media, sin nada destacable. 0 hallazgos con oc/dum.

### E46 · Lectura por forma y letras en espejo; César + reordenación fija dentro de palabra (2026-12-08)
- Idea del usuario: el escriba dominaba los símbolos (sin tachones) y algunos parecen letras latinas invertidas (d, p).
  EVA ya es una transliteración por parecido visual; leerla "tal cual" y con espejos (d↔b, p↔q, y↔g, s↔z), sin
  búsqueda: legibilidad latín −0,46…−0,47, romances −0,16…−0,36, inglés hasta +0,17 (por los dígrafos ch/sh/th);
  sustitución al azar −0,69 de media. Galimatías: el parecido con letras latinas puede indicar cómo se diseñó el
  alfabeto, no la clave.
- César + reordenación FIJA dentro de cada palabra (p. ej. 1-3-2-4-5-7): cubierto por el puntuador de anagramas (bolsa
  de letras por palabra, cualquier permutación) con mono/homo; control positivo 100 %; campañas anagram y
  cribs_anagram sin señal (real > control 9-11 %; occitano aparte, E45).
- Imágenes multiespectrales (2024, mencionadas por el usuario): anotada como idea para la revisión final un análisis
  de imagen que compruebe si la transcripción EVA junta glifos distintos o separa variantes (relevante para homófonos).

### E47 · El Voynich no repite FRASES (2026-12-08) · `scripts/analisis/formulas.py`, `results/formulas.md`
- Secuencias de 3-4 palabras repetidas ≥ 3 veces, mismo número de unidades (34.111): Voynich 13 (3-gramas) / 0
  (4-gramas); lenguas por palabras 192-998 / 20-391; lenguas por SÍLABAS 496-1806 / 87-1298. Primera palabra de
  párrafo: 576 distintas en 740 (sin fórmula tipo "Recipe"); suelen empezar por gallows p/t (¿mayúscula?).
- Agrupando variantes a 1 glifo (familias E41): Voynich 13 → 297 (3-gramas), 0 → 2 (4-gramas); lenguas +10-40 %.
  Controles: sintético Markov-2 de glifos (sin frases) 2-3 → 226-235 y 0 → 0; Voynich con palabras barajadas 0 → 77.
  → el salto al agrupar es sobre todo efecto de agrupar; queda estructura LOCAL (297 vs 77; ≈ sintético +30 %) pero
  ninguna frase repetida de 4 palabras.
- **Conclusión**: ningún texto real (palabras o sílabas, 7 lenguas) carece así de expresiones repetidas.
  **Debilita mucho la hipótesis "palabra = sílaba" (E41)** y cualquier cifrado que conserve las palabras del claro.
  Junto a la ausencia de huella de léxico (E41), apunta a un texto generado a nivel de glifos con reglas locales y
  copia de palabras cercanas con variaciones (autocopia, E12). No prueba ausencia de significado, pero si lo hay, no
  está codificado palabra a palabra.

### E48 · `alberti_nuevas`: el óptimo NO usa desplazamientos (2026-12-08)
- 0 hallazgos; real > control 41 %, ΔL −0,023. Al revisar las claves: TODAS las configuraciones (periodos 2-7,
  oc y dum, reales y controles) guardan desplazamientos [0,0,…]. No es un fallo: el kernel deja fijo shift[0]=0 y
  mueve los demás (control positivo Alberti p3 repetido hoy: 100 %); si el texto no tiene estructura periódica el
  óptimo es "todos iguales" = monoalfabético. Resultado: el Voynich no muestra estructura de polialfabético
  periódico (coherente con la entropía, E16).
- Trampa evitada: `claves_periodicas.py` contaba esas claves degeneradas como coincidencias (100 % en p2-4 "por
  azar"); ahora las separa en una columna "sin desplazamientos" y solo busca palabras en claves no degeneradas.

### E49 · Dialectos Currier A y B: mismo sistema, no dos claves (2026-12-08) · `scripts/analisis/dialectos.py`
- Top-300 de A presente en B: 79 % (mitades de A 86 %, de B 96 %; latín vs latín 66 %, castellano XV vs antiguo 69 %,
  catalán vs occitano 44 %, italiano vs latín 14 %). Correlación de rangos A-B +0,42 (dentro de dialecto +0,55/+0,65).
- A y B usan las MISMAS palabras con distintas preferencias (tema, estilo o escriba); descarta "misma lengua con dos
  claves/ortografías distintas".

### E50 · Rachas de palabras con el mismo final (observación del usuario en f2r/f3r, 2026-12-08) · `scripts/analisis/finales.py`
- Pregunta: ¿las tiradas de palabras que acaban igual (el "2" = EVA `r` tras `o`/`a`; `y`; `n`) son anómalas?
- Finales del Voynich muy concentrados: A `y` 32 %, `l` 19 %, `r` 17 %, `n` 16 %; B `y` 45 %, `n` 17 %, `r` 14 %, `l` 14 %
  (latín `t`/`s` 18 %, `m` 15 %; castellano XV `e` 21 %, `a` 19 %, `o` 18 %, `s` 16 %).
- Pares vecinos con el mismo final: A 24 %, B 30 % (lenguas 10-21 %), pero barajando dentro de la página ya sale 21 %/29 %:
  casi todo se explica por el **inventario pequeño de finales**. Exceso por vecindad 1,05-1,12 (romance 1,14-1,21,
  latín ritual 1,25, alemán/inglés < 1): del tamaño de una concordancia (rosa alba, las hojas largas), no mayor.
- Conclusión: lo que se ve es real y se explica casi entero por los pocos finales. El exceso es compatible con una
  lengua flexiva, pero NO descarta un texto generado (un autocopista también lo daría): la medida no discrimina.

### E51 · ¿Los finales son abreviaturas de escriba? Comprobaciones previas (2026-12-09) · `scripts/analisis/abreviaturas.py`
- **A favor (posición)**: `y` se coloca como el "9" latino: final 74 % (A) / 88 % (B), inicial 13 / 6 %, medio solo 11 / 5 %.
  `m` y `n` son casi exclusivamente finales (92-98 %).
- **En contra (cantidad)**: -us cierra el 6 % de las palabras latinas y con-/cum- abre el 2 %; la `y` cierra el 32-45 %.
  "9" = -us literal NO cuadra; tendría que ser un signo genérico de "aquí falta la terminación".
- **En contra (final dictado)**: H(final|glifo anterior)/H(final) = 0,49 (A) / 0,37 (B); lenguas 0,62-0,75, abreviadas o no.
  El último glifo no se elige libremente: lo impone el anterior (-dy, -ey, -iin, -ar, -ol).
- **En contra (entropía)**: abreviar SUBE h2 (latín 3,48 → 3,69 suave → 3,75 suspensión total); el Voynich está en 2,3-2,6.
  Como capa única queda descartada; solo cabe encima de una capa verbosa.
- Consecuencia para el ataque (pendiente, al acabar la cola): la unidad de terminación no debe ser el último glifo sino
  la **rima entera** (-dy, -edy, -aiin, -ar, -ol…) = una terminación (-us, -um, -is, -orum…); el resto, sustitución.

### E52 · Campaña `comun_nuevas` (clave común, occitano y neerlandés medio; 2026-12-09) · `results/resumen_comun_nuevas.md`
- 360 trabajos, 216 reales: **0 hallazgos**. ΔL media −0,034 (45 % supera a su control = azar), Δwz −0,34.
- Lo más alto (dum · apr_todo · homonull en C_recetas2, +0,26 a +0,31) sale igual en las TRES direcciones y sin palabras
  (wz −0,4 a 1,1): control flojo, no señal. El texto es un bucle ("eeneinadeedisen…").

### E53 · Campaña `brutal_nuevas` (26 páginas Currier B, occitano y neerlandés medio; 2026-12-09) · `results/resumen_brutal_nuevas.md`
- 1248 trabajos: **0 hallazgos** (46 % supera a su control = azar). Lo más alto (dum, glyph, rev, homo en 5 páginas, +0,27
  a +0,36) son bucles "senenen" con word_z negativo. #118474 (f105v, oc, rev; wz 4,6): con su clave fija en otras 8
  páginas wz cae a −0,7…0,5 → descartado.

### E54 · Cada palabra = 1-3 letras, clave única para todo el manuscrito (2026-12-09) · `voynich/pareja.py`, `scripts/pareja.py`
- Hipótesis (pariente del cifrado Naibbe, Greshko, Cryptologia 2025, pero sin dar por conocida la tabla): principio de
  palabra = una letra, rima = otra, con homófonos; palabra que es solo rima = una letra. ~200 símbolos, ~40.000 letras.
- **Solver nuevo** (C++, texto y alfabeto sin límite). **Control positivo 100 %** en 25 s con 165 símbolos; también con 4.000
  palabras, 20-30 % de símbolos equivocados, 35 % de huecos (98 %) o lengua emparentada (occitano con modelo catalán 97 %).
  Alemán: 100 % pero solo una minoría de arranques llega (mediana 0,10) → ahí mirar el mejor arranque, no el acuerdo.
- Qué costó: (1) con bigramas la clave verdadera NO es el óptimo (por eso falló el EM/HMM); (2) los cuadrigramas con
  suelo duro se atascan → condicionales interpolados + entropía con peso 1; (3) trampa "principio = consonante, final =
  vocal" (53 % de acierto, siempre la misma) → repartir las letras POR TABLA. **Vale para los demás ataques con clave común.**
- Criterio: acuerdo entre arranques (1,00 si hay solución; 0,1-0,4 si no) + Δ frente a wshuf/markov. La legibilidad sola
  no decide (los controles falsos llegan a ~0,5).
- Voynich (`results/pareja.jsonl`): troceo `par` en Currier B, 13 lenguas × fwd/rev/wordrev = 39 configs: acuerdo
  0,04-0,55 (como los controles, 0,04-0,50) y Δ legibilidad −0,13…+0,10 → **sin señal**. Faltan A, todo y los troceos tri/apr/palabra.

### E55 · El final de palabra es una terminación abreviada (idea del usuario: el "9"; 2026-12-09) · `voynich/termin.py`, `scripts/termin.py`
- Raíz glifo a glifo (homófonos) + final = terminación de 2-3 letras de la lista de la lengua (40 más frecuentes); palabras
  que son solo final = palabras cortas. Dos cortes: `rima` (-edy, -aiin, -ol: lo que aconseja E51) y `ult` (solo el
  último glifo: el "9" literal). En espejo (rev/wordrev) la lista es la de PRINCIPIOS de palabra (con-, per-...).
- **Control positivo 96-97 %** (latín, castellano XV, occitano; también con 6.000 palabras). Voynich en marcha.

### E56 · Grupo de glifos = letra, clave única para todo el manuscrito (2026-12-09) · `scripts/pareja.py --splits esq:...`
- Repite la hipótesis verbosa/homofónica (verbose, apr_todo, glyph_i, glyph) con el solver de E54 y TODO el texto de A o B
  (40-80.000 símbolos) en vez de página a página. Control positivo 100 % (33-58 símbolos, hasta 15 % de errores). En cola.
- Las tres (E54-E56) van en `scripts/cola_texto.sh` (en serie, reanudable, 8 hilos con nice). Para parar: matar por PID
  `cola_texto.sh` y su python; no necesita checkpoint. Para reanudar: `setsid nohup scripts/cola_texto.sh &`.

### E57 · Fallo del lector corregido: los cortes por dibujos pegaban palabras (2026-12-10) · `voynich/ivtff.py`
- `<->`/`<~>` (línea cortada por un dibujo) se borraba sin dejar espacio: 525 uniones en A (5 % de palabras), 225 en B
  (1 %). Las páginas sosas/recetas no tienen ninguna → campañas casi intactas. E50, E51 y fronteras repetidos: mismas
  conclusiones (la `y` sale aún más "final": solo 2-5 % en medio). E54/E55 de Currier A, borrados y repetidos.

### E58 · Nombres de plantas en la primera palabra del herbario (2026-12-10) · `scripts/plantas.py`, `results/plantas*.md`
- Previo: 96 % empiezan por p/t/k/f (10 % en el resto); sin esa letra parecen una palabra más. Palabras propias de una
  página repetidas en ella: 8 en 129 páginas (azar 3,7 ± 1,9): la planta no se nombra de forma repetida.
- Ataque (56 plantas × 10 lenguas a mano, clave homofónica única; eva/glyph, normal/espejo): control 100 % si el 60 % de
  las palabras son nombres; FALLA con un 30 %. Voynich: z entre −2,9 y +2,7 en 40 variantes = azar (máx. fr/it en espejo,
  eva, +2,7/+2,6, con descifrados distintos). **Sin señal**, aunque no descarta que solo unas pocas lo sean.

### E59 · Campaña `transp_nuevas` terminada (2026-12-10): 0 hallazgos (el único, #113327, descartado).

### E60 · Glifos que no valen nada (idea aceptada por el usuario, 2026-12-10) · `voynich/nulos.py`, `scripts/nulos.py`
- **Pregunta**: ¿hay glifos de adorno o relleno que ensucian todos los ataques? (E58: las letras altas iniciales parecen adorno.)
- **Método**: clave ÚNICA por sección (A, B); cada glifo = letra o NULO (tope 35 % del texto), homofónico. La puntuación es la
  verosimilitud exacta: un nulo aporta 0 → no hace falta penalización. Esquemas `glyph^` (distingue primer/último glifo de
  línea, que pueden ser adorno solo ahí) y `verbose`; 3 direcciones × 13 lenguas; controles wshuf y markov.
- **Control positivo**: latín + 34 homófonos + 6 nulos (20 % del texto): **100 %**, los 6 nulos exactos, 6-7 de 8 arranques.
- **Criterio**: aquí el acuerdo entre arranques (`ac2`) NO basta: con ~37 símbolos los arranques pueden converger al mismo óptimo
  falso (visto: verbose/A/fwd/osp_med `ac2` 1,00 con puntuación −0,100; controles −0,104/−0,110). Exigir además puntuación
  claramente > 0 (control positivo +0,33; < 0 = peor que no leer nada).
- Resultado: en curso (`results/nulos.jsonl`, `state/nulos.log`).

### E61 · Cada palabra es un número y cada número una letra (idea aceptada por el usuario, 2026-12-10) · `scripts/numeros.py`
- **Descartado un primer solver** (valor de la palabra = suma de los valores de sus glifos, módulo 24): control positivo 15-20 %
  (el paisaje es abrupto). No reintentar: lo de abajo lo engloba.
- **Método**: cada palabra DISTINTA es un símbolo (~1.600-2.000) y varias pueden valer la misma letra. Si la hipótesis fuera
  cierta saldría **sea cual sea la regla del número** (romanos, sumas, cuadrícula...). Solver de E54.
- **Control positivo** (13 lenguas, texto real escrito con las palabras del Voynich, 2 % ilegible): **93-97 %**, ~10 s, `ac2` ≥ 0,95.
  Sección A sola con palabras de ≥ 3 apariciones: el control falla (poco texto); cuenta sobre todo `todo` y `B`.
- La variante "número = palabra de un libro de claves" NO se prueba: ya está en contra por E47 (no se repiten frases).
- **Resultado (172 configuraciones, 13 lenguas)**: sin señal. `ac2` ≤ 0,38 (control ≥ 0,95) y NINGUNA supera en puntuación a sus dos
  controles. Bloque principal (todo el manuscrito, normal e invertido) completo; quedan variantes (A y B con ≥ 6, espacios dudosos unidos).
- **`comun` aparcada** (aprobado por el usuario): sus 1.980 trabajos están en estado `aparcado` (no se pierden; para recuperarlos,
  `UPDATE jobs SET status='pending' WHERE status='aparcado'`). E56 prueba los mismos esquemas con más texto, y E60 los nulos.

### E62 · Huecos de los estudios formales de 2026 (petición del usuario, 2026-12-10) · `scripts/analisis/huecos.py`, `results/huecos.md`
- **Leído** (preprints salvo indicación): Zhang y Sheng (arXiv 2610.34499), Rozanova y Temerev (2608.17096), Parisel (2604.19762 y
  2604.25979), Davis y Layfield (Digital Medievalist 19, revista, doi 10.4000/16k0a), Feaster (CEUR 3313, 2022). Varios se inclinan por "sin
  contenido": eso NO se usa (decisión 11 del usuario); se usan sus mediciones y lo que dicen NO haber probado.
- **No probado según ellos** (verificado en el original): "a cipher with a key that changes the table along the text, transpositions
  other than reversal and columns, and plaintexts transformed before enciphering" (Zhang y Sheng); "null insertion,
  transposition, larger groups, and state-dependent encodings" (Rozanova y Temerev); mensajes "with their letters spaced apart". Los
  tres solvers de Zhang y Sheng usan BIGRAMAS, que según E54 no identifican la clave: sus descartes son más débiles que los nuestros.
- **Medido aquí**: (a) enlace último glifo → primer glifo de la palabra siguiente: 0,138 bits (A) y 0,250 (B) dentro de la línea;
  −0,006 y 0,020 al saltar de línea → el enlace se REINICIA en cada línea. (b) El reparto cho/che de las dos hojas de un mismo bifolio
  se parece más de lo debido a mano + sección (p < 0,001 total y en A; 0,003 en B) → el ajuste cambia por BIFOLIO (encaja con
  "singulions" de Davis y Layfield). (c) 299 etiquetas en el zodiaco, 263 distintas (~30 por signo).
- **Ideas derivadas, por orden (sin lanzar; pendientes del usuario)**: 1) latín ABREVIADO tal como se escribía (corpus CoMMA) y lenguas
  sin vocales: todos nuestros modelos son de ediciones desarrolladas; 2) una clave por bifolio (~50); 3) corte cruzado: final de
  palabra + principio de la siguiente = una letra (E54 con otro troceo); 4) mensaje en una sola parte (primer glifo de cada línea:
  4.130; letras altas); 5) zodiaco = calendario Cisiojanus (texto CONOCIDO, una sílaba por día); 6) nomenclátor: palabras frecuentes
  enteras + resto deletreado (única cifra que Zhang y Sheng dejan abierta, y solo en árabe/hebreo).

### E63 · Prueba de Kasiski: la clave NO cambia con la posición (2026-12-10) · `scripts/analisis/kasiski*.py`, `results/kasiski.md`
- **Pregunta**: ¿puede haber Alberti/Vigenère/César progresivo/anillos? Con una clave de periodo p, las palabras repetidas caen a
  distancias múltiplo de p unas p veces más de lo esperado. **Control positivo** (latín): 3,0 / 7,2 / 24 veces con p = 3 / 7 / 24.
- **Voynich**: 0,66-1,08 veces para p = 2..24 (por símbolo en eva, glyph y verbose; por palabra) en A (hasta 4.235 pares) y B
  (hasta 24.455). Periodos 2-100 en palabras (anillos): B máximo 1,08; A 1,80 (p=90, ruido). Clave reiniciada en cada
  línea: 1,1-1,26 frente a 26,6 del control.
- **Conclusión**: ninguna clave que avance con la posición (letra, palabra o posición en la línea). Deja sin sentido `alberti`,
  `posicional_progresivo(_nuevas)` y los anillos (`anillos_brutal`): ~45 h de cola. **Aparcados (aprobado por el usuario)**: estado `aparcado` en la DB, junto a `comun`. Había que haberla
  hecho antes. No afecta a claves distintas por página/bifolio ni a `slots`.

### E64 · Latín/francés ABREVIADOS y lenguas SIN VOCALES (idea 1 de E62, 2026-12-10) · `voynich/derivadas.py`, `scripts/fetch_comma.py`
- **Pregunta**: ¿fallan los ataques porque los modelos son de ediciones desarrolladas y el copista cifraba lo que escribía (dñs, ꝑ, ⁊)?
- **Corpus**: CoMMA (HuggingFace `comma-project/comma-jsonl`, CC-BY 4.0): manuscritos reales; se filtran los fechados 1300-1490, con
  preferencia por vocabulario médico/herbal/astral. Conserva abreviaturas y el "9" (ꝰ/ꝯ → `k`; ⁊ → `w`; otros finales → `y`); es HTR, con
  errores. Lenguas `la_abr`, `fr_abr` y 13 `<lengua>_sv` (sin a e i o u/v y). NO están en `languages.yaml` a propósito (no replanificar).
- **Controles positivos**: glifo(s) = letra (motor E60): la_abr, fr_abr, la_sv, it_sv 100 %; gmh_sv 100 % (1 de 8 arranques). Símbolo = letra
  con ~1.700 tipos (E61/E66): la_abr 94 %; **sin vocales falla (26-54 %)** → las `_sv` solo se prueban en el motor E60.
- Puntuación del control sin vocales +0,14-0,19 (más baja que con vocales, +0,26-0,33): tenerlo en cuenta al juzgar.

### E65 · Una clave por bifolio y por mano de escriba (idea 2 de E62, 2026-12-10) · `scripts/bifolio.py`, `results/bifolio.jsonl`
- 52 bifolios (426-7.725 grupos; se exigen ≥ 600) + manos 2-5 × verbose/glyph/apr_todo × 13 lenguas × 3 direcciones, 2 controles.
- **Control positivo**: 100 % en 16/16 arranques con solo 1.000 símbolos (latín y alemán, 36 homófonos), puntuación ≈ +0,40. Menos de 1 s por
  configuración. **Criterio**: `ac2` y legibilidad NO discriminan con tan poco texto (los controles también dan 1,00 y 0,9): decide la
  puntuación (+0,40 si hay solución; ~0 en lo visto) y la media por lengua sobre todos los bifolios.

### E66 · Corte cruzado: los espacios caen dentro de las letras (idea 3 de E62, 2026-12-10) · `scripts/cruz.py`, `results/cruz.jsonl`
- `cruz`: una letra = final de palabra + principio de la siguiente (670-1.700 símbolos). `union`: grupos verbose, pero el último de una
  palabra y el primero de la siguiente son UN símbolo. Se corta en cada línea.
- **Control positivo** (latín, símbolos reales): cruz 97-98 % (todo, B), 85-92 % (A); union 100 %.

### E67 · Mensaje escondido en UNA PARTE del texto (idea 4 de E62, 2026-12-11) · `scripts/parte.py`, `results/parte.jsonl`
- **Pregunta**: ¿el resto es relleno y el mensaje va solo en una parte? Secuencias: primer glifo de cada línea de párrafo (4.130;
  acróstico), último glifo de línea, letras altas (k t p f cth ckh cph cfh) por PAREJAS no solapadas (8 tipos solos no dan 24 letras;
  8.993 parejas, 55-61 tipos), primer y último glifo de cada palabra (34.863). Clave única homofónica por sección (todo/B/A), fwd/rev,
  13 lenguas, controles wshuf (orden barajado) y markov.
- **Recuento**: el último glifo de línea es `y` en el 40 % (B: 42 %): ninguna letra de ninguna lengua es tan frecuente → ahí no puede haber
  una letra por glifo (se prueba igual como contraste). Lo mismo el último de palabra (`y` 41 %).
- **Control positivo** (`--cp`, texto real cifrado con el mismo nº de símbolos y largo): primer glifo de línea B/A 99-100 %, letras altas
  B/A 99-100 % (latín e italiano).
- **Resultado** (primeras 11 lenguas, primer glifo de línea, todo, fwd): puntuación real = la del control markov (latín −0,317 frente a
  −0,303; el control positivo da valores positivos); el texto sale "diiiiauaeeaut…". **Sin mensaje en los primeros glifos de línea.**
  Resto en la cola (4.ª cola: líneas y letras altas antes de los pliegos; palabras al final).

### E68 · Etiquetas del zodiaco = días del calendario Cisiojanus (idea 5 de E62, 2026-12-11) · `scripts/analisis/zodiaco.py`, `config/cisiojanus.yaml`
- **Pregunta**: ¿cada una de las ~30 figuras de cada signo es un día del mes escrito en la página, y su etiqueta cifra la fiesta del día?
  Texto llano: Cisiojanus latino (cada sílaba = un día; la palabra en que cae el día abrevia la fiesta), versión de Grotefend tomada
  literalmente de de.wikipedia. Sílabas con reglas latinas (qu = consonante; ae au oe eu = una): los 12 meses cuadran EXACTAMENTE con sus
  días. Meses de cada página según voynich.nu (Piscis = marzo … Sagitario = diciembre; Aries y Tauro en dos páginas de 15).
- **Método**: 299 etiquetas (`Lz`; `@` abre anillo) → ~293 legibles. Se prueban todas las alineaciones por mes (arranque 0..D−1 × sentido ×
  orden de anillos) y UNA clave glifo→letra para todo el zodiaco (ascenso por coordenadas, 20 arranques): fracción de aciertos del primer
  glifo (o de las 3 primeras posiciones, quitando la `o` inicial casi universal) frente a la primera(s) letra(s) de la palabra o sílaba del
  día; y correlación de largos. **Control**: etiquetas barajadas dentro de cada mes, mismo optimizador (elegir lo mejor de tantas
  alineaciones favorece por azar y el control lo paga igual); p = fracción de controles ≥ real.
- **Control positivo** (`--cp`, etiquetas falsas = `o` + palabra cifrada con clave fija letra→glifo, arranque/sentido al azar, 30 % de
  etiquetas reales como ruido): 3 posiciones 0,424 frente a controles 0,285 (máx. 95 % 0,292); 1 posición 0,386 frente a 0,331; largos
  0,522 frente a 0,475. La primera versión (solo primer glifo, clave homofónica que mezclaba letras) NO lo detectaba: corregida.
- **Resultado** (200 controles, `results/zodiaco.md`): 293 etiquetas legibles en 10 meses. Palabra, clave única: 0,246 frente a controles
  0,233 (95 %: 0,242), p = 0,025; largos 0,479 frente a 0,442, p = 0,06. Las otras 6 variantes (tras la `o`, por sílaba) quedan POR DEBAJO
  de sus controles (p 0,29-0,99). Con 8 pruebas, p = 0,025 no aguanta la corrección por comparaciones múltiples (Bonferroni 0,006), y la
  ventaja (+0,013) es la tercera parte de la del control positivo (+0,13).
- **Conclusión**: sin señal. Las etiquetas no cifran letra a letra la palabra/sílaba del Cisiojanus del día. Queda abierto que cifren
  otra cosa (nombres de estrellas, santos completos) o con otro calendario; no lo persigo sin una idea concreta.

### E69 · ¿Código de palabras? Estadística a nivel de palabra (2026-12-12) · `scripts/analisis/palabras.py`, `fusiones.py`, `results/palabras.md`, `fusiones.md`
- **Idea**: un código (cada palabra -> SIEMPRE la misma palabra cifrada) o cualquier cifrado sin homófonos dentro de la palabra conserva
  exactas las estadísticas de palabra: riqueza, hápax, cobertura de las más frecuentes, repetición y la información mutua (MI) entre
  palabras consecutivas. Trozos de 10.000 palabras, Voynich solo párrafos.
- **Resultado**: MI Voynich A 0,089 / B 0,131 bits frente a 0,27-0,85 en las lenguas limpias; solo se le acercan gl_pt_xv (OCR con
  errores, 0,112) y el latín ABREVIADO de manuscritos (0,187). Las 10 palabras más frecuentes cubren el 16-17 % (lenguas 19-31 %;
  latín abreviado 15 %). Repetición inmediata 0,8-0,9 % (lenguas 0,1 %; letanías 2 %).
- **Lectura**: un código puro de palabras NO encaja (conservaría la MI de una lengua). Encaja con que la MISMA palabra se escriba de
  varias formas (homófonos, variantes, abreviatura variable): eso dispersa cada palabra en varias y hunde la MI, como el ruido de OCR.
- **E69b, qué glifos son variantes**: si dos glifos son la misma letra escrita distinto, unirlos SUBE la MI; si significan distinto, la
  baja (control: unir letras reales en latín/italiano baja −0,006…−0,039; deshacer ruido e/ee/eee artificial sube +0,02…+0,10). En el
  Voynich, de las 120 parejas de 16 glifos (media +0,001; medida con barajadas FIJAS, sin ruido): **B: k=t 1.º (+0,034), ch=sh 2.º
  (+0,023), l=r 3.º, a=o 4.º (+0,015); A: l=r 1.º (+0,027), k=t 2.º (+0,015), a=o 3.º (+0,012), ch=sh 5.º (+0,009)**. Las mismas
  parejas en los dos "dialectos". Series e+ → e: B +0,035, A +0,007. Unir todas las letras altas: +0,035 (B).
- **Consecuencia**: k/t, ch/sh, l/r y a/o se comportan como homófonos (o como algo que no depende del contexto). El modo `homo` ya
  permite que dos glifos den la misma letra, pero fijar estas uniones quita grados de libertad al optimizador y reduce el vocabulario
  de los ataques de clave única por palabra (E54, E61).
- **E69c, fusión voraz** (`scripts/analisis/fusion_voraz.py`, `results/fusion_voraz.md`): unir en cada paso la pareja de glifos
  (frecuencia ≥ 200) que más sube la MI, hasta que ninguna suba > 0,002. **Controles**: latín con 6 letras partidas al azar en dos
  variantes → recupera EXACTAMENTE las 6 (i, s, a, n, o, t), vuelve a la MI del latín limpio (0,146) y después hace una unión espuria
  (m = s, +0,004); latín limpio → solo esa misma unión espuria (+0,004). Ganancia por azar ≈ +0,004 por paso.
  **Voynich B**: k=t (+0,030), ch=sh (+0,025), a=o (+0,014), l=r (+0,013); después todo es ≤ +0,005 (nivel de azar). **Voynich A**:
  l=r (+0,027), a=o (+0,015), a=y (+0,013), k=t (+0,016), ch=sh (+0,013), k=l (+0,008), y más uniones pequeñas (+0,004…+0,007).
  El método, sin que se le diga nada, elige en B justo las 4 uniones de la quinta cola (`VMS_FUSION=k=t,ch=sh,l=r,a=o,e+`); se mantiene.
  En A hay además a = y (las vocales a/o/y como una sola) — variante para A si la quinta cola da algo.

### E70 · Frase probable que CRECE (usuario 2026-12-07 y 2026-12-12: "buscar del revés y crecer hacia arriba") · `voynich/frase.py`, `voynich/cpu/frase.cpp`, `scripts/frase.py`
- **Idea**: en vez de buscar la clave a ciegas, suponer una frase (`config/frases_probables.yaml`, 73 conceptos a mano en 12
  lenguas, 106-123 frases de ≥ 6 letras por lengua), colocarla en cada posición y dejar que la clave parcial que da "crezca" al
  resto del manuscrito.
- **Método**: (1) colocar: homofónico → dos letras DISTINTAS no pueden caer en el mismo símbolo. (2) crecer barato: la clave
  parcial se aplica a todo el texto; las parejas de símbolos fijados contiguos (o a un hueco) se puntúan con la PMI de letras de
  la lengua, quitando la propia ventana: t = suma/√parejas. (3) las 10 mejores colocaciones se congelan en el solver homofónico
  de E54 (copia con símbolos fijos, `frase_sa`) y se completa la clave; ganancia = puntuación con frase − sin frase (mismo
  solver). Controles con el mismo proceso: Markov-1 y palabras barajadas; delta = ganancia real − mejor control.
- **Primeras comprobaciones**: en latín cifrado (30 símbolos, 20.000 letras) casi todo es coherente (699.463 colocaciones: el
  filtro homofónico es débil), pero el paso 2 pone arriba las 4 apariciones VERDADERAS de "dominus noster"/"dominus".
- **Control positivo** (`--cp`, latín del 20 % final cifrado homofónico, 3 frases metidas; 400.000 iteraciones, 4 arranques;
  `state/frase_cp.log`): cuando el solver libre ya acierta (30 símbolos; 60 símbolos con 4000 letras) la frase no cambia nada
  (ganancia 0, acierto 100 %) y las frases verdaderas salen en el top (2/3). **Caso clave: 80 símbolos, 20.000 letras — el solver
  libre FRACASA (acierto 0 %) y la frase "in nomine domini" (aparición natural) hace crecer la clave al 100 %, ganancia +0,533**;
  descifrado: "…incurribusethi…nosauteminnominedominideinostriinuocab…". Controles Markov: ganancia máx. −0,007…−0,057 (la frase
  falsa SIEMPRE estropea). → el método sirve justo donde los ataques a ciegas se atascan, y el control no da falsos positivos.
- **Tanda real**: sexta cola `scripts/cola_frase.sh` (espera a la quinta): esq:verbose y par, sin y con alfabeto reducido;
  después esq:glyph_i y tri. B/A × fwd/rev × 13 lenguas, 5 colocaciones por texto, 8 hilos. → `results/frase{_fus}.jsonl`.

- **Resultado (2026-12-23, sin reducir 208 configuraciones completas; reducido 164, falta acabar glyph_i/tri)**: la ganancia real (frase
  − sin frase) máxima es +0,014 sin reducir y +0,023 reducido (en el control positivo una frase verdadera daba +0,533). Los delta altos
  del reducido (esq:glyph_i/A/rev/ca +0,40, fr +0,21, esq:verbose/B/rev/fr +0,20) tienen ganancia real NEGATIVA (−0,19, −0,26, −0,03):
  la frase estropea la clave y la de los controles la estropea todavía más. No es señal. Textos: "homoseleslenshonlens…". **Sin señal hasta ahora.**
### E71 · ¿Clave por LÍNEA o elegida por la "MAYÚSCULA"? (usuario 2026-12-12) · `scripts/analisis/clases.py`
- **Idea**: (a) todas las primeras líneas con una clave, las segundas con otra… (en el párrafo o en la página); (b) el glifo
  "mayúscula" con que empieza el párrafo decide la clave; (c) lo mismo con la inicial de CADA línea.
- **Mayúsculas**: 740 párrafos (marca `<%>` de ZL3b). Primer glifo: **p 331 (45 %), t 171, k 78, f 32** (las 4 letras altas =
  83 %), o 30, q 26, ilegible 24, d 13, y 12, s 11, cph 4, sh 4. En B: p 256, t 108, k 33, f 15; en A: p 75, t 54, k 45, f 17.
  En la práctica, 4 "mayúsculas" + un 15 % de párrafos sin ella.
- **Prueba 1, reparto de glifos por clase** (divergencia JS media entre clases, sin la 1.ª palabra de cada línea; nulo = barajar
  líneas). Control positivo (latín por líneas, 5 claves distintas): **0,332 (×490 el azar)**. Voynich: línea del párrafo B 0,0073 /
  A 0,0109 (casi todo es la 1.ª línea; sin ella 0,0018 / 0,0027, ×1,4-2,3); línea de la página 0,0070 / 0,0087; mayúscula B
  0,0062 / A 0,0042; inicial de línea B 0,0067 / A 0,0130 (×3,4). Entre 25 y 150 veces menos que claves distintas.
  **Sensibilidad** (2 claves por línea alterna que solo intercambian letras): un intercambio a↔e ya da 0,006 (×47); 1-4
  intercambios al azar 0,04-0,15. → **Descartadas**: claves independientes por clase y desplazamientos tipo Alberti por clase
  (permutan las frecuencias). **No descartable por frecuencias**: que entre clases cambien solo 1-2 parejas de letras (daría lo
  mismo que el efecto de página).
- **Prueba 2, ¿la clase decide la VARIANTE (k/t, ch/sh, l/r, a/o, p/f, cth/ckh)?** Barajando líneas en toda la sección salen
  z = +3…+6 (ch/sh por línea y por mayúscula en B, k/t por mayúscula en A); **barajando DENTRO de cada página desaparece** (|z| ≤ 2,1
  salvo l/r por línea de página en A, +3,1 de 36 pruebas). La elección de variante depende de la página (escriba/tema), no de la
  línea ni de la mayúscula. Trampa: el nulo debe respetar la página.
- **PLAN (de menos a más, al acabar las colas)**:
  1. (minutos) Prueba 1 con nulo dentro de la página y curva de sensibilidad completa → cota de "cuántas letras pueden cambiar".
  2. (minutos) ¿La mayúscula es un indicador/nulo y no texto? Primera palabra del párrafo SIN la letra alta inicial: ¿es una
     palabra frecuente del resto? (si p/t/k/f se añaden delante de palabras normales, son señal, no letra).
  3. (horas) Solver de clave única con símbolos ETIQUETADOS por clase (clase, glifo) — homofónico de E56 con `esq:glyph_i`/
     `verbose`: deja que cada clase tenga su clave pero comparte lengua. Clases: 1.ª línea / resto; línea del párrafo 0-4, 5+;
     mayúscula p/t/k/f/otra; inicial de línea. Real frente a wshuf/markov + control positivo (latín con 1-2 intercambios por clase).
     Encaja en `scripts/pareja.py` con un `split` nuevo (`cls:<clase>:<esquema>`): sin cambiar el solver.
  4. Variante "la mayúscula indica el DESPLAZAMIENTO" (Alberti con índice): ya cubierta por el motor (`letra = clave + shift[clase]`,
     clases calculadas en el host). Solo si 1 da margen; hoy la frecuencia lo excluye (×25-150 por debajo).
- **E71b · ¿Relación entre párrafos con la MISMA mayúscula?** (usuario, `scripts/analisis/mayusculas.py`, `results/mayusculas.md`):
  - Depende de la SECCIÓN: p domina en estrellas/recetas (53 %) y textos sin dibujo (71 %); herbario más repartido (p 37, t 28,
    k 17 %); cosmológica t 43 %; astronómica casi sin mayúscula (76 % "otra"). El 1.er párrafo de la página lleva k el doble (17 % / 8 %).
  - **Vocabulario: NINGUNA relación.** Coseno entre párrafos misma − distinta mayúscula, nulo = barajar dentro de la página:
    |z| ≤ 1,5 en p/t/k/f, en la misma página y entre páginas. Secuencia (misma mayúscula que el párrafo anterior): 0,472 frente a
    0,449 ± 0,017 (z 1,3). Largo del párrafo igual (37-44 palabras).
  - **La mayúscula parece AÑADIDA a una palabra corriente**: la 1.ª palabra entera existe en el resto del texto solo el 19-47 %
    (palabras con letra alta inicial dentro del texto: 77 %); quitándole la letra alta existe el 62-75 % (pol → ol, tchedy → chedy,
    pchedar → chedar). Compatible con signo de párrafo/adorno o nulo (ya conocido en la literatura), no con selector de clave.
  - Consecuencia: tratar la letra alta inicial de párrafo como NULO en los ataques (740 glifos de ~190.000: efecto pequeño). El
    paso 2 del plan E71 queda hecho.
- **E71c · ¿ESTILO común o CONTINUIDAD entre párrafos de la misma mayúscula?** (usuario, `scripts/analisis/estilo_mayusculas.py`,
  `results/estilo_mayusculas.md`; 717 párrafos ≥ 12 palabras). 36 rasgos de estilo (reparto de 20 glifos, largo de palabra,
  palabras/línea, n.º de líneas, finales -y/-n/-l/-r, inicios qo/ch/sh/o/d, letras altas, series ee, riqueza).
  - Rasgo a rasgo, nulo = barajar dentro de la PÁGINA: máximo z +2,9 (glifo t) de 36 → azar. Barajando dentro de la ilustración
    salen z +2…+3,7 (o, k, e, ee, largo): diferencias de PÁGINA, no de mayúscula.
  - ¿Se adivina la mayúscula por el estilo? 39,8 % frente a 38,9 ± 2,1 % barajando dentro de la página (z +0,4).
  - Continuidad (orden actual del libro): párrafos cercanos con la misma mayúscula algo más parecidos (+0,0145), pero igual que
    barajando dentro de la página (+0,0125 ± 0,0053, z +0,4). Empalme última palabra → 1.ª palabra (sin la letra alta) del
    siguiente con la misma mayúscula: 6,0 % frente a 7,5 ± 1,0 % al azar (por debajo).
  - **Conclusión: los párrafos de una misma mayúscula NO comparten estilo ni continúan unos en otros**; todo lo que se parecen lo
    explica la página. Encaja con E71b (signo de párrafo añadido). Salvedad: orden ACTUAL de los folios (hay bifolios cambiados).
    **Corrección del usuario: NUNCA suponer el orden del libro** (CLAUDE.md, decisión 14). La continuidad se rehízo sin orden en E71d-H.
- **E71d · ¿Qué SEÑALA la mayúscula?** (usuario: la palabra que la lleva, la letra anterior, la siguiente…; `scripts/analisis/senal_mayuscula.py`,
  `results/senal_mayuscula.md`; MI frente a barajar las mayúsculas dentro de la página y de la sección, 300 veces):
  - **Glifo SIGUIENTE: única dependencia clara** (MI 0,095 bits; z +3,7 página, +6,3 sección). Tras p/f nunca hay `e` (0 %) y casi
    no hay `sh` (sh entre ch/sh 21-24 %); tras t/k, `sh` 39-44 % y `e` 8 %. **Es una regla general de la escritura**, igual dentro
    del texto: tras p/f, `e` 0-1 % y sh 6-10 %; tras t/k, `e` 23-40 % y sh 11-21 %. → la mayúscula obedece las mismas reglas de
    combinación que una letra alta dentro de palabra: o forma parte de la palabra, o el escriba elige p/t/k/f según el glifo que
    viene (p ante ch/o, t/k ante sh). Relación GRÁFICA, no de clave.
  - Palabra sin la mayúscula: el resto no depende de cuál sea (z −0,1); su largo, poco (z +1,8/+2,4).
  - Primeras palabras repetidas (76 palabras, 231 párrafos: tchedy ×10, pol ×10, tol ×8, polaiin ×7, pchedar ×7): misma página
    4 % (referencia 1,1 %), misma sección 36 % (27 %): algo de agrupación por tema, sin patrón de etiqueta.
  - Letra ANTERIOR (último glifo del párrafo previo en la MISMA página) y final del propio párrafo: nada (z −0,9…+0,3).
  - ¿Título? la palabra marcada reaparece en su párrafo el 12 % (la 2.ª palabra, 17 %): no.
  - Posición en la página: k y f algo más en el 1.er párrafo (45 %, 38 % frente a 26 % p): z +1,9/+2,2, débil. Secuencia dentro de
    la página: 0,472 frente a 0,451 ± 0,017.
  - ¿Eco de la letra en la 1.ª línea? 1,198 frente a 1,161 ± 0,031 (z +1,2): no.
  - **Continuidad SIN orden** (todas las parejas, 374.000): empalme última palabra → 1.ª palabra sin mayúscula, misma mayúscula
    6,98 % frente a distinta 7,56 %: no.
  - **Conclusión**: la mayúscula no señala ninguna palabra, ni letra anterior, ni párrafo hermano; solo se ajusta al glifo que la
    sigue con las reglas de combinación normales de la escritura (p/f no admiten `e` y casi no `sh` detrás).

### E71e · Paso 1 del plan E71: sensibilidad de "clave por clase" (2026-12-13) · `scripts/analisis/sensibilidad_clases.py`
- Reparto de glifos por clase (JS medio) frente a barajar DENTRO de la página (líneas; párrafos enteros para la mayúscula),
  sin la 1.ª palabra de cada línea. Curva de sensibilidad inyectando en el PROPIO Voynich una clave distinta (m intercambios
  de glifos) en una clase. Resultado en `results/sensibilidad_clases.md`.
- **La 1.ª línea de párrafo es distinta** (z +29 B, +32 A; efecto conocido de primera línea). Sin ella, NINGUNA clase se
  separa: línea en párrafo z −0,9/+1,6, línea en página +1,3/+0,6, mayúscula +1,4/−0,4 (nulo por párrafos), inicial de
  línea +1,0/0,0. Los z altos de la versión anterior venían de la 1.ª línea y de agrupar líneas de un mismo párrafo.
- Sensibilidad: 2 intercambios (4 glifos con otra letra) se detectan casi siempre (z +3…+36 sobre m=0); 1 intercambio
  solo en las clases grandes y con glifos frecuentes. **Cota: entre clases cambiaría como mucho UNA pareja de glifos.**
  Un desplazamiento por mayúscula (paso 4) cambia todas las letras → descartado. El paso 3 (solver con símbolos por clase)
  queda con prioridad baja (solo cubriría ese margen de una pareja).

### E72 · "Bolsa de palabras": clave única sin mirar el orden de las palabras (usuario 2026-12-13) · `voynich/bolsa.py`, `scripts/bolsa.py`
- Pregunta: ¿y si el texto es un puzzle (trozos de un sitio combinados con otros)? Con trozos grandes los ataques de siempre
  verían palabras; un puzzle fino (letras) aplanaría el texto y el Voynich es MÁS predecible que una lengua (E16). Hueco:
  palabras cambiadas de sitio + clave homofónica sobre TODO el manuscrito (los anagramas solo se hicieron por página).
- Método: modelo de lengua de 25 símbolos (24 letras + ESPACIO) entrenado con las palabras del corpus BARAJADAS (solo ve el
  interior de la palabra y sus bordes); el Voynich palabra a palabra con los espacios del manuscrito como espacio fijo;
  recocido `cpu/bolsa.cpp` (copia de pareja.cpp con 25 letras y símbolos fijos). Medidas: legibilidad de palabras,
  palabras del diccionario (fracción de apariciones de ≥ 3 letras, tipos distintos de ≥ 4) y acuerdo, frente a controles
  markov1/markov2 DENTRO de la palabra. `rev` = `wordrev` (sin orden).
- **Control positivo** (`results/bolsa_cp.log`; palabras no vistas, barajadas, homofónico): latín 20.000 palabras/40 símbolos
  acierto 100 %, diccionario 83 % (control 16 %); 5.000 palabras 100 % (81 % vs 16 %); 80 símbolos 100 %; italiano 60
  símbolos 100 % (90 % vs 29 %); occitano resuelto con modelo catalán 97,5 % pero la diferencia es pequeña (leg +0,04,
  diccionario 42 % vs 31 %) aunque se lee ("son resposta … en fontanilla que de li requis"). El acuerdo NO discrimina
  aquí (los controles markov también dan 1,00): deciden diccionario y legibilidad frente a controles, y leer los mejores.
- Séptima cola `scripts/cola_bolsa.sh`: espera a que acabe la tercera (cola_texto) para no añadir carga; esq:verbose,
  apr_todo, glyph_i, después par, glyph, tri × B/A × fwd/rev × 13 lenguas (~300 configuraciones, ~4-5 min cada una).
- Primeras pruebas en el Voynich (texto sin sentido: "eiumes mec ds meime iseius seius"); sin señal:
  esq:verbose/B/fwd/la: leg 0.726 (m1 0.628, m2 0.682), diccionario 0.238 (m2 0.204), acuerdo 0.21 (m2 0.05).
  esq:verbose/B/fwd/it: leg 0.714 (m1 0.691, m2 0.724), diccionario 0.360 (m2 0.370), acuerdo 0.38 (m2 0.67).

- **Resultado completo (cola terminada 2026-12-23 11:13, 312 configuraciones)**: mejor legibilidad real − mejor control markov +0,117
  (esq:glyph_i/A/rev/fr), después +0,100 (tri/A/rev/la: "uis a ego elo a ei pro ero ei a a ui ex ego ex et et et") y +0,097; ninguna
  llega a +0,15. Diccionario real − m2 máximo +0,225 (esq:verbose/B/rev/la_rit, con legibilidad POR DEBAJO del control). Todo son
  sílabas cortas repetidas. **Sin señal** (dentro de lo que cubre su control: homofónico de 40-80 símbolos con palabras barajadas).
### E73 · Deshacer las "manías del escriba" (idea elegida por el usuario, 2026-12-19) · `scripts/analisis/manias.py`, `manias_equiv.py`, `voynich/limpia.py`
- **Pregunta**: ¿hay glifos que dependen del SITIO y no del mensaje, y se pueden deshacer con reglas sencillas? Referencia = palabras
  interiores de líneas normales; por sitio, JS de bigramas de glifos; reglas voraces (cambiar/quitar/añadir) aprendidas en media muestra
  de páginas y medidas en la otra media. Todo dentro de la línea (decisión 14).
- **Control positivo** (latín con 4 manías inventadas): las 4 recuperadas (67-110 % del exceso en páginas no vistas). **Negativo** (latín
  normal): ninguna regla en los sitios de línea; tras -d inventa una floja (6 %, y baja las palabras conocidas).
- **Voynich** (`results/manias.md`, `manias_equiv.md`; % = exceso quitado en páginas no vistas): inicial de párrafo, quitar p (B 50 %, A 44 %)
  y t; 1.ª línea p→k (34 %, 47 %), f y cph también; fin de línea m→r (21 %, 10 %; l casi empata, `in` también en B); inicio de línea, quitar y
  (22 %, 19 %) y s (B 21 %). Quitar d al inicio: B flojo, A NO (−14 %). Son fenómenos conocidos en la literatura; lo nuestro es la regla y su
  validación. **Detrás de cada final (-y, -n, -l, -r…) ninguna regla sencilla lo explica** (como en el latín, donde ese enlace es lengua).
- **Texto limpio** (`VMS_LIMPIO=1` → `*_lim.jsonl`): toca 7,9 % (A) y 10,8 % (B) de las palabras; sin reglas sale idéntico al original. Tipos
  −7 % / −10 %; h2 2,343→2,289 (A) y 2,108→2,043 (B): queda AÚN más predecible, no más parecido a una lengua.
- **Límite**: E54 aguanta 20-30 % de símbolos equivocados, así que un 8-11 % de palabras tocadas no explica por sí solo que no salga nada.
- Primeras 7 configuraciones (esq, fwd, la/it/fr): Δ −0,06…+0,06, como el original. Acuerdo 0,987 en verbose/A/fwd/fr: NO es señal (en los
  312 esq originales hay acuerdo ≥ 0,95 en 38 reales, 38 wshuf y 37 markov; texto sin sentido).
- Octava cola `scripts/cola_limpio.sh`: espera a la 3.ª y va DELANTE de la 7.ª (bolsa), que ahora la espera.

### E74 · ¿Cada signo depende del signo cifrado anterior? Regla florentina (2026-12-20) · `scripts/analisis/estado.py`, `results/estado.md`
- **Origen**: clave de Piero Capponi (Florencia, h. 1487; M. Vito, HistoCrypt 2025): tras cifrar una letra, el signo siguiente del alfabeto pasa a
  ser la "a" (c_i = c_{i-1} + 1 + p_i), con nulos y nomenclátor de 13 nombres. Es posterior al Voynich, pero la idea es de la época.
- **Huella**: con esa regla todas las filas P(signo | anterior) son la misma distribución cambiada de sitio, sea cual sea el alfabeto → misma
  entropía en todas. **Control positivo** (latín cifrado así): dispersión 0,01 bits, filas 3,85-3,90. Latín sin cifrar: 0,52.
- **Voynich**: dispersión 0,72 / 0,70 (A / B, glyph) y 0,36 / 0,51 (verbose); filas de 0,19 a 3,41 → **descartada** como cifrado único con esas
  agrupaciones. Con nulos metidos a mano la huella se emborrona: esa variante no está medida.

### E75 · Homófonos con reparto de época: ya cubiertos por E56 (2026-12-20) · `voynich/epoca.py`, `scripts/analisis/epoca_vs_libre.py`, `results/epoca_controles.md`
- **Pregunta**: las claves de h. 1400 (Mantua 1401) dan varios signos a las vocales y uno a las consonantes. ¿Imponer ese reparto encuentra
  claves que el homofónico libre de clave única (E56) deja escapar? El usuario: "¿No lo habíamos hecho ya esto de los homófonos?".
- **Método**: solver nuevo con mínimo y máximo de signos por letra (`cpu/epoca.cpp`). 12 claves falsas (la/it/fr, 24 y 34 signos, 0 y 15 % de
  errores, 35.000 letras), las mismas para los dos programas, 8 reinicios.
- **Resultado**: el solver de E56 recupera **12 de 12** (99-100 % de las letras, acuerdo 1,00). El nuevo también 12 de 12, sin ventaja (reinicios
  buenos 56/96 frente a 66/96). Con 15 % de errores la legibilidad baja a 0,64-0,70, por DEBAJO de muchos controles falsos: ahí decide el acuerdo.
- **Conclusión**: sin campaña sobre el manuscrito. E56 (312/312 sin señal) ya cubre estas claves para las 4 agrupaciones y 13 lenguas probadas.
  No cubre nulos, sílabas, nomenclátor ni otras agrupaciones. Una prueba previa (1 de 8 reinicios, acuerdo 0) usaba `epoca` sin
  restricciones, no el programa de E56: no valía como indicio de hueco.

### E76-E78 · Tritemio y Bacon (2026-12-20) · `voynich/ocultos.py`, `scripts/ocultos.py`, `scripts/analisis/avemaria.py`
- **E77 "Ave María"** (cada palabra = una letra, tabla por posición): coincidencia en columna / global 0,99-1,19 (B) y 1,05-1,13 (A); controles
  cifrados 8-28. Primera posición de línea: 1.159 / 854 palabras distintas (control 20). **Descartado** (P = 2-60 y varios hasta 400).
- **E78 Bacon** (mensaje en elegir k/t, ch/sh, l/r, a/o; grupos de 5) y **E76 Steganographia** (cuentan palabras alternas): novena cola. Control dentro
  del propio Voynich: 20/20 y 10/10. Límite: un glifo ilegible descoloca la cuenta hasta el final de la unidad (49 de 83 páginas B tienen alguno:
  contar por página vale poco; por línea, 96 de 2.478).

- **E76 repetición (2026-12-23, decisión 15)** · `scripts/analisis/stegano_repite.py` → `results/stegano_repite.md`. Los 6 casos más altos
  (≥ +0,14), con el real re-resuelto con semillas 0/1/2 (la 0 reproduce el original: 0,964 y 0,948 → reconstrucción correcta) y controles
  wshuf/markov con semillas 2/3/4. Peor caso real − mejor control: fr/linea −0,162 (un markov llega a 0,951), gl_pt_xv +0,097, gmh +0,116 y
  +0,149, la +0,080, fr/B −0,065. **Ninguno aguanta +0,15** y los textos son bucles de sílabas ("ellasellaena…", "alleralle…"): el +0,20
  original era suerte de la semilla del control. **E76 queda sin señal** (lo que cubre su control: 20/20 y 10/10).

### E79 · Revisión de los algoritmos (petición del usuario, 2026-12-20)
- **FALLO GRAVE, corregido**: en `kernels.cu` el contador de bigramas de la penalización KL2 era de 1 byte y saturaba en 255. Los bucles
  ("ententent…") dejaban de pagar y puntuaban más que un texto real. De 36.044 resultados `quad`, ~6.500 están inflados y **3.019 por encima de 0,9
  de legibilidad interna: ahí una solución real podía quedar tapada. NO cuentan como descartados** (casi todo `multi`/`multinull`, también en
  `brutal*` y `aprendido*`; algo en `slots_nuevas` y `comun_nuevas`). Control latín multi 3.800 letras: viejo 10 %, nuevo 76 %.
- **`verify` corregido**: no quitaba el glifo en `wdrop:` ni separaba la conjunción en `cribs_anagram`. Repetida la 17947: sigue descartada.
- **`ocultos.py`**: cortaba el mensaje en cada línea (Bacon 6/10 → 20/20). Resultados viejos apartados en `state/invalidos/`.
- **Controles con poca potencia**: `word:free` (posicional) recupera solo 1 de 4 mensajes; el "100 %" anotado era UNA semilla. `multi` en francés
  falla (0/2 con el motor nuevo): su óptimo puntúa más que el texto real. En ambos, "sin señal" no descarta. En estudio: temperatura inicial fija (t0 = 8).
- **Bien**: lector (1 signo descartado en todo el manuscrito), transposiciones (1.254/1.254 ida y vuelta), decimación, y puntuación de pareja, frase,
  nulos, época y termin = recuento independiente. **Sin revisar**: rings.cpp, syllab, plantas, bolsa (solo leída). 11 trabajos de
  `posicional` con diferencia de 0,03-0,07 entre motor y recuento, sin explicar.
- **Norma nueva**: antes de lanzar nada, recuento independiente + control positivo con VARIAS semillas y el largo real + mirar los primeros resultados.

### E80 · ¿Repetir una palabra = plural o intensidad? (idea del usuario, 2026-12-20) · `scripts/analisis/reduplicacion.py`, `results/reduplicacion.md`
- **Idea**: "machacar machacar" = machacar mucho; "flor flor" = flores. Predicción: se repiten solo ciertas palabras.
- **Resultado**: la repetición es SELECTIVA (p = 0,001 en B, 0,002 en A, frente a barajar el párrafo). Más de lo esperado: B `qokeedy` 18 (8,1), `qokedy`
  16 (7,6), `qotedy` 4 (0,6); A `chol` 23 (7,7). Menos: A `daiin` 7 (24,3); B `aiin` 0 (7,8).
- **En contra**: en total no hay más parejas que barajando cada línea (B 189 / 190; A 95 / 90). Las lenguas las evitan (latín 8 / 208, italiano 15 / 184).
- **Lectura**: compatible con palabras "de contenido" que se repiten y palabras "de enlace" que no; no demuestra plural ni intensidad.
- **Ataque propuesto, SIN programar**: (1) ¿los vecinos de `X X` se parecen a los de `X` sola?; (2) clasificar palabras en contenido / enlace por esta
  medida y comparar `daiin`, `aiin` con las palabras de enlace de cada lengua; (3) fundir `X X` en `X` + marca y repetir los ataques de clave única.

### E81 · Pasos 1 y 2 de E80: vecinos de las repetidas y palabras de enlace (2026-12-20) · `scripts/analisis/enlace.py`, `results/enlace.md`
- **Control** (reparto por páginas + variedad de vecinos; entrenado con 4 lenguas, probado en la 5.ª): acierto 0,72-0,82 con el molde de B y 0,65-0,77
  con el de A (0,5 = azar). Sirve para el conjunto, no para decidir palabra a palabra.
- **Enlace**: `daiin` sale como enlace en las dos secciones (puesto 3 y 13 de 60); `qokeedy` y `qokedy`, como contenido (57 y 50). Pero `aiin` sale
  como contenido (29 y 60) y `chol` cambia (2 en B, 59 en A). **Entre las 60 palabras no hay relación entre «enlace» y repetirse poco** (B −0,04, p = 0,35;
  A +0,11, p = 0,80): la predicción general de la idea NO se cumple.
- **Vecinos**: B: la racha `X X` va rodeada de lo propio de `X` (−0,88; X suelta −1,22 ± 0,13; sitio al azar −1,41 ± 0,16). Compatible con "más X", no lo
  demuestra. A: la prueba no distingue (suelta −1,40 ± 0,16, azar −1,48 ± 0,22).
- **Conclusión**: no da para un ataque que fije significados. Queda una pista suelta: `daiin` como palabra de enlace.

### E82 · ¿`daiin` es una conjunción? (pregunta del usuario, 2026-12-20) · `scripts/analisis/conjuncion.py`, `results/conjuncion.md`
- **Método**: perfil de 7 rasgos (frecuencia, reparto, variedad de vecinas, X X, X a X, vecinas parecidas) aprendido en 11 lenguas y probado en la 12.ª.
  **Control**: la conjunción verdadera queda 1.ª de 60 (mediana) y entre las 5 primeras el 93 % de las veces, con los moldes de B y de A.
- **A favor**: `daiin` queda 1.ª de 60 en B y en A por separado. En A es el 4,4 % de las palabras (conjunciones reales: mediana 4,3 %). Vecinas
  parecidas entre sí en B (+2,5; reales +2,3 ± 0,9).
- **En contra**: termina párrafo 24 veces en A (esperadas 11) y línea 103 (71): una conjunción no puede cerrar un texto. Se repite seguida 12 veces
  en el manuscrito. En B es solo el 1,3 %. También queda 1.ª como "de": el detector dice "palabra de enlace", no cuál. Siempre hay un primero de 60.
- **Conclusión**: buena candidata a palabra de enlace; como conjunción pura no encaja con los finales de párrafo.
- **Propuesto, SIN programar**: fijar `daiin` = palabra de enlace de cada lengua (et/e/y/de/in…) en el solver de clave única y ver si el resto
  mejora más que fijando otra palabra igual de frecuente (control).

### E83 · ¿`daiin` es un signo de cierre o de relleno? (2026-12-20) · `scripts/analisis/cierre.py`, `results/cierre.md`
- **Cierre**: en A cierra 24 de 234 párrafos, pero ya se esperan 14 por su gusto por el FIN DE LÍNEA (p = 0,015, sin corregir por probar varias
  palabras). En B no destaca. El argumento de E82 "cierra párrafos, 24 frente a 11" era demasiado fuerte: buena parte es efecto de la línea.
- **Relleno**: si sobrara, sus vecinas casarían como contiguas (1). Sale 0,00 ± 0,11 en B y +0,15 ± 0,09 en A → **no es relleno**.
- **Trampa**: `qokeedy`/`qokedy` dan +0,7 en esa prueba, pero lo produce su forma (q- tras -y): no contarlo como señal.

### E84 · `daiin` fijada como palabra de enlace y resolver el resto (2026-12-20) · `scripts/bisagra.py`, `scripts/cola_bisagra.sh`, `results/bisagra.jsonl`
- **Método**: `daiin` = et/e/y/de/in/que… (2 letras en `verbose` d+aiin; 3 en `glyph_i` d+a+iin; 1 como signo entero); homofónico de clave única, A y B,
  13 lenguas. Control: otras 20 palabras de frecuencia parecida fijadas a lo mismo. ~146 pruebas, 10-12 h.
- **Controles**: 7 de 7 textos recuperados (la, it, osp_xv, fr, gmh). La palabra verdadera pierde 0,00 frente al solver libre; las equivocadas,
  >= 0,11 (latín) y >= 0,07 (alemán). Los empates son la misma palabra con otros signos. Puntuación = recuento independiente.
- **Cómo leerlo**: indicio solo si `daiin` pierde ~0, las demás pierden claramente y el texto se lee. Azar del solver en el Voynich: ~0,01-0,02.
- **Resultado (completo 2026-12-22, 146/146)**: SIN SEÑAL. `daiin` queda primera en 7 de 146 (lo que da el azar: 146/21 ≈ 7) y siempre empatada o casi
  (margen máximo 0,005, `A/gmh/er`; el criterio pedía ≥ 0,03 y texto legible). En 103 de 146 queda del puesto 6 en adelante. Ningún texto se lee.
  Pendiente por la decisión 16: repetir sin la letra alta inicial.

### E85 · ¿Un salterio, unas cantigas o un rezo detrás de las repeticiones? (2026-12-20) · `scripts/analisis/salmos.py`, `cantos.py` → `results/salmos.md`, `cantos.md`
- **Pregunta** (usuario): las palabras seguidas repetidas serían "amen amen" y el texto seguiría un libro de salmos, cantigas u otros cantos.
- **Perfil**: seguidas por 1000 palabras: Voynich 8,4 (A) y 8,2 (B); salmos 1,1; letanías 17,2; prosa 0,3-0,5. En el Voynich las reparten 45-75 palabras distintas; en
  salmos y letanías, 13-15. `daiin` cierra el 10 % de los párrafos de A (no "casi todos") y en B ninguna palabra pasa del 2 %.
- **Huella de repeticiones** (sin clave): distancia de cada palabra a su aparición anterior, alineada con el texto candidato. Supone una palabra = una palabra.
  Control: tramos cifrados de 120 palabras recuperados 8/8 incluso con un 40 % escrito de otra forma; con 60 palabras, 8/8, 7/8 y 3/8 (0, 20, 40 %).
- **Resultado**: sin señal en 22 de 24 comparaciones (A y B; salmos, letanías, italiano, cantigas, occitano; tal cual y con variantes unidas). Las dos con p = 0,03 (letanías, variantes
  unidas) son ARTEFACTO: al unir o=a, sh=ch, r=l, `chol shol chal…` se vuelven la misma palabra repetida 7 veces y encajan con la serie «or or or…» del corpus (abreviatura de
  *ora pro nobis*); el tramo de B coincide solo en 6 posiciones sueltas. Además, barajar destruye la repetición local del Voynich (E80) y favorece estos casos: la referencia
  correcta para la huella es un barajado que conserve las parejas seguidas. Mejorar antes de las equivalencias por fragmentos.
- **Sin letra alta inicial** (decisión 16; `SIN_ALTA=1`, `results/salmos_sin_alta.md`, 2026-12-22): lo mismo. 10 de 12 sin señal (p 0,10-1,00); las dos con
  p = 0,03 son otra vez letanías con variantes unidas (A 26,8; B 24,6), el artefacto «or or or» descrito arriba.
- **No cubre**: palabras que no correspondan una a una, espacios falsos, otra obra o traducción distinta de las probadas.

### E86 · Combinaciones de 2, 3 y 4 palabras repetidas (2026-12-20) · `scripts/analisis/frases.py` → `results/combinaciones_repetidas.html`, `results/frases.md`
- Todo el manuscrito: 2 palabras 2.677 (azar 2.349 ± 33); 3 palabras 186 (41 ± 7); 4 palabras 8 (0 ± 1), de las que 7 son la serie de signos sueltos de f57v.
- **Sí hay combinaciones por encima del azar** (`s aiin`, `or aiin`, `ol shedy qokedy`), pero muchas menos que en cualquier texto comparado. Con 11.000 palabras, combinaciones de 3:
  Voynich 28-39; italiano 202; salmos 486; cantigas 551; letanías 884. De 4: Voynich 0-1; resto 36-762.
- **Sin estribillos**: ninguna combinación de 3 sale 3+ veces en una página de texto (cantigas: 357; 178 sin desplegar los estribillos abreviados por la edición).
  La escritura variable no lo explica sola: cantigas con un 40 % escrito de otra forma conservan 191. Uniendo variantes, Voynich B llega a 3.
- **Sin la letra alta inicial** (decisión 16): 2 palabras 2.704 (azar 2.401 ± 31); 3 palabras 188 (43 ± 8); 4 palabras 8. Mismo resultado.

- **Patrones cortos** (1-2-1-2, 1-2-2-1, 1-2-3-1-2-3), con y sin letra alta: `scripts/analisis/abab.py` → `results/patrones_cortos.md`.

### E87 · ¿Fórmula de arranque común? (2026-12-20) · `scripts/analisis/formulas.py` → `results/formulas.md`
- Párrafos cuyas dos primeras palabras son iguales a las de otro: Voynich 0-1 %; salmos 85 %; cantigas 91 %. Los comienzos se parecen entre sí MENOS que las demás líneas (5 signos, sin letra alta: A 0,12 frente a 0,35 %; B 0,27 frente a 0,65 %).
- Lo único común es la **letra alta inicial**: p/t/k/f abren el 82 % (A) y 87 % (B) de los párrafos, y solo el 7-9 % de las demás líneas. Si hay fórmula, cabe en ese signo (¿calderón, "Recipe", "Item"?) o la clave cambia en cada párrafo.

### E88 · Fórmulas de época contra todos los comienzos (2026-12-20) · `config/formulas_arranque.yaml`, `scripts/analisis/arranques.py` → `results/arranques.md`
- 118 fórmulas (fechas "año de nuestro señor…", invocaciones, dedicatorias, "aquí comienza", recetas) en 7 lenguas, por estructura de letras repetidas, sin usar el orden de páginas.
- **Un signo = una letra**: 0 encajes de 12+ letras. **Con homófonos**: 181 frente a 240 esperados por las otras líneas; ninguno de 20+ letras. Sin señal.
- Controles: todas las fórmulas cifradas por nosotros encajan. **No cubre** otra grafía, abreviaturas (*dñi*, *xpi*), nulos, un signo con varias letras o clave cambiante. Una fecha en cifras tampoco.

### E89 · Ideas de un monje del s. XV: lengua de juego, notarikon y sufijos por tema (2026-12-22) · `scripts/analisis/monje.py` → `results/monje.md`
- **Pregunta** (usuario): qué técnicas de un erudito del s. XV quedaban sin probar. Comprobaciones baratas, sin GPU, de las ideas 2, 4 y 5 de "Pendiente".
- **Recuento independiente**: h1-h2 latín 0,46 y Voynich EVA 1,53 (E19: 0,45 y 1,50). Transformaciones comprobadas a ojo (`autor` → `auputorpo` / `afaufutofor`).
- **Lengua de juego** (jerigonza: sílaba + "p" + vocal; farfallino: vocal + "f" + vocal; 7 lenguas): h1-h2 sube de 0,46-0,65 a 0,59-0,86, lejos del Voynich
  (1,38 glifos, 1,53 EVA); no crea repeticiones seguidas (siguen en 0,3-2,0 frente a 8,4) y casi DUPLICA el largo de palabra (6,7-10,5 frente a 4,5-5,0).
  **No explica el Voynich como capa única.** El furbesco y el Rotwelsch cambian palabras enteras (jerga de vocabulario): eso es el caso del nomenclátor, no este.
- **Notarikon** (cada signo = inicial de una palabra): h1-h2 0,02-0,14 frente a 1,4-1,5. Perfil opuesto: **descartado como capa única.**
- **Sufijo por tema** (Lingua Ignota): exceso de información mutua tema-final / tema-comienzo (2 signos; temas barajados entre páginas como referencia).
  Voynich A (herbario/farmacia) 1,06; B (herbario/estrellas/biológica) 0,62. Lenguas con obras distintas: latín 0,63, neerlandés 0,84, francés 0,98.
  **Control positivo**: la Vulgata con un sufijo propio de cada libro en el 10 % de las palabras de 4+ letras da 2,05; en el 30 %, 4,92.
  **Sin señal**: el Voynich está dentro de lo que da una lengua. Sin letra alta: 1,08 y 0,62 (igual).
- **No cubre**: un juego con relleno distinto o combinado con cifrado verboso; sufijos de tema en menos del ~10 % de las palabras.

### E90 · Texto macarrónico: latín mezclado con lengua vulgar (2026-12-22) · `voynich/macaronico.py`, `scripts/analisis/macaronico_rescore.py`, `scripts/analisis/macaronico/` → `results/macaronico*.{md,json,jsonl,log}`
- **Pregunta**: idea 1 del "monje del s. XV" (lo normal en recetarios médicos). Con modelos de UNA lengua, ¿se nos habría escapado un texto mixto?
- **Modelos** `mx_<v>` (11: latín + cada lengua vulgar, a partes iguales, tramos alternos de 1-40 palabras). Separación estricta: cada fuente aporta solo
  lo que su propio modelo usó para entrenar; la reserva sale de lo que hay detrás de LOS DOS cortes al 90 % (letras y palabras) y todos los cortes del
  modelo mixto caen dentro de ella (assert). El primer intento lo paró el assert (en osp_xv el corte por letras cae más tarde): corregido.
  **Recuento independiente**: techo a mano −4,098 frente a −4,119 guardado (mx_it). El modelo mixto lee latín y lengua vulgar a ~1,0; cada modelo solo, la otra a 0,1-0,5.
- **Control positivo** (texto mixto nunca visto, cifrado como E54, 24.000 palabras; y homofónico corto de 2.500 y 6.000 letras; 2-3 semillas):
  el solver con UNA lengua recupera el 96-99,8 % de la clave (mixto: 100 %). **Recuperar, recupera; lo que falla es DETECTARLO**: la legibilidad
  con una lengua queda en 0,57-0,79 (mixto ~1,0), al nivel de los controles del Voynich (0,6-0,7). Solo lo salvaba el acuerdo entre arranques o leer el texto.
- **Por eso, en vez de lanzar una campaña nueva, se re-puntuaron las 1.339 claves ya guardadas** (`results/pareja*.jsonl`; 39 no se reproducen y se
  descartan; en las demás el texto y la legibilidad reconstruidos coinciden con los guardados). Medidas:
  1. Legibilidad con el modelo mixto: NO discrimina (el modelo mixto es más permisivo: galimatías como «eauilesttestt…» sube de 0,70 a 0,91, como el control 0,96).
  2. Autocorrelación por tramos (ventanas de 30 letras, latín − vulgar): mixto 0,39-0,44, puro 0,03-0,12; pero el Voynich da 0,12 de base por su
     estructura local y los controles barajados la destruyen (trampa conocida): no sirve sola.
  3. **Ganancia de permitir la segunda lengua** (media del mejor de los dos modelos por ventana de 60 letras − media con una): mixto **+0,13…+0,25**,
     puro +0,00. Voynich, 3.399 comparaciones: mediana +0,002, p99 +0,10, máx. +0,165. Los más altos: troceo `palabra` con legibilidad negativa (sin
     sentido en cualquier modelo) y `esq:apr_todo` latín ritual + occitano/francés (+0,15; mejor 0,79). Re-resuelto con sus controles: el control de
     palabras barajadas (semilla 1) también gana +0,133 con occitano («enstmentetiettantuentuent…»): son bucles -ent/-est que el occitano y el francés aceptan.
- **Conclusión: sin señal de texto macarrónico en ninguna clave de clave única guardada.** La campaña con modelos mixtos (`scripts/cola_macaronico.sh`,
  preparada, SIN lanzar) encontraría casi las mismas claves (el solver ya recupera el 96-99 %): poco valor; mejor no gastar ~16 h.
- **No cubre**: las campañas página a página de la GPU (claves en `state/search.db`, sin re-puntuar), `bolsa` y `frase`; mezclas con otra proporción
  o con tramos de 1-3 palabras (términos latinos sueltos dentro del texto vulgar).

### E91 · Frases conocidas CON ABREVIATURAS contra TODO el texto (2026-12-22) · `voynich/fragmentos.py`, `voynich/cpu/huella.cpp`, `scripts/fragmentos.py` → `results/fragmentos.md`
- **Pregunta** (usuario): "abreviaría algo, no todo". E88 exigía la frase entera letra a letra y solo en comienzos: una palabra abreviada la rompía.
- **Datos reales de abreviatura** (CoMMA, 1401-1500): llevan abreviatura el 30-34 % de las palabras latinas (82 códices) y el 9 % de las francesas (13).
  Las más comunes: ⁊ (et), ẽ (est), ĩ (in), ꝙ (quod), nõ, cũ, ꝑ, uł, q̃, suꝑ, eiꝰ, autẽ, sũt, dñs.
- **Método**: 321 piezas de <= 6 palabras (`config/fragmentos.yaml` de confianza alta o media + las 118 fórmulas de E88; 8 lenguas). Cada palabra va entera o
  abreviada con reglas FIJAS (léxico de Cappelli/CoMMA + -us→ꝰ, -rum→ꝵ, con-→ꝯ, per-→ꝑ, pro-→ꝓ, nasal→raya); todas las combinaciones, con la raya como
  signo propio o perdida. Encaje por estructura (como E88: sin clave), con hasta K = 0-3 fallos, en TODAS las posiciones de cada página (nunca entre páginas).
  Azar: 100 trozos del corpus de la misma lengua con el mismo nº de palabras, el mismo largo entero y abreviado, y las palabras repetidas en los mismos sitios.
  Señal fuerte: **coherencia** = dos piezas distintas de la misma frase halladas en la misma página y a la distancia que les toca.
- **Revisión antes de lanzar** (decisión 15): recuento independiente C/Python 0 diferencias; igual que E88 a K=0 (0 diferencias). Control positivo con el largo real
  (piezas abreviadas al 30 %, homófonos sobre los signos reales, insertadas en el texto; 3 semillas × 8 piezas): limpias 20/24 (glyph) y 18/24 (verbose);
  con una errata 17/24; con una abreviatura no prevista (letra perdida) 10/24 y 8/24. Fallan sobre todo las fórmulas cortas (14-19 letras): poca potencia.
  **Oración entera** (18 palabras, abreviada al 30 %, con una abreviatura no prevista Y una errata): hallada 12/12 en glyph y en verbose; 10/12 con 2+ piezas.
- **Trampa detectada al mirar los primeros resultados**: las piezas con una palabra repetida dentro ("quod est superius et quod est superius") encajaban 3 veces
  más que su azar por las repeticiones del propio Voynich (`qokain … qokain`); sin ellas, azar. Y las llenas de "est, et, quod" encogen al abreviarse y encajan
  más fácil. Corregido igualando el azar en las dos cosas.
- **Primeros resultados** (glyph/fwd, con y sin letra alta): piezas mejores que todo su azar 0-4 por casilla frente a 3,2 esperadas; **coherencia 0**. Sin señal.
- **Cola preparada, SIN LANZAR**: `scripts/cola_fragmentos.sh` (24 configuraciones: glyph/glyph_i/verbose/apr_todo × fwd/rev/wordrev × con/sin letra alta;
  ~8 min cada una con 3 hilos, menos con 8). No cubre: un signo = varias letras (salvo verbose/apr_todo), nulos intercalados, clave que cambia dentro de la
  frase, otra traducción u orden de palabras, abreviaturas fuera de las reglas (solo una por frase entera se tolera bien).
- **Resultado (2026-12-24 12:33, 24 configuraciones × mono/homo × K=0-3, con y sin letra alta)**: piezas que encajan mejor que TODOS sus trozos de azar:
  30 / 32 / 49 / 57 (K = 0/1/2/3) frente a **154 esperadas por azar** en cada K → por DEBAJO del azar; la celda más alta, 5 frente a 3,2
  (apr_todo/fwd/homo, K=0), normal entre 192 celdas. **Coherencia 0**: ninguna frase deja dos piezas en la misma página a su distancia. Con y
  sin letra alta sale casi igual. Los mejores casos (`in principio` invertido en f50v, márgenes 5-9) son galimatías. Conclusión: **sin señal**.

### E92 · ¿Cuánto "baila" la transcripción? ZL3b frente a Takahashi (decisión 17, 2026-12-24) · `scripts/analisis/transcripciones.py` → `results/transcripciones.md`
- Pregunta (usuario): "podemos estar leyendo homlre en lugar de hombre". Medir cuánto difieren dos lecturas independientes del mismo manuscrito.
- Método: 5.214 líneas con el mismo locus; glifos EVA sin espacios alineados con difflib; '?' no cuenta.
- **Resultado**: 191.893 glifos, **1,86 % distintos**; **36 % de las líneas** y **13,8 % de las palabras** tienen alguna diferencia. Parejas:
  **a↔o 614**, **r↔s 315**, **e↔c 241 y e↔h 262** (ch/ee/eh), **k↔t 152**, y↔o 104, c↔s 112, g↔m 52, p↔f 22; glifos `i` y `e` de más o de menos
  (~100 cada uno: aiin/aiiin). Espacios: en líneas con los mismos glifos, 565 fronteras que ZL pone e IT no y 288 al revés. ZL declara 817 dudas `[a:b]`.
- Lectura: una palabra de cada 7 podría estar mal en ALGUNA de las dos → todo recuento EXACTO de palabras pierde mucho. Las confusiones
  coinciden con el alfabeto reducido de `VMS_FUSION` (k=t, a=o; además r=s y c/e/h que no estaban): esas tandas ya absorben parte.
- Siguiente: control positivo con ruido (`scripts/analisis/ruido_control.py`, `scripts/cola_ruido.sh`, espera sola a E91): homofónico 30 símbolos,
  2000 letras, la/it × 3 semillas × {sust, parejas, indel} × {2, 5, 10 %} + 0 %, con su control markov1; mide clave recuperada, Δ frente al
  control y palabras ≥ 5 exactas vs tolerantes (a una letra).
- **Resultado del control con ruido (2026-12-24 13:53, 60 casos)**: el solver aguanta los errores de transcripción. Clave recuperada 93-100 % incluso con un 10 %
  de glifos mal leídos (la discrepancia medida entre ZL e IT es 1,86 %, así que el error de ZL será ~1 %). Pasa el criterio de hallazgo (Δ ≥ +0,15)
  en **59 de 60** (falla it/parejas/10 %/semilla 2, +0,110). Las palabras EXACTAS sí caen mucho (latín con 10 % de sustituciones: 52-61 de ~130), pero las
  TOLERANTES (a una letra) recuperan casi todas (125-148; control 9-34). Conclusión: con una sustitución homofónica, que no encontremos nada NO se explica
  por errores de transcripción del nivel medido; y los recuentos de palabras deben ser tolerantes (E93 lo hizo: no rescata nada). No probado: verboso,
  multiletra ni errores en los espacios.

### E93 · Recuento TOLERANTE de todos los resultados guardados (decisión 17, 2026-12-24) · `scripts/analisis/tolerante.py` → `results/tolerante.md`, `.csv`
- Pregunta (usuario): "¿cómo afrontamos que una palabra se parezca a otra pero no lo sea (fallo de transcripción)?" ¿Hay algún descifrado guardado que
  no destacó porque un glifo mal leído rompe las palabras?
- Método: en cada `results.plaintext`, palabras DISTINTAS de un diccionario de la lengua (5-9 letras: 90 % inicial del corpus, frecuencia ≥ 2, 4000 por
  longitud, + palabras clave) presentes exactas o a UNA sustitución; real frente al MEJOR control (mismo jkey salvo el control). Vectorizado (claves en
  base 25 con un comodín). **Revisión**: contrastado con búsqueda bruta letra a letra en 12 textos → idéntico (la primera versión contaba de menos: un
  patrón con comodín puede encajar con varias palabras). Calibración: 2000 letras reales no vistas frente a su sustituto markov1 de letras.
- **Resultado**: 104.289 resultados, 21.461 configuraciones con real y controles. Texto real da tol6 = 267-803 palabras (según lengua) y el markov
  84-301. Mejor margen bruto +153 (oc, `anillos_brutal_nuevas` 126185: 252 frente a 99; un texto occitano real da 803). Normalizado por el salto
  real − markov de su lengua: **máximo 0,45** (49313, anillos_brutal, enm), 14 configuraciones > 0,3, **ninguna > 0,5**, media −0,04. Los primeros son
  bucles de sílabas (`thethether…`, `ghengher…`) que con tolerancia rozan muchas palabras cortas.
- Conclusión: la tolerancia NO rescata nada: ningún resultado guardado se acerca a un texto real ni admitiendo una letra mal por palabra. Faltan los
  6.598 trabajos de la repetición KL2: `scripts/cola_tolerante.sh` repite el recuento solo al acabar (relevo).

### E84b y E94 · preparados 2026-12-24 (aprobados), los lanza el relevo tras el KL2
- **E84b**: E84 SIN la letra alta inicial (decisión 16), `VMS_SIN_MAYUS=1` → `results/bisagra_sm.jsonl` (`scripts/cola_bisagra_sm.sh`, ~3 h). Revisión: con
  `VMS_SIN_MAYUS` cambian solo las primeras palabras de párrafo (A 190, B 412; 0 mal); `daiin` casi no cambia (B 313 → 315): se espera lo mismo que E84.
- **E94**: alfabeto reducido AMPLIADO con las confusiones de E92: `VMS_FUSION="k=t,p=f,ch=sh,l=r,l=s,a=o,e+,i+"` (nuevo: r=s, p=f, número de `i`), con
  y sin letra alta, sobre E61 (`numeros.py`) y E54 (`pareja.py`) → `*_fusx(_sm).jsonl` (`scripts/cola_fusx.sh`, ~13 h). Tipos de palabra: 7.248 → 4.470
  (fusión de E69) → 3.882. `ch`/`ee` NO se funde: choca con `e+` (que ya junta e/ee/eee). Revisión: `numeros.py` lee el texto por su cuenta; se le añadió
  `VMS_SIN_MAYUS` y se comprobó que da las mismas palabras que `pareja.voynich_lines` en A y B, con y sin letra alta.
- **Resultado E94 (2026-12-25, completo con y sin letra alta; commits 63a4b55 y 4e58415)**: SIN SEÑAL. Controles positivos 90-99,8 %.
  E61 (`numeros_fusx*`): en 0 de 312 configuraciones (cada mitad) el texto real supera a su mejor control (Markov o palabras barajadas); el mejor queda −0,005.
  E54 (`pareja_fusx*`): con letra alta máximo delta +0,137 (`tri/B/fwd/fr`); sin letra alta UN caso pasa de 0,15 (`tri/B/rev/la_rit` +0,191), pero es un bucle de
  sílabas ("seritteritosintite… titatedementum") y su acuerdo (0,152) queda por DEBAJO del Markov (0,201) y del barajado (0,156): descartado.
- **Resultado E84b (2026-12-25 10:36, 146/146, commit a53a895)**: SIN SEÑAL, igual que E84. Sin letra alta `daiin` queda primera en 9 de 146 (azar ≈ 7;
  con letra alta 7), margen máximo 0,0036 (`A/gmh/und`; el criterio pedía ≥ 0,03 y texto legible), 102 de 146 del puesto 6 en adelante (con letra alta 103).

### E95 · Palabras MEDIANAS (6-8 glifos) como cribs + escalado tolerante (idea del usuario, 2026-12-24) · `scripts/familias.py`, `scripts/cola_familias.sh` → `results/familias.jsonl`, `.md`
- Pregunta (usuario): "en lugar de las ultra largas, las que son largas pero tienen pinta de normales, 7 caracteres o así". Datos: 6 glifos 1.776 tipos
  (145 con ≥ 5 apariciones), 7 glifos 1.162 (52), 8 glifos 551 (8); `qokeedy` 307, `qokaiin` 265; forman FAMILIAS a un glifo (`qokeedy`/`qoteedy`/`okeedy`/`olkeedy`).
- Método: unidad = letra, homofónico, espacios del manuscrito como fronteras. Cada pareja V (6-8 glifos, ≥ 5 apariciones) = W (palabra de la lengua del mismo
  largo en unidades, compatible, ≥ 1/5 de la frecuencia de V) da una clave parcial; se aplica SIN reajustar a las demás palabras (≥ 3 apariciones) y se cuentan
  las palabras distintas del diccionario con ≤ 1 letra libre o equivocada (decisión 17). Control de cada lengua: 2 PSEUDODICCIONARIOS (trigramas de letras,
  mismo largo y frecuencia). glyph/glyph_i/verbose × A/B × con/sin letra alta × 13 lenguas = 156 tareas.
- **Revisión**: escalado vectorizado = recuento bruto letra a letra en 8 claves al azar. **Control positivo** (texto no visto, homofónico 30 símbolos): con 35.000
  palabras y 2 % de ruido, real/pseudo la 62/9, it 105/23, fr 108/33, osp_xv 28/6; con el largo de la sección A (11.600 palabras), 2 semillas y 2-5 % de ruido:
  la 43-49/9, it 41-49/11-14, fr 26-33/9-11, dum 40-51/15-22; **clave de la mejor pareja 100 % correcta en los 20 casos**. Cruce de lenguas (la↔it, fr↔dum):
  real ≈ pseudo (9/8, 13/13, 10/11, 17/15) → sin falsas alarmas. Primer resultado real: glyph/B/con/la 31 frente a 24 (`olkchedy` = tertius), la_rit 11/11.
- Lanzamiento: lo lanza el relevo (`config/relevo.txt`, antes que E84b y E94). No cubre: varias letras por unidad salvo verbose, espacios falsos, nulos.
- **Resultado provisional (155/156, 2026-12-24 17:10)**: sección A nada (real ≈ pseudo). Sección B: margen real − pseudo de hasta +14 (glyph/B it 40/26, gmh 35/21,
  osp_med 32/22; igual con y sin letra alta); media de todas las configuraciones +2,8 (sd 3,9). Sospechoso: en el control positivo el real saca 3-5 veces el pseudo
  y aquí 1,5; la pareja ganadora es casi siempre `olkchedy` con una palabra distinta en cada lengua (tornata, geisten, tertius) → posible artefacto de las familias
  y terminaciones del Voynich (-edy) frente a la morfología real (-ata, -ten), que el control positivo (texto real cifrado) no pone a prueba.

### E95b · Control negativo de E95: texto sintético que imita la sección B (aprobado por el usuario 2026-12-24) · `familias.py --neg`, `scripts/cola_familias_neg.sh` → `results/familias_neg.jsonl`
- Texto: cadena de Markov de orden k = 1, 2, 3 sobre los glifos de las palabras de B (con frontera de palabra), mismo nº de palabras (23.949), 2 semillas;
  glyph, con letra alta; diccionarios it, gmh, la, osp_med (24 tareas). Es un CONTROL, no la hipótesis del sinsentido (decisión 11).
- Parecido con B: real V=158 U=609; orden 3 V=142-156 U=571-600 (mismas palabras más frecuentes: chedy, shedy, ol, aiin, daiin); orden 2 V≈130 U≈510; orden 1 V≈130 U≈450.
- Prueba suelta: m3/s1/la real 31 / pseudo 28 (la sección B real: 31/24). Criterio: si el orden 3 da márgenes de +10/+14 como B → artefacto; si ≈ 0 → mirar la clave de B.
- Lo lanza el relevo detrás de E95 y delante de E84b.
- **Resultado (2026-12-24 18:50, 24 tareas)**: margen real − pseudo (máx) del texto SINTÉTICO, sin significado:
  orden 1: −6 a +5; orden 2: −3 a +9; **orden 3: it +11/+9, gmh +9/+9, osp_med +7/+7, la +3/+4**, con LAS MISMAS parejas ganadoras que la B real
  (`olkchedy` = tornata / geisten / acuerdo). B real: it +14, gmh +14, osp_med +10, la +7. El margen crece con el parecido a B (orden 1 → 2 → 3) y el
  orden 3 tiene algo menos de estructura que B (V 142-156 frente a 158, U 571-600 frente a 609), así que los 3-5 puntos que le faltan caben en esa diferencia.
- **Conclusión: el margen de E95 en la sección B es un ARTEFACTO** de las familias y terminaciones de las palabras del Voynich, no una lengua. E95 sin señal.
  Lección: los recuentos por diccionario necesitan también un control negativo con la ESTRUCTURA del Voynich (no solo pseudodiccionarios y cifrado de texto real).

### E96 · ¿Las terminaciones del Voynich son GRAMÁTICA? (idea del usuario 2026-12-24, aprobada 2026-12-25) · `scripts/analisis/morfologia.py`, `scripts/cola_morfologia.sh` → `results/morfologia.md`, `.json`
- Pregunta (usuario): "pensar si esas terminaciones podrían tener un sentido morfológico-sintáctico. Funcionar como verbos. O plurales… compararlo con las
  terminaciones más comunes de los lenguajes que tenemos". Ya hecho antes: E50 (vecinas con el mismo final, exceso 1,05-1,12, no discriminaba), E51 (la
  unidad es la rima -dy/-aiin), E55 (terminación = desinencia abreviada: nada), E89 (sufijos por tema: nada).
- Método (igual para Voynich y lenguas): raíz + terminación (las 20 terminaciones de 0-4 unidades que más raíces comparten). (1) PARADIGMAS y **léxico** =
  H(term | 2 últimas unidades de la raíz) − H(term | raíz entera): la raíz entera decide la terminación (domin-us/femin-a); (2) CONCORDANCIA: exceso de
  información mutua terminación-terminación a distancia 1-3 en la línea, frente a barajar las terminaciones entre apariciones de la misma raíz y posición
  de línea (global y dentro de bloques de 20 líneas), sin las parejas a un glifo de distancia (copias); (3) EMPAREJAR la red de terminaciones con cada lengua.
  Controles: sustituto de Markov de orden 3 de cada texto (estructura sin gramática, E95b), control positivo cifrado (mono, homofónico 30 y 40, verboso;
  2 semillas los duros), cruces entre lenguas. Voynich A y B × con/sin letra alta × con/sin glifos confundibles unidos.
- **Revisión (versión rápida, 3 lenguas)**: segmentación sensata (latín -us -um -is -am -em -nt; Voynich -edy -dy -aiin -ain -ol -ar). Permutación por grupos
  comprobada a mano. (1) Las medidas de paradigma NO separan latín de su Markov (el Markov da tantos paradigmas); **léxico sí**: Δ la +0,19, it +0,27, gmh +0,23,
  latín verboso +0,59, homofónico 30 +0,09, **pero homofónico 40 +0,01** (no detecta con muchos homófonos); Voynich −0,05…+0,01. (2) Concordancia Voynich B
  d1 +0,065 (sin copias; local +0,040), d2 +0,019, d3 +0,009 — mismo perfil de caída que el latín (+0,164 / local +0,083 / +0,045 / +0,009) a ~40 %;
  Markov ≈ 0. (3) **Emparejar NO supera su control** (Markov = Voynich ≈ 0,84-0,94; homofónico acierta 0-10 %): no cuenta.
- Lanzado a mano por encima de E94 (corto antes que largo) y en el relevo por si se interrumpe.
- **Corrección (2026-12-25)**: el filtro «sin variantes» se aplicaba solo al texto real → el sustituto de Markov con glifos unidos daba +0,02/+0,04 falso.
  Ahora el mismo filtro se aplica a cada barajada; el sustituto de Markov queda en |exceso| ≤ 0,009 en todas las variantes.
- **Resultado (completo, 13 lenguas, commit 031176e)**:
  - **Concordancia (lo único que sale)**: Voynich B, dentro de bloques de 20 líneas y sin copias, **+0,040/+0,045 bits (z 17-24)** en las 4 variantes (con/sin
    letra alta, con/sin glifos unidos): DENTRO del rango de las lenguas (mín. oc +0,010, mediana +0,048; ca +0,048, gp +0,045, gmh +0,031, enm +0,014).
    Cae con la distancia como en ellas (d2/d1: B 0,08-0,21; lenguas mediana 0,27). Voynich A más débil: +0,011/+0,017 (z ≈ 3), como occitano o inglés.
    Las copias con un glifo cambiado explican ~25 % del exceso bruto del Voynich (0,080 → 0,060); en las lenguas ≈ 0. Markov ≤ 0,009.
  - **Léxico**: Voynich −0,055…+0,010 (= su Markov). Lenguas +0,17…+0,43 salvo **osp_med −0,08** (no es universal). Control positivo: verboso +0,22…+0,65,
    homofónico 30 +0,04…+0,10, homofónico 40 entre −0,09 y +0,21 (ciego salvo en alemán). → El Voynich no lo tiene: compatible con muchos homófonos, no con
    una sustitución sencilla o verbosa de una lengua con flexión de este tipo.
  - Paradigmas (firmas, cobertura, plural «desnudo»): no separan las lenguas de su Markov → no informan. Emparejar: no supera su control (no cuenta).
- **Conclusión**: las terminaciones del Voynich se COMPORTAN como gramática en un aspecto (dependen de la terminación de la palabra vecina, con tamaño y caída
  de lengua real, sobre todo en B) y no en otro (la raíz entera no las decide, como pasa con mucha homofonía). No es un desciframiento; tampoco distingue aún
  concordancia de otras dependencias entre vecinas (p. ej. el final de una palabra condiciona el principio de la siguiente, efecto conocido del Voynich).
  Siguiente paso posible (E96b, sin aprobar): información mutua terminación-terminación CONDICIONADA a la raíz de la segunda palabra (la concordancia
  rosa alba la conserva; un efecto final→principio, no).

### E96b · Concordancia de terminaciones CONDICIONADA a la raíz (aprobada 2026-12-25) · `morfologia.py --cond` → `results/morfologia_cond.md`, `.json`
- cond2 = I(term₁; term₂ | raíz₂) frente a barajar term₂ entre parejas con la misma raíz₂, posición y bloque de 20 líneas (conserva el efecto final→principio);
  cond1 igual con raíz₁. Sin parejas de copia. Control NEGATIVO nuevo **MX**: Markov de orden 3 que CRUZA las palabras (final→principio sin concordancia),
  2 semillas. Revisión: I(X;X|Z) = 2,0 bits (exacto), independientes ≈ 0.
- **Resultado**: (1) **MX reproduce el 55-75 % de la «concordancia» de E96 en B** (sin condicionar: MX +0,021…+0,034 frente a Voynich +0,040…+0,045); en las
  lenguas MX da casi nada (+0,001…+0,008): el Voynich tiene una dependencia final→principio entre palabras vecinas MUCHO más fuerte que una lengua.
  (2) Al condicionar, Voynich B sin glifos unidos cond2 +0,005 (z 2,1-2,6), A +0,001/+0,003; MX sin unir −0,002…+0,004, MX con glifos unidos hasta +0,010
  (z 4,1) → el residuo del Voynich (con unidos +0,009…+0,013) no se distingue con claridad del control. cond1 B con glifos unidos +0,021 (z 6-9) frente a MX ≤ 0,007:
  único valor que sobresale, sin explicación clara. (3) Lenguas cond2 +0,001…+0,019 (débil en it, gmh, enm, oc); **control positivo cifrado (homofónico 30/40,
  verboso) ≈ 0 en todos**: la prueba es CIEGA justo en los cifrados que mejor encajan con el Voynich.
- **Conclusión**: la «concordancia» de E96 es sobre todo el efecto final→principio entre palabras vecinas; no hay prueba de concordancia gramatical más allá
  de él, pero tampoco se puede descartar (la prueba no ve nada a través de homófonos o cifrado verboso). Lo útil: una dependencia entre palabras vecinas
  mucho más fuerte que en cualquier lengua apunta a que los espacios del manuscrito NO son fronteras de palabra verdaderas, o a que el final de una
  «palabra» y el principio de la siguiente forman una unidad → refuerza la vía de espacios falsos (verboso con espacios que no separan; T9).

### E97 · Lenguas de Flandes en todas las campañas: neerlandés del s. XV, bajo alemán medio, picardo (2026-12-25) · `scripts/corpus_flandes.py`
- Petición del usuario (2026-12-24, "anota esos idiomas para cuando nos quedemos sin trabajos"; 2026-12-25: "prepáralo para que no se quede la GPU
  sin nada"): la GPU se queda sin trabajo al acabar el KL2 y la lista aprobada solo tenía trabajo de CPU.
- **Corpus** (OCR de ediciones del s. XIX-XX en archive.org, dominio público; limpiados línea a línea por `scripts/corpus_flandes.py`: ≥ 3 palabras,
  ≥ 1 palabra-marca de la lengua antigua, NINGUNA del idioma moderno de los editores ni de latín, poca basura de OCR, sin siglas de aparato; abreviaturas
  diplomáticas ꝛ → r, ẽ → en; el OCR en bruto queda en `data/raw/ia/`):
  - `nl_xv` (452 k letras): Der minnen loep (Dirc Potter, 1411-12), Dat kaetspel ghemoralizeert (Brujas 1431, prosa), Antidotarium Nicolai en
    neerlandés medio (recetas), Elckerlijc (h. 1495). Techo −3,96, suelo −6,18.
  - `gml` (504 k): Reinke de Vos (Lübeck 1498, con su glosa en prosa), Redentiner Osterspiel (1464), Valentin und Namelos (solo el poema bajoalemán),
    **Mittelniederdeutsche Arzneibücher** (recetas médicas, 183 k) y Des dodes dantz (Lübeck 1489). Techo −4,05, suelo −6,29.
  - `pcd` (738 k): Adam de la Halle (Feuillée, Robin et Marion), Jean Bodel (Saint Nicolas), Aucassin et Nicolette, Manekine, cartas del Ponthieu (prosa)
    e Istore et chroniques de Flandres (prosa s. XIV-XV, topada a 400 k letras para que no domine). Techo −4,13, suelo −6,00.
  - Fuera: todo lo impreso en gótica (Narrenschyp de Brandes, Historie van Reynaert de 1485, crónicas de Lübeck, Fastnachtspiele, Gothaer Arzneibuch:
    el OCR es basura) y DBNL (su robots.txt prohíbe la descarga automática; respetado).
- **Trampa encontrada por el control positivo**: la primera versión de `gml` recuperaba solo el 76-78 % con homófonos y su texto real puntuaba 0,415: la
  edición de Valentin und Namelos trae también la prosa en alemán CENTRAL, extractos en sueco y fragmentos en neerlandés, y el texto de prueba
  ("dirsywasalleynebeyirdos…") era alto alemán. Recortado al poema (líneas 3779-9661) → 100 % / 98,9 % / 95,5 %.
- **Controles positivos** (largo 2000; homo30 también con 3000): mono 100 % en las tres; homo30 nl_xv 98,6 %/98,6 %, gml 98,9 %/99,4 %, pcd 98,2 %/97,9 %;
  homo40 98,4 / 95,5 / 97,8 %; anagrama 99,8 / 100 / 95,0 %. **`multi` beam+sa FALLA: nl_xv 20 %, gml 14 %, pcd 13 %** — y comparando, también
  `dum` 20 %, `fr` 20 %, `gmh` 19 % (solo `la` 96 %): el óptimo con unidades multiletra (bucles "datendenghinenschen…") puntúa más que el texto real en
  las lenguas no latinas. Ya se sabía para el francés (E79); ahora consta que es general. **Un "sin señal" en `multi` (y en el modo multi de `brutal`)
  NO descarta estas lenguas.**
- **Campañas gemelas `<c>_flandes`** (langs [nl_xv, gml, pcd]; copia exacta de las `_nuevas`) de las 13 bases NO aparcadas (decisión 13: sin alberti,
  posicional_progresivo, anillos_brutal, comun): **17.436 trabajos**. `pum_flandes` reutiliza los MISMOS 160 candidatos de `pum_nuevas` (no se recalcula
  la huella media, que cambia al añadir lenguas). Copia de la DB antes de encolar: `state/search_antes_flandes.db`.
- **Orden y duración** (estimadas con las `_nuevas`, GPU + CPU): cribs_anagram ~2 h, aprendido 3, anillos_espacio 4 (CPU), explore 4, anagram 4,
  cribs 5, multi 8, posicional 12, anillos 13 (CPU), slots 18, brutal 38, pum ~160, transp ~300 → ~570 h (~3,5 semanas).
- **Lanzamiento**: `config/relevo.txt` (`flandes_gpu`, `flandes_cpu` como cadena larga), delante de `kl2_*`, con requisito "no queda ningún trabajo KL2
  sin empezar" (`scripts/sin_pendientes.py kl2 --solo-pending`) y fin "no queda nada `_flandes` pendiente". Así la GPU entra sola en cuanto acaba el KL2.
- **Primeros resultados (2026-12-25 20:50, decisión 15)**: arrancó solo a las 19:15 (GPU) tras el KL2; terminadas explore, anagram, aprendido, cribs_anagram y
  anillos_espacio (mucho más rápido de lo estimado). 344 configuraciones con control: 0 hallazgos; mejor delta de legibilidad +0,097 (pcd y gml, f105r), por debajo de 0,15; textos de bucle de sílabas.

### E98 · T9 «Lupa que se desplaza»: ¿bloques de k glifos alineados con el principio de línea? (2026-12-25) · `scripts/analisis/lupa.py` → `results/lupa.md`, `.json`
- Idea del usuario: un aparato o plantilla que recorre la línea y convierte cada letra en k glifos seguidos, con espacios falsos. Si la ventana arranca
  en cada principio de línea, los bloques de k glifos ALINEADOS con ella son las unidades del cifrado y tienen menos entropía que los desalineados.
- Método: por línea, glifos seguidos sin espacios; una palabra ilegible corta la línea; solo la zona interior [2k, L−2k) (sin los glifos especiales
  de principio y final); entropía de los bloques en cada fase φ = 0..k−1 con las mismas unidades; S = cuánto destaca la fase más ordenada (no se supone
  cuál); nulo = desfasar cada línea al azar (200 veces) → z. También desde el FINAL de línea y largo de línea mód k (χ²). k = 2, 3, 4; lecturas glyph,
  eva y glyph_i; secciones todo/A/B; CON y SIN letra alta (108 pruebas: |z| ≥ 3,5 para contar).
- **Controles positivos** (latín, italiano, alemán y francés cifrados con k glifos por letra, 3 semillas, largos de línea de B): z 76-118 con códigos al
  azar; también con muchos homófonos (78-116), con códigos sacados de los propios k-gramas del Voynich (78-119), y con 1 % (44-98) o 3 % (28-77) de glifos
  perdidos o añadidos (decisión 17). Si la ventana NO reinicia en cada línea: z −1…3 (ciega, por construcción). **Negativos**: Markov 3 del Voynich
  z −1,2…+3,5; lengua sin cifrar −1,3…+2,1.
- **Resultado: no hay efecto de fase.** Voynich z −1,4…+3,5 (el máximo, glyph_i/A/sin letra alta/k3, z 3,53 y S 0,066 bits, está en el borde y dentro
  de lo que da su propio Markov, 3,47; los positivos dan S 0,4-4,3 bits). Largo de línea mód k: χ² máx. 13,5 (eva/A/k4; ~27 pruebas distintas: no
  significativo; los positivos dan miles).
- **Conclusión**: se DESCARTA una ventana de ancho fijo (2, 3 o 4 glifos por letra) que arranque en cada línea, incluso con errores de transcripción. No
  cubre (sin señal NO descarta): unidades de largo variable (verboso clásico), ventana que siga de corrido sin reiniciar en la línea, ventana alineada
  con otra cosa (palabra, párrafo), ni anchos físicos de glifo (eso necesita las imágenes).

### E99 · Imágenes, paso 3: líneas y palabras de la foto emparejadas con ZL (usuario 2026-12-25: "Perfecto. Adelante") · `scripts/analisis/imagen.py` → `results/imagenes/palabras.json`
- Pregunta: ¿dónde está físicamente cada palabra de la transcripción? (base para la plantilla, el prisma y para medir errores de transcripción, decisión 17).
- Método: tinta por umbral local (Sauvola) dentro del pergamino; bloque de texto = zona densa de trazos de tamaño de glifo. LÍNEAS con la página ENDEREZADA:
  inclinación local en ventanas de 260×450 px (ángulo que hace más nítido el perfil de los centros del cuerpo de los glifos), integrada → y' = y − D(x, y);
  líneas = picos del perfil de y'. (Probados antes y descartados: perfil horizontal simple —las letras altas y las patas lo emborronan—, picos por franjas
  encadenados y vecinos mutuos —saltan de línea en las páginas curvadas—.) Cada trazo va a la línea con la que más solapa la franja del cuerpo. Líneas
  imagen↔ZL por programación dinámica sobre la longitud (permite saltar sobrantes). PALABRAS: se conocen las de ZL (`.` y `,` como cortes); otra
  programación dinámica elige los n−1 huecos que mejor cuadran (huecos grandes + ancho previsto por glifo EVA, reajustado por mínimos cuadrados no negativos).
- Resultado: líneas detectadas = ZL exactas en 5 de 9 páginas (resto ±1-2: números de folio, líneas cortas); 3.934 palabras colocadas (98 %).
  **Control (alineación falsa: palabras desplazadas una posición en su línea)**: correlación ancho medido-previsto real 0,62 frente a 0,09; por página
  f58r 0,85/0,18, f58v 0,74/0,13, recetas 0,54-0,67 frente a −0,01…0,14; ancho razonable (0,6-1,6× lo previsto) 81-94 %. Revisado a ojo en f105r y f58r:
  la mayoría de las cajas caen sobre su palabra; quedan errores locales (líneas apretadas de recetas, palabras pegadas).
- Limitaciones: los anchos POR GLIFO no salen identificables a nivel de palabra (h≈0, i≈0,1: `ch`, `aiin` van siempre juntos) → hace falta segmentar
  glifos dentro de la palabra (paso siguiente). `ancho_rel` en el JSON sirve para filtrar palabras dudosas. Muestras: `results/imagenes/palabras_f58r.jpg`, `palabras_f105r.jpg`.
- Dependencias nuevas en `.venv`: scipy, scikit-image, pillow (`requirements.txt`).

### E100 · Imágenes, paso 3b: glifos dentro de la palabra (usuario 2026-12-25: "Sigue") · `scripts/analisis/glifos.py` → `results/imagenes/glifos.json`
- Método: palabras de E99 cuyo ancho cuadra (0,75-1,33× lo previsto: 2.744 de 3.932), recentradas en su propia franja de cuerpo (la curva de línea se
  desvía ±0,7 cuerpos localmente). Glifos = tokenización `glyph` (ch, sh, cth, ckh… = 1). Programación dinámica de cortes: columnas con poca tinta en la
  franja del cuerpo + ancho típico de cada glifo, reajustado en 4 vueltas. 13.181 glifos colocados (folio, línea, palabra, x0-x1).
- **Comprobación**: clasificador por forma (ventana de ancho fijo centrada + ancho del corte; discriminante lineal; validación cruzada por páginas, 18 tipos
  con ≥ 40 ejemplos): **53,5 % con estos cortes, 39,6 % con cortes a partes iguales, 13,6 % azar**. Primera versión (ventana estirada, distancia simple, sin
  recentrar) 22,6 / 18,3 / 13,2: descartada. Anchos relativos (glifo EVA = 1): i 0,56, e 0,67, h 0,64, a 0,95, o 0,86, r 1,00, ch 1,33, sh 1,49, cth 2,07, ckh 2,25.
- Confusiones del clasificador (transcrito → parece): ch↔sh 17-18 %, s→r 19 %, k→t 13 %, i↔e 11-13 %, a↔o 7 %, a↔y 2 %. OJO: con un 53 % de acierto estas
  confusiones son sobre todo del CLASIFICADOR, no de la transcripción; además la ventana ve a los vecinos (contexto). TODAVÍA NO mide los errores de ZL.
- Siguiente paso propuesto: validarlo donde se sabe que hay duda (lecturas alternativas `[a:b]` de ZL y discrepancias ZL/IT2a: ¿la imagen apoya una de las
  dos más que el azar?) y mejorar el clasificador (más páginas, rasgos de trazo).

### E101 · I0: ¿el clasificador de glifos ve la duda de los transcriptores? · `scripts/analisis/glifos.py` (`validar`) → `results/imagenes/glifos.json`
- Pregunta: en las lecturas dudosas no se sabe cuál es la buena; la prueba es si la imagen es MÁS AMBIGUA entre las dos lecturas donde los transcriptores
  dudan que en los glifos sin duda del mismo par. Margen = puntuación discriminante(lectura usada) − (la otra). Base: glifos sin disputa del mismo tipo frente
  al mismo rival (mismo reparto de pares). Permutación de medianas (2000).
- Resultado: **ZL frente a Takahashi (IT2a)**: 50 glifos (a/o 15, r/s 5, o/a 5, s/r 4, ch/sh 6, k/t 2…): margen 0,35 frente a 0,84, **p = 0,04**; la imagen
  prefiere la otra lectura en el 40 % (base 30 %). **Alternativas `[a:b]` de ZL**: 21 glifos: 0,52 frente a 1,17, p = 0,14 (misma dirección, pocos casos).
- Conclusión: el clasificador sigue la ambigüedad visual real (débil; 9 páginas). Para medir errores de transcripción hacen falta más páginas y mejor
  clasificador. Sesgo conocido: el corte usa el ancho de la lectura ZL (favorece algo a ZL).

### E102 · I1: variantes ocultas de glifo — NO CONCLUYENTE (herramienta ciega) · `scripts/analisis/variantes.py` → `results/imagenes/variantes.json`
- Método: cada tipo frecuente en 2 grupos de forma (k-medias sobre su propio corte, media de la página restada; segunda versión en un espacio discriminante
  entrenado con todos los tipos); ¿el grupo predice el glifo a dos posiciones, condicionado al vecino inmediato y a la página? (permutación por estratos).
- **Control positivo FALLA**: juntando glifos que SÍ son distintos (ch+sh, k+t, a+o, r+s, e+i, d+l) los grupos no los separan (pureza 50-58 % píxeles;
  51-57 % espacio discriminante entrenado con la pareja fusionada). Además hay FUGA: el corte de un glifo depende de los demás glifos de la palabra
  (programación dinámica con anchos previstos), y hasta los grupos del control "predicen" el contexto (p < 0,05 en 5 de 12) sin separar nada.
- Conclusión: con estas fotos y este corte NO se pueden buscar variantes ocultas; los "p < 0,05" del Voynich (a, d, r, t…) NO cuentan. NO descarta la idea.
  Haría falta: más páginas, cortes independientes de la transcripción y un clasificador mejor (p. ej. red pequeña).

### E103 · I3: final de línea — preliminar, sin valor discriminante · `scripts/analisis/final_linea.py` → `results/imagenes/final_linea.json`
- Con las cajas de E99, líneas con ≥ 4 palabras que llegan al margen (A 49, B 167). Hueco antes de la ÚLTIMA palabra menor: A 0,80 / B 0,78 glifos frente
  a 0,9-1,2 en el resto de la línea (aprieta para que quepa). En B la última palabra sale MÁS ANCHA de lo previsto (1,22 frente a 0,93-0,99): probablemente
  los rabos finales (y, m, n de final de línea) o tinta del margen.
- INVÁLIDO: la pendiente largo real/natural (A 0,10, B 0,33): se eligieron solo líneas que llegan al margen, que por fuerza miden lo mismo (sesgo de selección).
- Revisión de la idea: apretar al final NO distingue copiar de componer/cifrar (cualquiera ve llegar el margen palabra a palabra). Solo lo distinguiría
  la ANTICIPACIÓN (ajustar huecos al principio de la línea según el largo de las palabras finales). Sin manuscrito de control no sabemos si 0,8 es lo normal.

### E104 · I2 paso 1: ritmo de pluma — la oscuridad de la tinta tiene orden, con signo distinto al del control · `scripts/analisis/pluma.py` → `results/imagenes/pluma.json`
- Control (usuario: "Claro descarga"): Free Library of Philadelphia, Lewis E 246 (archive.org `lewis_e_246`, Alemania s. XIV-XV, latín, cursiva gótica, dominio
  público), 4 páginas reducidas al 30 % (x-altura comparable). Su línea de base se detecta con líneas rectas (página pautada; la de E99 falla en cursiva).
- Medida: oscuridad del NÚCLEO del trazo (media del 30 % de píxeles de tinta más oscuros por columna, franja del cuerpo); palabras por huecos de tinta
  (umbral que da el nº real de palabras: Voynich ≈ ZL, control ≈ 9-10 por línea); oscuridad media por palabra; asimetría de las diferencias entre
  palabras seguidas (recarga = sube de golpe y baja poco a poco → asimetría POSITIVA). Nulo: palabras barajadas dentro de la línea (500).
- Resultado: **Voynich** +0,42…+1,06 en 6 de 9 páginas (f58r, f58v, f105r, f106v, f107r, f112v; nulo ±0,10-0,17, f105r ±0,47), ≈ 0 en f104v, NEGATIVA en
  f106r (−0,53) y f111r (−0,49). **Control** NEGATIVA en las 4 (−0,37…−0,84; nulo ±0,20-0,28). Primera palabra de línea: en el Voynich más CLARA que el resto
  en 7 de 9 (la línea no empieza tras recargar); en el control sin patrón.
- Conclusión provisional: hay estructura de orden en la oscuridad en los dos (muy por encima del azar) con signo opuesto. El positivo del Voynich encaja
  con recargas; el negativo del control no tiene explicación todavía (¿saturación de la tinta muy oscura, otra pluma/tinta, rúbricas en rojo?).
  **Revisión a ojo (f107r)**: 2 de los 5 mayores saltos eran las ESTRELLAS del margen (centro rojo) tomadas por palabras. Corregido: tinta roja fuera
  (R−G > p95 de la página + 12; también rúbricas del control) y, en el Voynich, solo las palabras ZL de E99 (ancho 0,75-1,33×). **Resultado corregido**:
  Voynich +0,29…+0,64 en las mismas 6 páginas (nulo ±0,12-0,17; z ≈ 2-5), ≈ 0 en f104v, f106r, f111r (los negativos eran artefactos); control
  −1,18 / −0,36 / −0,23 / +0,06. La primera palabra de línea ya no sale más clara (era la estrella). Sigue: ¿por qué el control no da positivo?
  **2026-12-26 — por qué el control salía negativo y medidas robustas** (`pluma_robusta.py`, `pluma_sierra.py`, `pluma_recargas.py` → `results/imagenes/pluma_*.json`):
  - Revisión a ojo del control: sus mayores BAJADAS son los adornos finos de final de línea (colas en diagonal) y signos pequeños (`z` = et), más las líneas
    de pautado: un adorno claro al final de línea es una bajada sin subida detrás (la línea se acaba) → asimetría negativa. Corrección para los dos
    manuscritos: sin el último salto de cada línea y sin "palabras" < 1,5 cuerpos.
  - La asimetría de momentos depende de unos pocos saltos enormes (f104v +0,04 → +2,88 solo por quitar el último salto): se usa la ASIMETRÍA POR
    CUANTILES ((q90+q10−2·q50)/(q90−q10)). La fracción de bajadas NO sirve (sigue la tendencia de cada página a lo largo de la línea).
  - Iluminación desigual de la foto: la oscuridad se mide ahora como FONDO LOCAL (mediana del pergamino sin tinta, ventana ~150 px) − núcleo del trazo.
  - Resultado: asimetría por cuantiles **Voynich +0,13…+0,17 en 6 páginas** (f58v, f104v, f105r, f106v, f107r, f112v; nulo ±0,06-0,07), ≈ 0 en f58r, f106r,
    f111r; **control −0,08 / −0,03 / −0,18 / +0,02**.
  - **Control positivo SINTÉTICO** (diente de sierra conocido añadido a las secuencias reales del control): la medida lo detecta con recargas de ≥ 6-10
    unidades (la diferencia mediana entre palabras es 3,4): A=10 da +0,08…+0,12, A=15 +0,11…+0,26, según recargue cada 3-12 palabras. Lo del Voynich equivale
    a recargas de ~10-12 unidades (aclarado visible); el control latino (tinta casi negra) no tiene diente de sierra medible: NO sirve de control positivo.
  - Subidas bruscas (> 2,5× la mediana de |dif|), contando palabras seguidas de la página: una cada **7-14 palabras** (mediana ≈ 9: más o menos una recarga
    por línea). En f106r y f111r el 67-73 % caen en la PRIMERA palabra de línea (recarga al empezar y se aclara a lo largo de la línea; base 15 %); en las
    demás, en mitad de línea (12-38 %).
  - Conclusión: el Voynich muestra un ritmo de tinta compatible con recargas de pluma (sube de golpe, se aclara durante ~9 palabras). Siguiente: bajar al
    nivel de glifo (¿hay recargas DENTRO de palabra y en qué fronteras caen?).
  PENDIENTE antes de interpretar: revisar a ojo los saltos grandes (¿parecen recargas?), normalizar por tipo de glifo y bajar al nivel de glifo para ver
  en qué fronteras caen (hipótesis del cifrado verboso).

### E105 · NOMENCLÁTOR: palabras-código + deletreo homofónico, clave única (usuario 2026-12-26: "centremos el tiro en descifrarlo") · `voynich/nomen.py`, `voynich/cpu/nomen.cpp`, `scripts/nomen.py`, `scripts/cola_nomen.sh` → `results/nomen.jsonl`
- Hueco: el cifrado diplomático italiano de 1400-1450 (Milán, Venecia, Florencia, Papado) combinaba PALABRAS-CÓDIGO para las palabras frecuentes con una
  sustitución homofónica para el resto; NUNCA probado aquí (0 menciones en 104 experimentos): todos los ataques tratan cada palabra o como letras o como un
  código entero. Encaja con las pocas palabras enteras muy repetidas del Voynich (daiin, ol, chedy, aiin, ar…).
- Solver nuevo (C++): cada símbolo es una LETRA (deletreo con homófonos) o una PALABRA de un diccionario (300 más frecuentes de la lengua); salida de
  longitud variable con delta EXACTA por segmentos (margen ≥ 3 letras de tokens que no cambian); cuadrigramas condicionales + entropía por clase (como E54).
- **Control positivo** (texto no visto, ~8.000 palabras ≈ sección A): latín 60 códigos + 45 símbolos de letra: letras **100 %**, legibilidad 0,98, acuerdo 0,97;
  italiano 100 %, 0,95, 0,97. Palabras-código solo 33-40 % (se juzgan por 3 letras a cada lado: [se] por [deus]): se detecta el nomenclátor y se lee el
  deletreo, pero no se identifica cada código. **Control REALISTA** (el atacante no sabe qué palabras son códigos: toma las T más frecuentes): latín 30
  códigos atacados con T=60 y 60 con T=30, italiano 30/60: letras **100 %** y legibilidad 0,96-0,98 en los tres. El acuerdo entre arranques NO sirve de
  criterio (con 4 arranques a veces solo uno la encuentra: 0,02-0,67) → se mide solo en letras y el máximo entre arranques; decide la legibilidad frente a
  los controles (palabras barajadas, Markov).
- Voynich: T palabras más frecuentes de la sección = códigos; el resto se deletrea por grupos de glifos (glyph_i, verbose, glyph). T ∈ {60, 30, 120} ×
  B/A × 16 lenguas (288 configuraciones, ~70 h). Primero T60/glyph_i (32, ~11 h). En el relevo (`cpu|nomen`). Pendiente: versión sin letra alta (decisión 16).
- **Resultado (terminado 2026-12-29 19:38, 288 configuraciones)**: SIN señal. Mejor diferencia de legibilidad frente al mejor control 0,114 (glyph_i/T120/B/fr,
  umbral de hallazgo 0,15) con acuerdo entre arranques PEOR que sus controles (Δ acuerdo −0,15) y texto galimatías ("caieseeremdeeefaeruecui…"); siguientes
  gl_pt_xv T120/A 0,096 y gmh verbose/T30/A 0,089, igual de ilegibles. Versión sin letra alta (decisión 16) en el relevo (`cpu|nomen_sm`, ~23 h, detrás de E120).

### E106 · I8: ¿escribía por unidades? Huecos y uniones entre glifos dentro de la palabra · `scripts/analisis/unidades.py` → `results/imagenes/unidades.json`
- Medida: en cada frontera interna de palabra (cortes de E100, 10.529 fronteras), racha más larga de columnas sin tinta en el cuerpo a ±0,3 glifos del corte;
  "unida" = hueco 0. **Validación**: hueco entre palabras con espacio claro (`.`) 0,92 glifos, con espacio DUDOSO de ZL (`,`) 0,40, dentro de palabra 0,06
  (mediana): los dudosos quedan en medio, como debe ser.
- Pregunta: misma pareja de glifos, ¿más hueco cuando la frontera separa TROZOS (principio | rima de E51/E54; con cabeza, split_tri) que dentro de un trozo?
  Permutación del rótulo dentro de cada pareja; control: mismas fronteras por palabra puestas al azar.
- Resultado: AL REVÉS: en la frontera de trozo hay algo MENOS hueco (−0,013/−0,017 glifos, z −2,1/−3,2) y la tinta UNE más (+7,0 %/+6,8 %, z +3,0/+3,5);
  control al azar ≈ 0 (z ≤ 1,7). El escriba no escribía principio y rima por separado (más bien los enlazaba). El resto lo explica la forma de las letras:
  tras `o` casi siempre hueco (o|k 85 %, o|d, o|r 84 %, o|l 77 %); `q|o` unido el 73 % (apoya `qo` = un signo); d|y, e|e, e|d, a|l unidos ~45-57 %.
- Conclusión: ni los huecos ni las uniones marcan fronteras de unidad tipo principio/rima; no da una segmentación nueva. (Sin control positivo de "escritura
  por unidades": la prueba solo dice que esa segmentación concreta no se ve en la pluma.)

### E107 · I9: "claves" dibujadas — f57v y f49v · `scripts/analisis/margen_f49v.py` → `results/imagenes/margen_f49v.json`
- Imágenes (alta resolución, misma copia de archive.org): f1r, f49v, f57v, f66r, f116v (`results/imagenes/procedencia.md`).
- **Anillo de f57v** (ZL f57v.3): la misma serie de 17-18 signos ×4 (`o l d r v x k m f @169 v t r @170 @171 y I/c @172`, variantes f/p, I/c). Ocho de esos
  signos (v, x, I, @169-@172) casi NO aparecen en el resto del manuscrito (0-34 veces en ~190.000 glifos): NO puede ser el alfabeto ni un disco para el texto
  principal (que usa otros signos). Será otra cosa (numeración, calendario…). Descartado como clave del texto.
- **Columna del margen de f49v** (un signo suelto antes de cada una de 26 líneas: f o r y e @140 k s p o @192 y e @140 @164 p o @192 y e @140 d y e k y; la
  serie "p o @192 y e @140" se repite): ¿índice de clave por línea, como la letra índice del disco de Alberti? (1) Las líneas con el mismo signo NO se parecen
  más (diferencia de JSD +0,034 bits, z = +1,4); (2) las líneas no son más heterogéneas que líneas al azar del mismo texto (χ² z = +1,5). **Controles
  positivos**: clave distinta por signo z = +11,5 / +20,0; solo 6 glifos permutados por signo z = +6,3 / +10,7. **Descartado** un índice de clave por línea
  (que cambie ≥ 6 glifos). f66r: su columna lleva también signos del anillo de f57v (@169, @172, x); la transcripción no dice a qué línea va cada uno.

### E108 · La hoja 58 a fondo (f58r + f58v): ¿algo a simple vista? · `scripts/analisis/hoja58.py`, `scripts/analisis/margen_izq.py` → `results/imagenes/hoja58.json`, `margen_izq.json`
- Pregunta (usuario 2026-12-26): "investigar absolutamente todo lo que puedas sobre una hoja para ver si a alguien se le ha escapado algo a simple vista".
  Elegida la hoja 58 (sosa, solo texto, alta resolución, poco estudiada).
- Literatura: voynich.nu (cuaderno 8: quedan 57, 58, 65, 66; bifolios 58/65 y 57/66; faltan 59-64 —f58v era la última página antes del hueco—;
  estrellas de 6, 7 y 8 puntas; "recuerdan a las recetas del cuaderno 20"; párrafo 1 con 3 líneas sangradas "sin razón obvia"); foro voynich.ninja
  (MarcoP 2018: la sangría sería un hueco para una inicial que no se pintó); notas de ZL: "sospecho una secuencia tipo clave en el último párrafo" y
  "la mayoría de líneas del párrafo parecen tener un carácter inicial de más" (sin desarrollo publicado que hayamos encontrado). Stolfi: 403.
- **Margen izquierdo (lo nuevo)**: en el párrafo 3 de f58r el primer glifo de cada línea SOBRESALE del margen; el bloque está alineado por el
  SEGUNDO glifo. Medido con las cajas de E99: x0 de la 1.ª palabra (sin la 1.ª línea del párrafo, así la letra alta no interviene; decisión 16),
  quitada la inclinación del margen, contra la anchura prevista del primer glifo: pendiente −1,45 (p = 0,001, permutando dentro del párrafo;
  dispersión x0 21 px → 17 px alineando el 2.º glifo). Los otros párrafos de la hoja +1,25 y +2,52 (alineación normal); f58v y las páginas
  de recetas con cajas: nada significativo (f111r par 3 −4,8, p = 0,04, con pocas líneas). Columna de glifos sobresalientes (líneas 27-41):
  y y o y o o s y d s o s d y d — solo y/o/s/d, ninguna q (en A, 30 % de las líneas empiezan por otra cosa: p ≈ 0,005 de que pase en 15 líneas).
  Pero quitando ese glifo NO salen palabras más frecuentes (rango 48-60 de 104 párrafos): no es un prefijo separable evidente.
  Lectura posible (hipótesis, no comprobada): en los manuscritos de VERSO la inicial de cada verso se separa en columna a la izquierda;
  el párrafo 3 podría ser texto por versos, o la columna una marca añadida después (índice, numeración).
- Estrellas: dos familias. Las de 6 puntas (f58r par 1 y f58v par 1) tienen centro pintado de ocre/amarillo ((R+G)/2−B 59 y 52 frente a 36 y 34
  del pergamino) y un rabo que baja hasta la primera letra del párrafo; las de 7 y 8 puntas (f58r par 2 y 3) tienen un círculo de tinta y
  ningún pigmento (23-29 ≈ pergamino). f58v tiene 4 párrafos y una sola estrella; los párrafos 2 y 3 empiezan con una `p` enorme en el margen.
- Vocabulario: f58r tiene la MAYOR proporción de palabras que no aparecen en ninguna otra página (27 % de sus palabras; puesto 1 de 63 páginas
  con ≥ 150 palabras; mediana de A 16 %); f58v 15 % (puesto 23). 158 palabras exclusivas en la hoja, ninguna repetida; 40 sin vecina a un
  glifo (decisión 17). Parecido (coseno sin las 20 más comunes): f58r ↔ f58v 0,33; después f70r2, f86v6, f89r1 y f66v (0,29, mismo cuaderno);
  f66r 0,25; su compañera de bifolio f65v solo 0,08 (pocas palabras) y f57r 0,11. f58v se parece más a páginas B (f82v, f80r, f107v).
- Añadidos y correcciones: la línea f58v.33 ("garabateada después" según ZL) está escrita más pequeña entre dos líneas pero con la MISMA tinta
  (RGB 151/126/100 frente a 152/126/100 de la línea de encima): añadida en la misma sesión, no después por otra mano. Las tres últimas palabras
  de f58v.11 tampoco difieren en tinta. f58v.3 tiene una `k` repasada (corrección visible). f58r.4 termina en un glifo raro (@210) que IT2a lee `m`.
- Otras: repeticiones seguidas otar otar, chear chear, opaiin opaiin; primeras líneas de párrafo cargadas de `op-`/`yp-` (ypar ypal opal
  opaldaiin; opcheear ofadain opsheolaiin opydaiin), el efecto conocido de las horcas en primera línea. ZL/IT2a difieren en 39 de 80 líneas
  (más 13 solo en espacios), lo habitual. Las manchas rojas de abajo en f58v son del canto de las hojas de debajo.
- Conclusión: lo único medible que no hemos visto publicado es la columna de glifos fuera del margen en el párrafo 3 de f58r (confirma
  objetivamente la nota de ZL). Por sí sola no descifra nada; abre la prueba "¿líneas = versos?" y "¿columna = índice por línea?".
- **CORRECCIÓN (E109, mismo día)**: medido sobre la TINTA real (no con las cajas de E99 y anchos previstos) la dispersión del inicio de línea
  y la del 2.º glifo son iguales (14,1 frente a 14,3 px). Lo que hay es pequeño: las 3 líneas que empiezan por `s` (33, 36, 38) cruzan el
  margen ~25-40 px (2-3 mm); y/o/d no. Se explica por la forma de la `s` (trazo hacia la izquierda). El "p = 0,001" de arriba lo producían
  esas tres líneas a través de la anchura prevista de la `s`. Y la composición de las iniciales (solo y/o/s/d) NO es rara (p = 0,90 con la
  distribución de A: son las cuatro iniciales más comunes; el "p ≈ 0,005" era una cuenta elegida a posteriori). Imagen señalada para el
  usuario: scratchpad `f58r_par3_senalado.jpg`.

### E109 · El glifo inicial de línea en todo el manuscrito: ¿índice de clave, versos con rima, glifo separado? · `scripts/analisis/columna.py`, `hueco_inicial.py` → `results/imagenes/columna.json`, `hueco_inicial.json`
- Pregunta (usuario 2026-12-26: "profundiza en estas características todo lo que puedas"), a raíz de E108.
- A. Párrafos con iniciales de línea raras (≥ 10 líneas sin la 1.ª, verosimilitud frente a la distribución de su lengua, 4000 simulaciones):
  0 de 63 con p < 0,01 (esperados 0,6). f58r par 3 p = 0,90; f58v par 1 p = 0,12. No hay párrafos con "columna" especial.
- B. ¿Glifo inicial = índice de clave por línea (Alberti)? Parecido (JSD de glifos del resto de la línea) entre líneas del mismo párrafo con el
  mismo glifo inicial frente a distinto; nulo permutando iniciales dentro del párrafo. Real z = +0,39 (todo, 168 párrafos), −0,58 (A), +0,96 (B).
  Control positivo (cada inicial cambia 6 de los 8 glifos más comunes): z = +18,8 / +10,3 / +14,3. → DESCARTADO para claves de ese tamaño;
  una clave que tocase solo 1-2 glifos no se vería.
- C. ¿Líneas = versos con rima? Coincidencia del último glifo (k=1) o los dos últimos (k=2) de líneas consecutivas y a distancia 2 frente a
  distancia ≥ 3 en el mismo párrafo: z entre −1,2 y +0,7 (con y sin la 1.ª línea de párrafo). Control positivo (30 % de pareados): z +22 a +45.
  → No hay rima de final de línea (ni pareada ni alterna).
- D. Imagen (9 fotos, cortes de E100, hueco de E106): el primer glifo de la línea NO está más separado del resto de su palabra que la misma
  pareja de glifos dentro de la línea (diferencia −0,006 glifos, z = −0,4; uniones −4,8 %, z = −0,9; solo 8 parejas con casos suficientes).
  En bruto sí parece más suelto (0,14 frente a 0,10; unido 26 % frente a 38 %), pero es por qué glifos empiezan las líneas.
- E. ¿La `s` inicial sobresale en general? Inicio de tinta real (9 fotos, sin 1.ª línea de párrafo, quitada la inclinación del margen): las líneas
  que empiezan por `s` arrancan de media 14 px más a la izquierda que las demás (p = 0,07, n = 30): tendencia débil, propia de la forma de la letra.
  En f58r par 3 las tres `s` sobresalen (−19, −22, −26 px); en el par 1 de la misma página no (+3, +39, +44; solo la línea 7, −36).
- Conclusión: la nota de ZL ("carácter inicial de más", "secuencia tipo clave") no se sostiene con estas medidas: ni columna fuera del margen
  (solo la `s` por su forma), ni iniciales raras, ni índice de clave, ni rima, ni glifo despegado. Cerrado salvo idea nueva.


### E110 · Hoja 58: revisión visual completa (borrados, correcciones, tintas, colores, marcas) · a ojo + realces en scratchpad (sin script versionado)
- Pregunta (usuario 2026-12-26): "¿nada más interesante en esas páginas? Trazos, cosas que se intentaran borrar, formas de escribir, dibujos, rasgos".
- Método: las dos caras a resolución completa en 16 trozos revisados a ojo; mapas de realce (tinta débil fuera de la tinta normal, canal
  amarillo (R+G)/2−B menos fondo, contraste local); búsqueda automática de motas rojas/verdes; color y oscuridad de cada palabra (cajas E99).
- Resultado:
  - Borrados: ninguno visible (márgenes, mitad inferior vacía de f58r y huecos entre párrafos limpios en los tres realces).
  - Tinta: todo el texto es de la MISMA tinta; las palabras más oscuras/menos saturadas son recargas de pluma (oscuridad y croma van
    juntas). Solo el número "58" es de otra tinta (no aparece en el canal amarillo): foliación posterior. Corrección: solo la `k` repasada de
    f58v.3. La línea apretada f58v.33, misma tinta (E108).
  - Color: dos motitas ROJAS diminutas en el texto de f58v (línea 26, entre `ol` y `al` —donde ZL pone una coma— y línea 35): salpicaduras
    de pintura roja como la de los centros de estrella de las recetas. Nada verde sobre la hoja (lo verde es el canto de otras hojas y f65r).
  - Motas negras: una nube de ~40 puntitos sobre "cholty" de f58r línea 16-17 y puntos sueltos más negros que la tinta (suciedad o
    excrementos de mosca, típicos); algunos puntitos de pluma en la línea base entre palabras (f58r.4, f58v.24).
  - Estrellas: las de 6 puntas con rabo y centro amarillo de f58 son del MISMO tipo que las de las recetas (cuaderno 20), que alternan centro
    rojo y centro amarillo, todas con rabo hacia el párrafo; las de 7 y 8 puntas con círculo de tinta de f58r son de otro tipo. A ojo, en
    f105r el número de puntas varía (6-8) sin orden visible: el 6-7-8 de f58r parece casual.
  - Escritura: primeras líneas con horcas altas y `p` de penacho largo (efecto conocido); la última palabra de muchas líneas separada para
    llegar al margen derecho (el escriba ajustaba el final de línea); mancha redonda de líquido que atraviesa la hoja; cinta de reparación en el lomo.
- Conclusión: nada que dé una pista para descifrar; lo único "nuevo" son las motitas rojas (salpicadura del iluminador) y la confirmación de
  que las estrellas de f58 son las de las recetas.

### E111 · Categorías gramaticales inducidas (¿verbo, nombre…?) y orden entre ellas · `scripts/analisis/categorias.py`, `categorias_juntura.py` → `results/categorias.json`, `categorias_sm.json`, `categorias_juntura.json`
- Pregunta (usuario 2026-12-26): "sacar una frase de las que empiezan por s e ir hacia arriba; ¿establecer el uso sintáctico o morfológico de cada
  palabra (verbo, nombre u otra cosa)?". Nunca probado en el proyecto.
- Método: clases de palabra por sus vecinos dentro de la línea (palabras con ≥ 8 apariciones; contexto = palabra anterior y siguiente entre
  las 300 más frecuentes + inicio/fin de línea; PPMI → SVD 40 → k-medias, k = 8). Orden: IM clase→clase siguiente con validación cruzada
  (clases aprendidas en líneas pares, medida en impares) frente a las palabras interiores barajadas. Controles: latín e italiano reales en
  "líneas" de 9 palabras, Voynich barajado antes de aprender. Con y sin letra alta inicial (decisión 16).
- Controles: latín exceso +0,226 bits (z = +96; las clases recuperan categorías: medida V 0,34 frente a 0,16 al azar —una clase de
  et/in/ad/de/non/ut, otra de est/sunt/dixit/fecit, otra de eum/eos/te/me, otra de eius/eorum/suis…—); italiano +0,130 (z = +55);
  Voynich barajado +0,000 (z = +0,1). La herramienta funciona.
- Voynich: SÍ hay orden entre clases: +0,064 bits (z = +18; B +0,042 z = +18, A +0,011 z = +1,7); sin letra alta +0,047 (z = +13), B +0,093.
  Clases estables (acuerdo 0,84 entre semillas) y marcadas por el principio/final de la palabra (clase `-y`: chedy shedy…; `qo-`: qokeedy
  qokain…; `-r/-s`: or dar okar sar; `-aiin/-ar/-al`; una clase que prefiere el principio de línea: saiin shor tol…).
- PERO el tipo de orden NO es el de una lengua: en el Voynich casi toda la información está en la DIAGONAL (una palabra de una clase va
  seguida de otra de la MISMA clase: obs/esp 1,64-2,42 en la diagonal; la diagonal ≈ 100-119 % de la IM), mientras en latín/italiano está
  FUERA de la diagonal (clase X → clase Y, p. ej. preposición → nombre; máximo fuera 5,5 y 9,9; diagonal −14 % / 16 %). Es "lo parecido va
  junto" (autocopia, vocabulario local: fase 12), no "categoría A seguida de categoría B".
  Juntura (último glifo ↔ primer glifo de la siguiente, nulo que la conserva): explica ~54 % del orden en B (15-16 % en latín/italiano).
- Etiquetado de f58r par 3: la mitad de sus palabras son demasiado raras para clasificar (es la página con más palabras únicas, E108).
  Ej. f58r.38: s[-r/-s] ysheos[?] okaly[qo-/-y] cheos[o-/-l] otey[qo-] ykar[-r/-s] ls[-r/-s] aiin[-aiin/-ar] okaiin[o-] ytolkal[?].
- Conclusión: no se pueden asignar papeles de verbo/nombre: no aparecen categorías que se alternen como en una lengua. Compatible con que la
  palabra del Voynich NO sea la palabra del texto llano (cifrado verboso/silábico, E-fases anteriores), no con su ausencia de contenido (decisión 11).

### E112 · SÍLABA POR PARTES: cada palabra del Voynich = una sílaba; principio → ataque, final → rima (usuario 2026-12-27: "Continuamos", anotada la víspera) · `voynich/silaba.py`, `voynich/cpu/silaba.cpp`, `scripts/silaba.py`, `scripts/analisis/silaba_encaje.py` → `results/silaba_encaje.json`, `results/silaba_control.jsonl`
- Paso 0, encaje (`silaba_encaje.py`; mismas 34.863 unidades): la RIMA del Voynich (e*[oa]?i*d?[ylrnmsog]?) tiene 4,76 bits, como la rima de sílaba
  de las lenguas (núcleo+coda: 4,16-5,82); el PRINCIPIO (cabeza|cuerpo) 6,68 bits frente a 3,7-4,1 del ataque → haría falta ~6 grafías por ataque
  (o que el cuerpo lleve algo más). Unidades distintas: Voynich 7.022 (TTR 0,20) frente a 764-2.512 sílabas (0,02-0,07). IM dentro de la unidad
  1,23 (lenguas 0,54-1,22); entre unidades seguidas (rima → principio siguiente) 0,87 (lenguas 0,36-0,66).
- Solver: generalización de nomen.cpp: cada símbolo tiene CLASE (0 principio → ataque; 1 rima → núcleo+coda) y solo puede ir a unidades
  de su clase (inventario de la lengua que cubre el 99,5 %, cadena vacía incluida); salida de longitud variable, delta exacta por segmentos,
  cuadrigramas condicionales + entropía por clase (como pareja/nomen). Silabeo: ataque máximo legal (grupos iniciales de palabra del corpus).
- **Controles positivos (decisión 15)** — texto NO visto (10 % final), homófonos ∝ frec^0,6 con reparto de Dirichlet, solo símbolos con ≥ 5
  apariciones (como en el Voynich), 3 M iteraciones × 4 arranques, 6 hilos:
  la 34.000 sílabas, 1.459 símbolos, semillas 1 y 2: **99,7 % / 99,7 %** (acuerdo 1,00); con 5 % de símbolos mal leídos 98,6 %; largo de A
  (11.000, 720 símbolos) 99,5 %; cifrado con OTRO silabeo (coda máxima) 98,4 % (letras 97,7 %); it 99,5 %; osp_xv 98,3 %; fr 96,9 %;
  gmh 86,3 % (acuerdo 0,57; su texto de prueba es más corto). ~2,5-6 min por resolución.
  Recuento independiente (Python) de la puntuación del C++: 769,649 frente a 769,637 (redondeo).
- Pendiente: OK del usuario para lanzar sobre el Voynich (A → B → todo × 16 lenguas, controles wshuf y markov; después sin letra alta y sin cabeza).

### E113 · Campañas aparcadas recuperadas para la GPU (usuario 2026-12-27) · `config/search.yaml`, `config/relevo.txt`, `scripts/sin_pendientes.py`
- Usuario: "Recupera todas las campañas que se puedan ejecutar y no hayamos lanzado sobre la gpu". Desaparcadas (decisión 13 revocada para ellas):
  `alberti` (1.584), `comun` (1.980), `posicional_progresivo` (9.504), `posicional_progresivo_nuevas` (656 restantes). Gemelas nuevas con las lenguas
  de Flandes (no existían porque estaban aparcadas al crear E97): `alberti_flandes` (432), `comun_flandes` (540), `posicional_progresivo_flandes` (2.592).
  `anillos_brutal` (8.624) sigue aparcada: es solo de CPU.
- Orden (cortas primero, ritmos de GPU medidos: alberti ~55/h, comun ~93/h, posicional progresivo ~190/h): posicional_progresivo_nuevas (~3,5 h) →
  comun_flandes (~6 h) → alberti_flandes (~8 h) → posicional_progresivo_flandes (~14 h) → comun (~21 h) → alberti (~29 h) → posicional_progresivo (~50 h).
- Trampa evitada: `sin_pendientes.py flandes` contaba TODAS las campañas `%_flandes`; con las gemelas nuevas el relevo habría relanzado en bucle la cadena
  vieja. Ahora usa la lista fija de las 13 de E97, y `desaparcadas` es grupo aparte. Copia de la DB antes: `state/backups/search_antes_desaparcar_20261227.db`.

### E114 · ¿Por qué no salen palabras LARGAS en los descifrados? (usuario 2026-12-27: "¿no es raro que no hayamos encontrado una sola palabra más allá de 2-3 letras, aunque no significaran nada?") · `scripts/analisis/palabras_largas.py` → `results/palabras_largas.json`
- Método: en los textos descifrados guardados en la DB (≤ 3000 por grupo y lengua: pruebas reales y sus controles markov1/wshuf), palabras DISTINTAS del
  vocabulario completo de la lengua (≥ 2 apariciones) de 6, 7… letras como subcadena, por 1000 letras. Referencias de la misma longitud: texto real no visto
  (sin espacios) y galimatías de 4-gramas de la lengua (cadena de Markov de letras: lo mejor que fabrica un optimizador que solo mira cuadrigramas).
- Resultado (6 letras / 7+ por 1000 letras): lengua real 14-28 / 18-42; **galimatías de 4-gramas 8-15 / 3-10**; descifrados del Voynich **0,2-1,9 / 0,03-0,6**,
  IGUAL que sus controles (la: real 0,68/0,18, markov 0,69/0,21; it 0,68/0,10 frente a 0,65/0,11; fr 1,88/0,59 frente a 1,99/0,78…).
- Lectura: no es raro, es la firma de no tener la clave. Ni siquiera galimatías con buenas estadísticas de letras: con los modelos probados, el Voynich
  descifrado se queda MUY por debajo (legibilidad 0,5-0,85; el galimatías de 4-gramas da ~1). La estructura propia del Voynich (repetición, baja entropía,
  palabras rígidas) obliga a la salida a repetirse ("orahoratpratianet…") y las palabras largas no caben. Cuando el modelo es el correcto (controles positivos)
  aparecen solas: el latín recuperado por E112 da 30 por 1000.
- Consecuencia práctica: criterio INDEPENDIENTE de la puntuación (el optimizador no lo mira): `silaba.largas_por_1000` (≥ 6 letras). Añadido a E112
  (`rec[kind]["largas"]` en real, wshuf y markov). Un acierto verdadero daría decenas por 1000 frente a ~1 de los controles.

### E115 · CHECO ANTIGUO (`cs_old`) en todas las campañas (usuario 2026-12-28: "Mira el checo antiguo") · `scripts/corpus_checo.py`, `config/languages.yaml`, `config/search.yaml` (`<c>_checo`)
- Por qué (conversación del 2026-12-28): las bañistas desnudas del Voynich se parecen a las "doncellas de baño" de la Biblia de Wenceslao (Praga, 1390s) y a
  los baños del Bellifortis de Kyeser (1405); el manuscrito aparece en Praga y el C14 da 1404-1438. Nunca se había probado el checo. (El hebreo se dejó para
  después como prueba barata: el usuario y yo coincidimos en que "judíos con desnudos" pega poco.)
- **Corpus** (cs.wikisource, ediciones del s. XIX en dominio público; sin las páginas de introducción/notas de los editores): Dalimil (h. 1314, ed. Jireček
  1877; 124 k letras), Alexandreida (h. 1300; 85 k), Manuscrito de Hradec (h. 1360, sátiras de oficios incl. los bañeros; 9 k), Podkoní a žák (h. 1400; 11 k),
  Štítný, Kniežky o šašiech (h. 1376; 71 k), Hus, Dcerka (h. 1412; 41 k), Chelčický, O cierkvi svaté y O trojiem lidu (h. 1420-1440; 61 k) → **402 k letras**.
  Las Knihy naučení de Štítný no están en Wikisource. No hay recetarios ni herbarios checos antiguos accesibles (Křišťan z Prachatic quedaría bien: pendiente).
- **Grafía**: hacia 1400 se escribía con DÍGRAFOS (la de diacríticos de Hus, 1406, se generaliza más tarde): č→cz, ř→rz, š→ss, ž→z, ł→l, v→w; ě, ň, ť, ď y
  vocales largas sin diacrítico (j→i lo hace la normalización común). OJO: sin esta conversión la `ł` de la edición de Jireček no se descompone con NFKD y la
  normalización común TIRABA la palabra entera. Techo −4,298 (recuento independiente −4,296), suelo −6,539.
- **Controles positivos** (largo 2000, semillas 1/2/3): mono 100/100/100 %; homo30 99,9/100/99,9 %; homo30 largo 3000 99,9/99,9/100 %; homo40 99,9/100/99,9 %;
  anagrama 100/100/100 %. **`multi` beam+sa 7,8/25,9/14,1 %: falla como en todas las lenguas no latinas (E97)** → un "sin señal" en `multi` no descarta el checo.
- **Campañas gemelas `<c>_checo`** (langs [cs_old]; copia exacta de las `_flandes`, comprobado por código salvo `langs`), 16 en total: las 13 de E97 + las
  desaparcadas de E113 (alberti, comun, posicional_progresivo). `pum_checo` = los mismos 1280 candidatos de `pum_flandes`. **7036 trabajos**. Copia de la DB
  antes: `state/backups/search_antes_checo_20261228.db`. `anillos_brutal` (aparcada) es la única base sin gemela: si se replanificara metería cs_old.
- **Lanzamiento**: `config/relevo.txt` `checo_gpu` y `checo_cpu` (cadena larga), con requisito "no queda Flandes pendiente", DELANTE de `desaparcadas_gpu`
  (regla "cortos antes que largos": el checo son ~25-30 h, medidas con las `_flandes`, que tardaron ~52 h para tres lenguas; las desaparcadas ~130 h).
  Orden: `scripts/sin_pendientes.py` CHECO. Primeros resultados: revisar al arrancar (decisión 15).

### E116 · ALEMÁN DEL SUR DEL S. XV (`fnhd`) y VÉNETO ANTIGUO (`vec`) en todas las campañas (usuario 2026-12-28: "Adelante añade esos también a la búsqueda con el checo") · `scripts/corpus_sur.py`, `config/languages.yaml`, `config/search.yaml` (`<c>_sur`)
- Por qué (conversación del 2026-12-28, "¿a quién le pega dibujar desnudos en manuscritos entre 1450 y 1550?"): los baños con desnudos salen en los "hijos
  de los planetas" (Venus) de los libros domésticos del sur de Alemania (Hausbuch de Wolfegg h. 1480, Tubinga h. 1475) y en el De Sphaera de Módena (h. 1470);
  en la alquimia (Aurora consurgens, Buch der heiligen Dreifaltigkeit de Constanza, Splendor solis de Augsburgo); en los librillos de baños (Folz, Núremberg
  1480; Baden según Poggio, 1416). Nuestro `gmh` es alemán medio de los s. XII-XIV y nuestro `it`, toscano.
- **`fnhd`** (1,03 M letras): Narrenschiff (Brant, Basilea; impresión de 1499 transcrita en de.wikisource, espacio Seite: limpia, sin OCR; 193 k), Der Ring
  (Wittenwiler, Constanza h. 1408-10; ed. 1851; 233 k), Des Teufels Netz (lago de Constanza h. 1420; ed. Barack 1863; topado a 250 k), Buch der Natur (Megenberg,
  Baviera h. 1350, historia natural con hierbas; ed. Pfeiffer 1861; topado a 250 k), Oswald von Wolkenstein (Tirol h. 1400-1445; ed. Weber 1847; 105 k).
  Fuera: Ackermann aus Böhmen (OCR de Knieschek 1877 malo; la ed. de 1917 es casi toda aparato). Techo −4,259 (recuento independiente −4,261), suelo −6,584.
- **`vec`** (277 k letras): Libro di cucina del secolo XIV (recetario veneciano; ed. Frati 1899; 46 k), Trattati religiosi e Libro de li exempli (ed. Ulrich 1891;
  89 k), autos judiciales de Lio Mazor 1312-14 (ed. Levi 1904; 26 k), Poesie de Leonardo Giustinian (Venecia s. XV; ed. Wiese 1883; 116 k). Fuera: la Navigatio
  sancti Brendani en véneto (ed. Novati 1892): el OCR lee la s larga como f ("mefe", "cofa"). Techo −4,140 (recuento −4,141), suelo −5,984.
- **Limpieza**: el filtro por palabras-marca de Flandes (`corpus_flandes.py`, reutilizado) + avisos de Google Books + siglas de aparato, y un **2º filtro nuevo
  tipo EM**: trigramas de caracteres "antiguo" (líneas aceptadas) frente a "moderno" (líneas rechazadas por palabras del idioma de los editores), 3 vueltas
  reentrenando; se queda la línea si se parece más a lo antiguo. Quitó la prosa de los editores que se colaba (~20 % en el Buch der Natur, la introducción de
  Wolkenstein). Quedan erratas de OCR sueltas (como en `gl_pt_xv`). TRAMPA: en `languages.yaml` `no` y `on` sin comillas son booleanos (rompió build-lang).
- **Controles positivos** (largo 2000, semillas 1/2/3): fnhd mono 100/100/100 %, homo30 97,5/97,0/98,2 %, homo30 largo 3000 98,6/96,1/99,2 %, homo40 95,8/96,5/96,5 %,
  anagrama 94,5/90,0/100 %, `multi` 17,4/16,5/8,6 % (falla, como todas las no latinas). vec mono 99,9/100/100 %, homo30 98,5/100/99,6 %, largo 3000 99,6/100/100 %,
  homo40 98,2/100/99,8 %, anagrama 99,0/99,8/100 %, `multi` **86,5/80,4/80,9 %** (¡funciona bastante, a diferencia de las demás no latinas!).
- **Campañas gemelas `<c>_sur`** (langs [fnhd, vec]; copia exacta de las `_checo` salvo `langs`, comprobado por código), 16; `pum_sur` = los 1280 candidatos de
  `pum_flandes` × 2 lenguas. **14.072 trabajos**. Copia de la DB: `state/backups/search_antes_sur_20261228.db`.
- **Lanzamiento**: misma cadena que el checo (`checo_gpu` / `checo_cpu` en `config/relevo.txt`), las 32 campañas `_checo` y `_sur` INTERCALADAS de la más corta a la
  más larga (grupo `checo` de `scripts/sin_pendientes.py`), ~80-90 h, delante de las desaparcadas. Primeros resultados: revisar al arrancar (decisión 15).

### E117 · CIFRA AGRUPADA (con pérdida): varias letras comparten un glifo y el lector las distingue por el contexto (usuario 2026-12-28: "Prepáralo y mételo consecuentemente a la cola") · `voynich/agrupada.py`, `scripts/agrupada.py`, `scripts/agrupada_pasan.py`, `scripts/cola_agrupada.sh`
- Por qué (conversación del 2026-12-28): el manuscrito parece escrito y leído DE CORRIDO (sin tachones, ~5 manos, 240 páginas) y aun así nada lo rompe.
  Un sistema fácil de leer que la estadística no rompe es uno CON PÉRDIDA (como el T9): la correspondencia no es exacta y nuestro optimizador busca una
  exacta. Solo se había probado un caso particular, "sin vocales" (E64, y allí el control fallaba).
- **Modelo**: letra → grupo (partición de las 24 letras en K grupos) → glifo(s) homófonos o nulo. Lengua DERIVADA `<lengua>_g{f|d}{K}` (corpus con cada letra
  sustituida por su grupo) y el motor de clave única de E60 (`nulos.solve`) SIN CAMBIOS: glifo → grupo. **Lectura**: Viterbi de 2º orden con los trigramas
  de la lengua original dentro de cada grupo → texto en letras. Criterio decisivo: palabras largas por 1000 letras de la lectura (E114).
- **Particiones**: `f` FONÉTICA (fusiones acumuladas: i/y, c/k/q, s/z, u/w, x, b/p, d/t, g, f, m/n, l/r, e/i, o/u, a/o, h; p.ej. K=12: a·bfp·cgkqx·dt·e·h·iy·lr·mn·o·sz·uw)
  y `d` DATOS (agrupamiento de Brown de las letras por bigramas; en latín junta muchas consonantes). K = 14, 12, 10.
- Recuento independiente del techo de las derivadas: la_gf14 −3,767 (= −3,7670), la_gf12 −3,621 (= −3,6217).
- **Control positivo (latín, 60.000 glifos, 34 homófonos + 6 nulos al 20 %, 2 % de ruido, 200.000 iteraciones)**:
  | | grupos | letras leídas (techo) | palabras largas/1000 (texto original 29,8) |
  |---|---|---|---|
  | f14 | 100 % | 96,2 % (96,4) | 21,3 |
  | f12 | 100 % | 92,4 % (92,8) | 17,1 |
  | f10 | 100 % | 80,3 % (81,2) | 11,9 |
  | d14 | 100 % | 96,5 % (96,7) | 21,7 |
  | d12 | 100 % | 91,2 % (91,5) | 17,0 |
  Lectura f14: "ezdeusquifacismirabilianotamfecistiinpopuli…" (original "esdeusquifacismirabilia…"). **Funciona y se LEE**: un acierto real daría
  12-22 palabras largas frente a ~1 de los descifrados del Voynich hasta hoy.
- **Cola** (`scripts/cola_agrupada.sh`, relevo `cpu|agrupada`, detrás del nomenclátor y de la sílaba por partes): 1) controles con los MISMOS 50.000 iters del
  Voynich (la, it, gmh, cs_old × f/d × 14/12/10 × 2 semillas); 2) solo las (familia, K) que pasan (`agrupada_pasan.py`: grupos ≥ 90 % y ≥ 8 largas/1000 en la
  mayoría) → Voynich: 19 lenguas × glyph^/verbose × B/A, real + wshuf + markov, fwd → rev → wordrev (~20 h cada una) y sin letra alta (decisión 16).
  Resultados en `results/agrupada.jsonl` (`_sm`).

### E118 · ¿DÓNDE se para el escriba? Recargas de pluma frente a las palabras (usuario 2026-12-28: "¿Podrían las marcas de arranque de tinta ayudarnos?" → "Prepáralo todo y ponlo a la cola") · `scripts/analisis/recargas.py`, `scripts/cola_recargas.sh` → `results/imagenes/recargas.{json,md}`, `recargas_datos.json`
- Idea: si el escriba CIFRABA sobre la marcha desde un texto claro, pararía (y mojaría) al acabar palabras del texto claro → las recargas se acumularían tras
  ciertas palabras Voynich (las que cierran palabra latina). Si COPIABA un texto cifrado, no. Y si para él la palabra Voynich no era una unidad, habría recargas dentro.
- Datos: las 9 páginas de alta resolución (E99/E100; sin descargas nuevas): 3.934 palabras, 13.181 glifos. Oscuridad del núcleo (E104) por palabra y glifo, MENOS la
  esperada por la forma de sus glifos (media de cada tipo en la página). Recarga = subida entre palabras seguidas > 2,5 × mediana |dif|. 1.894 pares, 137 recargas.
- T1: ¿recarga × clase de la palabra anterior (final), siguiente (principio), largo? χ², nulo = permutar dentro de página × posición × tercil de tinta gastada.
  T2: asimetría (subidas − bajadas grandes) entre glifos seguidos, ENTRE palabras y DENTRO (por frontera interna: tras qo, tras ch/sh, antes de -dy…).
- Controles (revisión previa, decisión 15): positivos SINTÉTICOS sobre las secuencias reales (el manuscrito latino de control no tiene diente de sierra medible):
  recargas solo tras -y/-dy con amplitud 1,5× la mediana → detectado (p < 0,01) en 5-6 de 6; tras -n: 1,5× no (p 0,03-0,07), 3× sí 6/6 (E104: las recargas reales ≈ 3×).
  Negativo: oscuridades barajadas en la línea, con y sin diente de sierra al azar → 5 % de p < 0,05 (calibrado). T2: recargas concentradas tras `qo` → asimetría
  +0,58/+0,82 (detectado); recargas DIFUSAS dentro de las palabras → NO detectables (se diluyen en 9.500 fronteras).
- Primer resultado (500 permutaciones): final de la anterior p 0,026-0,032 con letra alta, 0,12 sin ella: tras palabras en `-y` (no `-dy`: -ey, -ky, -chy…) recarga
  el 12 % frente al 5-8 % del resto. Principio de la siguiente p 0,78; largo p 0,75. Glifos: ENTRE palabras asimetría +0,15 (IC 0,05-0,25), DENTRO −0,01 (IC ±0,06):
  las recargas caen entre palabras; ninguna frontera interna destaca. Lectura: indicio DÉBIL (no sobrevive a 3 pruebas × 2 versiones); con 9 páginas solo se ve
  un efecto fuerte. Para confirmarlo harían falta ~40-60 páginas de texto (descarga: pedir permiso). La versión final (2000 permutaciones) la lanza el relevo tras el nomenclátor.

### E118b · Recargas en 56 PÁGINAS (usuario 2026-12-28: "Sí adelante dale caña a todo") · `scripts/analisis/ampliado.py`, `recargas.py --ampliado` → `results/imagenes/palabras_ampliado.json`, `glifos_ampliado.json`, `recargas_ampliado.{json,md}`
- Descargadas 45 páginas más de archive.org (`voynich-manuscript-fhd`, 249 MB en total; procedencia y sha256 en `results/imagenes/procedencia.md`): recetas f103r-f116r
  (las 16 que faltaban), biológica f75r-f84v (20) y herbario A (f3r, f6v, f8r, f8v, f17v, f22r, f42r, f42v, f49r) + f1r y f49v ya bajadas. NNN ↔ folio por miniaturas a ojo
  (135 = f75r … 154 = f84v; 183 = f103r) y por el emparejamiento con ZL. Procesado E99/E100 aparte (no toca palabras.json/glifos.json): recetas 41-51 de ~50 líneas
  emparejadas, biológica y herbario peor (figuras), 18.919 palabras, 52.697 glifos; anchos real/desplazado r 0,55 / 0,08 (alineación válida).
- 7.031 pares, 525 recargas (≈ 1 cada 13 palabras). **Trampa encontrada**: las palabras CORTAS o raras "recargaban" más (1 glifo: 14 %, p 0,016) por RUIDO de medida
  (menos píxeles → saltos mayores). Corregido dividiendo cada salto por la sd de ruido según el ancho (deciles): el efecto del largo desaparece (p 0,69-0,81).
- Quedaban efectos débiles del final (p 0,024 / 0,036 sin letra alta) y del principio (p 0,012 / 0,004). Prueba SIN contaminación (la palabra clasificada no entra en la
  resta: final con a-1 → b; principio con a → b+1): **final p 0,46 / 0,41; principio p 0,40 / 0,11** → nada. Potencia de esa prueba (controles sintéticos con la sd
  recalculada): recargas solo tras `-n` detectadas en 6/6 ya con 1,5× la mediana; solo tras `-y/-dy` (la mitad de las palabras) solo con 4,5× (3×: 1/6).
  Control negativo calibrado (0-5 % de p < 0,05).
- Glifos: recargas ENTRE palabras (asimetría +0,09, IC 0,04-0,15), DENTRO nada (−0,003 ± 0,03); ninguna frontera interna destaca (control concentrado tras `qo`:
  +0,25 / +0,60 detectado).
- **Conclusión**: el escriba mojaba ENTRE palabras y no dentro (la palabra Voynich es una unidad de escritura, como en E106), pero NO elegía detrás de qué palabra:
  no hay rastro de fronteras de un texto claro en la tinta. No distingue copiar de cifrar sobre la marcha si la unidad del escriba era la palabra Voynich entera.
  Lo que no ve: preferencias suaves por una clase muy frecuente (-y/-dy) y recargas repartidas dentro de las palabras.

### E119 · CIFRA APILADA: agrupada (E117) + otra capa a la vez (usuario 2026-12-28: "Prepáralo todo y ponlo a la cola para cuando acabe lo actual") · `voynich/agrupada.py` (`mal_trocea`), `scripts/agrupada.py --tag _apilada`, `scripts/cola_apilada.sh` → `results/agrupada_apilada*.jsonl`
- Motivo: cada truco "legible de corrido" se probó SOLO (verboso, nulos, abreviaturas, agrupada…); un lector entrenado aplica dos o tres a la vez. E117 ya junta
  agrupada + homófonos + nulos + nuestra tokenización verbosa; falta: (a) que NUESTRA agrupación de glifos esté MAL (el escriba usa otras unidades), (b) agrupada
  sobre lenguas ABREVIADAS de verdad (la_abr, fr_abr de CoMMA, E64), (c) agrupada con la agrupación verbosa APRENDIDA (`apr_todo`).
- Control (a), `mal_trocea`: una fracción `tokerr` de los símbolos mal troceada SIEMPRE igual: la mitad, las parejas más frecuentes leídas como un solo símbolo (su
  letra se pierde); la otra mitad, símbolos leídos como dos (el trozo de más es un nulo). 10 % y 20 %, en la e it.
- Cola (detrás de E117, requisito state/agrupada.ok, solo las familia/K que pasaron E117): controles → abreviadas que pasan × glyph^/verbose/apr_todo × fwd/rev/wordrev
  + sin letra alta → si el troceo del 10 % pasa: apr_todo × 19 lenguas × fwd/rev/wordrev + sin letra alta. Criterio decisivo: palabras largas frente a sus controles.
- Control (revisión previa, 1 semilla, 50.000 iteraciones como en la cola; f12): **la con 10 % mal troceado: letras 91,6 % (techo 92,8 %), largas 15,4 (techo 18,3)**;
  con 20 %: 90,6 %, 15,3 → la agrupada AGUANTA una tokenización equivocada. **la_abr f12: grupos 100 %, letras 86,3 % (techo 86,6 %), largas 36,3**; d12: 100 %,
  78,9 %, 28,1. Con troceo equivocado el acierto por glifo baja (86,8 %) solo por los trozos de más: el paso se juzga por la lectura (≥ 90 % de su techo y largas ≥ 8).

### E120 · CAPAS APILADAS: tabla lado-del-texto × lado-de-los-glifos con VALIDACIÓN CRUZADA (usuario 2026-12-29: "¿Cómo vas a combinar los cifrados fáciles?" → "Muy bien adelante") · `voynich/derivadas.py` (`construye_sv`), `voynich/agrupada.py` (`cv`), `scripts/agrupada.py` (`bloques`), `scripts/cola_e120.sh` → `results/agrupada_e120*.jsonl`
- Idea: cada truco fácil es una transformación del CORPUS (abreviar, quitar vocales, agrupar letras: lengua derivada) o de la TRANSCRIPCIÓN (unidad = glifo /
  verbosa / aprendida, variantes fundidas k=t ch=sh l=r a=o e+, letra alta, dirección); el mismo motor de clave única (homófonos + nulos) y la lectura Viterbi
  sirven para cualquier casilla. E117 = agrupada; E119 = agrupada × abreviada × troceo equivocado; E120 = SIN VOCALES (19 lenguas + latín/francés abreviados) ×
  agrupada × glyph^/verbose/apr_todo × B/A × fwd/rev/wordrev, + variantes fundidas y sin letra alta (fwd).
- Lenguas derivadas nuevas: `<l>_sv` de nl_xv, gml, pcd, cs_old, fnhd, vec y `la_abr_sv`, `fr_abr_sv` (techos −4,08…−4,31).
- **Validación cruzada** (nueva, también para E117 y E119, que aún no habían arrancado): bloques de 50 palabras (~5 líneas), 1 de cada 5 apartado; la clave se aprende
  con los otros 4 (corte entre bloques) y se LEE el apartado sin tocarla: `largas_test` y `delta_largas_test` frente a los mismos controles (wshuf y markov troceados
  igual). Lo que solo da palabras en lo aprendido es sobreajuste. `--sin-cv` lo desactiva.
- Control positivo con validación cruzada (1 semilla, 50.000 iteraciones, apartado / aprendido / techo de letras; largas apartado y del original):
  la d12 91,7 / 91,1 / 91,5 %, 29,3 (orig. 29,8); la_sv d12 97,1 %, 17,3 (11,0); la_sv f12 70,6 %, 11,3; la_abr_sv d12 94,2 %, 9,2 (11,7); cs_old_sv d12 93,0 %, 6,4 (5,5);
  it_sv d10 90,9 %, 8,4 (6,5). Grupos 100 % en todos. Sin vocales hay pocas palabras largas incluso en el original → criterio de paso: largas ≥ min(8, ½ del original).
- Prueba real (verbose/B/fwd/la_sv_gd12): 20 s por configuración con sus dos controles (no 160 s como se estimó para E117) → E117 y E119 también serán mucho más cortos.
  Sin señal en esa casilla (largas 2,4 / apartado 3,7 frente a controles 2,2 / 3,9).
- Cola: `cpu|e120` detrás de E119; controles (la_sv, it_sv, cs_old_sv, fnhd_sv, la_abr_sv × f/d × 14/12/10, con validación cruzada) → solo lo que pasa → ~2.300 + ~1.500
  configuraciones (~20 h).

### E121 · CIFRA DE SELECTOR: una marca dice qué glifos valen, o un glifo de inicio y otro de fin (usuario 2026-12-29) · `voynich/selector.py`, `scripts/analisis/selector_criba.py`, `scripts/selector.py`, `scripts/cola_selector.sh` → `results/selector_criba.{jsonl,md}`, `results/selector*.{jsonl,md}`
- **Idea del usuario**: "un carácter indicara que se tome la siguiente letra o las siguientes dos o la anterior y la siguiente o las dos anteriores… o que haya un
  carácter de inicio y otro de fin". El resto sería relleno (por eso el texto se repite tanto). Es nuevo: E60 quitaba tipos de glifo ENTEROS; aquí el mismo glifo
  vale o no según lo que tenga al lado, y ningún ataque anterior habría leído nada si fuera así.
- **Reglas** (`selector.reglas`; ~1.280 por caso, más ~400 uniones): marca = espacio (`#`) o uno de los 22 glifos más frecuentes; toma +1, +2, −1, −2, (+1,+2),
  (−2,−1), (−1,+1), cada glifo una letra (`@`) o lo tomado = UN símbolo (`=`, verboso: marca+siguiente, pareja…); dentro de la palabra (`pal`) o ignorando espacios
  (`flujo`). Corchetes inicio…fin con los 14 glifos más frecuentes (también inicio = fin, interruptor), quedándose con lo de dentro o de fuera. Uniones: dos marcas, cada
  una con su desplazamiento (las 30 mejores de una marca). Troceos glyph y eva × secciones B y A × con y sin letra alta (decisión 16).
- **Criba sin clave** (condiciones NECESARIAS para letra a letra, simple u homofónico con homófono al azar): (1) **m1**: la sustitución no baja la entropía →
  H1(seleccionado) ≥ H1 de la lengua de MENOS entropía (19 + abreviadas + sin vocales; la mínima es pcd_sv ≈ 3,41 bits) en un trozo del mismo largo; (2) **mi**: lo que
  toman dos marcas seguidas son letras seguidas del claro → su información mutua debe ser la de la lengua (el homofónico la CONSERVA: I(C1;C2) = I(P1;P2)); se resta la del
  texto barajado (sesgo). Las lecturas erróneas (decisión 17) SUBEN la entropía y BAJAN la mi solo un poco: control con 2 % de glifos cambiados.
- **Control positivo de la criba** (latín, italiano, checo, alemán, checo sin vocales y latín abreviado ESCONDIDOS en el texto real de B con 6 reglas, 3 semillas):
  m1 ≥ +1,05 siempre; mi 0,18-0,62 (la menor, la_abr y cs_old_sv). Umbral mi = mitad del menor = **0,09 bits**.
- **Resultado de la criba** (glyph/B con letra alta; los otros 7 casos iguales): de 246 reglas de una letra por glifo pasan **6**; la mediana de mi con una toma por
  marca es **0,024 bits** (controles 0,18-0,62). Lo que toman marcas seguidas está casi DESLIGADO: no son letras seguidas de una lengua. Ejemplos: primer glifo de
  cada palabra (`#@+1`, acróstico) H1 3,33 < 3,42 y mi 0,063; último glifo (`#@-1`) H1 2,37 (imposible); glifo tras `o` H1 −0,61 por debajo. Pasan sobre todo
  CORCHETES (216 de 769) y UNIONES (107 de 398), pero porque sus tomas quedan a 1-3 glifos y la propia estructura local del Voynich da esa ligazón: la criba no puede
  juzgarlas → ataque con clave. Verbosas: pasan 22 de 135. Total que pasa: ~300-400 reglas por caso.
- **Ataque con clave** (`scripts/selector.py`): lo seleccionado → homofónico + nulos de E60 (`nulos.solve`, 50k iteraciones, 8 arranques); controles wshuf (palabras
  barajadas y después la regla) y markov (cadena de glifos y espacios y después la regla). Se salta una regla que selecciona ≥ 90 % lo mismo que otra ya hecha (del mismo
  tipo, @ o =): ~150-180 reglas distintas por sección. **Control positivo con clave: 99-100 % de letras, ac2 1,00, sc 0,22-0,40** en las 6 reglas (o@+1, #@+1,
  ch@−1,+1, [q…y], #=−1,+1, o=+1,+2) × latín/italiano/checo × 3 semillas, al largo real (12.500-32.000 símbolos), 3-17 s por resolución. OJO: el markov de las
  verbosas llega a sc +0,13 y el de los corchetes a ac2 1,00 → criterio: **ac2 ≥ 0,8 Y sc ≥ 0,05 Y sc ≥ max(controles) + 0,05**.
- **Cola** (relevo): `selector1` detrás de E119 y delante de E120 (más corta); `selector2` detrás de E120 (ver tandas abajo). Sin cubrir aún: rev × 14 lenguas,
  sin letra alta × 14, eva × rev/sm, sin vocales para lo que no son trocitos de palabra.
- **Trocitos de CADA palabra** (usuario: "X e Y en casi todas las palabras, para coger solo trocitos de cada palabra"): corchetes `pal`. Si los trocitos son
  fragmentos de un texto seguido, NO encaja: mi 0,00-0,09 frente a 0,21-0,55 con latín/italiano/latín abreviado/checo sin vocales escondidos con la misma regla
  ([o…q], [ch…y], [o…y], B y A, 2 semillas). **PERO** si cada trocito fuera una PALABRA ENTERA del claro, la ligazón entre trocitos es la de fin de palabra →
  principio de la siguiente, casi 0 también en las lenguas (la 0,023, it 0,095, cs_old 0,023, la_abr 0,023, cs_old_sv 0,006): **la prueba mi no vale para los
  corchetes** y el largo tampoco descarta (trocitos de hasta 4,5-4,9 glifos de media; palabras de 2,2 letras en vec_sv a 5,4 en latín). Corregido: a los corchetes
  solo se les exige m1 → ~290 corchetes distintos por sección van al ataque con clave (los `pal`: 45 en B, 40 en A), también contra lenguas SIN VOCALES.
- **Tandas (reordenadas)**: `selector1` (~12 h) = marcas sencillas y verbosas (5 lenguas) + trocitos de cada palabra (5 lenguas + la_sv, it_sv, cs_old_sv,
  gmh_sv, fr_sv, la_abr); `selector2` (largo, >100 h) = corchetes en el texto y dos marcas, sin letra alta, rev, otras 14 lenguas, eva, resto.
- **Respuesta a "¿encaja con la repetición?"**: la repetición encaja con el relleno, pero lo que se esconde tendría que variar como las letras y estar encadenado
  marca a marca. Lo que sigue a una marca concreta casi no varía (el Voynich es muy predecible glifo a glifo) y lo de marcas seguidas no está ligado. Las marcas
  sencillas no encajan; quedan los corchetes, las dos marcas a la vez y las verbosas, que solo el ataque con clave puede juzgar.
- **Ampliación (usuario 2026-12-29: "sí, añádelo")**: (a) **glifos RAROS de inicio/fin**: corchetes con al menos un glifo fuera de los 14 más frecuentes
  (≥ 20 apariciones: en B s p m ckh cth f h cph g c x cfh; 1.920 reglas por caso; `selector_criba.py --raros`, registros `"raro": true`, ~0,3 s por regla).
  Las marcas raras SENCILLAS ya estaban (las 22 primeras); de las más raras (g, c, x, cfh) se toma demasiado poco texto. Con `pal`, un fin raro equivale a
  "desde el inicio hasta el final de la palabra" ([o…g] dentro pal: 30.470 glifos, m1 +0,30). (b) **cifra AGRUPADA de E117 dentro de los trocitos**
  (`scripts/selector.py --grupos "f,d 12" | auto`: cada lengua se cambia por sus derivadas `<l>_g{f|d}{K}`, se lee con Viterbi en la lengua original y se cuentan
  palabras largas por 1000 letras, E114) y **abreviadas** (la_abr, fr_abr, la_abr_sv, fr_abr_sv). Todos los registros llevan ya `largas` (real, wshuf, markov).
- Control positivo (latín agrupado escondido en el texto real de B, 1 semilla, 50.000 iteraciones):
  | regla | la_gf12 grupos / largas (markov) | la_gd12 |
  |---|---|---|
  | [q…y] dentro flujo (N 31.564) | 100 % / 19,6 (1,6) | 100 % / 18,7 (1,6) |
  | [o…y] dentro pal (trocitos, N 36.393) | 100 % / 18,5 (0,9) | 100 % / 17,0 (1,5) |
  | [s…ckh] fuera flujo (raro, N 32.988) | 100 % / 18,5 (2,5) | 97,4 % / 16,2 (1,4) |
  | [ckh…y] dentro flujo (raro, N 1.548) | 27 % / 5,0 (7,8) | 8 % / 4,8 (8,7) |
  Lectura "aenonfecerditamorteanimarumeorum…". Funciona salvo con un inicio RARO y lo de dentro: ~1.500 glifos son demasiado pocos para una clave (por eso
  `--min-n 2000`); eso NO se cuenta como descartado (decisión 15), solo no se puede atacar con clave (la criba sin clave sí lo mira con N ≥ 500).
- Cola: al principio de `selector2` (detrás de E120): criba de raros (~1,5 h) → control → ataque raros (5 lenguas + fr_abr, la_abr; 150 reglas por sección, ~10 h)
  → control agrupada → trocitos de cada palabra con agrupada `auto` (las familia/K que pasan E117; la, it, cs_old, la_abr; 60 reglas por sección) y con fr_abr,
  la_abr_sv, fr_abr_sv (~13 h) → el resto de la tanda 2.
### E122 · Regla florentina CON NULOS (hueco abierto de E74, 2026-12-30) · `scripts/analisis/florentino_nulos.py` → `results/florentino_nulos.md`
- Regla de Capponi (c_i = c_{i-1} + 1 + p_i, en un alfabeto de orden secreto) más signos NULOS que no mueven el estado: sin los nulos, todas las filas
  P(signo | anterior) son la misma distribución cambiada de sitio (dispersión de su entropía ≈ 0). E74 solo midió la variante sin nulos.
- Prueba: quitar cada conjunto de 0-4 tipos de glifo entre los 18 más frecuentes (4.048 conjuntos) y medir la dispersión (como E74, filas ≥ 300 casos al mismo n).
- **Control positivo** (latín con la regla, 3 nulos al 20 %, 2 % de signos cambiados, 3 semillas): sin quitar nada 0,197-0,200; el conjunto VERDADERO sale el
  PRIMERO de 4.048 con 0,021-0,025. Control negativo (latín sin cifrar): 0,474 → mejor 0,122 quitando 4 letras.
- **Voynich** (mejor conjunto de 4.048): B glyph 0,697 → 0,294 (e y i q); B verbose 0,497 → 0,262 (ch y qo sh); A glyph 0,717 → 0,259 (o i a q);
  A verbose 0,360 → 0,205 (y qo s dy); sin letra alta igual (B glyph 0,296, B verbose 0,263, A glyph 0,250, A verbose 0,350 → 0,169). Siempre ≥ 8 veces el control y PEOR que el latín sin
  cifrar con 4 letras quitadas. **Descartada la regla florentina con hasta 4 tipos de nulo** (troceos glyph y verbose, con y sin letra alta). No medido: nulos que
  también mueven el estado, o más de 4 tipos de nulo.

### E123 · ¿Escrito por COLUMNAS y copiado por filas? Transposición de palabras entre líneas (idea 2026-12-30, "sigue pensando ideas") · `scripts/analisis/vertical.py` → `results/vertical.md`
- Idea: si el claro se escribió en una rejilla por filas y se copió por columnas, las palabras ligadas (concordancia de E96) quedarían una ENCIMA de otra.
- Medida (sin clave; solo líneas seguidas, decisión 14): exceso de información mutua de final (2 últimos glifos), principio y palabra entera entre vecinas en la
  línea (H) y en la misma posición de la línea siguiente desde el principio (V) o desde el final (Vf), frente a la 2.ª palabra tomada de otra línea a 3-8 líneas.
- **Control**: latín seguido H/final +0,378, V +0,009; latín escrito por filas y copiado por columnas H +0,006, V +0,295, Vf +0,298 → la prueba lo ve de sobra.
- **Voynich**: B H/final +0,070, V +0,020, Vf +0,005; A +0,049 / +0,004 / +0,004 (igual sin letra alta). La ligazón está EN LA LÍNEA, como un texto escrito
  por filas. **Descartada** la transposición de palabras entre líneas (por columnas, desde el principio o el final). Lo único vertical: en A, palabras ENTERAS
  repetidas en la misma posición desde el final en líneas seguidas (+0,12): la autocopia de líneas vecinas ya conocida (fase 12), no una transposición.

### E124 · CONTRACCIÓN: palabra = primera + última letra de una palabra del claro (idea 2026-12-30) · `voynich/derivadas.construye_fl`, `scripts/cola_contraccion.sh` → `results/pareja*.jsonl` (lenguas `<l>_fl`)
- Motivo: la contracción es LA abreviatura medieval más común (dns = dominus, scs = sanctus, gra = gratia): primera(s) letra(s) + última(s) + signo. Encaja
  con la palabra rígida del Voynich (principio + cuerpo + rima): principio = 1.ª letra, rima = última, el cuerpo = signo de abreviatura. Distinto de E54 (allí la
  palabra = DOS LETRAS SEGUIDAS del texto continuo) y de E64/E120 (abreviadas reales y sin vocales).
- Lenguas derivadas `<l>_fl` (cada palabra real → 1.ª + última letra; las de una letra igual): techo/suelo la −4,320/−5,003, it −4,134/−5,514, fr −4,646/−5,732,
  gmh −4,584/−5,719, cs_old −5,078/−5,908. Ataque = el de E54 sin cambios (`scripts/pareja.py --splits par --langs <l>_fl`; principio+final, 100/50/15 homófonos).
- **Control positivo** (contracción simulada palabra a palabra con el 10 % final del corpus, 15 % ilegible, 1.500.000 iteraciones, 2 semillas):
  | lengua | palabras | letras | acuerdo (su Markov) | leg (Markov) |
  |---|---|---|---|---|
  | la | 23.000 (B) | 95,3-96,0 % | 0,98 (0,47-0,48) | 0,83-0,89 (0,48-0,57) |
  | la | 11.500 (A) | 94,1-95,0 % | 0,97-0,99 (0,49-0,50) | 0,86 (0,54-0,62) |
  | it | 23.000 | 98,6-98,7 % | 0,99 (0,58-0,93) | 1,00 (0,84-0,87) |
  | fr | 23.000 | 97,7 % | 0,99-1,00 (0,34-0,35) | 1,04-1,07 (0,90-0,93) |
  | gmh | ~6.700 (todo lo apartado) | 24-60 % | 0,30-0,51 | — |
  | cs_old | ~8.200 (todo lo apartado) | 14-19 % | 0,20-0,28 | — |
  Funciona en latín, italiano y francés; en alemán y checo el texto apartado es demasiado corto: allí un resultado vacío NO descarta (decisión 15).
  En italiano el Markov llega a acuerdo 0,93: decide la legibilidad frente a los controles, no solo el acuerdo.
- Cola: `cpu|contraccion1` (5 lenguas, B/A/todo × fwd/rev/wordrev, con y sin letra alta, ~2,5 h; detrás de E67 bis) y `cpu|contraccion2` (19 lenguas, troceo fijo
  y aprendido, ~12 h; detrás de la tanda 1 del selector).

### E125 · COMBINATORIA DE LLULL: ¿palabras = combinaciones de pocas casillas, como en las tablas del Ars? (idea n.º 3 de 2026-12-22; usuario 2026-12-30: "Adelante haz el Llull") · `scripts/analisis/llull.py` → `results/llull.md`
- Hipótesis: como en el Ars de Llull (letras B-K = conceptos, combinadas en tablas fijas de 2-3), cada palabra = casilla1 + casilla2 (+ casilla3) con pocos
  valores por casilla. Predicciones: (a) casillas INDEPENDIENTES (tabla completa: todas las combinaciones de los valores frecuentes usadas); (b) si la tabla es
  PARCIAL (combinaciones prohibidas), las usadas salen en proporción al producto de márgenes (cuasi-independencia); (c) si se copió una tabla, palabras seguidas
  que cambian UNA sola casilla (cuentakilómetros).
- Método, igual para todos los textos: troceo en K = 2 o 3 casillas no vacías aprendido del propio texto (EM + pulido por longitud de descripción, tipo Morfessor;
  palabras con ≥ 2 apariciones); relleno de la tabla de valores frecuentes (cubren el 80 %) frente al esperado si fueran independientes; KL entre la tabla y el
  modelo de cuasi-independencia (IPF con las casillas vacías como prohibidas) frente al KL de una muestra del propio modelo; pares seguidos en la línea que
  cambian una sola casilla frente a otra línea cercana (decisión 14). Voynich B y A, glyph y eva, con y sin letra alta (decisión 16). Lenguas: 24.000 palabras.
- **Controles positivos (todos OK)**: Llull de 2 y 3 casillas (9 y 20 conceptos, cada uno escrito con 1-3 letras) → troceo exacto, relleno 1,00 = esperado,
  KL = KL_sim (0,001-0,006); con 30 % de combinaciones prohibidas → relleno 0,69 y KL = KL_sim; tabla "3 de 9" copiada en orden → una casilla 0,71 frente a 0,11.
- **Resultado**:
  | texto (K = 2) | tabla | relleno (esperado) | KL cuasi / sim | una casilla real / nulo |
  |---|---|---|---|---|
  | Llull parcial (control) | 6×6 | 0,69 (1,00) | 0,001 / 0,001 | 0,223 / 0,222 |
  | lenguas (la, it, ca, osp_xv, fr, gmh, cs_old, enm) | 25×6…25×22 | 0,22-0,53 (0,86-1,00) | 0,16-0,59 / ≤ 0,008 | +0,00…+0,03 |
  | Voynich B glyph (con / sin letra alta) | 19×21 | 0,68 (1,00) | 0,55 / 0,013 | 0,133 / 0,118 |
  | Voynich A glyph (con / sin letra alta) | 25×11 | 0,68-0,69 (0,97) | 0,49 / 0,02 | 0,193 / 0,167 |
  Con K = 3: Voynich relleno 0,20-0,28 (esperado 0,78-0,93), KL 0,39-0,73 frente a 0,01-0,02; lenguas 0,06-0,12 y 0,44-0,80. Eva igual que glyph.
- **Conclusión: DESCARTADO** (ni tabla completa, ni tabla parcial, ni copia de tablas). El Voynich rellena su tabla de principio×final más que una lengua (68 %
  frente a 22-53 %: el troceo ch·edy, qok·eedy, d·aiin combina más libremente que raíz·terminación), pero las combinaciones usadas NO salen en proporción a sus
  márgenes (KL 0,5 bits, 30-40 veces lo de una tabla de Llull; igual que una lengua). Palabras seguidas: +0,01-0,03 (la autocopia ya conocida), nada que ver con
  copiar una tabla en orden (+0,60). Un glifo mal leído (decisión 17) no puede bajar un KL de 0,5 a 0,01.

### E126 · PISTAS EN LA IMAGEN (usuario 2026-12-30: "Sigue pensando en ideas. Igual hay algo en la imagen que no estamos viendo y da pistas") · `scripts/analisis/farmacia_herbario.py`, `rotulos.py`, `estrellas.py`, `estrellas_auc.py` → `results/rotulos.md`, `results/estrellas.md`, `results/imagenes/estrellas.json`
- Repaso previo de lo ya hecho con imágenes (E24 etiquetas/página, E58 nombres de planta, E68 zodiaco, E99-E110 fotos, E118 recargas) para no repetir.
- **E126a · Etiquetas de FARMACIA en el herbario** (¿la etiqueta de la planta pequeña = nombre de la planta dibujada en una página del herbario?): de 225
  etiquetas (≥ 4 glifos), 74 salen en el herbario frente a 147 ± 5 de palabras de los párrafos de farmacia del mismo largo; "específicas" (≤ 2 páginas, ≤ 4 veces
  en el MS) 7 frente a 14 ± 3,5. **Sin exceso** (las etiquetas son vocabulario propio, como ya decía E24). Las 7 parejas (f89r2 sodar → f53r, f89v2 chokam → f52r,
  f99v olsy → f5r, f100v okcheor → f93r, f101v olkor → f95r, f102v2 sarol → f39v, f89v2 chtchy → f42v/f47r) quedan para comparar los dibujos a ojo si se
  descargan esas fotos (no las tenemos: hace falta permiso).
- **E126b · Rótulos en círculo de 12 = meses o signos en orden** (f67r1: 12 radios; f67r2: 12 rótulos del círculo; orden de ZL): UNA clave común glifo → letra
  o nulo, con letras saltadas (abreviatura), alineamiento EM duro; 24 rotaciones/sentidos frente a 40 órdenes al azar de la MISMA lista (las listas falsas del
  corpus no sirven: meses y signos comparten terminaciones y encajan mejor que cualquier lista, z 2-5 en todo; primera versión descartada). Listas: meses en 13
  variantes (la, la ablativo, it, ca, los meses del propio zodiaco, osp, gp, fr, gmh ×2, enm, dum, cs_old) y signos en 7 lenguas; glyph y eva.
  Control positivo (meses cifrados con clave verbosa al azar, homófonos, 15 % nulos, 10 % letras saltadas): rotación correcta 8/9, p ≤ 0,05 en 6/9 (poder
  moderado). **Voynich: 5 de 80 con p ≤ 0,05 (lo esperable por azar: 4) y no repiten entre glyph y eva → sin señal.** Con este poder, no descarta del todo.
- **E126c · ESTRELLAS de las recetas (f103-f116)**: cada párrafo lleva una estrella; unas con el centro (o la estrella entera) ROJO y otras claras; un tercer
  tipo raro con el centro oscuro. Detección automática de manchas rojas en el margen asignadas a la 1.ª línea de párrafo de ZL (posiciones de E118b); fuera
  f104r, f108r, f111r, f111v, f112r y f114r (posiciones de línea mal emparejadas). 216 párrafos en 17 páginas (103 rojas, 113 sin rojo), revisado a ojo.
  - Las estrellas **ALTERNAN** roja/clara (rachas 162 frente a 119 ± 7 al azar; f103v, f105r, f113v, f115v casi estrictas): el adorno habitual de la época
    (colores alternos en calderones e iniciales), por sí solo no dice nada.
  - Texto según el color (permutando el color dentro de cada página): glifos p 0,16-0,21, letra alta p 0,4-0,5, largo p 0,5-0,6; **palabras p 0,016 (sin
    letra alta 0,008-0,010)**, también con un nulo que conserva la alternancia (girar la secuencia de cada página) y sin el primer párrafo de cada página
    (p 0,008). Bayes ingenuo dejando fuera cada página: AUC 0,596 frente a 0,494 ± 0,054 (p 0,017). Palabras más propias de los SIN rojo: qokeey (31/70),
    qokeedy (31/59), cheey; de los ROJOS: qotar (17/4), okaiin (44/29), aiiin (13/5).
  - **(NO CONFIRMADO en E126d)** **INDICIO DÉBIL, SIN CONFIRMAR** (unas 8 medidas probadas; p ≈ 0,01-0,02). Ojo: en f111r-f111v hay ~20 estrellas y ZL solo marca 6-8 párrafos: el
    "párrafo" de ZL no es siempre el tramo de una estrella. Para confirmarlo: asignar cada LÍNEA a la estrella que tiene encima (detectar también las claras,
    p. ej. por forma), recuperar las 6 páginas excluidas y repetir. Si se confirma: dos clases de entradas alternas → atacar cada clase por separado (¿una clave
    o un alfabeto por tipo de estrella?).

### E126d · CONFIRMACIÓN de las estrellas de las recetas (usuario 2026-12-30: "Adelante") · `scripts/analisis/estrellas2.py`, `estrellas2_control.py` → `results/estrellas2.md`, `results/estrellas2_despl.md`, `results/estrellas2_control.md`, `results/imagenes/estrellas_manual.json`, `results/imagenes/estrellas_grupos.json`

- **Anotación**: la detección automática de las estrellas CLARAS (por forma: perfil de tinta en el margen, borde del texto por franjas) no fue fiable
  (estrellas pegadas en f113r, borde del texto mal estimado en f105r/f113r/f114r). Se anotaron **A OJO** las 23 páginas f103r-f116r: posición en líneas
  (recta línea → altura con las alturas de E118b) y color (R = centro o pétalos rojos, C = clara), sin mirar el texto: **321 estrellas, 161 rojas, 160
  claras**. f111r tiene 17 estrellas (ZL marca 6 párrafos). Las 6 páginas que E126c dejó fuera entran ahora.
- **Alternancia casi perfecta**: 284 de 298 estrellas seguidas cambian de color (rachas 307 frente a 181 ± 8). Excepciones: f103r (varias C C), f108r (muchas
  claras seguidas: ¿pintura sin acabar?), f104r y f115r (una R R), f108v (una C C). Es el adorno alterno de la época.
- **Grupos**: cada estrella abre un grupo de líneas hasta la siguiente estrella (o hasta un comienzo de párrafo de ZL sin estrella); la estrella se pega al
  comienzo de ZL a ≤ 1,6 líneas (272 de 321 caen en uno). 321 grupos, 1010 de 1084 líneas. Robustez: desplazamiento común por página (`VMS_DESPL=1`, ±1 línea).
- **Resultado (divergencia de palabras, permutando el color dentro de cada página; con / sin letra alta)**:
  - 23 páginas: p 0,092 / 0,226 (con desplazamiento 0,084 / 0,152); glifos 0,19-0,21; largo 0,11-0,14.
  - **Las 17 páginas de E126c con los grupos bien hechos: p 0,116 / 0,206** (E126c daba 0,016 / 0,008: el efecto se deshace al corregir los tramos).
  - **Réplica en las 6 páginas nuevas: p 0,69 / 0,74** (con desplazamiento 0,96).
  - Fuera de muestra (Bayes ingenuo entrenado con las 17, adivina el color en las 6): AUC 0,564 / 0,527 frente a 0,496 ± 0,06 (p 0,13 / 0,32).
  - Las palabras más desequilibradas ya no son las de E126c (qokeey, qokeedy, qotar…): ahora qol, otchedy, kain / okal, qotchedy (cuentas pequeñas).
- **Control positivo de potencia** (dialecto inyectado en los grupos rojos: cada palabra de las 150 más frecuentes cambiada por su pareja con probabilidad q;
  8 semillas): 23 páginas detecta q = 0,2 en 6/8 y q = 0,3 en 8/8, pero q = 0,1 en 0/8; las 6 páginas solas tienen poca potencia (q = 0,3: 1/8).
- **Conclusión: NO SE CONFIRMA.** El indicio de E126c venía de los tramos de párrafo de ZL y de la detección parcial: con todas las estrellas desaparece y no
  se repite fuera de muestra. Descartada una diferencia de vocabulario entre colores de ≥ 20 % de las palabras frecuentes; una diferencia menor (≤ 10 %) no se
  puede descartar con este texto (decisión 15). Las estrellas alternan por adorno; no hay indicio de dos clases de recetas.

### E127 · Los 12 rótulos junto a las CARAS de f67r2 (usuario 2026-12-30: "Bájalo y vamos a pensar sobre él. Yo no tengo tan claro que sean meses o signos… centrarse en la parte derecha donde hay dos caras rojas y dos caras blancas y luego se van alternando. El texto justo debajo de las caras. ¿Se parece algo entre ellos?") · `scripts/analisis/caras_f67r2.py` → `results/caras_f67r2.md`

- **Foto**: archive.org `voynich-manuscript-fhd`, Voynich-New-121.jpg (f67r1 + f67r2; `results/imagenes/procedencia.md`). Revisado a ojo: los 12 loci `Ls` de ZL
  son los rótulos escritos junto a cada cara (radiales, hacia el centro), en el sentido del reloj desde las 9: qotoear, dchdar, y,saldal, ytodal, tol daiin,
  otar,dy, cho dal,g, ytchodly, octhys, ytokar, otolor, okodar (lectura de la foto compatible con ZL; k/t dudosos en okodar).
- **Caras**: lunas con la media luna sombreada en ROJO o en OCRE claro; color: **R B R B R B B R R B R B** (las dos blancas y las dos rojas seguidas, de las
  2 a las 5 en punto, son las que vio el usuario): una alternancia con UNA pareja vecina cambiada (F5-F6). La media luna está en el mismo lado en todas
  (vista con la cara hacia fuera): no parece marcar fases.
- **Parecido** (distancia de edición sobre glifos, y bigramas compartidos; con y sin letra alta):
  - Entre los 12: 0,71 frente a 0,79 ± 0,04 de 12 palabras del texto (p 0,03-0,05) pero 0,74 ± 0,04 de 12 rótulos astronómicos cualesquiera (p 0,21-0,32):
    se parecen como se parecen los rótulos entre sí (estilo de rótulo: o-/y- + galga, -dal/-dar/-ar), no más. Bigramas: p 0,09-0,19.
  - **Por color: nada** (los de distinto color se parecen incluso algo más; p exacto entre los 924 repartos 6/6 = 0,97; bigramas 0,12-0,13).
  - **Vecinos en el círculo**: por edición se parecen algo más (0,65 frente a 0,71 ± 0,03; p 0,016 / 0,041), por bigramas no (p 0,53-0,60): débil y con
    varias pruebas.
  - Parejas más parecidas: ytodal ~ ytokar (las dos blancas, OPUESTAS en el círculo, 4 y 10), qotoear ~ okodar (vecinas), y,saldal ~ ytodal (vecinas),
    otolor ~ okodar (vecinas), dchdar ~ okodar.
- **Son palabras casi únicas**: qotoear, ytodal, ytchodly, octhys, ytokar solo salen aquí; otolor también en un rótulo de f77v; saldal en f87r; dchdar en
  f39r y f104v; okodar 5 veces (dos en esta página: también en el centro). Las de dos palabras usan piezas corrientes (tol, daiin, otar, dy, cho, dal).
- Conclusión: los rótulos no se agrupan por el color de la cara; quizá algo por vecindad (débil). Ideas siguientes: comparar cada rótulo con el párrafo de SU
  sector (anillo del medio) y con el rótulo rojo de fuera del mismo sector; mirar los opuestos (6 parejas).

- **E127b · rótulo de cara frente al texto de SU sector** (`scripts/analisis/caras_sector.py` → `results/caras_sector.md`): distancia a la palabra más
  parecida del párrafo del mismo sector (y su encabezado) y al rótulo rojo de fuera, frente a los 12 giros y 5000 asignaciones al azar. **Nada**: párrafo
  p 0,53-0,67, rótulo rojo p 0,88-0,92 (con y sin letra alta). Pocas coincidencias sueltas (octhys ~ octhole, ytokar ~ ytoeopchey, y saldal ~ saral).
- **E127c · meses/signos con los rótulos de las CARAS** (`rotulos.py --caras` → `results/rotulos_caras.md`; misma prueba que E126b): con 40 órdenes al azar,
  12 de 40 filas con p ≤ 0,05 (el azar daría ~2), varias en glyph y eva a la vez (signos it/osp "pesci/piscis ←", meses enm "september →", gmh "wimmat ←",
  fr). Las filas no son independientes (nombres parecidos entre lenguas) y el nulo de 40 es grueso: repetición con 400 en `rotulos_caras_fino.py`.
  - **Con 400 órdenes** (`rotulos_caras_fino.py` → `results/rotulos_caras_fino.md`; filas marcadas + latín): p 0,010 (signos ca, glyph; eva 0,40), 0,015
    (meses enm glyph; eva 0,037), 0,015-0,028 (signos osp), 0,018 (meses gmh glyph; eva 0,09), 0,045-0,11 (meses fr), 0,055-0,068 (signos it); latín NADA
    (meses 0,38-0,45, signos 0,21-0,54); checo 0,18-0,76. Los arranques se CONTRADICEN: la cara de las 9 (qotoear) = septiembre (enm, sentido del reloj),
    octubre (gmh, al revés), Piscis (osp/it, al revés: ≈ febrero-marzo), Escorpio (ca).
- **E127d · control negativo** (`rotulos_caras_control.py` → `results/rotulos_caras_control.md`): sospecha de que el efecto venga de que los rótulos VECINOS
  se parecen (E127) igual que los nombres vecinos (septembER-octobER…). 12 juegos falsos de rótulos astronómicos al azar y 12 ordenados con vecinos igual de
  parecidos (0,648 frente a 0,646 de las caras), con las 4 listas de E127c: 4/48 y 4/48 pruebas con p ≤ 0,05 (≈ azar) y 0/12 juegos con ≥ 3 de 4 (las caras:
  4 de 4). La sospecha NO se confirma… pero esas 4 listas se eligieron porque las caras salían bien: repetición justa con las 20 listas (`TODAS=1`,
  `results/rotulos_caras_control_todas.md`; las caras: 6 de 20 en glyph).
  - **Repetición justa (20 listas, 12 juegos falsos con vecinos parecidos)**: los juegos falsos dan 31/240 pruebas con p ≤ 0,05 (13 %: la prueba se infla
    con listas parecidas entre sí y rótulos de vecinos parecidos); listas con p ≤ 0,05 por juego: 4, 3, 2, 1, 1, 1, 1, **6**, 4, 3, 1, 4. Las caras (6/20)
    quedan igualadas por 1 de 12 juegos falsos (p ≈ 0,15). **Conclusión E127c-e: los rótulos de las caras NO encajan con meses ni signos más que rótulos
    cualesquiera** (y los arranques se contradecían). Nota de método: con listas de 12 nombres correlacionadas, la "p" de E126b no es nominal (≈ 13 % de
    falsos positivos con 40 órdenes): los resultados de E126b sobre f67r1 y el anillo rojo (5/80) siguen siendo nulos.

- **E127f · "okodar" dos veces en f67r2** (pregunta del usuario: el rótulo de una cara aparece igual en el anillo de dentro): son DOS escrituras distintas en
  el pergamino (no un duplicado de la imagen): el rótulo junto a la cara de las 9 (F10, blanca, 12.º de ZL) y la 4.ª de las 8 palabras del anillo interior,
  al otro lado de la estrella (hacia las 3). Misma grafía (o-k-o-d-a-r). La línea de puntos que sale de una punta de la estrella va hacia la cara F10.
  okodar sale 5 veces en todo ZL (aquí ×2, f1v, f70r2 en un círculo, fRos en un círculo). Repetir un rótulo de ≥ 5 letras en la MISMA página de astronomía
  es raro: 16 de 485 (fuera de la Rosa, que acumula 9): f72r2 okaly, f72v3 okaly/otaly, f72v2 cheoldy, f73r otaly, f73v oteody y este.
- **Raspados y cambios de tinta (aparcado, usuario 2026-12-30)**: el primer mapa de color de tinta (teselas, a*/b* fuera de lo normal) marca sobre todo la
  PINTURA de plantas y figuras (f49r, f6v, f3r, f75r…), no tinta distinta. Para retomarlo: separar texto de pintura (máscara de trazo fino) y mirar solo líneas
  de texto. Prototipo en el scratchpad (no versionado): tinta.py.

### E128 · ATAQUE A LA RUEDA DE f67r2 (usuario 2026-12-30: "me centraría en si somos capaces de atacar esa colección del círculo. Con conceptos, nombres, signos, constelaciones, cualquier cosa. Si sacáramos eso el resto saldría solo") · `scripts/analisis/rueda.py` → `results/rueda_control_s*.md`, `results/rueda_real.md`, `results/rueda_nulo.md`

- **Geometría** (foto): las 8 palabras del centro están cada ~45° alrededor de una ESTRELLA DE 8 PUNTAS (≈ rosa de los vientos), en el sentido del reloj
  desde las 9: s.air (9, junto a la línea de puntos que va hacia la cara F10/okodar), soear, cpheey (12), okodar (~2-3), oepchod, s.acthhy, osar (6), oran.
  Galgas (pregunta del usuario sobre la "k"): centro – – p k p t – –; caras (desde las 9) t – – t t t – t t(cth) t+k t k: la k solo en ytokar y okodar (y en
  la okodar del centro).
- **Método**: UNA clave (glifo → letra o nulo, letras saltadas; EM duro de E126b) para leer A LA VEZ las 12 caras como lista de 12 en orden circular y las 8
  del centro como lista de 8. Estadístico = coste de compartir la clave (conjunto − por separado). Listas de 12: meses (13), signos (7), 12 vientos de Isidoro
  (la), apóstoles (la, it); de 8: vientos (it, ca, oc, la), 7 planetas + tierra (la, it). 23 × 6 × 2 esquemas = 276 parejas.
- **Control positivo** (misma clave verbosa al azar para las dos listas; 12 por nivel): rótulos de 8-11 glifos: orientación correcta 10/12, p ≤ 0,05 10/12;
  6-8 glifos: 9/12 y 7/12; 3-6 glifos: 0/12 y 2/12. Los reales miden 6,2 (caras) y 4,75 (centro): potencia JUSTA (lo que no salga no queda descartado).
- **Primeros resultados (sin calibrar)**: la mejor pareja en eva Y en glyph es la misma, **12 vientos de Isidoro + 8 vientos latinos**, con orientación
  coherente en los dos anillos (cara de las 9 = septentrio, centro de las 9 = aquilo, ambos al revés del reloj). Ojo: las dos listas comparten palabras
  (abarata compartir la clave): calibración con listas barajadas por pareja en marcha (`rueda.py nulo`, 100 por pareja).

- **Calibración (100 barajadas por pareja, `results/rueda_nulo.md`)**: p ≤ 0,05 en 9 de 276 (por azar ≈ 16; corregido en E128i: con 100 barajadas la p es discreta y p ≤ 0,05 sale 6 veces de cada 101); p ≤ 0,01 en 5 (≈ 5,5). Vientos 12 + vientos 8 latinos
  bajan a p = 0,05: su estadístico era el mejor porque las dos listas comparten palabras (también las barajadas). Las de p < 0,01 son mezclas sin sentido
  (apóstoles italianos + vientos italianos, signos italianos + vientos latinos, apóstoles latinos + vientos catalanes) y E127e ya mostró que esta p sale inflada.
  **Sin señal**: ninguna pareja coherente destaca.

### E128b · ¿FASES DE LA LUNA? SIMETRÍA EN ESPEJO (usuario 2026-12-30: "podrían ser las fases de la luna… qué ideas raras pero que encajen podrían tener esta duplicidad 8/12") · `scripts/analisis/espejo.py` → `results/espejo_f67r2.md`
- Fuente: Isidoro, Etym. III.54 *De formis lunae* (The Latin Library, `data/raw/isidoro_luna/etym3.html`, no versionado): bicornis, sectilis, dimidia, plena,
  dimidia, sectilis, bicornis + III.55 interlunium = 8 formas en círculo, SIMÉTRICAS (mismo nombre a ambos lados de la llena). Si el centro (8) o las caras (12)
  fueran una lista así, las palabras en posiciones espejo se parecerían. Estadístico: mejor eje (por posiciones o entre ellas), distancia media de las parejas
  espejo; nulo: mismas palabras barajadas con su mejor eje (20.000). Con/sin letra alta; glifos, EVA, bigramas.
- Resultado: centro p 0,94-0,98 (glifos/EVA; más DISPAREJO que al azar), bigramas 0,69; caras p 0,10-0,34. Con y sin letra alta igual. **Sin simetría en espejo.**
  El detalle de las galgas del centro (p k p alrededor de okodar, la 4ª) sale 1 de cada 21 por azar, pero elegido después de mirar: no cuenta.
- Los dibujos tampoco cambian de fase: las 12 caras llevan la media luna igual y del mismo lado.
- Ideas 8/12 de la época anotadas para el ataque de E128 (listas cortas de nombres): 8 horas canónicas, 8 formas de la luna (Isidoro), 8 "figuras" astrológicas
  de Isidoro III.14 (diametra, quadrata, trigona, hexagona, asyndeta, simul, superferens, superfertur), 12 casas astrológicas (verso "vita, lucrum, fratres,
  genitor, nati, valetudo, uxor, mors, pietas, regnum, benefacta, carcer"), 8 partes de la oración (Donato), 8 vicios de Casiano, 8 bienaventuranzas/12 apóstoles,
  12 signos en la 8ª esfera. Se añadirán en una sola tanda cuando acabe la calibración de E128, contando todas las listas en la corrección por azar.

### E128c · ¿DIOSAS? (usuario 2026-12-30: "Al ser caras de mujer podrían ser diosas de la antigüedad?")
- Las 12 caras (foto) son diminutas y casi iguales: una media luna con cara; no se distingue sexo.
- Manilio (Astronomica II) da un dios tutelar a cada signo, 6 diosas y 6 dioses: Palas, Venus, Apolo, Mercurio, Júpiter, Ceres, Vulcano, Marte, Diana, Vesta,
  Juno, Neptuno (F F M M M F M M F F F M). Las caras tienen 6 rojas y 6 blancas: ¿color = sexo? Mejor acuerdo en 24 orientaciones × 2 asignaciones: 8/12;
  cualquier patrón 6/6 al azar llega a 8 (p ≈ 1). **No.** (cálculo en línea, sin script)
- A la tanda de listas de E128: los 12 dioses de Manilio por orden de signos y las 12 Horas (diosas de las horas, Higino) si se confirma el texto.

### E128d · TANDA AMPLIA DE LISTAS (usuario 2026-12-30: "Santas… reglas de matemáticas… música… ciudades. Prueba todo lo que se te ocurra. Si la clave encaja se tiene que ver claro") · `LISTAS=amplia scripts/analisis/rueda.py real|nulo` → `results/rueda_real_amplia.md`, `results/rueda_nulo_amplia.md`
- Solo listas con ORDEN FIJO de la época (sin orden, 12 palabras cualesquiera encajan con todo; por eso ciudades no: no hay lista canónica ordenada).
  +13 de 12: dioses de Manilio (por signos) y de Ennio, 12 casas, horas 1-12, números 1-12 (la, it), tribus (Gén 49), piedras del Apocalipsis (Ap 21),
  frutos del Espíritu (Gál 5,22 Vulgata), mártires y apóstoles del Communicantes (canon de la misa), profetas menores, 12 césares.
  +12 de 8: horas canónicas, formas de la luna (Isidoro), figuras/aspectos (Isidoro), partes de la oración (Donato), vicios de Casiano, 8 tonos de la música,
  santos del Nobis quoque, santas (María + las 7 del canon; letanía), Filosofía + 7 artes, números 1-8, algorismo de Sacrobosco (sin numeratio).
  En total 36 × 18 × 2 esquemas = 1296 parejas. Cribado con NN = 30 barajadas por pareja; las mejores, con más barajadas y juegos falsos (como E127e).
- Lanzado en cadena tras la calibración de E128 (tarea en segundo plano).

### E128e · ¿"SE TIENE QUE VER CLARO"? LECTURA FUERA DE MUESTRA · `scripts/analisis/rueda_lee.py control` → `results/rueda_lee_control.md`
- Idea: con la clave ajustada en las 20 palabras de la rueda, leer el resto de f67r2 (anillo rojo, párrafos, encabezados) y ver si sale lengua mejor que
  con claves de listas barajadas. CONTROL POSITIVO (decisión 15): listas latinas + latín del tamaño del resto, todo con la misma clave verbosa al azar.
- Resultado: **el control FALLA**. Con la lista VERDADERA el resto se lee como galimatías (legibilidad 0,10-0,44) y solo 1 de 12 casos supera al nulo
  (p ≤ 0,05). 20 palabras cortas no fijan una clave verbosa (homófonos, glifos dobles, nulos) que sirva para leer otro texto.
- Conclusión: con este tipo de cifra, acertar la lista de la rueda NO se vería "claro" en el resto de la página; la prueba no tiene potencia y no se aplica al
  real (no descartaría nada). Haría falta más texto con contenido conocido.

### E128f · GLIFOS QUE PUEDEN SER DOS O DOS QUE PUEDEN SER UNO (usuario 2026-12-30: "seamos permisivos en esta búsqueda y las consecuentes")
- `VMS_PERMISIVO=1` (`rotulos.alinea`): además de glifo → letra/nulo y letra saltada, 1 glifo → 2 letras (ligadura) y 2 glifos seguidos → 1 letra, con
  penalización `VMS_PEN_MULTI` (1,0) y su coste de clave. Sin la variable, todo igual que antes (comprobado: `cifra` por defecto da lo mismo).
- Control: `rotulos.cifra(ligas=, parte=)` mete bigramas escritos con un glifo y glifos leídos partidos en dos; `rueda.py control` con LIGAS, PARTE,
  VMS_PERMISIVO → `results/rueda_control_s35[_l3_p10][_perm].md`. Decisión 17 ampliada en CLAUDE.md.

### E128g · ALQUIMIA, ELEMENTOS Y LISTAS DE 7 (usuario: "Hermes Trimegisto… alquimistas… elementos estilo oro plata"; "Incluso viento fuego aire") · `LISTAS=alquimia rueda.py real|nulo` → `results/rueda_*_alquimia.md`
- 12: procesos de Ripley; elemento de cada signo desde Aries (ignis terra aer aqua ×3, la/it); cualidad (mobile fixum commune ×4).
  8: rueda de elementos y cualidades (ignis calidum aer humidum aqua frigidum terra siccum; la/it), elementos y humores.
  7 con una palabra del centro LIBRE (8 huecos probados, también en el nulo): metales (Saturno…Luna), planetas (la/it), días (la/it), artes, dones,
  virtudes, pecados (SALIGIA), sacramentos, las 7 santas del canon, las 7 iglesias. 1344 parejas (solo las que llevan alguna lista nueva). En cadena tras _amplia.
- Hermes Trismegisto: sus listas conocidas (15 estrellas, piedras y hierbas del Liber Hermetis; 36 decanos) no son de 12 ni de 8.

- **Control del modo permisivo (E128f)**, 12 casos (3 parejas × 4 semillas), letras saltadas 0,35; casos con p ≤ 0,05 (orientación correcta):

  | alineamiento | sin errores de segmentación | con 3 ligaduras + 10 % de glifos partidos |
  |---|---|---|
  | estricto (el de siempre) | 8/12 (9/12) | 6/12 (5/12) |
  | permisivo, penalización 1 | 5/12 (4/12) | 2/12 (6/12) |
  | permisivo, penalización 3 | 5/12 (6/12) | 7/12 (6/12) |

  El estricto ya absorbe bien los glifos partidos (una mitad → nulo); el permisivo con penalización 1 inventa demasiado. Con penalización 3 (por defecto
  desde ahora) gana un poco si hay errores de segmentación y pierde sin ellos → se usará como SEGUNDA pasada ("con y sin"), no en lugar del estricto.
  Ficheros `results/rueda_control_s35[_l3_p10]_perm_pen{1,3}.md`.

### E128h · HERMES (15) Y OTRAS LENGUAS (usuario 2026-12-30: "aunque no encaje porque son 15 prueba subconjuntos. También prueba en otros idiomas… checo, francés, occitano, alemán del sur") · `scripts/analisis/rueda2.py` (TANDA=lenguas|hermes|alquimia) → `results/rueda2_<tanda>.md`
- Hermes: Agrippa I.32 ("the doctrine of Hermes, and Thebit"; esotericarchives.com): 15 estrellas (Algol … Deneb Algedi), sus 15 piedras y sus 15 hierbas, en
  orden. Ventanas de 12 o de 8 nombres SEGUIDOS (lista circular) con todas las rotaciones; subconjuntos sueltos no (455 o 6435 formas: encaja todo).
  Control (piedras, ventana de 12 al azar + planetas, clave verbosa, saltadas 0,35, 20 barajadas): 2 de 4 con p = 0, 1 con 0,15, 1 fallo.
- Lenguas: meses, signos, números 1-12 frente a números/vientos/rueda de elementos/planetas/días/metales de la MISMA lengua: fr, oc, ca, osp, cs_old
  (dígrafos), alemán del sur (Pfinztag, Ertag), it, enm, dum. 108 parejas. Grafías aproximadas de la época (sin fuente para cada una).
- Más rápido: las 3 mejores orientaciones de cada lista (real o barajada) se calculan una vez y sirven para todas sus parejas. La tanda de alquimia
  (E128g, 672 parejas) se pasa aquí en vez de `rueda.py nulo` (cadena anterior cancelada antes de empezar). NN = 50 por lista.
- En cadena tras `rueda.py nulo` de _amplia: lenguas → hermes → alquimia.
- **Resultado «lenguas»** (`results/rueda2_lenguas.md`): 216 pruebas (108 parejas × glyph/eva), p ≤ 0,05 en 7 (por azar ≈ 8), p = 0,02 (la mínima) en 3
  (≈ 4). Las de arriba sin coherencia entre esquemas (signos+planetas ingleses solo en eva; meses+planetas castellanos solo en glyph). **Sin señal** en
  francés, occitano, catalán, castellano, checo, alemán del sur, italiano, inglés medio ni neerlandés.

### E128i · TANDA AMPLIA CALIBRADA (santos, música, matemáticas, piedras, horas, Isidoro, vicios…) · `LISTAS=amplia NN=30 rueda.py nulo`
- 1296 parejas (DOCE2 + OCHO2 + las de E128 × glyph/eva), 30 barajadas cada una (`results/rueda_nulo_amplia.md/.json`).
- **Sin señal**: p ≤ 0,05 en 73 (por azar ≈ 84); p = 0 en 31 (por azar ≈ 42). OJO, error corregido: con N barajadas la p es discreta y p = 0 sale por
  azar 1 vez de cada N + 1; los "por azar" de los informes usaban 0,05·n y 0,01·n (subestimaban lo esperable). Corregido en `rueda.py`, `rueda2.py` y en
  `results/rueda_nulo.md` (E128: 9 frente a ≈ 16, 5 frente a ≈ 5,5: tampoco había exceso).
- Las parejas con p = 0 son mezclas sin sentido (mártires del canon + planetas en italiano, tribus + santas de la letanía, piedras + fases de Isidoro…).
  Con sentido solo dos: horas 1-12 + horas canónicas (comparten prima/tertia/sexta/nona, el mismo artefacto que los vientos) y **apóstoles del canon +
  santas del canon** (no comparten palabras) → recalibradas aparte con 300 barajadas nuevas (`scripts/analisis/rueda_calib_canon.py`).
- **Apóstoles + santas del canon** (`results/rueda_canon.md`): p = 0,013 con 300 barajadas; 16 juegos de rótulos falsos dan 0/16 con p ≤ 0,05
  (`rueda_falsos_canon.py`). Pero entre 1296 pruebas se esperan ≈ 17 así; en eva la misma pareja da p = 0,93; y la clave es degenerada (o/s/p/cph → a,
  ch/r/n/y → s: "iohannes" → iahanas, "thomas" → msmas): encajan las terminaciones -as/-us, no los nombres. **No cuenta.**

### E128j · FASES DEL DÍA Y GRADOS (usuario 2026-12-30: "fases del día (amanecer atardecer noche etc) o grados de sabiduría (ignorante...)") · `TANDA=dia NN=50 rueda2.py`
- Fuentes comprobadas (thelatinlibrary, en `data/raw/censorinus`, `data/raw/isidoro_7`, `data/raw/isidoro_11`):
  - Censorino, De die natali 24: 17 partes del día en círculo: media nox, de media nocte, gallicinium, conticinium, ante lucem, diluculum, mane, ad meridiem,
    meridies, de meridie, suprema, vespera, crepusculum, luminibus accensis / prima face, concubium, intempesta nox, ad mediam noctem → ventanas de 12 y de 8.
  - Isidoro V.30-31: "partes diei tres: mane, meridies et suprema"; "noctis partes septem: vesper, crepusculum, conticinium, intempestum, gallicinium,
    matutinum, diluculum" → 10 en círculo (ventanas de 8) y las 7 de la noche (hueco libre).
  - Grados: clero de Isidoro VII.12 (ostiarius, psalmista, lector, exorcista, acolythus, subdiaconus, diaconus, presbyter, episcopus; ventanas de 8), las 7
    órdenes (sin psalmista ni obispo), edades de Isidoro XI.2 (6 + senium). De memoria, sin fuente descargada: 7 grados del alma de Agustín (De quantitate
    animae 33: animatio … contemplatio), escala del entendimiento de Llull (lapis flamma planta brutum homo caelum angelus deus), 9 coros de Dionisio.
  - Los dones del Espíritu Santo (sapientia … timor) ya van en la tanda de alquimia (E128g).
- Parejas: las 9 nuevas de 8 contra las 40 de 12; Censorino@12 contra todas las de 8 (402 parejas × glyph/eva, 50 barajadas por lista). El mecanismo de
  ventanas tiene su control (E128h: Hermes); las listas de 7 con hueco van igual que en E128g.
- Orden de la cadena (cortas primero): lenguas → hermes → dia → alquimia. Al cancelar la cadena anterior con TaskStop también murió el python de "lenguas"
  (≈ 20 min perdidos): TaskStop mata el árbol entero; para reordenar, matar SOLO el bash por PID.

### E128k · ¿okodar = "PRIMERO / COMIENZO"? CUNA EN TODAS LAS FAMILIAS (usuario 2026-12-30: "Si usamos primero o comienzo… en todos los idiomas para esa palabra que se repite en ambas ruedas, ¿sale algo potable?"; y "aquí no estamos intentando adivinar el cifrado, estamos intentando adivinar si una palabra significa X y de ahí sacar el cifrado… revisa esto bien… para no perder posibles resultados buenos") · `scripts/analisis/okodar_primero.py`
- okodar: 5 veces en ZL (cara y centro de f67r2, círculos de f70r2 y de la Rosa, f1v) → candidata a marca de "comienzo" de un círculo.
- Método: suponer okodar = W (primero, principio, comienzo, inicio, origen, cabeza, oriente, uno… en las 19 lenguas, grafías aproximadas). Para cada
  FAMILIA de cifrado se enumeran TODAS las claves parciales que leen okodar como W; con cada una se leen las palabras del manuscrito hechas solo con esas
  unidades (ar 339, or 367, dar 291, okar 128, dor 67, kar 58… 1896 tokens) y se cuentan las que salen palabra de la lengua; mejor clave frente a 200
  palabras al azar de la misma lengua y LONGITUD con el mismo proceso.
- Primera versión (solo sustitución y "permisiva"): REVISADA por petición del usuario. Fallo: la sustitución obliga a que las dos o de okodar sean la misma
  letra (primo, principio, origo, initium… ni se probaban) y la permisiva perdía potencia en italiano (p 0,3-0,7 con la palabra verdadera).
- Familias ahora: sustitución (+ nulos, homófonos), verbosa (2 glifos → 1 letra, glifo → 2 letras), POSICIONAL (clave distinta al principio, en medio y al
  final de la palabra: las dos o pueden ser letras distintas), posicional + verbosa, ABREVIADA (faltan letras de W, siempre la primera; al leer el resto
  cuenta la palabra abreviada) y ANAGRAMA (letras desordenadas). Cada una en los dos sentidos (palabra al revés) y con y sin la letra alta (decisión 16).
  Control positivo por familia, con texto cifrado con esa familia (`results/okodar_primero_control.md`).
- **Control positivo** (`results/okodar_primero_control.md`, latín e italiano, 3 semillas; p ≤ 0,05 con la palabra verdadera): sustitución 12/12
  (también al revés), anagrama 6/6, verbosa 2/6, abreviada 2/6, posicional 1/6, posicional+verbosa 0/6. → Solo sustitución y anagrama pueden DESCARTAR;
  en las otras cuatro, "no sale" no cuenta (decisión 15): hay demasiadas claves para una sola palabra; harían falta más cunas o el crecimiento de E70.
- Usuario: "Inicio y okodar tienen las mismas letras… homófonos": inicio/initio/inizio tienen la misma letra en 1, 3 y 5 (o-k-o-d-a-r con a y o → i):
  encajan con UNA clave de sustitución (o→i k→n d→c a→i r→o; or/ar → io, dar/dor → cio). Si a/o es confusión de transcripción (okodor), sin homófonos.
  Añadidas a la tanda «llave» (initio, inicio en latín y romances; e initia, plural de initium, a propuesta del usuario: o→i k→n d→t a→i r→a).
- Tandas encadenadas (usuario: "si no sale nada… llave comienzo inicio primero arranque. Y si no… lo contrario: fin final último cénit"): GRUPO=comienzo →
  llave → fin (`results/okodar_primero{,_llave,_fin}.md`).
- **Error detectado y corregido (antes de informar)**: en la primera pasada real (`results/okodar_primero_v1_sesgado.md`, retirado) las palabras al azar que
  NO encajaban en okodar con la familia contaban como 0 → cualquier candidata que encajara parecía buena (sustitución: 23 con p ≤ 0,05 frente a 6 por
  azar; Dutch/alemán "eerst", "erste" arriba por leer or→et, ar→te). Ahora el nulo son 200 palabras de la misma longitud que TAMBIÉN encajan. El control
  por familia tenía el mismo sesgo → repetido. **Control corregido**: sustitución 10/12, anagrama 5/6, verbosa 2/6, abreviada 2/6, posicional 1/6,
  posicional+verbosa 0/6 (casi igual que antes: la palabra verdadera también gana a las que encajan). Siguen descartando solo sustitución y anagrama.
- Limitación conocida: con UNA palabra de cuna la familia posicional casi no deja leer nada más (las unidades de okodar en otras posiciones no están en la
  clave). Siguiente paso posible si algo destaca: hacer crecer la clave a TODO el texto con el solver de E70 (`voynich/frase.py`, símbolos congelados) y
  comparar con cunas al azar.

- **Resultados con el nulo corregido** (`results/okodar_primero{,_llave,_fin}.md`; p ≤ 0,05 / por azar sobre las que encajan):
  comienzo: sustitución 19 / 6,1, anagrama 4 / 5,2, verbosa 16 / 23, posicional 21 / 13, posic+verbosa 8 / 26, abreviada 23 / 26.
  llave: sustitución 12 / 3,6 (p ≤ 0,01: 5 / 0,7), anagrama 7 / 4,6, abreviada 39 / 25, posicionales 0. fin: sustitución 10 / 8,4, el resto ≤ azar.
  Arriba en sustitución: la familia de "uno" (oon enm, een nl_xv/dum, ein gmh, uno osp/it: o,k → nulo; ar → on/en/in/no), **inicio/inizio (it, vec;
  p 0,010-0,025: or/ar → "io", dar/dor → "cio")**, **llaue (osp_xv/osp_med, p 0,005-0,01: or → la, ar → ue…)**, inici (ca, al revés), ende (gml/nl_xv), last.
  Latín initio/initia/initium solo en abreviada (p 0,025; familia con exceso general y poca potencia).
- **Señuelos (control de sesgo; `GRUPO=senuelo`, `results/okodar_primero_senuelo.md`)**: las candidatas son palabras FRECUENTES (letras y trozos
  frecuentes) y el nulo palabras al azar → ¿sesgo? 4 palabras de la misma longitud y rango de frecuencia por cada candidata de los tres grupos, sin ese
  significado: sustitución 44 / 54,7 por azar (sin exceso; 8 % de las palabras distintas con p ≤ 0,05 frente al 22 % de las candidatas de comienzo y llave,
  13 % de fin). **El exceso de las candidatas NO lo explica la frecuencia.** Abreviada: 10 % en señuelos = comienzo y fin (llave 17 %).
- **Decisión del usuario (2026-12-30)**: "tampoco te pases de peligroso… vamos a estar descartando una pista… solo porque salga una palabra muchas veces";
  y con clave parcial salen "medias palabras" (faltan letras, puede haber nulos desconocidos) → los controles de sesgo CALIBRAN, no filtran; las mejores
  candidatas pasan a la prueba siguiente, y toda cuna que dé indicio entra en la lista de **pistas abiertas** (abajo) aunque una prueba con clave a
  medias salga negativa.

### E128l · La clave de okodar = W CRECE al texto entero (preparado, SIN LANZAR) · `scripts/analisis/okodar_crece.py`
- Clave de la candidata (solo sustitución y abreviada: glifo → letra o nulo) congelada en el solver de E70 (`frase.crece`), troceo glifo, texto entero,
  glifos nulos quitados; ganancia = con clave − libre. Frente a 20 señuelos que encajan en okodar y leen el manuscrito IGUAL O MEJOR (los de más tokens
  entre 200): así la repetición de or/ar/dar no cuenta, cuenta el RESTO de la clave. Tiene su control positivo (`... okodar_crece.py cp`: it/la cifrados
  con homófonos, la cuna es la palabra cifrada de 5-6 símbolos más frecuente). Aprobado por el usuario; pendiente de pasar el control y lanzar.

### E128m · Con okodar = W, ¿el RESTO DE LA RUEDA sale palabras? (usuario 2026-12-30: "si en esas sustituciones el resto de la ruleta infiere palabras
reales o no… no sobre el libro entero sino sobre esos trozos del círculo") · `scripts/analisis/okodar_rueda.py`
- Los 18 rótulos restantes de f67r2 (12 caras + 8 del centro menos los dos okodar). Con inicio: c[ch]cio, [y][t]inio, i[t]i[l]io, [s]i[i]o, ioi[n]…
- Puntuación estricta: los glifos libres (q t e ch y s l i n cth g cph p h) por recocido + pulido glifo a glifo (homófonos y hasta 2 nulos, como la familia):
  rótulos que salen palabra (exacta 1, a una letra 0,5; abreviada admite suspensiones y contracciones). Puntuación LAXA (sin adivinar el resto): cada glifo
  libre es comodín (letra o nada) independiente en cada rótulo; cuenta los rótulos compatibles con alguna palabra. Las dos frente a 200 señuelos que
  encajan en okodar (nulos_de). Con y sin letra alta inicial (galgo/pedestal) del rótulo.
- Control positivo (`... okodar_rueda.py cp`): 18 palabras reales al azar (largos de los rótulos) cifradas con homófonos en las que o/k/d/a/r llevan las
  letras de la clave verdadera; mismos señuelos. Primera versión con fallos (optimizador corto: la verdadera solo 13-14 de 18; patrón de la cuna distinto
  del de okodar → 17-26 señuelos): aun así latín initio 15,5-17,5 frente a 10 ± 1 de los señuelos. Corregidos los dos y repetido.

### E128n-p · okodar (2026-12-31): formas de cifrar nuevas, lecturas alternativas, colisión con ytodal y validación con terceras palabras
- **Transcripciones** (usuario: "en la foto leo claramente okodar"): Takahashi lee la cara "okadar" y el centro "okodas"; ZL okodar en las dos. Revisado a
  ojo en Voynich-New-121.jpg: las dos parecen okodar. La Rosa tiene "ykodar ykodar" (y f90r1 ykodar). La línea de puntos de la estrella va hacia la izquierda,
  entre s.air (1.º del anillo interior) y oran (último), y apunta al okodar de las caras (9 h); el okodar interior está enfrente (3 h). Lectura propia: parece
  una carta astrológica (ascendente a la izquierda, 12 casas) → okodar en los dos extremos del horizonte ("horizonte/ascendente/ángulo"?): propuesto, sin lanzar.
- **E128n** (`okodar_primero.py`): familias nuevas SILÁBICA (1-2 glifos → 1-3 letras) y PROGRESIVA (César progresivo dentro de la palabra); variable CUNA
  (okadar, okodas, ykodar, okodor = confusión a/o → inicio sin homófonos, otodar). Control (`results/okodar_primero_control_nuevas.md`): silábica 2/6,
  progresiva 2/6 (no descartan). En cola: okodar con las nuevas y luego las 5 lecturas alternativas con todas las familias (ykodar primero).
- **k = n por estadística (solo f67r2)**: k 5,3 % (n: 6,3-7,4 %), pero k nunca va al final de palabra (n: 16-35 % al final). La "n" de EVA va siempre al
  final: k = n en medio y n = n al final sería un cifrado posicional. **l = m**: glifo l 6,1 %, 55 % al final (manuscrito) ≈ m latina 5,9 %, 49 % al final;
  en italiano/castellano la m casi nunca es final → encaja solo en latín. Clave o→i k→n t→n d→c r→o y→u l→m (a→i/u) sobre f67r2 frente a 500 claves al
  azar: latín 4-5 palabras (azar 3 ± 3), italiano 12 (io ×6; p 0,046 con 6 pruebas), castellano 1-7: nada por encima del azar.
- **E128o colisión okodar + ytodal** (`okodar_par.py`; usuario: ytodal, cara clara de arriba, "unicum/animal"): ytodal comparte o, d, a; W2 buscada en todo
  el léxico (1 glifo tolerado); ganancia de la clave conjunta frente a 50 señuelos con su mejor W2'. Control 6/7 recuperado (p ≤ 0,05). unicum encaja con
  inicio solo si la a de ytodal está mal leída (a→u frente a a→i). Real: inicio + "ricco" (it) / "dico" (vec): ganancia igual que los señuelos (p 0,45-0,84).
- **E128p validación con terceras palabras** (`okodar_tercera.py`; usuario: "usa una tercera palabra como test… transcripción propia"): con los 8 glifos
  de okodar+ytodal quedan leídos ENTEROS otolor, ytokar y otardy (transcripción propia sobre la foto: otardy y ytokar como ZL; otolor con el 4.º glifo
  dudoso l/d). 18 pruebas, p ≤ 0,05 en 1 (azar 0,9: gmh ein + rain → "ann rain ainer"). inicio: idiio dinio idioc (peor que los señuelos). La clave
  inicio + unicum da otolor "inimio", ytokar "uninio/uninuo", otardy "iniocu/inuocu": no salen palabras (otodor daría "inicio", pero es okodar con t por k).

- **E128q juego de las 3 palabras con k = n** (`okodar_kn.py`, 2026-12-31; usuario: "me da la sensación que el carácter de la k es una n… juguemos
  solo con estas 3 palabras"): okodar = W1 recorre TODO el léxico (sustitución con homófonos, ≤ 2 nulos) y ytodal = W2 (1 glifo mal leído), con la k
  fija; validación en otolor|otodor, ytokar, otardy. Control: la misma búsqueda con k = cada una de las otras letras (y nulo). 7 lenguas × fwd/rev.
  Laxo (a una letra 0,5): la prueba se SATURA (casi todas las letras llegan a 2,5-3) y n queda a media tabla (puesto medio ≈ 10 de 20; arriba solo
  en ca fwd, empatada con 3 letras, y 2.º en osp_xv fwd). Estricto (sin nulos, solo palabras exactas): con k = n no hay ninguna palabra italiana ni
  véneta de forma "XnX…"; latín initio + ytodal = initio → otodor "initio" (1/3); osp rev da 2/3 con "manana" (mañana), pero es una clave que
  COLAPSA (k, d, t → n; o, a, y → a): todos los rótulos leen "manana". Sin señal para k = n con estas 3 palabras; la pista k = n sigue abierta
  (solo baja de prioridad). `results/okodar_kn.md`.
- **Nuevas familias (silábica, progresiva) para okodar** (E128n): comienzo 18/29 y 0/2 por azar, llave 10/26 y 1/6, fin 17/30 y 0/1: por debajo del azar.
- E128m (rueda real) murió por falta de memoria con 38/42 hechos (`okodar_par` ocupa 18 GB); los 38 se recuperaron del log a
  `results/okodar_rueda.jsonl` y el script es ahora reanudable; se repiten solo los 4 que faltan (abreviada fwd de initio y initia).
  **Terminada (2027-01-02 13:56), 42/42**: p ≤ 0,05 estricta en 6 (azar ≈ 2,1), laxa en 0. Mejores: nl_xv een fwd 0,030; la initio abreviada fwd
  con alta 0,035 ("iueio idiio … mito meio … mio"); osp_xv uno rev 0,035; dum een 0,050; nl_xv ende rev 0,050 (con y sin alta). Ninguna lectura de la
  rueda con aspecto de texto; exceso leve y repartido entre lenguas sin relación → sin señal clara; initio sigue en PISTAS ABIERTAS. `results/okodar_rueda.md`.

### IDEAS PARA PONER EN MARCHA (usuario 2027-01-01, Año Nuevo; NO lanzadas, pendientes de diseñar con él "fresco")
Palabras del usuario: "¿sustituciones o anillo fácil, pero que vaya por pares e impares?… fuerza bruta real sobre una colección pequeña de palabras como
hicimos. Pero nuestros diccionarios… tampoco son 100 % de fiar… hay que levantar la liebre, podría haber incluso abreviaturas… Y claro todo esto podría ir
mezclado. No sé la mejor forma de profundizar sobre todas estas ideas y probarlas de una forma razonable."
1. **Dos anillos alternos (pares / impares)**: la 1.ª usa el anillo A, la 2.ª el B, la 3.ª otra vez el A… Hay que probar las DOS lecturas de "la primera":
   (a) por LETRA dentro de la palabra (glifo 1, 3, 5 → A; 2, 4, 6 → B) y (b) por PALABRA (palabra 1, 3, 5 → A; 2, 4 → B).
2. **Anillo por posición** (letra dentro de la palabra): (a) primera y última con su anillo propio y las del medio con otro; (b) solo la primera con un
   anillo y el resto con otro; (c) solo la última con uno y el resto con otro.
3. **Un solo anillo y la última palabra/grupo = terminación**: el final se lee como una terminación común (latín -us, -um, -orum, -ibus, -is…) en vez de letra a letra.
4. **Mezclas** de lo anterior (p. ej. 2a + 3).
- **Ya hecho antes (no repetir tal cual, pero no cierra estas ideas)**: `slots` (alfabeto propio para inicial/medio/final/palabra de una letra, GPU, páginas
  enteras, sin señal; E13/E24), `pos: word:free` (desplazamiento según posición en la palabra), anillos alternos por palabra `alt` (E28-E30, campañas
  `anillos*`), terminaciones abreviadas (E51). Lo NUEVO de la idea: sobre una COLECCIÓN PEQUEÑA (rótulos de la rueda de f67r2, como E128m/q), con fuerza
  bruta REAL en lo que sea pequeño, diccionario TOLERANTE (a una letra, abreviaturas, comodines) y combinando esquemas.
5. **Identificar la(s) palabra(s) que hacen de CONJUNCIÓN** (usuario 2027-01-02: "si existen podríamos inferir más fácil el idioma; si no existe podría
   ser alguno que no tenga conjunciones o estar escrito raro"). Aprobada para cuando haya hueco. Base ya hecha: E82 (`conjuncion.py`: perfil de 7 rasgos
   aprendido en 11 lenguas y probado en la 12.ª; `daiin` 1.ª de 60, pero cierra párrafos) y E14/E18 (glifos `s`/`t`/`k` con perfil de conjunción
   PEGADA). Lo nuevo: (a) lista completa de candidatas en A y en B y en cada sección, no solo `daiin`; (b) además de la conjunción suelta, la PEGADA
   al principio (como el "wa-"/"ve-" árabe y hebreo, o la y/e pegada de los escribas) y al final (como el "-que" latino); (c) usar su "firma"
   (largo, % del texto, posiciones en la línea, qué la rodea, "X y X") para ordenar las lenguas candidatas: una conjunción de 1 letra (e, y, i) no
   deja la misma huella que et/und/and/ende; (d) si NINGUNA palabra ni glifo pegado tiene perfil de conjunción: anotarlo como pista (lengua con
   conjunción enclítica, texto tipo lista/receta/tabla, o cifrado que la esconde). Control: el mismo detector sobre las lenguas del corpus, también
   quitándoles la conjunción o pegándola, para ver qué huella deja cada caso.
- **Propuesta de diseño (Claude, para discutir)**: un único script "gramática de esquemas" = ALFABETO BASE (qué letra es cada glifo: no cabe en fuerza bruta,
  24! → recocido o cuna okodar fija) × HORARIO (qué anillo toca a cada glifo: 1a, 1b, 2a, 2b, 2c, nada) × ANILLOS (si son "fáciles" = el alfabeto girado k
  pasos: 24² = 576 claves con dos anillos, 24³ = 13.824 con tres → fuerza bruta completa) × FINAL (letra a letra o tabla de terminaciones de la lengua).
  Puntuación tolerante (exacta 1, a una letra o abreviatura conocida 0,5, comodines para letras no fijadas) y, para no engañarnos: (i) control positivo por
  esquema (rótulos sintéticos cifrados con ESE esquema, varias semillas, el largo real), (ii) nulo = el mismo esquema sobre rótulos de otra rueda/página o
  señuelos, (iii) contar cuántos esquemas se prueban (con tantas combinaciones alguna sale por azar: p corregida). Orden: los de fuerza bruta completa
  primero (anillos fáciles con la cuna okodar fijando la base), después los que necesitan recocido.

### E129 · Anillos por pares/impares y por posición sobre rótulos (ideas del usuario 2027-01-01; lanzado 2027-01-02)
- **Primer intento, recocido** (`scripts/analisis/anillos_rotulos.py`: alfabeto base + horario de anillos + giros + terminación, nulo markov1 de
  rótulos): el CONTROL POSITIVO FALLA (con 20 rótulos y ~30 símbolos el recocido saca 10-13/20 con la clave verdadera a 20/20; los nulos 14-15). No se
  usa para resultados; queda el código (colecciones, nulos markov, horarios) que reutiliza el segundo.
- **Solucionador de criptogramas** (`scripts/analisis/cripto_rotulos.py`): palabras del diccionario rótulo a rótulo, coherentes con lo ya fijado, haz de
  300, el rótulo con MENOS candidatos primero (con "el más largo primero" el control se quedaba en 11-13/20). Homófonos sí, nulos no. Giros de los
  anillos fáciles por FUERZA BRUTA (24 con dos anillos). Puntuación = rótulos que son palabra exacta; nulo = 30 colecciones markov1 con los mismos
  largos y variantes, resueltas igual.
  Control positivo (la, f67r2, 2 semillas): sustitución simple 20/20 (19-20 verdaderas); letra_par y palabra_par fáciles 20/20 (17-20 verdaderas);
  anillos LIBRES a medias (1/20 y 20/20); con TERMINACIÓN inventa lecturas (13-15 "palabras", 0-2 verdaderas) → ahí un resultado alto NO es señal.
  Tres anillos (ini_med_fin, 576 giros) aplazado por tiempo (~30 min por resolución).
  Control completo (la + it × 2 semillas, palabras verdaderas recuperadas de 20; `results/cripto_rotulos_cp.md`): FÁCILES todos bien (uno 12-20,
  letra_par 16-20, palabra_par 17-20, ext_med 17-20, ini_resto 18-20, fin_resto 17-20); LIBRES bien en palabra_par/ini_resto/fin_resto (11-20), a
  medias en ext_med (0-16) y MAL en letra_par (0-3 salvo una semilla); con TERMINACIÓN casi nunca (0-15, casi siempre 0-2): sus resultados no cuentan.
  Prueba real: f67r2 (12 caras + 8 centro), 7 lenguas, con/sin letra alta, fwd/rev, 22 esquemas. Resultados en `results/cripto_rotulos.md/.jsonl`.
  Pendiente: replicar lo que salga en las otras ruedas (zodiaco f70v2-f73v, f68r1, f68r2, f69r; `COLS=`).
- Anécdota de la sustitución simple en f67r2 (latín, prueba de velocidad): 9/20 exactas frente a nulos 7 ± 1 (máx 9): okodar = "egenum" ×2, qotoear =
  "uenenum"… sin calibrar todavía.

### E130a · La LÍNEA DE PUNTOS de f67r2 marca dónde EMPEZAR a leer (usuario 2027-01-02) · `scripts/analisis/punto_rueda.py` → `results/punto_rueda*.md`
Palabras del usuario: "los puntos esos no creo que sean el horizonte. Creo que marcan por dónde hay que empezar a leer… la ruleta será una serie de algo
pero no creo que sean puntos cardinales"; "la primera palabra no sería okodar"; "Es la que empieza como una interrogación y espacio otra palabra. ¿Posible
'el X'?"; "Yo hablaba del [anillo] más interno". → La serie empieza en **s.air** (1.º del anillo interior en ZL; el "." de ZL es un ESPACIO, no un punto
dibujado: revisado en la foto) y sigue alejándose de oran: s.air, soear, cpheey, okodar, oepchod, s.acthhy, osar, oran. Las caras quizá siguen después.
- Cambia E126b-E128 (que probaban las 24/16 rotaciones): con el arranque FIJO la prueba tiene mucha más potencia. La idea del "horizonte" (E128n) queda
  aparcada (el usuario no cree en puntos cardinales).
- **"s" suelta** en todo el MS: 350 veces (10.ª "palabra"), delante de palabras cortas (aiin 59, ar 20, or 12, y 10, air 9…), que TAMBIÉN aparecen
  pegadas con más frecuencia (saiin 127, sar 81, sain 64, sair 29) → se comporta como algo antepuesto que a veces se escribe separado (artículo,
  conjunción, preposición; cf. E82: s con perfil de conjunción pegada). Compatible con "el X"; no lo prueba.
- Método: alineamiento de E126b (clave común glifo → letra o nulo, letras saltadas), arranque fijo; p frente a 400 órdenes al azar de la MISMA lista con
  el mismo arranque, y "rango" = puesto de la orientación del punto entre todas las rotaciones. Modos: `centro_sair` (1 orientación), `centro` (2 sentidos),
  caras `okodar_ultimo` (empieza en la cara de al lado), `okodar_fuera` (okodar = marca, 11 caras), `okodar_primero`. Con/sin letra alta; anillo interior
  con la s suelta dentro o FUERA (artículo). 51 listas de 12 (meses desde enero y desde MARZO, signos, números, ordinales, vientos, apóstoles, dioses, casas,
  procesos alquímicos…) y 23 de 8 (vientos, planetas, horas canónicas, luna de Isidoro, partes de la oración, vicios, tonos, artes, números, ordinales…).
- **Control positivo** (`results/punto_rueda_cp.md`): caras 21/24 con p ≤ 0,05 (casi todas rango 1); anillo interior 11/18 (poder moderado, 8 rótulos);
  con letras saltadas al 35 % igual. Calibración con 12 juegos FALSOS de rótulos con vecinos parecidos (E127d) en `results/punto_rueda_calib.md`.
- Resultado: (en curso)
- **Listas del Heptameron añadidas** (usuario: "si fueran pasos de una receta o de un ritual…"; "Adelante"): los círculos de magia ritual de Pietro
  d'Abano (s. XIV) son anillos concéntricos de NOMBRES que se recorren en orden. Nombres de las 12 horas del día y de la noche (dos grafías: la página se
  leyó por resumen y hay variantes), el 2.º círculo de primavera (12 nombres: 3 ángeles del día + Talui + 4 ángeles + cabeza del signo + tierra, sol, luna;
  uno por cada día) y 7 ángeles de los días + Adonay (8). Fuente: esotericarchives.com/solomon/heptamer.htm (ed. Peterson). Se pasan tras la 1.ª tanda.

### E130b · ¿Los rótulos de la rueda son PASOS DE UNA RECETA (verbos en imperativo)? (usuario 2027-01-02) · `scripts/analisis/receta_rueda.py` → `results/receta_rueda*.md`
- Verbos de recetario en 7 lenguas (la, it, osp_xv, ca, fr, enm, gmh; 20-49 por lengua: toma/recipe, tere, misce, coque, cola, destilla, calcina…).
  Anillo interior desde s.air (con la s suelta dentro o FUERA: ℞ / artículo) y caras; con/sin letra alta; fwd/rev.
- 1.ª versión (emparejamiento libre con alineamiento verboso, letras saltadas): **control positivo FALLIDO** (0/8 verbos verdaderos, p 0,18-0,82; con
  repeticiones colapsaba en "sume sume sume"): sin potencia con 8 rótulos → NO se lanzó (no descarta nada).
- 2.ª versión: criptograma de E129b (sustitución con homófonos, glifo = letra, sin nulos) con el diccionario reducido a los verbos; nulo = colecciones
  markov1 con los mismos largos. **Control positivo: 16/16 recuperados** (8/8 y 12/12 exactos, p en el mínimo). Limitación: solo cifra de sustitución
  (un verbo verboso o abreviado no se vería).
- **Resultado (84 pruebas): p ≤ 0,05 en 1 (por azar ≈ 4,2)** → los rótulos NO leen como verbos de receta con sustitución simple. Lo poco que sale
  es la pareja ytodal/okodar (misma forma) leyendo el mismo verbo ("digere … digere", "hierue … hierue") y, en el interior, 3-4 de 8 (nulos 2-3). Sin
  "toma" en s.air. Queda abierto con cifra verbosa/abreviada (no cubierta). `results/receta_rueda_cripto.md`.


### PISTAS ABIERTAS (cunas con indicio; una prueba negativa con clave a medias NO las cierra, solo baja su prioridad — usuario 2026-12-30)
- okodar (f67r2, ruedas) = inicio / inizio (it, vec; sustitución con homófonos o→i k→n d→c a→i r→o) · llaue (osp_xv, osp_med; o→l k→∅ d→a a→u r→e) ·
  "uno": een (nl_xv, dum), ein (gmh), oon (enm), uno (osp_xv, osp_med, it) · inici (ca, al revés) · initio / initia / initium (la, la_rit, abreviada) ·
  ende (gml, nl_xv), last (enm) · verbosa/posicional (fuera del solver): erste/ersten (fnhd, gmh), eerst (nl_xv, dum), primier (oc).
- ytodal = unicum (la; con okodar = inicio salvo la a) · glifo l = m final latina (estadística de posición) · k = n en medio y n (EVA) = n final (posicional).

### Arreglos y repeticiones pendientes (2026-12-30)
- **`vms verify` con decimación** (hallazgo 105464, "index 177 is out of bounds"): `dec:K` en otra página con K no coprimo con su largo dejaba huecos SIN
  INICIALIZAR (basura). `transposition.decimation_decode` recorta ahora al mayor largo coprimo con K. 105464 verificado: legibilidad −0,12…+0,02 en las 7 páginas
  (en su página 0,2): sobreajuste, como ya decía su veredicto. Las búsquedas no estaban afectadas (`pum scan` solo genera K coprimos). Los otros 18 "error" del
  archivo son anillos antiguos sin verificación implementada.
- **E67 bis** (preparado el 2026-12-20 y nunca lanzado): las 40 configuraciones atascadas repitiendo una letra se repiten con el modelo sin premio a rachas
  (`scripts/cola_parte_bis.sh` → `results/parte_bis.jsonl`, ~2 h, en el relevo detrás de la sílaba por partes). Las 12 de `fin_linea`/`fin_palabra` que colapsan a
  "iiii" NO se repiten: un solo símbolo (`y`, 40 %) ya supera a toda letra de cualquier lengua (no puede ser una letra por glifo).

## Trampas conocidas (no volver a caer)
- Relevo: el proceso lanzado sale como `/bin/bash scripts/cola_X.sh` (con shebang), NO `bash scripts/...`: el patrón `pgrep -f "^bash scripts/cola_X.sh"` no lo ve y el relevo lanzaría otra copia. Usar `pgrep -f "bash scripts/[c]ola_X.sh"` (el corchete evita que el propio `bash -c` coincida).
- Yale (collections.library.yale.edu): robots.txt prohíbe `/manifests/`, `/pdfs/`, `/mirador/`. LEER el robots.txt en una orden APARTE antes de pedir nada. Imágenes: Commons.
- **Piezas con palabra repetida** (E91): encajan con el Voynich por sus propias repeticiones de palabra; el azar debe tener las mismas repeticiones.
- **Tabla hash de anagramas llena = bucle infinito** (2026-12-11): `build_anagram` usa sondeo lineal en 131.072 huecos; el corpus abreviado
  CoMMA tenía más firmas distintas y la reconstrucción de `la_abr` se quedó 4 h colgada sin error. Ahora guarda solo las más frecuentes (70 %).

| trampa | síntoma | solución |
|---|---|---|
| contador de 1 byte en el kernel (E79) | bucles que puntúan más que el texto real | 2 bytes; comparar motor y recuento independiente |
| control positivo con una sola semilla (E79) | "100 %" por suerte | varias semillas y el largo real |
| cuadrigramas condicionales add-k | galimatías de letras raras, cadenas aleatorias no convergen | probabilidad conjunta con suelo |
| homofónico sin KL | colapso a 3-4 letras frecuentes | `kl_weight` |
| multiletra sin KL de bigramas | sílabas en bucle que superan al texto real | `kl2_weight` |
| control barajado | el Voynich siempre gana +0,5 | control Markov-1 |
| un solo control con paisajes accidentados | "hallazgos" por suerte del optimizador | 3 controles, comparar con el mejor |
| contar apariciones de palabras clave | "ella" ×27 | palabras DISTINTAS; word_z ≥ 2 obligatorio |
| umbrales absolutos de legibilidad | todo homofónico llega a ~1 | siempre frente al control |
| matar el `tail` de una cadena encadenada | arranca la siguiente campaña en paralelo (comparten checkpoint) | matar primero el bash de la cadena |
| diccionario real frente a pseudodiccionario sobre el Voynich (E95b) | margen +14 que también da un texto sintético con la estructura de B | control negativo Markov de orden 3 sobre las palabras del Voynich |
| guardián CPU con la cadena KL2 encima (2026-12-24) | script auxiliar pausado a 82 °C que nunca reanuda (la CPU no baja de 77 con el KL2): E95 parado 1 h 20 | `CpuGuard(aux=True)` reanuda a `resume_temp_aux` 78 °C |
| emparejar controles sin `pos`/`crib` | controles de otro esquema | `evaluate_findings` empareja todos los campos |
| huella invariante como prueba "pum" en el Voynich | casi cualquier desorden "parece lengua" (exceso de orden de partida) | usarla solo para preseleccionar; decide la sustitución con controles |
- **Corpus nuevo: `build-lang` lee TODOS los `.txt` de `data/raw/corpus/<lengua>/`** (no solo las fuentes de `languages.yaml`): el OCR en bruto va
  fuera (`data/raw/ia/`), y una fuente `type: file` debe llamarse igual que su fichero (si no, `vms fetch` hace una copia y el corpus cuenta doble) (E97).
- **Ediciones con varias lenguas**: un libro "de" un texto bajoalemán traía también prosa en alemán central, sueco y neerlandés; el control positivo lo
  delató (texto real con legibilidad 0,4). Mirar SIEMPRE el texto de prueba del control y la legibilidad del texto real al añadir lengua (E97).

## Descartado (con motivo)

- Transposición, Vigenère/Alberti, César progresivo (texto/palabra) y autoclave como capa
  única: aplanan la entropía y el Voynich es más predecible que una lengua (E19).
- Sustitución mono/homofónica/nulos de las 9 lenguas sobre las 4 páginas (E5).
- César, Atbash, afines, Vigenère con palabras clave sobre EVA (E10).
- Un glifo como sustituto de los espacios (E11).
- Puntuación incremental para acelerar (E15).

## Pendiente / ideas
- **LENGUAS APUNTADAS (usuario 2026-12-28: "De momento apúntalo junto con el euskera a cosas pendientes")**, sin lanzar:
  - **Sueco antiguo** (prioridad media): mucho texto de 1350-1450 (Vadstena: Revelaciones de santa Brígida en sueco; leyes, crónicas, libros de medicina
    del s. XV). Fuente probable: Fornsvenska textbanken (Lund) — comprobar condiciones de uso antes de descargar.
  - **Danés antiguo** (prioridad media): herbario y libro de medicina de Henrik Harpestræng (s. XIII, copias s. XIV-XV): paralelo con el herbario del Voynich.
  - **Euskera** (prioridad baja, prueba barata al final): casi nada escrito antes de 1545; habría que usar Etxepare (1545) y Leizarraga (1571), un siglo
    tarde y con otra grafía. A favor solo su morfología aglutinante muy regular; la iconografía no apunta allí.
  - Noruego / islandés: no (la escritura noruega decae tras 1349; Islandia, sagas sin relación temática).
  - Añadir `cs_old`, `fnhd`, `vec` a la sílaba por partes (E112) con su control positivo (sílabas sin vocal del checo: "prwy", "wlk").
- **PARA EL 2026-12-27 (usuario: "Anótalo para mañana")**: SÍLABA POR PARTES. Cada palabra del Voynich = una sílaba, traduciendo cada
  parte por separado: principio (qo-, ch-, o-, d-…) → ataque consonántico (b, c, d, qu, pr, st… o nada); centro → vocal (a, e, i, o, u…);
  final (-dy, -aiin, -ol…) → coda (s, m, n, r, t, nt… o nada), con homófonos y con las variantes unidas antes (k=t, ch=sh, l=r, a=o, E69).
  ~40-60 incógnitas en vez de miles: identificable (la causa del fracaso de E44 eran los homófonos libres por palabra entera).
  Motivo: lo que más apoyan los datos (E41 sin léxico, dependencia entre vecinas de tipo sílaba; E111 sin categorías gramaticales;
  palabra rígida en tres partes ~ ataque-núcleo-coda) y lo único grande sin probar (E54 = 1 letra por parte, E56, E61, E66 sin señal).
  Pasos: (1) control positivo: latín y otras lenguas silabeadas, cifradas con un alfabeto de partes inventado + homófonos + errores,
  varias semillas, largo real; si no recupera, no se lanza; (2) Voynich A/B/todo × 16 lenguas × con/sin letra alta, controles wshuf y
  markov; (3) CPU, al relevo detrás del nomenclátor. ESPERAR el OK del usuario tras el control positivo.


- **REPETIR LOS TRABAJOS DEL FALLO KL2 (E79), medido 2026-12-24**: criterio EXACTO = trabajos `quad` con KL2 > 0 terminados antes del arreglo
  (2026-12-20 14:56) cuyo texto tiene alguna pareja de letras > 255 veces (solo ahí saturaba el contador): **6.595** (coincide con los ~6.500
  inflados). Con sus controles/reales del mismo grupo: **6.755 trabajos en 3.864 configuraciones**. Estimación (ritmos medidos, GPU+CPU), de la
  más corta a la más larga: aprendido/cribs/posicional ~5 h; + multi_fr, pum, brutal_fr ~15 h; + slots_nuevas, multi_nuevas, transp_nuevas,
  comun_nuevas, pum_nuevas ~45 h; + slots, brutal_nuevas ~62 h; + transp 77 h; + multi 106 h; + brutal **~140 h en total**. Lista de ids:
  se regenera con el criterio de arriba. **APROBADO Y LANZADO 2026-12-24 09:41**: copia `state/backup/search_antes_kl2_2026-12-24.db`; resultados viejos movidos a la tabla `results_kl2_viejo` (6.598); 6.598 trabajos a 'pending' (sin `comun_nuevas`, 157, por la decisión 13); colas GPU y CPU (22 hilos) con las 19 campañas de la más corta a la más larga (`state/cola_kl2_{gpu,cpu}.log`).
- [ARREGLADO 2026-12-30: era la decimación, ver «Arreglos»] **`vms verify` falla con tokenización `eva`** si la otra página tiene glifos fuera del vocabulario de la clave ("index 177 is out of bounds",
  hallazgo 105464 y otros 13 del archivo). Arreglar: glifos desconocidos → '?' (cobertura < 1).
- **DECISIÓN 17 (usuario 2026-12-23): la transcripción de glifos puede tener errores.** Revisar qué experimentos hechos exigían encaje
  EXACTO de glifos (p. ej. E88, E91 con K=0, búsquedas de palabras clave literales) y anotar que no descartan lecturas con un glifo mal
  transcrito. Medir la tasa de discrepancia ZL vs Takahashi (IT2a) por glifo para saber cuánto "baila" de verdad y qué parejas se confunden.
- **[HECHO → E97, 2026-12-25]** **LENGUAS PARA CUANDO SE VACÍE LA COLA (usuario 2026-12-24, "anota esos idiomas para cuando nos quedemos sin trabajos")**: zona de Flandes.
  Ya están `dum` (neerlandés medio, casi todo s. XIII: Maerlant, Reynaerde, Elegast, abele spelen), `fr` (Froissart, de Valenciennes) y `la`. Faltan:
  (1) **neerlandés del s. XV**, (2) **bajo alemán medio** (lengua de la Hansa, muy usada en Brujas; `gmh` es alto alemán), (3) **picardo** (francés del
  norte). Cada lengua nueva = buscar corpus de dominio público, modelo, control positivo y replanificar TODAS las campañas (~10.000 trabajos por lengua).
- **IDEA (usuario 2026-12-24): palabras MEDIANAS (6-8 glifos) en vez de las gigantes**, ver la nota de abajo y E95 cuando se prepare.
- **TAREA (usuario 2026-12-25): ver cómo conseguir y usar las IMÁGENES** (para el prisma y la plantilla, y para revisar la transcripción). Lo encontrado:
  el catálogo de Yale (collections.library.yale.edu/catalog/2002046, Beinecke MS 408) marca el manuscrito como digitalizado entero y de acceso público,
  con enlace a manifiesto IIIF; una FAQ de la biblioteca dice que el visor permite descargar todos los archivos. LICENCIA SIN CONFIRMAR. Plan: (1) leer
  la licencia y pedir permiso al usuario antes de descargar nada (cientos de imágenes, varios GB); (2) empezar con 4-6 páginas (las sosas f58r/v, f105r,
  f111r); (3) segmentar líneas y glifos alineándolos con la transcripción ZL → posición x-y de cada palabra y glifo; (4) prisma: forma de cada glifo
  frente a la minúscula latina del s. XV bajo una transformación común; (5) plantilla: agujeros por posición física; (6) decisión 17: medir la forma de
  los glifos dudosos (a/o, e/c, r/s, número de `i`, espacios) para saber cuánto se equivoca la transcripción.
  **[PASO 1-2 HECHO, 2026-12-25]** Usuario: "descarga… unas que tengan texto sobre todo más que dibujo". El robots.txt de Yale PROHÍBE `/manifests/` (y la
  ficha del catálogo responde 202 vacío a clientes automáticos) → no usar Yale por programa (una petición al manifiesto se hizo antes de leer el robots.txt;
  borrado sin usar). Fuente usada: **Wikimedia Commons**, «Voynich Manuscript (N).jpg» (escaneos Beinecke 2004, dominio público, 209 imágenes en orden,
  ~1200×1536 px: x-altura de glifo ≈ 10-12 px, justo para segmentar). 7 páginas de casi solo texto en `data/raw/imagenes/commons/` (no versionado):
  f58r, f58v, f104v, f105r, f106v, f111r, f112v; correspondencia N ↔ folio comprobada con la primera línea de ZL y el número escrito (N 115 = f58r,
  186 = f104v, 187 = f105r, 195 = f111r, 198 = f112v). Procedencia y sha256: `results/imagenes/procedencia.md`. Para más resolución: el usuario puede bajar
  a mano las de Yale desde su navegador (el robots.txt solo obliga a programas).
  **Alta resolución (usuario: "Esa resolución no es bastante mala?")**: archive.org, item `voynich-manuscript-fhd` (213 «Voynich-New-NNN.jpg», copia de
  terceros de las fotos Beinecke de 2014, EXIF Phase One IQ180 2014-10-10), ~2650×3750 px (2,4× Commons; x-altura ≈ 25-30 px, trazos nítidos). Misma
  numeración NNN que Commons. 9 páginas de texto en `data/raw/imagenes/ia_fhd/`: f58r, f58v, f104v, f105r, f106r, f106v, f107r, f111r, f112v (folio
  comprobado por el número escrito y la primera línea). USAR ESTAS; las de Commons quedan de respaldo.
- **TAREAS PARA LOS HUECOS (usuario 2026-12-25: "piensa más tareas y añádelas para hacerlas cuando tengamos hueco")**; cada una se prepara y revisa
  (decisión 15) antes de lanzarla, de la más corta a la más larga:
  - T1 · Concordancia A TRAVÉS del salto de línea (última palabra de una línea ↔ primera de la siguiente, y de párrafo a párrafo): en una lengua la frase
    sigue y la dependencia se mantiene; si el Voynich trata cada línea como unidad, desaparece. Minutos.
  - T2 · Por ESCRIBA (las 5 manos de Lisa Fagin Davis; mirar si ZL trae la mano en la cabecera de página) y por SECCIÓN (herbario, biológica, recetas,
    estrellas): terminaciones, concordancia (E96/E96b) y léxico. ¿Una mano o sección se comporta distinto? Minutos.
  - T3 · CLASES de concordancia: qué parejas de terminaciones empujan la dependencia (información mutua puntual) → agrupar las terminaciones que
    "concuerdan" entre sí (¿género o número?) y comparar el número de clases con las lenguas. Minutos.
  - T4 · E96/E96b con la transcripción de Takahashi (IT2a) como variante (decisión 17). Minutos.
  - T5 · Final de párrafo y de línea: qué terminaciones prefieren (¿verbo al final, como en latín?) frente al final de frase de las lenguas. Minutos.
  - T6 · Plantilla SIN imagen: detección del "peine" de posiciones (anotada abajo). Minutos-horas.
  - T7 · Prisma SIN imagen: gramáticas trazo → letra (anotada abajo). Minutos-horas.
  - T8 · Re-archivar el repositorio en Software Heritage tras cada resultado grande (pedir el OK antes: es un envío a un servicio externo).
  - **[HECHO → E98: sin efecto de fase]** T9 · "LUPA QUE SE DESPLAZA" (usuario 2026-12-25: quizá lo cifraron en un borrador con un aparato o una plantilla y luego lo copiaron en limpio, lo
    que explicaría que no haya correcciones; al mover la lupa varios glifos darían una letra y los espacios cambiarían de sitio). Lo que importa es la REGLA
    que aplicaba el aparato, que queda congelada en la copia: agrupación de glifos que depende de la POSICIÓN en la línea y espacios que no son fronteras.
    Prueba barata: si una ventana de ancho fijo recorre la línea (k glifos = 1 letra, ignorando espacios), los k-gramas alineados con el principio de línea
    (desfase 0 mod k) tendrían menos tipos y más estructura que los desalineados (desfase 1..k−1): buscar ese efecto de FASE para k = 2, 3, 4, contando
    glifos y también anchos aproximados; control: texto cifrado así (debe salir la fase) y su Markov (no debe). Minutos.
  - (Ya anotadas: lenguas de Flandes; imágenes.)
- **TAREAS DE IMAGEN (usuario 2026-12-25: "anota todas y vete procediendo conforme vaya habiendo huecos")**, sobre E99/E100, en este orden:
  - I0 [HECHO → E101: sí, débil, p = 0,04 con IT2a]: validar el clasificador de glifos donde se sabe que hay duda (lecturas `[a:b]` de ZL, discrepancias ZL/IT2a): ¿la imagen apoya una más que el azar?
  - I1 [INTENTADO → E102: no concluyente, control falla] VARIANTES OCULTAS de glifo: agrupar por forma cada tipo (o, e, y, a, d…); ¿salen subtipos? ¿predicen el glifo siguiente/anterior (información que la
    transcripción pierde)? Control: subtipos al azar / por posición en la línea.
  - I2 [EN CURSO → E104: ritmo compatible con recargas cada ~9 palabras; falta nivel de glifo] RITMO DE PLUMA (mojadas): saltos de oscuridad de la tinta a lo largo de la línea = recargas. ¿Caen en fronteras concretas (qo|, |aiin, ch|e…)? Un
    cifrador que consulta su tabla pararía en las fronteras de unidad del cifrado verboso. Control: manuscrito latino de la época (dominio público). Antes:
    comprobar que el JPEG conserva los matices de tinta.
  - I3 [PRELIMINAR → E103: aprieta el último hueco; la idea no discrimina copia/cifrado salvo anticipación] FINAL DE LÍNEA: ¿se aprietan o estiran glifos y huecos al acercarse al margen? (planificar = copiar; no planificar = componer/cifrar al vuelo).
  - I4: COLOR: realce de canales para ver raspados, correcciones y repasos; tipo de errores corregidos (copista: glifos parecidos; cifrador: otros).
  - I5: SESIONES DE TINTA por tono (párrafos, páginas; números de folio y estrellas): agrupar páginas escritas a la vez sin suponer el orden (decisión 14).
  - I6: FOURIER de cada línea (periodicidades físicas de los trazos; se solapa con cuadrícula/lupa: la última).
  - (2026-12-26: I5 tandas de tinta e I7 calcos/manchas APARCADAS: el usuario prefiere centrarse en descifrar.)
  - **Ideas de imagen para DESCIFRAR (usuario 2026-12-26: "anota todas y empieza con esas")**:
  - I8 [HECHO → E106: la pluma no marca principio|rima; qo unido 73 %] UNIDADES DEL ESCRIBA: huecos pequeños dentro de la palabra y uniones de tinta entre glifos vecinos (escritos de un tirón o no) →
    ¿fronteras fijas (tras `qo`, antes de `dy`…)? = segmentación del cifrado verboso para todos los ataques; pone a prueba la hipótesis de los espacios.
  - I9 [EN PARTE → E107: f57v no es alfabeto del texto; f49v no es índice de clave por línea] "CLAVES" DIBUJADAS: anillos de f57v (serie de 17 glifos ×4, como un disco de Alberti), columnas de glifos sueltos de f49v y f66r, marcas
    rojas de f1r, notas en letra latina de f116v/f66r: leerlas bien con la imagen y probarlas como clave (p. ej. f57v como anillo exterior).
  - I10: TRANSCRIPCIÓN CON DUDAS (probabilidad por glifo desde la imagen) para ataques tolerantes (decisión 17); necesita mejor clasificador.
  - I11: CORRECCIONES Y RASPADOS (copista: glifos parecidos; cifrador homofónico: equivalentes); poco visible sin multiespectrales.
  - I12: GLIFOS COMO SIGNOS DE ABREVIATURA latinos (y ≈ «9» -us, q ≈ «4» con-…): comparar formas; especulativa.
- **IDEA (usuario 2026-12-25): un PRISMA o una LENTE que convierta los glifos en letras latinas** ("algunas se parecen mucho y otras quizás con
  difracción o refracción de una lente podrían alterarse"). Física: un prisma, una lente o un espejo cambian la GEOMETRÍA (voltear, girar, estirar o
  comprimir en un eje, desplazar, bordes de color); la difracción no cambia la forma de una letra. Clave del análisis: si el aparato convierte cada glifo
  SIEMPRE en la misma letra, es una sustitución simple y no cambia la estadística: la entropía del Voynich (h2 2,3 frente a ~3 de las lenguas) la descarta
  sea cual sea la forma, y la lectura directa por parecido (E46) da galimatías. Solo sobrevive si el aparato JUNTA o PARTE trazos (varios glifos → una
  letra, como los palotes `i`/`in`/`iin` → m/n/u de la letra gótica, o `c`+`h` → otra letra): eso es un cifrado verboso hecho "de trazos".
  Cómo abordarlo SIN imagen: (a) pasar EVA a trazos (EVA ya describe la forma: `i` = palote, `c`/`e` = curvas, `ch` = dos curvas unidas…) y probar
  gramáticas trazo → letra al estilo de la letra gótica (contar palotes; curvas + palote = a/d…), midiendo si la entropía sube hacia la de una lengua
  (como E16/E19) y, si sube, atacar con el solver; (b) usar esas lecturas como pistas (cribs) en el solver homofónico. CON imagen (hace falta descargar
  los escaneos de la Beinecke: pedir permiso antes): comparar la forma de cada glifo con la minúscula latina del s. XV bajo una misma transformación
  (espejo, giro, compresión en un eje); si una sola transformación acerca muchos glifos a letras distintas, sería un indicio. PENDIENTE DE PROPONER.
- **IDEA (usuario 2026-12-25): una PLANTILLA (rejilla) que se pone sobre el texto y deja ver solo algunos glifos o palabras**, quizá sobre varias líneas
  a la vez, con la letra alta inicial de párrafo como marca para apoyarla. Nota histórica: la rejilla documentada es la de Cardano (1550), posterior a
  nuestra ventana, aunque una plantilla sencilla no exige teoría. Antecedente: E67 (mensaje solo en el primer/último glifo de línea, letras altas: nada).
  Cómo abordarlo SIN imagen: (a) DETECTAR antes de atacar: si hay rejilla, unas posiciones fijas (línea k del párrafo × palabra j, o columna de glifo
  aproximada sumando anchos típicos de glifo) llevan el mensaje y el resto es relleno; esas posiciones deberían tener estadística DISTINTA (entropía,
  vocabulario) y repetirse igual en todos los párrafos contando desde la letra alta. Medir cada posición frente a las demás, separando los efectos ya
  conocidos de principio y final de línea, con y sin letra alta, y con control (texto de lengua con un mensaje metido en posiciones fijas de una
  plantilla inventada: debe salir el "peine" de posiciones). (b) Si aparece un peine, extraer esa secuencia y atacarla con el solver (como E67).
  Dificultad: el texto rodea los dibujos y las líneas tienen largos distintos, y sin coordenadas la posición horizontal es aproximada. CON imagen:
  posiciones x-y reales de cada glifo (de los escaneos) para buscar agujeros por posición física. PENDIENTE DE PROPONER.
- **IDEA (usuario 2026-12-24, tras E95b): ¿las terminaciones del Voynich (-edy, -eedy, -dy, -aiin, -ain, -ey, -ol) tienen sentido
  MORFOSINTÁCTICO?** (desinencias verbales, plurales, casos). E95b mostró que esas familias "encajan" con la morfología de las lenguas reales.
  Pensar cómo sacar algo: (a) separar raíz + terminación en las palabras del Voynich y medir si la terminación depende de la palabra ANTERIOR o
  SIGUIENTE (concordancia, como adjetivo-sustantivo o sujeto-verbo) o solo de la raíz; (b) comparar el perfil de terminaciones (número de
  terminaciones distintas, su frecuencia, cuántas raíces admiten cada una, si se alternan en paradigmas tipo -a/-ae/-am) con el de las 13 lenguas,
  usando sus corpus con las desinencias más comunes; (c) ver si la posición en la línea/frase (inicio, final) prefiere unas terminaciones, como los
  verbos al final en latín; (d) si una terminación se comporta como plural, sus raíces deberían aparecer también sin ella. Siempre con control
  (texto sintético tipo Markov de orden 3, E95b) y con y sin letra alta. PENDIENTE DE PENSAR Y PROPONER (no aprobado).
- **IDEA (usuario 2026-12-23, sin programar): PALABRAS LARGAS como cribs, con transcripción que "baila".** Coger las palabras más largas del Voynich
  y encajarlas con palabras de la misma longitud (aprox.) de las lenguas candidatas; ver si la clave parcial de cada encaje ESCALA al resto
  del texto. Suponer que la transcripción puede fallar: algún glifo mal leído. Datos (texto de párrafos A+B, sin '?'): 34.315 palabras,
  6.906 tipos; ≥ 10 glifos: 253 apariciones / 242 tipos (casi todas únicas); ≥ 12: 28; la más larga, `cheoltchedaiin` (14).
  Ojo: muchas largas parecen DOS palabras pegadas (`oksheyqolkeey` = okshey+qolkeey, `shkeyqokeaiin`) → probar también partidas.
  Esbozo: (1) firma estructural (patrón de repeticiones de glifo/token, como E88/E91) contra palabras largas de cada corpus, en
  glyph/verbose/apr_todo; (2) "baile": tolerar 1 glifo distinto (K=1, como la errata de E91) y usar las lecturas alternativas de ZL
  (`[a:b]`) y de Takahashi (IT2a) como variantes; (3) escalar: clave parcial de cada encaje, aplicada SIN ajustar a todas las demás
  palabras (¿aparecen palabras del diccionario?) y congelada en el solver (como E70), frente a encajes en texto barajado/markov.
  Decisión 15 (control positivo con palabras largas cifradas y 1 glifo cambiado) y decisión 16 (con y sin letra alta) antes de lanzar.
  Riesgo: las palabras largas son pocas y casi todas únicas → poca potencia por encaje; el peso lo tiene el paso (3).
- **LANZAR E91 AL FINAL DE LA COLA (usuario 2026-12-23)**: `scripts/cola_fragmentos.sh` (24 configuraciones de frases con abreviaturas) cuando acaben
  `pum` y la Steganographia y se hayan repetido los dos casos altos de esta. Informar con y sin letra alta, y de la coherencia.
- ~~Repetir los casos altos de la Steganographia~~: HECHO (2026-12-23), sin señal. Ver E76 (repetición).
- **SIGUIENTE LÍNEA DE TRABAJO (usuario 2026-12-20): equivalencias por FRAGMENTOS. Empezar cuando acaben las colas actuales; sin programar.** "Es difícil que un libro no use ni una sola
  frase repetida de otro, y menos en aquella época. Si identificamos una frase, nos ayudaría a deducir el resto y cómo funciona" (como los cribs de Turing). Propuesta:
  1. Biblioteca de fragmentos que se copiaban de libro en libro: salmos, Padrenuestro, Ave María, Credo, bendiciones y conjuros; herbarios (Macer, Circa instans, Dioscórides), regímenes de salud, recetas, lunarios.
  2. Huella por PALABRAS (E85) para tramos de 60-120 palabras; huella por LETRAS (E88) para frases cortas, contra todo el texto y no solo los comienzos.
  3. Cada encaje da una clave parcial: aplicarla SIN ajustar al resto y ver si aparecen palabras; comparar con encajes en texto barajado. Enlaza con E70 (frase que crece).
  5. **EN CURSO (2026-12-22): `config/fragmentos.yaml`** (24 fragmentos latinos —oraciones, ensalmos, medicina, herbarios, alquimia, colofones— y el
     Padrenuestro de Wycliffe; con fuente, fecha y confianza). Falta: versiones vulgares atestiguadas desde ediciones. **Ampliar la biblioteca de frases (usuario 2026-12-20), mientras se computa lo anterior o si falla**: buscar en todas las fuentes posibles frases de la época en TODAS las lenguas de
     referencia (la, la_rit, it, osp_med, osp_xv, ca, gp, gl_pt_xv, fr, oc, enm, gmh, dum): incipits y explicits de catálogos de manuscritos, formularios notariales, oraciones, refranes, recetarios,
     herbarios, dedicatorias y colofones. Anotar fuente, fecha y grafía original de cada una; marcar las dudosas.
  4. Añadir abreviaturas de época y clave cambiante por párrafo. Nunca asumir el orden de las páginas. Control positivo antes de lanzar (decisión 15).
- **Ideas nuevas: cómo ocultaría algo un monje o un erudito del s. XV (usuario 2026-12-22: "sigue pensando"; SIN programar).** Excluye lo ya probado
  (sustitución, homófonos, nulos, verboso, Alberti, transposiciones, Bacon, Tritemio, florentino sin nulos, Polibio, acróstico, números, abreviaturas, sílabas,
  anagramas, anillos). Todas con control positivo (decisión 15) y con/sin letra alta (decisión 16). Por orden de preferencia:
  1. **HECHO (E90): sin señal; campaña preparada sin lanzar (poco valor).** **Texto macarrónico** (latín mezclado con lengua vulgar, lo normal en recetarios y tratados médicos del s. XV): nuestros modelos son de UNA lengua; una
     clave correcta sobre un texto mixto puntuaría mal en las dos. Prueba: modelos mezclados (la+it, la+gmh, la+osp_xv, la+ca, la+fr) con corpus reales de
     recetas mixtas si se encuentran, y los ataques de clave única más rápidos (pareja/bolsa). Barato: mismo motor, solo modelos nuevos.
  2. **HECHO (E89): no encaja como capa única.** **Lengua de juego o jerga** (jerigonza castellana: sílaba + "p" + vocal repetida; furbesco italiano; Rotwelsch alemán): añadir sílabas de relleno
     predecibles BAJA la entropía y crea repeticiones, justo lo raro del Voynich. Prueba barata sin GPU: aplicar cada juego a los corpus y comparar h2,
     repeticiones seguidas y largo de palabra con el Voynich (como E19); solo si alguno se acerca, atacar quitando el relleno.
  3. **HECHO (E125, 2026-12-30): descartado.** **Combinatoria de Llull** (Ars, muy leída en Cataluña, Italia y Bohemia en el s. XV): letras B-K = conceptos, combinadas en tablas fijas de 2-3
     elementos. Encajaría con la estructura rígida de casillas de las palabras del Voynich. Prueba barata: ¿el vocabulario se explica como producto de
     pocas casillas con alfabetos pequeños, y las combinaciones usadas se parecen a una tabla completa (todas las de 3 de 9) más que a una lengua?
  4. **HECHO (E89): sin señal.** **Vocabulario inventado con sufijos por tema** (como la Lingua Ignota de Hildegarda, s. XII: los árboles acababan en -buz): palabras = códigos y la
     terminación marca la clase (planta, parte del cuerpo, astro…). Prueba barata: ¿las terminaciones cambian con la sección del dibujo más que los comienzos
     y más que en una lengua real repartida por temas? Ojo: Currier A/B también cambia por sección; comparar dentro del mismo dialecto.
  5. **HECHO (E89): descartado como capa única.** **Notarikon** (cábala, conocida por eruditos cristianos a finales del s. XV): cada glifo = inicial de una palabra del texto. Prueba de 5 minutos: la
     sucesión de iniciales de una lengua tiene entropía ALTA y el Voynich baja → seguramente se descarta con E19; comprobarlo y anotarlo.
  6. **Clave corrida con un rezo** (desplazamiento = letra del Padrenuestro/Ave María repetido): cabe en el kernel (clases de posición con desplazamiento
     fijo). Prioridad baja: un polialfabético SUBE la entropía y el Voynich la tiene baja.
- ~~Hueco abierto: regla florentina CON nulos~~ → HECHO (E122, 2026-12-30): descartada con hasta 4 tipos de nulo.
- **E67 (`parte.py`), corregir y repetir** [→ E67 bis en el relevo, 2026-12-30]: en osp_xv, oc y ca varias configuraciones de `fin_linea`/`fin_palabra` colapsan a una sola letra
  ("iiiiii", "cccccc") y dan Δ falsos de hasta +0,366. No son señal, pero esas configuraciones tampoco quedan descartadas.

- **Cifrados reales de 1400-1450 (2026-12-20; propuesto al usuario, SIN programar)**, por orden de preferencia:
  1. **HECHO, ya cubierto por E56 (ver E75).** **Homófonos como los de la época**: en las claves italianas de h. 1400 las VOCALES tienen varios signos y las consonantes uno. Nuestro solver deja
     homófonos en cualquier letra. Imponer ese reparto (vocales 2-4, consonantes 1-2) quita libertad y falsas soluciones. Control positivo fácil.
  2. **Signos de sílaba** (MA, ME, TRA…) mezclados con letras, con descomposición al azar o "la más larga primero", y sílabas a caballo entre dos
     palabras (Lasry, HistoCrypt: su método intercambia signos manteniendo fijo el número de homófonos). Continúa E41/E44.
  3. **Nomenclátor**: las palabras más frecuentes = palabra entera o nulo, el resto deletreado.
  4. **Siembra con claves de época**: cifrar una receta latina con (1)-(3), escribir cada signo con varios glifos y pasarla por toda la cadena.
  Comparable histórico: Heidelberg, Cod. Pal. germ. 597 (desde 1426; medicina, astrología y alquimia; tres alfabetos cifrados, palabras sueltas o recetas
  enteras; Lang, Zotov y Piorko, "Sources of Alchemical Cryptography").
- **IDEA ANOTADA, SIN PROGRAMAR (2026-12-19; el usuario: "anótalo como idea pero por ahora no la programes"): buscar la AGRUPACIÓN de
  glifos y la CLAVE a la vez, sobre el texto limpio (E73).** Hoy la agrupación se fija antes (`verbose`, `glyph_i`, `apr_todo`…) y luego se
  busca la clave: si la agrupación es mala, ninguna clave puede salir. Esbozo: recocido con dos tipos de movimiento, (a) cambiar la
  letra de un grupo y (b) unir o separar grupos de glifos, con clave única para todo el manuscrito y `VMS_LIMPIO=1`. Riesgos: más libertad =
  más sobreajuste (hay que penalizar el número de grupos y dar la misma libertad a los controles `wshuf`/`markov`) y la puntuación debe ser
  comparable entre agrupaciones de distinta longitud. Antes de gastar horas: control positivo con latín cifrado con grupos inventados
  que el programa no conozca. No implementar ni encolar sin que el usuario lo pida.
- **Ideas 2026-12-10 para el motor de clave única** (propuestas al usuario, sin decidir): (1) **nulos**: letras altas de
  adorno (E58) y glifos sin valor; (2) **clave por mano** (los 5 escribas, `$H`) en vez de por Currier A/B; (3) **palabra =
  número** (estructura rígida tipo numeral romano; cada número, una letra o entrada de un libro de claves); (4) **sin
  vocales** (modelos de lengua solo con consonantes); (5) **zodiaco**: buscar el nombre del signo/mes en su página.
  Además: `comun` queda casi cubierta por E56 (mismos esquemas, más texto) salvo `homonull`.
- **Propuesta de "más potencia" (2026-12-07, aparcada hasta acabar la cola; decisión del usuario: ver primero
  qué sale y revisar al final si nada es prometedor).** Contexto: el usuario ve poco ~76 h para una máquina
  personal; explicado que no se recorren claves (24! ≈ 6·10²³) sino que se busca con recocido/árbol (~3·10⁷
  claves por trabajo; ~10¹² evaluadas hasta hoy, ~3·10¹² al acabar) y que más iteraciones aumentan el
  sobreajuste, no la señal. Dónde SÍ rentaría más cálculo, por orden de preferencia:
  1. **Búsqueda masiva de agrupaciones de glifos** (qué grupos son una letra): miles de esquemas posibles y solo
     se han probado 5 (eva, glyph, glyph_i, verbose, apr_todo). Criba rápida en CPU (huella estadística de lengua)
     → 100-200 mejores a la GPU con CLAVE COMÚN.
  2. **`comun` a lo grande**: secciones enteras (no muestras de ~4000 glifos) y ×5 iteraciones; con más texto el
     sobreajuste baja (aquí sí ayuda el cálculo). Requiere subir MAXCT (memoria compartida) o trocear.
  3. Barrido de las 227 páginas con los métodos principales (~2 semanas): poco valor con clave por página.
  También pendiente: solver de sílabas (E44) con familias de variantes como homófonos fijados a priori.
- **Análisis de imagen de los glifos** (usuario 2026-12-08, a raíz de las imágenes multiespectrales de 2024):
  comprobar con los escaneos de alta resolución si la transcripción EVA fusiona glifos distintos o separa variantes de
  uno (posibles homófonos que la transcripción oculta). Trabajo grande; para la revisión final.
- **Lenguas a añadir al acabar la cola** (conversación 2026-12-07): el usuario ve más probable latín o lengua
  romance (escribas de la Iglesia; arameo u otras exóticas no encajan por geografía/formación), griego posible pero
  "artificial", y quizá algo "estilo holandés". Propuesto añadir **occitano** (los meses del zodiaco en letra
  latina tienen formas que muchos relacionan con occitano/catalán) y **neerlandés medio** (+ quizá bajo alemán),
  con sus frases probables. Mantener todas las hipótesis abiertas.
- **Ataque con palabra probable / "crib dragging"** (idea del usuario 2026-12-07: suponer "le roi / the king /
  el rey", cifrarlo y buscar colisiones; hacer DESPUÉS de las búsquedas actuales). Diseño:
  1. Cribs por POSICIÓN (no al azar): primera palabra de cada párrafo de las recetas f103-f116 (Recipe /
     Accipe / Item / Toma / Prenez / Pren: si el cifrado es determinista por palabra, esas posiciones repetirían
     la misma palabra cifrada — comprobable al instante); etiquetas junto a dibujos; zodiaco (meses en letra
     latina de otra mano: abril, may, augst…; ~30 etiquetas por página ¿días del mes?).
  2. Arrastre: colocar el crib en cada posición → clave parcial implicada (por familia: mono, homo, verboso,
     sílabas) → aplicarla a TODO el texto → puntuar si "enciende" otras zonas (palabras del diccionario,
     cuadrigramas) frente a colocaciones al azar. Milisegundos por intento: miles de cribs × posiciones.
  3. Listas por género y lengua: recetas (recipe, accipe, item, aqua, pulvis, misce, contra, dolor; toma, agua;
     prenez, eaue; pren, aygua), herbario (herba, radix, flos, folia, virtus; yerva, rayz), religioso (deus,
     amen, pater, sancta), y los del usuario (el rey, le roi, the king).
  4. **Mejor con FRASES que con palabras sueltas** (precisión del usuario: "me parece casi imposible que nunca
     salga 'el hombre' o su traducción"): una frase larga fija muchas letras a la vez (menos colocaciones falsas,
     más clave revelada si acierta). Fuentes: (a) las 500 combinaciones de 2-3 palabras más frecuentes de cada
     corpus; (b) temáticas: el hombre / l'homme / the man / der man / homo / hominem, la cabeza, el agua, las
     mugeres, el dolor, toma el, recipe de… Buscadas SIN espacios (pueden caer a mitad de una "palabra").
     **Corrección del usuario: NO generarlas del corpus** (la Celestina o un salmo tienen vocabulario raro) →
     lista hecha a mano para un manuscrito médico/herbal/recetas/astrológico: `config/frases_probables.yaml`
     (11 lenguas × persona y cuerpo, plantas, receta, males y remedios, astros, religioso; ortografía de época).
- **Glifos finales como ABREVIATURAS de escriba** (a raíz de E50; **ver E51: usar la rima entera, no el último glifo**; el usuario quiere que se valore al acabar la cola,
  2026-12-08). El "9" (EVA `y`, 32-45 % de los finales) se parece a la nota tironiana/abreviatura latina de
  -us/con-; `r`, `n`, `l`, `m`, `s` cierran casi todo lo demás. Hipótesis: el último glifo no es una letra sino un
  signo de terminación (-us, -um, -is, -or, -ur, -ent, -orum…) o de suspensión (letras omitidas). Ataque propuesto:
  1. Raíz + final: descifrar la raíz de cada palabra con sustitución (mono/homo/verbosa) y el glifo final como
     una "unidad de terminación" elegida de una tabla de finales por lengua (latín: us, um, is, em, ur, or, ent,
     orum, ibus…; romance: os, as, es, en, er, ar…), dentro de la misma clave y puntuando con palabras enteras.
  2. Variante "suspensión": el final = "aquí faltan letras" → puntuar solo la raíz como prefijo de palabras del
     diccionario (como `anagram`, pero con coincidencia de prefijo).
  3. Comprobaciones baratas previas: ¿los finales dependen de la palabra anterior (concordancia) más que de la
     raíz? ¿Las raíces sin final se reparten como raíces de una lengua (nº de raíces distintas, longitudes)?
  Encaja con el kernel actual: es un caso de unidades multiletra restringidas a la posición final (`slots` +
  `multi`). Control positivo: latín con terminaciones abreviadas por un signo.
- **Crecer de menos a más con la clave caliente** (pregunta del usuario 2026-12-08): hoy se optimiza una clave por
  página (o por página virtual en `comun`) y solo DESPUÉS se aplica fija a otras páginas. Variante: optimizar en una
  página, CONTINUAR el recocido desde esa clave añadiendo la página siguiente, y así hasta una sección; si en algún
  paso la legibilidad se desploma frente a su control, la clave era sobreajuste. Más texto = menos claves posibles.


- **Inferir la agrupación verbosa** (qué secuencias de glifos son UNA letra) maximizando que el
  perfil h1/h2 y las longitudes de palabra se parezcan a los de una lengua; después resolver la
  sustitución sobre esa agrupación (E19).
- Resultados de la cola (en este orden): `multi`, `anagram`, `cribs`, `cribs_anagram`,
  `aprendido`, `pum`, `posicional` (word:free), `slots`, `alberti`, `transp`,
  `posicional_progresivo`.
- Ampliar el corpus ritual (ensalmos en lenguas vulgares: castellano, catalán, alemán) si
  `la_rit` da alguna señal.
- ¿El vocabulario temático sigue a los dibujos más allá de la autocopia local? (sin GPU; la
  prueba de etiquetas ya está hecha: E24)
- Aprender agrupaciones por sección (`scripts/vms pum learn --section A|B`): Currier A y B
  podrían ser "dialectos" distintos del mismo sistema.
- Autoclave (desplazamiento según la letra anterior; Bellaso/Cardano, s. XVI).
- Desplazamiento por número de línea (casi gratis con las clases de posición).
- Combinar `ch` como espacio extra con el puntuador de anagramas.
