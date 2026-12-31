# Conversaciones de diseño (resumen)

Lo que se ha discutido con el usuario: hipótesis planteadas, respuestas, decisiones y su
porqué. Complementa a `docs/BITACORA.md` (experimentos y resultados) y a `CLAUDE.md`
(decisiones vigentes y estado). Si una idea "nueva" ya está aquí, mirar su resultado en la
bitácora antes de repetirla.

---

## 2026-11-30 · Planteamiento inicial

**Usuario:** intentar descifrar el Voynich con un plan en fases, ejecutable en local y
reanudable en cualquier momento; lenguas candidatas de 1400-1500 (castellano, catalán,
galaico, italiano, inglés, alemán antiguos, latín); 20-30 palabras comunes por lengua;
algoritmos de cifrado de la época; considerar palabras escritas del revés; sospecha de que
algunos caracteres representan espacios → ignorar los espacios del manuscrito y tratar cada
página como una cadena continua; usar 3-4 páginas poco comunes; guardar algoritmo + clave si
la "legibilidad" mejora; usar CUDA (3080 Ti) y poder retomar.

**Decisiones:**
- Páginas: el usuario descartó f1r y f116v ("todo el mundo las ha probado") y pidió páginas
  "sosas" de en medio; si algo sale, probarlo después en las grandes → f58r, f58v, f105r, f111r
  y verificación con la misma clave en páginas de otras secciones.
- Lenguas: añadir español antiguo además de castellano medieval; castellano y galaicoportugués
  coexistían → 9 modelos (latín, castellano s. XIII-XIV, español s. XV, catalán,
  galaicoportugués, gallego/portugués s. XV, italiano, inglés medio, alemán).
- "Inglés antiguo" en 1400-1500 es inglés medio; "galaico antiguo" = galaicoportugués.
- Advertencia dada desde el principio: la entropía del Voynich es demasiado baja para una
  sustitución simple de una lengua europea (literatura); por eso la agrupación de glifos es un
  eje de búsqueda.
- Venv: en el repo (había espacio); si falta, en `/media/pianista/Disco Viejo/ai`.

## 2026-11-30 · GPU

**Usuario:** perfil conservador, la tarjeta tiene 5 años.
**Decisión:** ciclo de trabajo 60 %, pausa a 72 °C, reanuda a 62 °C, tope blando 250 W (sin
sudo); tope duro opcional con `sudo nvidia-smi -pl 250`. Más tarde (2026-12-05) el usuario dijo
"da igual la temperatura, sigue adelante con todo": se interpretó como seguir con el trabajo,
**manteniendo** el perfil (no se subió sin preguntar).

## 2026-12-03 · Variantes pedidas

**Usuario:** añadir letras cambiadas de orden; que un glifo pueda ser más de una letra (según
las posibilidades de cada lengua); que todo sea backtracking y no fuerza bruta absoluta; César y
derivados se pueden revisar "a ojo".
**Respuesta/decisiones:** anagramas por palabra (bolsa de letras); unidades multiletra por
lengua (dígrafos y abreviaturas medievales); árbol con poda (beam search) + recocido; galería
`vms eyeball` para César, Atbash, afines y Vigenère con palabras clave.

## 2026-12-03 · Conjunciones y palabras cortas

**Usuario:** ¿buscar cercanía de palabras cortas hacia las largas? Las cortas podrían ser
conjunciones; o el final de una palabra podría ser la conjunción "en espejo".
**Respuesta:** ataque por cribs (palabras probables). Paso 1 estadístico (¿qué palabras cortas se
comportan como conjunciones?), paso 2 fijarlas en la clave. Se advirtió de la explicación rival
de autocopia (Timm & Schinner 2020).

**Usuario:** "claro, es que no hay conjunciones; ¿cómo las habrías ocultado tú? En la época no
habría claves complicadas. ¿Y si hay un carácter que hace de espacio?"
**Respuesta:** en el s. XV se omitían, se escribían con un signo propio (nomencladores, nota
tironiana ⁊ = et) o se pegaban a la palabra (-que). Medido: ningún glifo sustituye bien a los
espacios; la repetición está en la secuencia de glifos; los espacios originales son la
segmentación más parecida a una lengua (`results/espacios_glyph.md`).

## 2026-12-03 · Hallazgos y persistencia

**Usuario:** guardar los hallazgos en un fichero con su transcripción y cómo se llegó a ellos.
**Decisión:** archivo permanente `results/hallazgos/` (nunca se borra; veredictos manuales).

## 2026-12-03 · Velocidad

**Usuario:** ¿qué pinta tiene la velocidad?
**Respuesta:** explore ~1.570 trabajos/h; multi ~370/h; propuesta de puntuación incremental.
(2026-12-05: implementada, validada y resultó MÁS lenta → desactivada.)

## 2026-12-05 · Autocopia

Medido (`results/autocopia.md`): variantes a un glifo concentradas en la misma página por encima
de cualquier lengua; compatible con autocopia o con vocabulario propio de cada página.

## 2026-12-05 · Algoritmos "sencillos pero no estándar"

**Usuario:** si nadie lo encontró, no sería uno de los ultra usados; podría ser sencillo pero no
estándar, p.ej. un César donde cada letra usa además su posición (la primera con X, la siguiente
con X+1...).
**Respuesta/decisiones:** familia de cifrados posicionales caseros: César progresivo en el texto
(idea del usuario), por palabra, desplazamiento según la posición dentro de la palabra y
alfabetos por posición (inicial/medio/final). Motivación: en el Voynich cada glifo tiene
posiciones casi fijas en la palabra. Controles positivos 100/100/100/98,8 %.

## 2026-12-05 · ¿Faltan espacios?

**Usuario:** ¿cómo lo atacarías usando los espacios? ¿No parece que faltan espacios? ¿Hay algún
carácter que dé huecos de 1-2 letras con sentido, tipo conjunciones (et / y)?
**Respuesta (medido, `results/espacios_faltan.md`):** con `ch` como espacio extra las
longitudes de palabra pasan a ser las de una lengua, pero la repetición no baja. `s`, `t` y `k`
tienen el perfil estadístico de una conjunción pegada (frecuencia 3-6 %, vecinos variados);
`o` e `y` no. → campañas de cribs (`s`/`t`/`k` = et/e/y/and/und congelado en la clave).

**Usuario:** añadirlo a la cola y persistir todo para no volver sobre nuestros pasos y poder
replicar. → `docs/BITACORA.md`, exportación CSV por campaña, manifiesto de datos con sha256.

## 2026-12-05 · Cifrados de "todo o nada"

**Usuario:** ¿y si es un algoritmo que no da pistas, y cuando das con la clave, "pum", sale?
Tenerlos en cuenta, pero con un carácter algebraico no muy complejo; añadir esa clase a la cola.
**Respuesta (medido, `results/entropia.md`):** la clave se separa en parte estructural (pocas
opciones: se enumeran todas) y sustitución (con pistas: recocido). Los "todo o nada" sencillos
(transposición, Vigenère/Alberti, César progresivo, autoclave) aplanan el texto, y el Voynich es
lo contrario, más predecible que cualquier lengua (h1-h2 = 1,50 frente a 0,45): quedan
descartados como capa única. El perfil coincide con un cifrado verboso (1,63), cuya agrupación
de glifos es también un "todo o nada" → agrupación aprendida (`apr_todo`) y enumeración
exhaustiva de transposiciones con clave, decimación, bustrófedon y nulos posicionales (campañas
`aprendido` y `pum`). La huella invariante no discrimina en el Voynich (exceso de orden de
partida), así que la prueba la da la sustitución con controles.
**Decisión:** el César progresivo pasa al final de la cola.

## 2026-12-05 · Cómputo frente a intentos pasados

**Usuario:** la 3080 Ti tiene mucha más capacidad que muchos intentos pasados (incluida la NSA).
**Respuesta:** cierto (Friedman: tabuladoras IBM; `explore` ya probó ~35.000 millones de claves
completas), pero el cuello de botella es la hipótesis y la puntuación, no la velocidad. Lo que
aporta la GPU es descartar con rigor y a escala; el siguiente uso con más potencial sería
explorar millones de agrupaciones verbosas candidatas con varios puntos de partida.

## 2026-12-05 · Zipf

**Usuario:** si fuera inventado, ¿cómo cumple la ley de Zipf? ¿Hay cifrados que la mantienen?
¿Podría ser casualidad?
**Respuesta (medido, `results/zipf.md`):** no es casualidad, pero Zipf es barato (letras al azar
con espacios también la cumplen). Los cifrados que conservan la identidad de la palabra la
mantienen exacta; los progresivos/polialfabéticos la rompen. El Voynich la cumple con un
vocabulario de tamaño de lengua → compatible con sistemas que conservan la palabra.

## 2026-12-05 · ¿Demasiado caro para ser un invento?

**Usuario:** hacer un códice en 1400-1500 era carísimo (vitela, conocimientos, varias personas,
inventar el código): como pintar un Goya para hacer una estupidez.
**Respuesta:** argumento sólido (vitela datada 1404-1438; cinco manos según Lisa Fagin Davis,
2020; escritura fluida y practicada), pero no cierra el caso: "sin sentido" no equivale a broma
(texto ritual/mágico), y la inversión también encaja con un fraude para vender caro (Han van
Meegeren; según la carta de Marci, Rodolfo II habría pagado 600 ducados, aunque la datación es
casi dos siglos anterior). Las medidas propias (vocabulario de tamaño de lengua, Zipf,
vocabulario propio de cada página) junto a las rarezas (exceso de predictibilidad, repetición,
variantes) apuntan más a contenido real en un sistema poco habitual (verboso / notación propia)
que a una broma: es la hipótesis que se persigue.

## 2026-12-05 · ¿Un falsificador sería tan detallista?

**Usuario:** para engañar a un rey no hace falta un sistema y un idioma copiados a la perfección
sin correcciones; bastaría con dibujos y letras inventadas.
**Respuesta:** de acuerdo en que descarta el "fraude chapucero a mano" (reglas internas de
palabra, dos dialectos A/B, vocabulario por sección, Zipf: esfuerzo absurdo para engañar). Pero
la consistencia sale gratis con un PROCEDIMIENTO de generación (Rugg 2004: tablas + rejilla;
Timm & Schinner 2020: copiar y modificar palabras cercanas, compatible con nuestra medida de
autocopia). La falta de correcciones vale para ambos casos (un galimatías no tiene errores
posibles). La alternativa seria al contenido real es la generación por procedimiento, y se
puede distinguir: un procedimiento no sabe de qué trata cada página.
**Propuesta pendiente:** (1) ¿las ETIQUETAS de plantas/figuras aparecen en el texto de su
propia página más de lo esperable? (2) ¿el vocabulario temático sigue a los dibujos más allá
de la copia local?

## 2026-12-05 · Conjuros y ataque brutal a las páginas poco estudiadas

**Usuario:** las páginas de plantas y constelaciones son lo más estudiado; podría ser un conjuro
("fuego, fuegos, para curar") con palabras repetidas y variaciones, y creerías que habla de la
planta. Prefiere atacar a fondo las páginas menos exploradas.
**Respuesta/decisiones:** un texto de fórmulas repetidas (ensalmos, letanías) explicaría la
repetición, las variantes y el exceso de predictibilidad sin cifrado raro; nuestros modelos están
entrenados con prosa → idea pendiente: corpus de letanías/ensalmos. Nueva campaña `brutal` sobre
las 26 páginas de texto poco estudiadas (todas Currier B), detrás de `aprendido`.

## 2026-12-05 · Repriorizar y commit/push continuo

**Usuario:** adelante, anota lo que necesites, reprioriza y siempre commitea y pushea lo que se
vaya viendo y procesando; avisará cuando se vaya a dormir para parar la exploración.
**Decisiones:** cola por evidencia (cribs → aprendido → brutal → slots → posicional →
cribs_anagram → resto de multi/anagram → alberti → transp → pum → posicional_progresivo) con
`scripts/cola.sh` (commit + push por campaña) y `scripts/autosave.sh` (cada hora). Mientras la
GPU trabaja, pruebas de CPU: etiquetas (E24, relación débil) y conjuro (E25: el texto de
fórmulas explica la repetición pero no las variantes ni la baja entropía → nueva lengua `la_rit`).

## 2026-12-05 · Persistencia final

**Usuario:** cuando acabes, guardar todo lo hablado en el proyecto, commitear y pushear.
→ este documento + commit/push automático al terminar la cola (resultados, hallazgos, CSV,
manifiesto).

## 2026-12-05 (noche) · ¿Compensa CUDA? CPU y GPU a la vez

- Usuario: "¿Ha sido buena idea usar CUDA? ¿Comparado con mi CPU de 12 núcleos hay ganancia?"
  Medido (E26): GPU al 60 % ≈ CPU entera en el banco sintético; ganancia modesta porque el trabajo
  está limitado por la latencia de memoria (accesos aleatorios a la tabla de cuadrigramas), no por cálculo.
- Usuario: "¿No hay VRAM suficiente vs la RAM? ... podemos lanzar cosas en la CPU y otras en la GPU".
  Respuesta: la VRAM sobra (la tabla ocupa 1,3 MB de 12 GB); más RAM no ayudaría. Decisión: trabajador
  CPU con el mismo kernel, en paralelo con la GPU sobre la misma cola (reserva atómica). +~45 % de ritmo.
- Estimación previa de lo pendiente (~37 h solo GPU, ~12,5 h lo prioritario) baja en proporción (~25 h).
- Usuario: "Vigila las temperaturas... una cosa es descubrir el Voynich y otra quedarme sin PC para
  siempre. Que no se estorben entre ellos los trabajos ni se queden pendientes por mala sincronización."
  Hecho: guardián térmico de CPU (pausa 82 °C / reanuda 72 °C), vigía independiente con parada de
  emergencia (CPU 88 / GPU 80 / NVMe 70 °C) y comprobaciones de sincronización cada 5 min. La GPU
  conserva su perfil conservador (60 %, 72/62 °C, 250 W).
- Usuario: "Y que no se pierdan posibilidades... me reiría si justo saltamos la solución buena por no
  procesarla". Auditoría (`scripts/auditoria.py`): sin huecos de proceso (0 pendientes sin modelo,
  0 'done' sin resultado, 0 NaN, 0 reales sin control). Hueco de cobertura: `la_rit` faltaba en 7
  campañas planificadas antes de añadirla → replanificadas. 27 "casi hallazgos" listados para revisión
  manual (casi todos de `explore`, ya revisados: bucles de sílabas).

## 2026-12-06 00:40 · Parada para apagar el PC
- Parada ordenada: cadenas GPU y CPU → SIGINT con checkpoint (`state/ckpt/batch.npz` lote 23725-23740 al
  83 %, `batch_cpu.npz` lote 23693-23708 al 90 %) → autosave y vigía → refind/export/auditoría (0 problemas).
- Estado: aprendido 800/800, brutal 704/6240, resto pendiente. Hallazgos vigentes: ninguno nuevo.
- **Para reanudar**: `scripts/cola.sh brutal slots posicional cribs_anagram multi anagram alberti transp pum
  posicional_progresivo explore`; esperar a que la GPU retome su lote; después
  `WORKER=cpu THREADS=22 scripts/cola.sh <misma lista>`; `scripts/autosave.sh`; `.venv/bin/python scripts/vigia.py`.

## 2026-12-06 · Anillos tipo César que giran por palabra (hasta 4)
- Usuario: anillo con glifos por un lado y abc…z+espacio por el otro, que gira una vez por palabra; con
  varios anillos sería intratable; explicaría "25 símbolos con derivaciones elegantes". Pide explorarlo
  con hasta 4 anillos y pensar el mejor ataque.
- Respuesta (E28): la clave inicial no es el problema (se absorbe en el orden del anillo exterior); lo
  delator es que girar por palabra DISPERSA cada palabra en 24-25 formas. Simulado 1-4 anillos: el texto
  pierde casi toda repetición; el Voynich repite como una lengua → descartado por palabra, línea, párrafo
  y glifo-disparador. Por página y "derivaciones" ya están cubiertos (sustitución por página / homofónico).
- Usuario: "¿Y no podría darse la casualidad de que dos palabras sean parecidas porque justo transpongan
  tras girar el anillo una o tres veces?" Medido: sí ocurre, pero 13-80 veces menos (idénticas) y 3-15
  veces menos (a 1 glifo) de lo que se ve en el Voynich. No basta.
- Usuario: "las estadísticas son sobre novela, que no se parece a un texto médico o salmo; la Celestina es
  muchísimo más variable". Rehecho con latín ritual y con el propio Voynich como claro: el ritual se parece
  más al Voynich (razón del usuario en eso), pero tras el anillo cualquier texto pierde su repetición
  (top10 ~5 %, TTR 0,95). La conclusión se mantiene, ahora sin depender del corpus.
- Usuario: "¿No tiene sentido intentar lo del anillo? Yo lo implementaba aunque fuera al final de la cola,
  con una heurística: si sale una palabra bien del diccionario, y desechando combinaciones raras.
  Intentaría hacer backtrack." Hecho (E29): solver de backtracking por diccionario, controles positivos
  100 % con 1-4 anillos; campañas `anillos` y `anillos_brutal` al final de la cola de la CPU. Piloto: el
  texto real encaja PEOR que sus controles.

## 2026-12-06 · ¿Cómo se descifra con espacios? / dispositivos de la época
- Usuario: "no veo claro cómo descifras si hay espacios". Explicado: (1) espacios visibles = orden de
  girar (lo implementado); (2) espacio en el anillo: se gira al leer el glifo-espacio, que cambia cada
  palabra; con hueco visible el último glifo rotaría (el Voynich acaba el 92 % de palabras en 5 glifos →
  descartado); sin hueco visible (huecos falsos) queda abierto → añadido a la cola (E30).
- Usuario: "Añádelo a la cola. ¿Había dispositivos de cifrado en esa época?" → disco de Alberti (h. 1467):
  exactamente un anillo que gira; Alberti proponía cambiar de posición cada pocas palabras → añadida la
  variante "gira cada M palabras" (alt:e2/e3/e4).

## 2026-12-06 · Verboso y homofónico; clave común para todo el manuscrito
- Explicados verboso (grupo de glifos = 1 letra) y homofónico (varios glifos = la misma letra).
- Usuario: "¿la homofonía sería igual que el anillo?" → No, es lo contrario: homofonía = varios símbolos
  para UNA letra fija (descifrado inmediato con la tabla); anillo = UN símbolo con varias letras según la
  posición (polialfabético).
- Usuario: "lo de que varios símbolos sean una letra pero común para todo el manuscrito, ¿lo hemos
  atacado? Añádelo si no". Hueco real: siempre una clave por página. Añadida la campaña `comun` (E32) con
  una clave para grupos de 8-22 páginas, priorizada justo detrás de `brutal`.
- Usuario: "ordena los trabajos por su finalización: si algo se comprueba en 30 minutos y otra cosa
  necesita 7 días, deja el de 7 días al final". Medidos s/trabajo por campaña y trabajador; nuevo orden de
  ~5 min (explore la_rit) a ~7 h (pum). `brutal` (resto ~5,5 h) pasa casi al final por esta regla.

## 2026-12-06 · Claves cortas ("amor", "deus", "dios") y Polibio
- Usuario: algoritmos sencillos de la época con palabra clave corta (≤ 5-6 letras). Respuesta: alfabeto por
  clave, Vigenère/Bellaso con clave, columnar con clave (todos ya cubiertos) y Polibio (hueco).
- "Adelante, mételos": Polibio probado en CPU y descartado (E33: 50 % palabras pares, cientos de tipos de
  par). Lectura de la clave en `alberti` añadida al resumen automático; por azar las claves de ≤ 5 letras
  casi siempre "son" alguna palabra, así que solo cuentan comparadas con los controles o si son largas.
  No hay campaña GPU nueva: el orden de la cola no cambia.
- Usuario: "Tampoco seas muy duro con la legibilidad: a ver si estamos cerca, nosotros lo veríamos y el
  algoritmo lo tira". Aclarado: nada se descarta (todo guardado); añadida la galería de revisión humana
  por campaña (E35) con cobertura de palabras reales y texto troceado en MAYÚSCULAS para leerlo a ojo.

## 2026-12-06 · Francés
- Usuario: "no hemos tenido en cuenta el francés; los apóstrofes pegan poco con el sistema pero igual
  deberíamos añadirlo". Añadido `fr` (E37): los apóstrofes no son problema (se ignoran como los espacios).
  Corpus con Le Ménagier de Paris (recetas, h. 1393). Todas las campañas replanificadas y cola reordenada.

## 2026-12-06 16:25 · Parada para apagar el PC
- Parada ordenada: cadenas GPU y CPU → SIGINT con checkpoint (`batch.npz` y `batch_cpu.npz`, ambos lotes de
  controles `lshuf` de `posicional` al ~50 %) → autosave y vigía → refind/export/auditoría.
- Pendiente de veredicto: ¿la ventaja de `posicional` (+0,043 frente al mejor control, 65 %, todas las
  lenguas) cae frente a `lshuf` (barajar dentro de cada línea)? (E39)
- **Para reanudar** (orden por duración; los lotes a medias se retoman en la primera campaña):
  `scripts/cola.sh posicional multi anagram slots comun alberti posicional_progresivo transp brutal pum`;
  esperar a que la GPU retome; `WORKER=cpu THREADS=22 scripts/cola.sh posicional anillos_brutal multi
  anagram slots comun alberti posicional_progresivo transp brutal pum`; `scripts/autosave.sh`;
  `.venv/bin/python scripts/vigia.py`.

## 2026-12-07 · ¿Escrito en espejo?
- Usuario: "¿estamos considerando que esté del revés? Siempre he tenido la impresión de que está escrito en
  espejo". Ya se probaba `rev` en casi todo y `wordrev` en explore; añadidos `rev` a transp y pum y `wordrev`
  a comun (E40).

## 2026-12-07 · "Me sigue pareciendo poco para una fuerza bruta en una máquina personal"
- Explicado: no es fuerza bruta de claves (inviable), sino búsqueda guiada; ~10¹² descifrados evaluados hasta hoy.
  Propuestas para usar más potencia donde sí rinde (agrupaciones de glifos masivas; `comun` a lo grande; barrido
  de todas las páginas). Decisión del usuario: anotarlo y, al acabar la cola, revisar por dónde seguir si nada
  es prometedor (anotado en BITACORA, "Pendiente / ideas").
- Usuario: "averiguar una secuencia y probar en el resto: suponer 'le roi / the king / el rey', cifrarlo y buscar
  colisiones en los glifos (solo cuando acabemos las búsquedas actuales)". Anotado el diseño del ataque con
  palabra probable (crib dragging) en BITACORA "Pendiente / ideas": cribs por posición (inicio de recetas,
  etiquetas, zodiaco), arrastre con propagación de la clave parcial a todo el texto, listas por género/lengua.
- Usuario: "lo haría con FRASES probables, no palabras sueltas; es ir más a saco pero puede funcionar; me parece
  casi imposible que nunca salga 'el hombre' o su traducción". Anotado: frases frecuentes de cada corpus (top-500
  de 2-3 palabras) + temáticas, sin espacios, con propagación de la clave parcial.
- Usuario: "las frases no las generamos desde el corpus (la Celestina o un salmo tienen palabras raras); tenemos
  que hacer el ejercicio nosotros". Hecha a mano `config/frases_probables.yaml` (géneros médico/herbal/recetas/
  astrológico/religioso, ortografía de época, 11 lenguas); el usuario puede añadir.

## 2026-12-07 · Posibilidades y lenguas
- Usuario: "¿qué posibilidades nos das? ¿soy un romántico?". Respuesta sincera: descifrarlo, muy baja (< 1 %); pero
  no parece una chorrada (estructura muy regular, dos dialectos, pista de silabario E41) y la búsqueda ya aporta
  resultados replicables (vías cerradas con controles).
- Usuario: no cree en lenguas raras (arameo, etc.): latín o romance (escribas de la Iglesia); griego posible pero
  artificial; quizá algo tipo holandés; mantener hipótesis. Propuesto añadir occitano y neerlandés medio al acabar
  la cola (anotado en BITACORA "Pendiente / ideas").
- Usuario: "añade esas lenguas y verifica en los pasos ya realizados con esos; priorízalos para alinear algoritmos
  sobre todas las lenguas". Hecho (E45): occitano y neerlandés medio con corpus de época, 17 campañas gemelas
  (+20.312 trabajos) por delante de todo lo pendiente.

## 2026-12-07 ~20:00 · Parada para apagar el PC
- Parada al terminar `cribs_nuevas` (cadenas cortadas antes para no empezar otra campaña; búsquedas terminadas
  solas; 0 trabajos 'running'; sin checkpoints pendientes salvo `batch_antes_oc_ampliado.npz`, apartado a propósito).
- Cola pendiente, en orden: anillos_nuevas, multi_nuevas, posicional_nuevas, anillos_brutal_nuevas, alberti_nuevas,
  slots_nuevas, comun_nuevas, brutal_nuevas, transp_nuevas, posicional_progresivo_nuevas, pum_nuevas (el occitano
  de lo ya hecho se ha repetido con el corpus ampliado hasta cribs_nuevas incluido), y después slots, anillos_brutal,
  alberti, brutal, comun, transp, posicional_progresivo, pum.
- **Para reanudar**: `scripts/cola.sh anillos_nuevas multi_nuevas posicional_nuevas anillos_brutal_nuevas
  alberti_nuevas slots_nuevas comun_nuevas brutal_nuevas transp_nuevas posicional_progresivo_nuevas pum_nuevas slots
  anillos_brutal alberti brutal comun transp posicional_progresivo pum` (GPU) y lo mismo con `WORKER=cpu THREADS=22`;
  `scripts/autosave.sh`; `.venv/bin/python scripts/vigia.py`.

## 2026-12-08 · Imágenes, letras en espejo y César con palabras reordenadas
- Usuario: imágenes de 2024 (multiespectrales) → idea de análisis de imagen anotada para la revisión final; glifos que
  parecen letras latinas invertidas → lectura por forma y espejos probada al instante: galimatías (E46); "un César pero
  escribiendo las palabras como 132457, ¿nos daríamos cuenta?" → sí: lo cubre el puntuador de anagramas (100 % en el
  control positivo), sin señal en el Voynich.

## 2026-12-08 ~13:20 · Parada para apagar el PC
- Parada ordenada durante `comun_nuevas` (checkpoints `batch.npz` y `batch_cpu.npz`, lotes de comun_nuevas).
- Hoy: occitano repetido con corpus ×15 (solo destaca en anagramas, efecto de su vocabulario poético); posicional_nuevas,
  alberti_nuevas (desplazamientos 0 = sin estructura periódica, E48) y slots_nuevas sin señal; 6 hallazgos de anillos
  descartados por verificación; análisis nuevos: lectura por forma/espejo (E46), el Voynich no repite frases (E47,
  debilita la hipótesis de las sílabas), dialectos A y B = mismo sistema (E49).
- **Para reanudar**: `scripts/cola.sh comun_nuevas brutal_nuevas transp_nuevas posicional_progresivo_nuevas pum_nuevas
  slots anillos_brutal alberti brutal comun transp posicional_progresivo pum` (GPU; espera a que retome) y lo mismo con
  `WORKER=cpu THREADS=22`; `scripts/autosave.sh`; `.venv/bin/python scripts/vigia.py`.

## 2026-12-09 · Nuevos ataques
- Usuario: ¿qué pinta tiene, ideas? → propuesto: palabra = 1-2 letras (pariente del cifrado Naibbe, Greshko 2025, Cryptologia),
  terminaciones abreviadas, nombres de plantas, y probar el sinsentido. **Decisión: el sinsentido se desecha; las otras
  tres a la cola.**

## 2026-12-09 22:25 · Parada ordenada (el usuario sigue otro día)
- Parada durante `transp_nuevas` (1424/1728 hechos; checkpoints `batch.npz` y `batch_cpu.npz`). Hallazgo #113327 (dum, f58r,
  brev:3) verificado y descartado: la clave no vale en otras páginas y su control se colapsó.
- `cola_texto.sh` parada en E55 (terminaciones): 2 de 52 hechas; E54: 56 configuraciones hechas (39 de Currier B, 17 de A).
- **Para reanudar** (4 procesos; GPU primero y esperar a que retome):
  1. `setsid nohup scripts/cola.sh transp_nuevas posicional_progresivo_nuevas pum_nuevas slots anillos_brutal alberti brutal
     comun transp posicional_progresivo pum > state/cola.log 2>&1 < /dev/null &`
  2. Lo mismo con `WORKER=cpu THREADS=22` delante y `state/cola_cpu.log`.
  3. `setsid nohup scripts/cola_texto.sh > state/cola_texto.log 2>&1 < /dev/null &` (E55 → E56 → E54; salta lo hecho).
  4. `scripts/autosave.sh` y `.venv/bin/python scripts/vigia.py` (también con setsid nohup).
- **Pendiente de programar**: nombres de plantas (primera palabra de cada página de herbario; lista a mano en todas las lenguas).

## 2026-12-10 · Ideas de los estudios formales y poda de la cola
- Usuario: "Adelante" (glifos nulos E60, palabra = número E61, aparcar `comun`) → "Busca ideas que se hayan escapado en estudios más
  formales" → E62/E63 → "Adelante": aparcar `alberti`, `posicional_progresivo(_nuevas)` y `anillos_brutal` (Kasiski) y programar E64 (latín
  abreviado y sin vocales), E65 (clave por bifolio) y E66 (corte cruzado). Quedan sin lanzar las ideas 4-6 de E62.

## 2026-12-10 22:06 · Parada ordenada (el usuario sigue mañana)
- GPU: `pum_nuevas` a medias (16 trabajos en `batch.npz`); pendientes `pum_nuevas` 2048 + 16, `slots` 1320, `brutal` 4064, `transp` 9504,
  `pum` 15620. E61: 172 configuraciones reales, sin señal. E55: 46 de 52. E65: 46. E60: 2. E66 y E64: sin empezar.
- Descarga de CoMMA completa; los modelos `la_abr`/`fr_abr` se reconstruyen solos en la cola (falta `data/lang/la_abr/COMPLETO`).
- Hallazgos #130107 y #130394 (dum, f58r, `pum_nuevas`) verificados y descartados.
- **Para reanudar** (5 procesos; GPU primero y esperar a que retome el checkpoint):
  1. `setsid nohup scripts/cola.sh pum_nuevas slots brutal transp pum > state/cola.log 2>&1 < /dev/null &`
  2. Lo mismo con `WORKER=cpu THREADS=22` delante y `state/cola_cpu.log`.
  3. `setsid nohup scripts/cola_texto.sh > state/cola_texto.log 2>&1 < /dev/null &` (E55 → E56 → E54).
  4. `setsid nohup scripts/cola_nuevos.sh > state/cola_nuevos.log 2>&1 < /dev/null &` (E61 → E65 → E66 → E60/E64).
  5. `scripts/autosave.sh` y `.venv/bin/python scripts/vigia.py` (también con setsid nohup).
- Ojo con la temperatura: con las tres colas de CPU más pruebas a mano la CPU llegó a 83 °C; no lanzar pruebas pesadas a la vez.

## 2026-12-11 · Reanudación, horas y dos ideas nuevas
- Usuario: "Continuemos. Hay un voynich que descifrar. Me parece poco 43 horas anyway" → las 43 h eran solo la cola principal y estaban
  cortas: con los ritmos medidos son ~51 h; las colas 3.ª (~34 h) y 4.ª corren a la vez. Pocas horas porque los ataques nuevos (clave
  única) tardan segundos y se aparcaron ~54 h (Kasiski).
- Usuario: "Adelante programa y dame informe de situación" → E67 (mensaje en una parte: primer/último glifo de línea, letras altas,
  primer/último glifo de palabra) y E68 (etiquetas del zodiaco = días del Cisiojanus).
- Fallo encontrado: la reconstrucción de `la_abr`/`fr_abr` llevaba 4 h colgada (tabla hash de anagramas llena → bucle infinito).
  Arreglado en `langmodel.build_anagram`; modelos reconstruidos con el corpus CoMMA completo (4,5 M letras cada uno).

## 2026-12-11 21:06 · Parada ordenada (el usuario sigue mañana)
- GPU y CPU: `slots` a medias (16 + 16 trabajos en `batch.npz` / `batch_cpu.npz`); pendientes `slots` 488, `brutal` 4064, `transp` 9504,
  `pum` 15620. Tercera cola en E56 (grupo de glifos = letra). Cuarta cola en E67 (13 configuraciones hechas, sin señal).
- Hallazgos #131773 y #131777 (oc, f105r, `pum_nuevas`) verificados y descartados. Vigentes: 0.
- E68 (zodiaco): control positivo OK; la prueba real (200 controles, 1-2 h, sin checkpoint) se cortó: relanzar
  `nice -n 10 .venv/bin/python scripts/analisis/zodiaco.py 200 > state/zodiaco.log 2>&1` → `results/zodiaco.md`.
- **Para reanudar** (igual que el 2026-12-10, con la lista principal nueva):
  1. `setsid nohup scripts/cola.sh slots brutal transp pum > state/cola.log 2>&1 < /dev/null &` (esperar a que retome el checkpoint)
  2. Lo mismo con `WORKER=cpu THREADS=22` delante y `state/cola_cpu.log`.
  3. `setsid nohup scripts/cola_texto.sh > state/cola_texto.log 2>&1 < /dev/null &`
  4. `setsid nohup scripts/cola_nuevos.sh > state/cola_nuevos.log 2>&1 < /dev/null &`
  5. `scripts/autosave.sh` y `.venv/bin/python scripts/vigia.py` (setsid nohup); después E68.

## 2026-12-12 · Frase que crece y clave por línea
- Usuario: "¿buscar del revés? coger una frase entera e intentar descifrarla con las palabras/caracteres que tenemos y crecer
  hacia arriba". Es el ataque con frase probable del 2026-12-07 (lista `config/frases_probables.yaml`) + crecimiento de la clave:
  programado E70 (`scripts/frase.py`), control positivo en marcha; la tanda completa irá detrás de la quinta cola.
- Usuario: "anota otra idea para cuando vayamos de menos a más: ¿clave por orden de línea (todas las primeras líneas con una
  clave, las segundas con otra)? ¿o que la mayúscula del principio decida la clave? ¿cuántas mayúsculas hay?". E71: 740 párrafos,
  4 mayúsculas (p 45 %, t 23 %, k 11 %, f 4 %). Pruebas rápidas: claves independientes o desplazadas por clase, descartadas por
  frecuencias (×25-150 por debajo del control positivo); queda abierto que cambien 1-2 letras → plan de 4 pasos en BITACORA E71.
- Usuario: "¿puede haber relación entre frases que empiecen con la misma mayúscula?". E71b: no en el vocabulario ni en la
  secuencia; sí con la sección (p en recetas/estrellas). La mayúscula parece añadida delante de una palabra corriente.
- Usuario: "estadísticas globales por si comparten estilo, letras comunes, número de palabras, continuidad… aplicado a las
  mayúsculas". E71c: 36 rasgos, clasificador y continuidad; nada supera a barajar dentro de la página. No comparten estilo ni
  continúan unos en otros.
- Usuario: "No asumas nunca que el manuscrito está bien ordenado" → decisión 14 en CLAUDE.md (pruebas sin orden o dentro de la página).
- Usuario: "¿podrían señalar palabras, letras…? la palabra que lleva la mayúscula, la letra anterior, la siguiente". E71d: solo el
  glifo siguiente depende de la mayúscula, y es la regla general de combinación (p/f no llevan e ni casi sh detrás). Nada más.
- Usuario: "Paramos por hoy" (22:00). Parada limpia: `brutal` terminada (6240, 0 hallazgos vigentes); `transp` 2608/9504 con
  checkpoint GPU y CPU; `pum` (15620) sin empezar. Cola de texto: 656 configuraciones, mejor Δ +0,17 (tri/B/osp_med) y
  +0,15 (glyph/B/fr), pero con acuerdo 0,03 y 0,43 y texto sin sentido → sin señal. Bifolio rev/wordrev a medias; quinta y
  sexta colas sin empezar. Al reanudar: cola.sh GPU y CPU (`transp pum`), autosave, vigía y colas 3.ª-6.ª.

## 2026-12-13 · Puzzle, bolsa de palabras y ¿fallo nuestro?
- Usuario: "Continuamos" → relanzadas todas las colas (transp y pum retoman del checkpoint). E71e (paso 1 del plan de
  mayúsculas): sin la 1.ª línea de párrafo ninguna clase se separa; la prueba detecta 2 intercambios de glifos → como mucho
  cambiaría UNA pareja entre clases; el desplazamiento por mayúscula queda descartado.
- Usuario: "¿Podría ser un puzzle, trozos de un sitio combinados con otros? Aunque no hemos encontrado ni una palabra".
  Respuesta: trozos grandes no esconderían palabras (los cuadrigramas siguen dentro del trozo); un puzzle fino aplanaría el
  texto y el Voynich es más predecible que una lengua; palabras cambiadas de sitio = anagramas (por página). Hueco: lo
  mismo sobre todo el manuscrito → E72 "bolsa de palabras" ("Ok. Prepáralo"); control positivo OK; séptima cola.
- Usuario: "¿Cómo explicas que no hayamos encontrado ninguna palabra? ¿Fallo de implementación? ¿Eres estricto?".
  Respuesta: los controles positivos usan el mismo código y recuperan 96-100 %; el umbral (+0,15) queda muy por debajo
  de lo que da una solución real (+0,5) y los casi hallazgos (428) se revisan. Lo débil es la hipótesis: el Voynich
  lleva menos información por glifo que una lengua, así que hay que agrupar glifos y no sabemos cómo; además nomenclátor,
  abreviatura o tabla tipo Naibbe. Pendiente: "siembra" de extremo a extremo (página falsa cifrada en la propia cola,
  del lector al detector de hallazgos), cuando haya CPU libre.
- Usuario: "Paralo que vamos a descansar por hoy" (19:23). Parada limpia: `transp` a medias con checkpoint GPU y CPU, `pum`
  sin empezar; termin rev/wordrev (E55) y parte ini/fin_palabra (E67) a medias (reanudables); corte cruzado (E66) terminado
  sin señal (mejor +0,089; ac2 alto también en su control wshuf). Hallazgos vigentes: 0. Al reanudar: vigía, cola.sh GPU y
  CPU (`transp pum`), autosave y colas 3.ª-7.ª (la 7.ª, bolsa, espera a la 3.ª).

## 2026-12-19 · Nuevas ideas y manías del escriba
- Usuario: pide nuevas formas de afrontarlo. Propuestas: (1) examen con un cifrado tipo Naibbe por toda la cadena ("siembra"); (2) buscar
  agrupación y clave a la vez; (3) deshacer las manías del escriba; (4) misma planta en herbario y farmacia; (5) forma de las recetas frente a
  libros conocidos; (6) nomenclátor; (7) transcripción de Takahashi; (8) imágenes de los glifos.
- Usuario: "Me fiaría más de la 3 que del resto. De momento plantéate la 3" → E73: reglas validadas, texto limpio y octava cola.
- Propuesta tras E73: buscar agrupación y clave a la vez sobre el texto limpio. Usuario: "Primero dame el estado y anótalo como idea pero
  por ahora no la programes" → anotada en BITACORA (Pendiente / ideas). Sin código ni cola.
- Estado 20:37: `transp` 9008/9504, `pum` 15620 sin empezar, E55 138/156, E67 301/390; sin señal. Revisados 6 hallazgos automáticos sin
  veredicto (9155, 97492, 97840, 98548, 99336, 99910): descartados. **Corrección**: el "Hallazgos vigentes: 0" del 13-12 no era exacto;
  los cuatro primeros ya estaban activos y sin revisar.
- Usuario: "Para y mañana seguimos" (22:43). Parada limpia: `transp` TERMINADA (9504; 0 hallazgos sin veredicto, los que saltaron, descartados);
  `pum` 608 hechos, 32 a medias con checkpoint GPU y CPU, 14980 pendientes; E55 150/156 (mejor +0,048), E67 324/390. El +0,216 de
  fin_palabra/todo/fwd/oc (E67) es degenerado ("cccccc…"), no señal. Texto limpio (8.ª cola) sin empezar, salvo las 7 pruebas. CPU a
  82-85 °C entre 22:06 y 22:08 (aviso del vigía, sin emergencia). Al reanudar: vigía, cola.sh GPU y CPU (`transp pum`), autosave,
  colas 3.ª-6.ª, 8.ª y después 7.ª.

## 2026-12-20 · Cifrados de 1400-1450
- Usuario: "Adelante y sigue pensando opciones… infórmate en internet sobre cosas de la época". Reanudado todo a las 11:15.
- Usuario: "Cuéntame más sobre los cifrados de 1400-1450, cómo podemos analizarlos por ese lado y dime el estado actual" → E74 (regla florentina
  descartada) y lista de ataques con cifrados de época en BITACORA (Pendiente / ideas), sin programar. E55 terminada (156/156, sin señal); 8.ª cola en
  marcha. Hallazgo automático 17947 (pum) revisado y descartado.
- Usuario: "Procede con las pruebas del cifrado florentino" → el ataque completo no se hizo (un filtro automático cortó la respuesta); queda E74 y
  la variante con nulos como hueco abierto.
- Usuario: "Adelante prueba homófonos" y después "¿No lo habíamos hecho ya?" → tenía razón: E75 comprueba que E56 encuentra 12 de 12 claves de
  época. No se lanza campaña.
- Usuario: "mete el tritemio, tritemio ave María y bacon a la cola" → E76-E78.
- Usuario: "Revisa que estén bien implementados todos los algoritmos" y "quiero que seas muy muy cuidadoso… siempre los revises bien antes de lanzarlos" →
  E79: fallo grave en el motor. `pum` parada (14:22) hasta validar la corrección; los 32 trabajos a medias se repetirán.
- Usuario: página con las 30 palabras más frecuentes y las repetidas seguidas → `results/palabras_repetidas.html`.
- Usuario: "Las repeticiones en vez de conjuros podría ser un verbo repetitivo (machacar machacar) o un plural (flor flor = flores)" → E80.
- Usuario: "Adelante" → E81. "Prueba a ver si [daiin] como conjunción tendría sentido en base a lo que sabemos" → E82.
- Usuario (2026-12-20): ¿las repeticiones serían "amen amen" de un libro de salmos? Comparar estructuras; también cantigas y otros cantos → E85.
- Usuario: combinaciones de 2, 3 y 4 palabras repetidas, en una página → E86, `results/combinaciones_repetidas.html`.
- Usuario: después de las colas, centrarse en **equivalencias por fragmentos** (una frase identificada ayudaría a deducir el resto) → anotado como siguiente línea en BITACORA, "Pendiente".
- Usuario: como Turing con las frases fijas de los alemanes, ¿había fórmulas de arranque en lenguas romances y encajan con nuestros comienzos? → E87. Fechas "X del mes del año… de nuestro señor", dedicatorias, en TODOS los comienzos → E88.
- Usuario: apuntar para la cola, si lo anterior falla o mientras se computa: buscar en todas las fuentes posibles frases de la época en todas las lenguas de referencia → BITACORA, "equivalencias por fragmentos", punto 5.
- Usuario: guardar los HTML en el proyecto (ya están en `results/`) y hacer los experimentos con y sin la mayúscula inicial → decisión 16 en CLAUDE.md.
- Usuario: "Descansamos por hoy. Mira a ver si hay algo digno de mención" → hallazgos #21239 y #22411 revisados y descartados; huella E85 sin señal (los dos p = 0,03 son artefacto). Todo parado ~22:00 con checkpoint.

### 2026-12-22 · Parada
- Usuario: "Paramos". Parada ordenada: cadenas, solvers (pareja tri,apr; bolsa_lim; stegano), SIGINT a las dos búsquedas `pum` (checkpoints 11:17), autosave y vigía.
  `pum` 6.720/15.620. E84 terminado sin señal. E85 sin letra alta (`SIN_ALTA=1 salmos.py`) se cortó a mitad (iba por la sección A, igual que con ella): relanzarlo al reanudar.

### 2026-12-22 · Reanudado; ideas de un monje del s. XV
- Usuario: "Continua" → todo relanzado (pum desde checkpoint; E85 sin letra alta otra vez desde cero). "Una vez arranques, sigue pensando en ideas que
  pudiera usar un monje o alguien culto del siglo XV para ocultar información en el códice." → 6 ideas nuevas en BITACORA (Pendiente): macarrónico,
  lengua de juego/jerga, combinatoria de Llull, vocabulario inventado con sufijos por tema, notarikon, clave corrida con un rezo.
- Usuario: "Adelante" (comprobaciones baratas 2, 4 y 5) → E89: lengua de juego no encaja (entropía, largo de palabra, sin repeticiones); notarikon descartado;
  sufijo por tema sin señal (control positivo al 10 % lo detecta). Pendientes de esta lista: macarrónico (1), Llull (3), clave corrida (6).
- Usuario: "Adelante. Prepara todo el trabajo que sea posible antes de lanzarlo. Y revisa por favor que la implementación sea perfecta. Que no tengamos
  problemas como la otra vez." → E90 (macarrónico): modelos mixtos con separación estricta de reservas, recuento independiente, controles positivos con
  varias semillas y largo real; el control mostró que el hueco era de DETECCIÓN, no de recuperación → re-puntuación de las 1.339 claves guardadas con una
  medida calibrada (ganancia de la segunda lengua): sin señal; los casos altos caen ante sus controles re-resueltos. Campaña mixta preparada y no lanzada.
  Biblioteca de fragmentos iniciada (`config/fragmentos.yaml`).

### 2026-12-22 · Noche: estado y casos de la Steganographia
- Usuario: "Estado?" → pum 10.432/15.620, Steganographia 335/416 con dos casos sobre +0,15 (fr y gl_pt_xv, sección A; textos de bucles).
  Propuesta: repetirlos con 3 semillas de control al acabar esa cola. Usuario: "Me parece bien. Apunta para repetirlo" → anotado en BITACORA (Pendiente).
- Usuario: "Tengo una duda… si se descubriera el método tendríamos las palabras no?" / "Pero ningún método hasta ahora ha sacado una hoja entera" → sí: ningún
  desciframiento publicado se sostiene; con un libro de códigos el texto ya son las palabras pero sin diccionario. "Estamos buscando ataques con frases
  conocidas…?" → E70, E85, E88; falta tolerar abreviaturas. Usuario: "abreviaría algo, no todo… es muy largo como para abreviar en toooodo" (CoMMA lo
  confirma: 30-34 % de palabras latinas, 9 % francesas). "Me parece bien. Hazlo" → E91 preparado y revisado; cola `cola_fragmentos.sh` sin lanzar.

### 2026-12-23 · Parada
- Usuario: "Paramos por hoy". Parada ordenada (00:21): cadenas, solvers (frase glyph_i/tri, bolsa, stegano), SIGINT a las dos búsquedas `pum`
  (checkpoint GPU; los 16 de CPU vuelven a 'pending'), autosave y vigía; refind/export/auditoría. `pum` 11.744/15.620. Steganographia 378/416.
- Pendiente al reanudar: (1) acabar la Steganographia y repetir con 3 semillas de control sus dos casos altos (fr y gl_pt_xv, sección A);
  (2) revisar y dar veredicto a 3 hallazgos nuevos de `pum` sin veredicto (101806 osp_xv f58v, 102520 enm f58v, 103324 osp_xv f105r): legibilidad
  absoluta 0,08-0,30 (galimatías; la diferencia sale de controles muy negativos), como los anteriores ya descartados;
  (3) preguntar si se lanza `cola_fragmentos.sh` (E91, preparada).
- Usuario: "Anota para mañana esto para el final de la cola: ¿Lanzo la campaña completa de frases (las 24 configuraciones)…?" → anotado: E91 va al final de la cola.

### 2026-12-23 · Reanudado
- Usuario: "Continuamos" → todo relanzado (08:16): pum GPU+CPU desde checkpoint, frase (glyph_i/tri), bolsa (par/glyph/tri), Steganographia, autosave, vigía.
- Hallazgos nuevos de pum 101806, 102520, 103324: DESCARTADOS (galimatías; con la misma clave en otras 7 páginas la legibilidad cae a negativa).

- 2026-12-23 (mañana): repetición de los casos altos de la Steganographia (E76) con semillas nuevas → ninguno aguanta +0,15 frente
  a los controles (un markov de fr llega a 0,951). Sin señal. E91 sigue esperando a que acabe `pum` (lanzarla a mano).

- 2026-12-23 (mediodía), idea del usuario: "Coger las palabras más largas del voynich e intentar matchearlas con algunas palabras de esa
  longitud y en las lenguas que estamos explorando y ver si escala. Asumir además que la transcripción que estamos usando puede ser
  incorrecta y algún carácter puede bailar." → anotada en BITACORA (Pendiente), sin programar. Dato: muchas de las más largas parecen
  dos palabras pegadas.

- 2026-12-23, regla nueva del usuario (decisión 17 en CLAUDE.md): "Me refiero a la transcripción de glifos. Tengamos en cuenta que podemos
  estar leyendo homlre en lugar de hombre y desecharlo. Yo no me fiaría para nada y anotaría como hipótesis en nuestras reglas a seguir que
  la transcripción puede tener errores." → todo encaje debe tolerar ≥ 1 glifo mal leído y usar las lecturas alternativas (ZL [a:b], Takahashi).

- 2026-12-23 23:10: `pum` acabó a las 17:23 (15.620 hechos) y la campaña de frases E91 estaba "para lanzar a mano": nadie la lanzó y la máquina
  estuvo ~6 h parada. Usuario: "Ya seguimos mañana. Pero por favor, la siguiente sé proactivo. No estés pendiente de mí que hemos perdido 6
  horas a lo tonto". → Regla: toda cola aprobada para "después de X" lleva un programador automático. La E91 se arrancó 7 s y se paró (no
  escribió nada). Parada nocturna: vigía y autosave parados; 4 hallazgos nuevos de pum descartados (104962, 105292, 105230, 106848: caen en
  otras páginas); 105464 (pum, dec:120, f58v) queda pendiente: `vms verify` falla ("index 177 is out of bounds") — revisar mañana.
  Mañana, al reanudar: lanzar E91 (cola_fragmentos.sh) lo primero y dejar encadenado lo siguiente.

- 2026-12-24: "Continuamos" → E91 lanzada la primera; 105464 descartado. Medidos los trabajos del fallo KL2 (6.755 con controles, ~140 h);
  el usuario aprueba ("Me parece bien. Dale"): copia de la DB, resultados viejos a `results_kl2_viejo`, 6.598 trabajos reencolados (sin
  comun_nuevas, aparcada) y colas GPU+CPU lanzadas de la más corta a la más larga.

- 2026-12-24: E92 (ZL vs Takahashi: 1,86 % de glifos distintos, 14 % de palabras; a↔o, r↔s, e↔c/h, k↔t) y control con ruido preparado y
  programado tras E91. Usuario: "Asegúrate que si la CPU o la gpu se quedan sin trabajo ir lanzando siguientes" → `scripts/relevo.sh` +
  `config/relevo.txt` (lista de aprobados). Visto de paso: el trabajador CPU estaba en pausa térmica (82 °C con E91 + GPU; reanuda a 72 °C).

- 2026-12-24: el usuario aprueba las tres propuestas ("Sí perfecto"): recuento tolerante (E93, hecho: no rescata nada, máximo 0,45 del salto de un texto
  real), E84 sin letra alta (E84b) y alfabeto ampliado (E94), estas dos en el relevo tras el KL2. Relevo: la GPU debe verse libre dos vueltas seguidas
  (avisó en falso a las 11:00, en el hueco de commit entre multi_fr y pum).
  Pregunta: si llegáramos a una solución, ¿cómo comunicarla sin que le quiten el mérito (Lisa Fagin Davis, Yale, Xataka, arXiv)? Respuesta: primero un
  depósito público con fecha (Zenodo, DOI gratis e inmediato; arXiv es gratis pero pide aval la primera vez), con método, clave y código reproducible;
  nada en privado antes; después expertos (Fagin Davis, Beinecke, René Zandbergen, foro voynich.ninja) y revista (Cryptologia); prensa lo último.
  Ojo: el repositorio de GitHub es PÚBLICO y el autoguardado sube cada hallazgo al momento.


- 2026-12-24: el usuario prefiere mantener el repositorio PÚBLICO como prueba de prioridad. Aclarado: las fechas de los commits las pone el
  ordenador local (falsificables); GitHub registra los push, pero lo sólido es un archivo externo. Aprobado: petición a Software Heritage
  ("Save code now", gratis, permanente), n.º 2799658, 2026-12-24 10:48 UTC. Repetirla de vez en cuando (p. ej. al acabar cada campaña grande);
  Zenodo (DOI) el día que haya un resultado que aguante la verificación, antes de escribir a nadie.

- 2026-12-24: E95 preparado y revisado (control positivo 20/20 con la clave correcta). Usuario: "Me parece bien. Prioriza siempre los algoritmos
  cortos sobre los largos." → relevo: los trabajos finitos aprobados corren de uno en uno por encima de las cadenas largas (KL2), del más corto al
  más largo; E95 arranca solo al acabar el control con ruido, después E84b (~3 h) y E94 (~13 h); el recuento tolerante espera al KL2.

- 2026-12-24 17:10: E95 casi acabado: sección B con margen real − pseudo de +14 (it, gmh), sospechoso de artefacto. Propuesto un control negativo
  (texto sintético que imita B, Markov de orden 1-3, sin significado). Usuario: "Me parece bien" → E95b en el relevo, delante de E84b.

- 2026-12-24 19:15: E95b → el margen de E95 es un artefacto; sin señal ni hallazgo vigente. Usuario: "Anota pensar si esas terminaciones podrían
  tener un sentido morfológico-sintáctico. Funcionar como verbos. O plurales… compararlo con las terminaciones más comunes de los lenguajes que
  tenemos." → anotado en BITACORA (pendientes, sin aprobar). "Acabamos por hoy, páralo todo después de anotar. Mañana más." → parada completa
  (relevo, E84b a medias, cadenas KL2, búsquedas con checkpoint, autosave y vigía). Al reanudar: vigía, autosave, las dos cadenas KL2 y el relevo
  el último (relanzará E84b, que retoma por results/bisagra_sm.jsonl).

- 2026-12-25: "Continuamos" → todo reanudado (vigía, autosave, cadenas KL2, relevo). Propuesto E96 (terminaciones como gramática: paradigmas, concordancia,
  emparejar con las lenguas). Usuario: "Adelante prepáralo" → preparado, revisado (emparejar no supera su control; léxico ciego con 40 homófonos) y lanzado.
  E84b terminado: sin señal, como E84.

- 2026-12-25: usuario: dos ideas "aunque no podemos atacarlas sin imagen": (1) un prisma/lente que convierta los glifos en letras latinas; (2) una
  plantilla (rejilla) sobre el texto, quizá sobre varias líneas, con la letra alta como apoyo. "Anota estas ideas y dale una vuelta a cómo podríamos
  abordarlas" → anotadas en BITACORA (pendientes), cada una con una vía SIN imagen y otra CON imagen.

- 2026-12-25: E96 completo (concordancia de terminaciones con tamaño de lengua en B). Usuario: "Me parece bien. Prepara eso [E96b] y anota a la lista ver
  cómo podemos hacer lo que te comenté antes de las imágenes. Piensa más tareas y añádelas para hacerlas cuando tengamos hueco." → E96b preparado y lanzado;
  tarea de imágenes (catálogo Yale 2002046, licencia por confirmar, pedir permiso antes de descargar) y tareas T1-T8 en BITACORA.

- 2026-12-25: usuario: "¿Cómo lo escribes [con aparato óptico o plantilla] para no liarte? Quizás lo hicieron primero en otra parte y lo copiaron y eso explica que
  no haya correcciones. Igual desplazando la lupa varios glifos daban una letra o un espacio se movía de sitio." → respuesta: borrador + copia en limpio es la
  práctica normal; el aparato solo actúa al cifrar y su regla queda congelada; se traduce en cifrado verboso con espacios falsos y agrupación por posición
  (lo que más queda por probar). Anotada T9 (efecto de fase de una ventana fija).

- 2026-12-25: usuario: "Prepáralo para que no se quede la gpu sin nada por favor" (lenguas de Flandes). → E97: corpus de neerlandés del s. XV, bajo alemán
  medio (con recetarios médicos) y picardo desde archive.org (DBNL prohíbe bots: no usado), limpiados y revisados; controles positivos OK salvo `multi`
  (que tampoco funciona en dum/fr/gmh: solo latín; anotado que ahí no descarta); el control destapó un corpus contaminado con alto alemán (corregido).
  13 campañas `<c>_flandes` (17.436 trabajos, ~570 h) en el relevo: la GPU entra sola al acabar el KL2.

- 2026-12-25: usuario: "Sí por favor" (preparar T9, la lupa que se desplaza). → E98: `lupa.py`, controles positivos muy potentes (z 28-119, también con
  errores de transcripción y códigos con aspecto de Voynich); Voynich sin efecto de fase (z ≤ 3,5, como su Markov). Descartada una ventana fija de 2-4
  glifos que arranque en cada línea; no cubre unidades de largo variable ni ventana de corrido.

- 2026-12-25: usuario: "Seguimos sin nada tangible no?" → sí, sin nada legible; E94 completo sin señal. Se le propone lo único con datos nuevos: las imágenes.
- 2026-12-25: usuario: "Descarga me parece bien. Pero descarga unas que tengan texto sobre todo más que dibujo." → 7 páginas de casi solo texto de Wikimedia
  Commons (dominio público; Yale prohíbe a programas el manifiesto IIIF): f58r, f58v, f104v, f105r, f106v, f111r, f112v. Resolución baja (~1536 px de alto).
- 2026-12-25: usuario: "Esa resolución no es bastante mala?" → sí para la forma de los trazos. Encontrada en archive.org una copia de las fotos Beinecke de
  2014 a ~2650×3750 px (2,4×): 9 páginas de texto bajadas (f58r, f58v, f104v, f105r, f106r, f106v, f107r, f111r, f112v).
- 2026-12-25: usuario: "Perfecto. Adelante" (separar líneas y glifos y emparejar con ZL) → E99: líneas y palabras de las 9 fotos emparejadas con ZL
  (3.934 palabras, 98 %; control de alineación desplazada 0,62 frente a 0,09). Glifos dentro de la palabra: siguiente paso.
- 2026-12-25: usuario: "Sigue" (glifos dentro de la palabra) → E100: 13.181 glifos colocados; clasificador por forma 53,5 % (cortes a partes iguales 39,6 %,
  azar 13,6 %). Aún no basta para medir errores de transcripción; propuesto validarlo con las lecturas dudosas de ZL y las discrepancias con IT2a.
- 2026-12-25: usuario: "Qué cosas podríamos probar con la imagen…? frecuencias o colores" → propuestas: variantes ocultas de glifo, ritmo de pluma (mojadas
  en fronteras de unidad del cifrado), final de línea, correcciones por color, sesiones de tinta, Fourier. Usuario: "Anota todas y vete procediendo conforme
  vaya habiendo huecos" → tareas I0-I6 en BITACORA; orden: I0 (validación), I1, I2, I3, I4, I5, I6.
- 2026-12-25 (tareas de imagen, sin pedir más): E101 (I0) el clasificador ve la duda ZL/IT2a (p = 0,04); E102 (I1) variantes ocultas no concluyente (el
  control positivo falla: la herramienta no separa glifos conocidos); E103 (I3) final de línea preliminar, la idea no discrimina copia/cifrado.
- 2026-12-25: usuario: "Claro descarga" (manuscrito de control para I2) → Lewis E 246 (Filadelfia, latín, dominio público), 4 páginas. E104: la oscuridad de la
  tinta del Voynich sube de golpe y baja poco a poco (6 de 9 páginas, como recargas); el control sale al revés: pendiente de revisar a ojo.
- 2026-12-25 22:45: usuario: "Paramos todo. Toca dormir" → parada nocturna: relevo (4628) primero, cadenas flandes GPU/CPU (98816, 98980), SIGINT a las dos
  búsquedas de `posicional_flandes` (checkpoints batch.npz y batch_cpu.npz de 22:45; 32 'running' se retoman), autosave y vigía; refind/export/auditoría
  (6 resultados con NaN ya conocidos). Flandes: hechas cribs_anagram, aprendido, anillos_espacio, explore, anagram, cribs, multi; posicional 160/288.
  AL REANUDAR: vigía, autosave, las dos cadenas `cola.sh` de flandes (línea de config/relevo.txt; la GPU con `scripts/cola.sh …`, la CPU con
  `WORKER=cpu THREADS=22 scripts/cola.sh …`) y el relevo el ÚLTIMO.
- 2026-12-26 13:26: usuario: "Seguimos!" → reanudado tras reinicio del equipo (GPU legible): vigía, autosave, cadenas flandes GPU (retoma su lote) y CPU, relevo el último. Sigo con I2 (control).
- 2026-12-26: usuario: "No. Mejor centremos el tiro en descifrarlo. Sigue dándole vueltas con ideas que puedan funcionar" → no se bajan las 213 fotos; I5 (tandas de tinta) e I7 (calcos/manchas, nueva) APARCADAS. Idea elegida: NOMENCLÁTOR (palabras-código + deletreo homofónico), nunca probado.
- 2026-12-26: E105 nomenclátor: control positivo y realista OK (letras 100 %); campaña en el relevo (T60/glyph_i primero, ~11 h).
- 2026-12-26: usuario pide ideas de imagen para descifrar (marcas, colores…) → I8-I12 anotadas; "Anota todas y empieza con esas sí": I8 (unidades del escriba) e I9 (claves dibujadas; descargar f57v, f49v, f66r, f1r, f116v).
- 2026-12-26: usuario pregunta si los huecos de pluma (E106) significan que leemos mal los glifos → no: es mecánico (forma de la letra); solo apoya `qo` = un signo, ya probado (`verbose`).
- 2026-12-26: usuario: "investigar absolutamente todo lo que puedas sobre una hoja para ver si a alguien se le ha escapado algo a simple vista" → hoja 58 (E108):
  lo nuevo es que en el párrafo 3 de f58r el primer glifo de cada línea sobresale del margen (alineado por el 2.º; p = 0,001); estrellas en dos familias;
  f58r es la página con más palabras exclusivas del manuscrito.
- 2026-12-26: usuario: "Sí. Y por favor señálame lo de que está fuera de la columna porque soy incapaz de verlo… Profundiza" → imagen señalada; al medir sobre la tinta
  real el efecto se reduce a las 3 líneas que empiezan por `s` (2-3 mm, forma de la letra): E108 corregido. E109: iniciales no raras, no índice de clave, no rima, no glifo despegado.
- 2026-12-26: usuario: "¿No hay nada más interesante en esas páginas? Trazos, borrados, formas de escribir, dibujos…" → E110: revisión visual completa de la hoja 58; sin borrados, una sola tinta (salvo el "58"), dos motitas rojas de pintura, motas de suciedad; estrellas = tipo recetas. Nada que ayude a descifrar.
- 2026-12-26: usuario: "¿Y si sacamos una frase de las que empiezan por s… establecer si cada palabra es verbo, nombre u otra cosa?" → E111: clases inducidas por vecinos; hay orden pero de tipo "lo parecido va junto", no alternancia de categorías como en latín/italiano: no se pueden asignar papeles gramaticales.
- 2026-12-26: usuario: "¿Qué unidades propones entonces para cada palabra?" → propuesta: SÍLABA POR PARTES (principio → ataque, centro → vocal, final → coda; variantes unidas). Usuario: "Anótalo para mañana y corta por hoy" → anotado en BITACORA (Pendiente, arriba del todo).
- 2026-12-26 21:48: parada nocturna: relevo (5651) primero, cola_nomen (23336) y su python (32800; reanudable en results/nomen.jsonl, iba por verbose/T60/A),
  cadenas flandes GPU/CPU (4099, 4170), SIGINT a las búsquedas (GPU `pum_flandes`, checkpoint batch.npz 21:48, 16 'running' se retoman; CPU `brutal_flandes`
  sin lote a medias), autosave y vigía; refind (34 hallazgos recalculados) / export / auditoría.
  AL REANUDAR: vigía, autosave, las dos cadenas `cola.sh` de flandes (línea de config/relevo.txt; GPU `scripts/cola.sh …`, CPU `WORKER=cpu THREADS=22 scripts/cola.sh …`)
  y el relevo el ÚLTIMO (relanzará cola_nomen solo). Mañana: sílaba por partes (control positivo primero).
- 2026-12-27 10:41: usuario: "Continuamos" → reanudado (vigía, autosave, cadenas flandes, relevo el último; el relevo relanzó el nomenclátor). E112 sílaba por partes: encaje, solver y controles positivos (97-99,7 %; gmh 86 %).
- 2026-12-27: usuario: "No. Espera que pase nomenclator y lanzamos luego esto. ¿Qué queda por lanzar y estado?" → E112 al relevo con requisito state/nomen.ok (scripts/cola_silaba.sh: con letra alta, sin letra alta, sin cabeza).
- 2026-12-27: usuario: "Recupera todas las campañas que se puedan ejecutar y no hayamos lanzado sobre la gpu sí" → E113: desaparcadas alberti, comun, posicional_progresivo(_nuevas) + gemelas de Flandes; al relevo detrás de Flandes (~130 h GPU). anillos_brutal (solo CPU) sigue aparcada.
- 2026-12-27: usuario: "¿No es raro que no hayamos encontrado una sola palabra más allá de 2-3 letras, aunque no significaran nada?" → E114: los descifrados tienen ~1 palabra de 6+ letras por 1000 (igual que sus controles) frente a 8-15 de un galimatías de 4-gramas y 14-28 del texto real; criterio "palabras largas" añadido a E112.
- 2026-12-27 21:36: el equipo se SUSPENDIÓ sin querer (21:33-21:35). Usuario: "Para todo ordenadamente y mira que nada se haya perdido" → parada: relevo (4553), cola_nomen (8087) y su python
  (8118; results/nomen.jsonl íntegro, 138 líneas válidas), cadenas flandes (4098, 4218), SIGINT a las búsquedas. La CPU (`pum_flandes`) guardó checkpoint (batch_cpu.npz 21:36, lote 148361-148376).
  La GPU (`transp_flandes`) quedó COLGADA en CUDA tras reanudar (0 % de GPU, 100 % de un hilo, no atendía SIGINT): SIGKILL; su checkpoint batch.npz de 21:33:58 (lote 144345-144360,
  justo antes de suspender) está intacto y coincide con los 16 'running' de la DB → se pierde como mucho ~1 min. Copias en state/backups/suspension_20261227/ (checkpoints + DB; integrity_check ok).
  Autosave y vigía parados; refind (38) / export / auditoría (sin cambios: los 6 NaN son antiguos). LECCIÓN: tras una suspensión, CUDA no sobrevive: parar y relanzar la búsqueda GPU.
  AL REANUDAR: igual que el 26 (vigía, autosave, las dos cadenas flandes, relevo el último).
  Tras la suspensión CUDA queda ROTO (cupy: `cudaErrorUnknown` en getDeviceCount; nvidia-smi sí funciona): hay que recargar `nvidia_uvm`
  (`sudo rmmod nvidia_uvm && sudo modprobe nvidia_uvm`) o reiniciar antes de relanzar la GPU.
- 2026-12-28 10:47: usuario: "Continuamos" (tras reiniciar el equipo por la suspensión) → CUDA de nuevo OK; reanudado (vigía, autosave, cadenas flandes, relevo el último). Los dos lotes a medias se retomaron de su checkpoint.
- 2026-12-28: usuario: "¿Qué idioma hablaban los judíos de la época? ¿Había transcripción a alfabeto latino? ¿Quién tenía dibujos de desnudos?" → respuesta: hebreo (escrito) + lengua local
  (castellano, yidis, judeoitaliano…), que escribían EN LETRAS HEBREAS (no al revés); desnudos: De balneis Puteolanis, Biblia de Wenceslao (Praga), Bellifortis, Tacuinum… Propuesta: checo antiguo y hebreo.
  Usuario: "Judíos con desnudos me pega poco la verdad, ¿a ti?" → de acuerdo; checo primero, hebreo después como prueba barata. Usuario: "Mira el checo antiguo" → E115.
- 2026-12-28: usuario: "¿Más ideas de a quién le pega dibujar desnudos en manuscritos entre 1450-1550?" → hijos de los planetas (Venus: baños) en los libros domésticos del sur
  de Alemania y el De Sphaera de Módena; alquimia (Aurora consurgens, Constanza, Splendor solis); librillos de baños; obstetricia; anatomistas. Ojo: el C14 da 1404-1438.
  Propuesta: alemán del sur del s. XV y véneto/lombardo. Usuario: "Adelante añade esos también a la búsqueda con el checo" → E116 (`fnhd`, `vec`, gemelas `<c>_sur`, misma cadena que el checo).
- 2026-12-28: usuario: "¿Euskera encajaría mal verdad? ¿Las nórdicas usaban el latín? ¿Suecia o Noruega?" → euskera: casi nada escrito antes de 1545, baja prioridad;
  sueco antiguo (Vadstena, libros médicos) y danés antiguo (herbario de Harpestræng) plausibles pero más débiles que checo/alemán del sur. Usuario: "De momento apúntalo
  junto con el euskera a cosas pendientes" → BITACORA, Pendiente (arriba).
- 2026-12-28: usuario: "¿Crees que el cifrado se hacía para ir leyendo sobre la marcha o para que alguien descifrara con cuidado?" → de corrido: sin tachones, ~5 manos
  (Davis 2020), 240 páginas; encaja con un sistema local y aprendible (verboso, sílabas, abreviaturas). Usuario: "Pero si está preparado para leerse fácil, ¿no es
  contraproducente que no hayamos encontrado nada?" → no: lo que se rompe con estadística es la correspondencia exacta; un sistema CON PÉRDIDA (varias letras por
  glifo, T9) se lee fácil y no se rompe así. Usuario: "Prepáralo y mételo consecuentemente a la cola" → E117 (cifra agrupada; control latín 100 % de grupos, 80-96 % de letras leídas).
- 2026-12-28: usuario: "¿Qué tipos de cifrado que no hayamos explotado encajarían en que se pudiera leer a simple vista? ¿Podrían las marcas de arranque de tinta
  ayudarnos?" → casi todo lo legible de corrido está probado POR SEPARADO; lo que falta es APILAR capas (agrupada + verbosa/abreviada, con nuestra tokenización
  equivocada). Tinta: las recargas (E104) pueden decir DÓNDE se paraba el escriba (fin de palabra del texto claro si cifraba sobre la marcha). Usuario: "Prepáralo
  todo y ponlo a la cola para cuando acabe lo actual" → E118 (recargas × palabras; relevo `cpu|recargas` tras el nomenclátor; primer resultado: indicio débil tras
  palabras en -y, p 0,03 con letra alta / 0,12 sin ella; las recargas caen entre palabras, no dentro) y E119 (cifra apilada; relevo `cpu|apilada` tras E117;
  control: agrupada aguanta 10-20 % de troceo equivocado, 91 % de letras; la_abr 86 %). Para confirmar E118 harían falta ~40-60 páginas más (pedir permiso).
- 2026-12-28: usuario: "Sí adelante dale caña a todo" → 45 páginas más (archive.org, 249 MB) y E118b con 56 páginas: el efecto tras -y y el de las palabras cortas eran
  ruido de medida; con la prueba sin contaminación (con potencia comprobada) no queda nada. El escriba moja ENTRE palabras pero no elige detrás de cuál. E118/E119 siguen en el relevo.
- 2026-12-28 21:20: usuario: "Para y dime resultados de hoy" → parada: relevo (4523), cola_nomen (7324) y su python (7370; results/nomen.jsonl íntegro, 198 líneas válidas),
  cadena checo GPU (29491) y SIGINT a su búsqueda (`slots_sur`, checkpoint batch.npz 21:20:43, 16 'running' se retoman), autosave (4245) y vigía (4244); refind (38) / export /
  auditoría (sin problemas nuevos). La cadena CPU del checo no estaba en marcha (la CPU la ocupaban el nomenclátor y los análisis). AL REANUDAR: vigía, autosave, cadena
  `checo_gpu` (línea de config/relevo.txt: `scripts/cola.sh …`) y el relevo el ÚLTIMO (relanzará el nomenclátor y, si la CPU está libre, `checo_cpu`).
- 2026-12-29 10:37: usuario: "Seguimos" → reanudado (CUDA OK tras reiniciar): vigía, autosave, cadena `checo_gpu`, relevo el último; el relevo relanzó el nomenclátor y `checo_cpu` (10:43).
- 2026-12-29: usuario: "¿Cómo vas a combinar los diferentes cifrados fáciles para ver si sale algo?" → tabla: trucos del lado del texto (abreviar, sin vocales, agrupar
  letras = lenguas derivadas) × trucos del lado de los glifos (unidad, variantes fundidas, letra alta, dirección), mismo motor; control positivo por casilla, palabras
  largas como criterio y VALIDACIÓN CRUZADA nueva. Usuario: "Muy bien adelante" → E120 al relevo detrás de E119 (~20 h; 20 s por configuración); la validación
  cruzada también para E117 y E119.
- 2026-12-29: usuario: "¿Y si un carácter indicara que se tome la siguiente letra o las dos siguientes o la anterior y la siguiente…? ¿O un carácter de inicio y otro de
  fin? ¿Encaja con la cantidad de caracteres repetidos? Apunta la idea e implementa algo que busque en ese sentido" → E121 (cifra de selector). Criba sin clave con
  control positivo: las marcas sencillas NO encajan (lo que toman marcas seguidas está desligado: 0,02 bits frente a 0,18-0,62 de una lengua escondida); corchetes, dos
  marcas y verbosas pasan y van al ataque con clave (control 99-100 %), en el relevo: tanda 1 delante de E120, el resto detrás. Usuario: "Aunque alguna palabra hubiéramos
  cazado, ¿aún sin saber eso?" → no: si fuera así, ningún ataque anterior habría leído nada (el relleno se leía como letras; E60 solo quitaba tipos de glifo enteros).
- 2026-12-29: usuario: "¿X e Y podrían aparecer en casi todas las palabras para coger solo trocitos de cada palabra? ¿Encaja estadísticamente?" → como fragmentos de un
  texto seguido NO (ligazón 0,00-0,09 frente a 0,21-0,55 con una lengua escondida); pero si cada trocito fuera una palabra entera, la prueba no vale (entre palabras la
  ligazón es ~0 también en las lenguas) → corregida la criba (corchetes solo con la prueba de entropía) y los trocitos de cada palabra van los primeros al ataque con
  clave, también con lenguas sin vocales. Usuario: "si tuviera muchísimo texto lo encontraríamos con los otros cifrados" → probablemente solo si el relleno fuera poco (cifra sin medir); con trocitos de cada palabra el relleno es ~60-65 % y no.
- 2026-12-29 17:30: usuario: "Informe de situación" → todo en marcha, sin novedades (nomenclátor 266/288, checo+sur 27 %, 42 hallazgos todos descartados, CPU 76 °C).
  Pregunta pendiente (¿glifos raros como inicio/fin y cifra agrupada o abreviada dentro de los corchetes?). Usuario: "Sí añádelo" → E121 ampliado: criba `--raros`,
  `selector.py --raros solo` y `--grupos auto`; control positivo de la agrupada dentro de corchetes 97-100 % de grupos y 16-20 palabras largas/1000 (markov 1-2);
  con un inicio raro y lo de dentro hay demasiado poco texto para una clave (~1.500 glifos). Al principio de `selector2` (~25 h).
- 2026-12-29 20:00: usuario: "Cómo vamos" → nomenclátor terminado sin señal (mejor 0,114 < 0,15, galimatías); recargas repetidas (sin cambios); sílaba por partes arrancada;
  2 hallazgos nuevos de anillos_checo (#155928 f105r, #156378 f111r) descartados: mismo artefacto (barajado igual en 7 páginas, bucles de sílabas). Faltaba el
  nomenclátor sin letra alta (decisión 16) → `cpu|nomen_sm` en el relevo detrás de E120.
- 2026-12-29 20:57: usuario: "Para por hoy" → parada nocturna: relevo, sílaba por partes (bash + python), cadenas `cola.sh` GPU y CPU, SIGINT a los dos `vms search`
  (checkpoints batch.npz y batch_cpu.npz a las 20:57; 16 + 16 'running' se retoman), autosave y vigía; refind (44 hallazgos, todos descartados), export y auditoría
  (sin cambios: 6 NaN antiguos). Al reanudar: CUDA → vigía → autosave → cadena `checo_gpu` (config/relevo.txt) → relevo el último (relanza sílaba y `checo_cpu`).
- 2026-12-30 10:08: usuario: "Continuamos. Después de lanzar todo sigue pensando ideas que no hayamos probado o mira cosas pendientes de implementar que estuvieran
  como idea en la bitácora" → reanudado (CUDA OK, vigía, autosave, `checo_gpu`, relevo; el relevo relanzó sílaba y `checo_cpu`). Pendientes de la bitácora:
  regla florentina CON nulos (E122, en curso; control: los nulos verdaderos salen primeros), `vms verify` con decimación arreglado (hallazgo 105464), E67 bis
  (40 configuraciones atascadas, preparado desde el 20 y nunca lanzado) al relevo. Ideas nuevas: E123 escrito por columnas y copiado por filas → descartado
  (la ligazón está en la línea); E124 CONTRACCIÓN (primera + última letra de cada palabra, la abreviatura medieval más común) → control 94-99 % en latín,
  italiano y francés; al relevo (tanda corta de 5 lenguas detrás de E67 bis, el resto detrás del selector 1).
- 2026-12-30 12:10: usuario: "Adelante haz el Llull" → E125 (`scripts/analisis/llull.py`, minutos de CPU). Controles positivos OK (tabla completa, parcial y copiada
  en orden). Voynich: rellena su tabla principio×final más que una lengua (68 % frente a 22-53 %), pero las combinaciones no salen en proporción a los márgenes
  (KL 0,5 bits frente a 0,01 de una tabla de Llull) ni las palabras seguidas cambian una casilla cada vez → descartado.
- 2026-12-30 13:00: usuario: "Sigue pensando en ideas. Igual hay algo en la imagen que no estamos viendo y da pistas" → E126, tres pruebas con lo ya descargado:
  (a) etiquetas de farmacia en el herbario: sin exceso; (b) 12 rótulos en círculo de f67r1/f67r2 = meses o signos en orden: sin señal (control con poder
  moderado); (c) estrellas de las recetas: alternan roja/clara (adorno), y las palabras de los párrafos de estrella roja difieren algo de las de los claros
  (p ≈ 0,01-0,02, clasificador AUC 0,60): indicio débil, por confirmar asignando cada línea a su estrella.
- 2026-12-30 14:30: usuario: "Adelante" (confirmar las estrellas) → E126d: anotadas a ojo las 321 estrellas de las 23 páginas de recetas (rojas y claras,
  alternan en el 95 % de los casos), cada línea asignada a su estrella. El indicio NO se confirma: 23 páginas p 0,09-0,23; las 17 de E126c con los tramos bien
  hechos p 0,12-0,21; las 6 páginas nuevas p 0,7; fuera de muestra AUC 0,53-0,56 (p 0,13-0,32). Control: la prueba ve un cambio del 20 % de las palabras
  frecuentes, no uno del 10 %.
- 2026-12-30 15:10: usuario: "Bájalo y vamos a pensar sobre él… no tengo tan claro que sean meses o signos… la parte derecha donde hay dos caras rojas y dos
  caras blancas y luego se van alternando. El texto justo debajo de las caras. ¿Se parece algo entre ellos?" → descargada la foto de f67r (archive.org,
  4 imágenes del desplegable); E127: colores R B R B R B B R R B R B; los rótulos no se parecen por color; algo por vecindad (débil); casi todos únicos.
- 2026-12-30 15:30: E127b-e (seguimiento de f67r2): rótulo de cara frente a su sector: nada. Meses/signos con los rótulos de las caras: algunas listas salían
  bien (p 0,01-0,02) pero con arranques contradictorios y latín nulo; el control justo (juegos falsos de rótulos con vecinos igual de parecidos, 20 listas)
  iguala a las caras (p ≈ 0,15) → no encajan con meses ni signos más que rótulos cualesquiera.
- 2026-12-30 17:45: "He mirado y podrían ser las fases de la luna… Qué ideas raras pero que encajen podrían tener esta duplicidad 8/12" → E128b: Isidoro da 8
  formas de la luna simétricas (bicornis, sectilis, dimidia, plena… + interlunio); ni el centro ni las caras tienen simetría en espejo (p 0,10-0,98). Ideas 8/12
  de la época anotadas para probarlas como listas en el ataque de la rueda cuando acabe la calibración.
- 2026-12-30 18:00: "Al ser caras de mujer podrían ser diosas de la antigüedad?" → E128c: las caras no permiten distinguir sexo; los 12 dioses de Manilio
  (6 diosas, 6 dioses) no casan con los colores rojo/blanco (8/12, lo que da el azar). Dioses de Manilio y Horas de Higino, a la tanda de listas.
- 2026-12-30 18:30: "Mira esas figuras. Santas… reglas de matemáticas… música… Ciudades. Prueba todo lo que se te ocurra. Si la clave encaja se tiene que ver claro"
  → E128d: 25 listas nuevas con orden fijo (santos y santas del canon, letanía, tonos, algorismo, piedras, profetas, casas, dioses…), 1296 parejas en cadena tras la
  calibración. E128e: el control de "leer el resto de la página con la clave" falla incluso con la lista verdadera: con 20 palabras no se vería claro.
- 2026-12-30 19:00: "Recuerda que lo que pensamos que es un glifo podrían ser dos o al revés… seamos permisivos" → E128f (alineamiento permisivo + control con
  ligaduras y glifos partidos; decisión 17 ampliada). "Vale, si acabas sin acierto quiero que sigas explorando posibilidades." "Hermes Trimegisto… alquimistas…
  oro plata"; "Incluso viento fuego aire" → E128g: alquimia, elementos, metales y listas de 7 con hueco, en cadena.
- 2026-12-30 19:30: "aunque no encaje porque son 15 prueba subconjuntos. También prueba en otros idiomas (checo, francés, occitano, alemán del sur…)" → E128h:
  ventanas de 12/8 de las 15 estrellas, piedras y hierbas de Hermes (Agrippa); listas en 9 lenguas emparejadas dentro de cada lengua; programa con caché.
  Control del modo permisivo: pierde potencia sin errores de segmentación; se hará como segunda pasada con penalización 3.
- 2026-12-30 21:00: "¿Alguna noticia?" → tanda amplia (santos, música, matemáticas, piedras, horas…) calibrada: sin señal (E128i). Detectado y corregido
  el cálculo de "lo esperable por azar" con p discreta (era más alto de lo que decíamos: la calibración de E128 tampoco tenía exceso).
- 2026-12-30 21:30: "Piensa también si pueden ser fases del día (amanecer atardecer noche etc) o si pueden ser grados de sabiduría (ignorante... Etc)" →
  E128j: partes del día de Censorino (17) e Isidoro (3 + 7 de la noche), grados del clero, edades, grados del alma (Agustín), escala de Llull, coros
  angélicos; en cadena delante de la alquimia. Antes: apóstoles + santas del canon (p 0,013) descartada (no se sostiene en eva, clave degenerada).
- 2026-12-30 22:00: "Si usamos primero o comienzo… en todos los idiomas para esa palabra que se repite en ambas ruedas, ¿sale algo potable?" → E128k (cuna okodar = W).
  Usuario: "lo estás probando en todas las combinaciones de cifrados…? aquí no estamos intentando adivinar el cifrado, estamos intentando adivinar si una
  palabra significa X y de ahí sacar el cifrado… revisa esto bien" → revisado: la primera versión solo cubría sustitución (las dos o de okodar = misma letra
  dejaba fuera primo/principio/origo). Ampliada a 6 familias (sustitución, verbosa, posicional, posicional+verbosa, abreviada, anagrama) × sentido × letra alta,
  con control positivo por familia.
- 2026-12-30 22:40-23:30: resultados de E128k (exceso en sustitución: inicio/inizio, llaue, la familia de "uno"; señuelos de igual frecuencia SIN exceso →
  no es sesgo de frecuencia). Usuario: "tampoco te pases de peligroso… descartando una pista… solo porque salga una palabra muchas veces" → los controles
  de sesgo calibran, no filtran; lista de PISTAS ABIERTAS en la bitácora. Usuario: "si en esas sustituciones el resto de la ruleta infiere palabras reales…
  sobre esos trozos del círculo" → E128m (`okodar_rueda.py`, estricta + laxa con comodines, porque "faltan muchas letras… puede haber algún nulo que
  todavía no conocemos"). E128l (crecer la clave al texto entero) aprobado, sin lanzar.
- 2026-12-30 23:30: "para ahora y mañana le damos" → parada nocturna. PENDIENTE al reanudar: (1) control de E128m (`okodar_rueda.py cp`, se paró con 2/12
  casos: it inicio p 0,005 y 0,37) y después la prueba real; (2) control de E128l (`okodar_crece.py cp`) y lanzarla; (3) tanda «alquimia» de la rueda
  (`TANDA=alquimia NN=50 rueda2.py`, cortada a medias, no reanudable); (4) pasada permisiva de las tandas de la rueda.

### 2026-12-31 ~15:00 · Parada de Nochevieja
- Usuario: "Paramos todo por hoy". Parado: relevo, `okodar_par` (E128o, 45 líneas hechas → `results/parciales/okodar_par_parcial_20261231.log`; sin reanudación, hay que relanzarlo entero o solo las que faltan),
  rueda real E128m (41/42 en `results/okodar_rueda.jsonl`, reanudable: `scripts/analisis/okodar_rueda.py` hace solo la que falta y escribe el .md),
  espera de las variantes de okodar (ykodar, okodor, okadar, okodas, otodar × llave/comienzo/fin; sin empezar), autosave y vigía.
- Pendiente al reanudar: vigía, autosave, la rueda (1 caso), las variantes de okodar (cuidado con la memoria: `okodar_par` ocupaba 18 GB; no a la vez), relevo el último.
  Propuesto: repetir E128q (k = n) prohibiendo que una letra tenga más de 2 glifos (sin claves que colapsan, tipo "manana").
