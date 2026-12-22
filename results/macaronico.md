# E90 · ¿Alguna clave ya encontrada es de un texto macarrónico (latín + lengua vulgar)?

Script: `scripts/analisis/macaronico_rescore.py`. Modelos mixtos: `voynich/macaronico.py` (latín + lengua vulgar a partes iguales, tramos de
1-40 palabras; reserva que ningún modelo ha visto). Se re-puntúan las claves guardadas en `results/pareja*.jsonl` (sin volver a resolver).

## Control positivo (texto mixto cifrado como E54, 24.000 palabras)

| texto | modelo del solver | semilla | acierto de la clave | legibilidad con ese modelo | con el modelo mixto |
|---|---|---|---|---|---|
| mx_gmh | gmh | 1 | 0.984 | 0.57 | **0.96** |
| mx_gmh | la | 1 | 0.969 | 0.75 | **0.96** |
| mx_gmh | gmh | 2 | 0.984 | 0.57 | **0.96** |
| mx_gmh | la | 2 | 0.972 | 0.74 | **0.97** |

## Voynich: 3399 re-puntuaciones de 1339 claves
Descartadas por no reproducirse: {'clave distinta': 39}.

Legibilidad con el modelo mixto: mediana 0.75, máxima 1.15. Cambio frente a la original: mediana +0.07, máximo +0.25.

### Las 15 que más suben

| fichero | configuración | modelo mixto | leg. original | leg. mixta | Δ control original | acuerdo | texto |
|---|---|---|---|---|---|---|---|
| pareja | esq:apr_todo/B/wordrev/la_rit | mx_fr | 0.68 | **0.93** | +0.015 | 0.44 | `estsaremntuietetenteuiuitenstetn·ernestseentenseenenstttiuiesttensteii` |
| pareja_lim | esq:apr_todo/B/rev/la_rit | mx_oc | 0.65 | **0.90** | -0.002 | 0.32 | `eiuamesttesttatasuaiiriimetiametuicedufeeiututeoetidetoesiuiseeasntace` |
| pareja_lim | esq:apr_todo/A/wordrev/la_rit | mx_oc | 0.58 | **0.83** | +0.002 | 0.30 | `uetaseeusiemuesteoseriemestoeesusteuuestestceuesuouerieostustueruuiesu` |
| pareja | esq:apr_todo/B/wordrev/la_rit | mx_oc | 0.68 | **0.92** | +0.015 | 0.44 | `estsaremntuietetenteuiuitenstetn·ernestseentenseenenstttiuiesttensteii` |
| pareja_lim | esq:apr_todo/B/rev/la_rit | mx_fr | 0.65 | **0.90** | -0.002 | 0.32 | `eiuamesttesttatasuaiiriimetiametuicedufeeiututeoetidetoesiuiseeasntace` |
| pareja_lim | esq:apr_todo/B/wordrev/la_rit | mx_fr | 0.63 | **0.87** | +0.016 | 0.52 | `escaselncdetsetentseurdtenstet·esnestseentenseenensttiiurestiensteruen` |
| pareja_lim | esq:apr_todo/B/wordrev/la_rit | mx_oc | 0.63 | **0.87** | +0.016 | 0.52 | `escaselncdetsetentseurdtenstet·esnestseentenseenensttiiurestiensteruen` |
| pareja | esq:apr_todo/B/rev/la_rit | mx_fr | 0.63 | **0.87** | -0.021 | 0.30 | `eauilesttesttitintoiiaraaletuiletuitedicieiumumeuetadetuesiuasieisntit` |
| pareja_lim | esq:apr_todo/A/wordrev/la_rit | mx_fr | 0.58 | **0.82** | +0.002 | 0.30 | `uetaseeusiemuesteoseriemestoeesusteuuestestceuesuouerieostustueruuiesu` |
| pareja | esq:apr_todo/B/rev/la_rit | mx_oc | 0.63 | **0.86** | -0.021 | 0.30 | `eauilesttesttitintoiiaraaletuiletuitedicieiumumeuetadetuesiuasieisntit` |
| pareja_lim | esq:apr_todo/B/rev/la_rit | mx_dum | 0.65 | **0.89** | -0.002 | 0.32 | `eiuamesttesttatasuaiiriimetiametuicedufeeiututeoetidetoesiuiseeasntace` |
| pareja | esq:apr_todo/A/wordrev/la_rit | mx_oc | 0.58 | **0.82** | +0.009 | 0.26 | `uetsaseausiepuasteoseriepastoeasustauuastastcauesuouerieostustuaruuies` |
| pareja | esq:apr_todo/B/rev/la_rit | mx_dum | 0.63 | **0.86** | -0.021 | 0.30 | `eauilesttesttitintoiiaraaletuiletuitedicieiumumeuetadetuesiuasieisntit` |
| pareja | esq:apr_todo/B/wordrev/la_rit | mx_dum | 0.68 | **0.90** | +0.015 | 0.44 | `estsaremntuietetenteuiuitenstetn·ernestseentenseenenstttiuiesttensteii` |
| pareja | esq:apr_todo/A/wordrev/la_rit | mx_fr | 0.58 | **0.80** | +0.009 | 0.26 | `uetsaseausiepuasteoseriepastoeasustauuastastcauesuouerieostustuaruuies` |

### Las 10 con legibilidad mixta más alta

| fichero | configuración | modelo mixto | leg. original | leg. mixta | texto |
|---|---|---|---|---|---|
| pareja_lim | esq:glyph/A/rev/dum | mx_dum | 1.10 | 1.15 | `deinteereinalleuenensealeneteindeeinereneineisereneneinsenseeneimeeiun` |
| pareja | esq:glyph/A/rev/dum | mx_dum | 1.10 | 1.14 | `deinmeereitalleteenensealenemeindeeitereneineisereneneinsenseeneideeit` |
| pareja_lim | esq:glyph/A/wordrev/dum | mx_dum | 1.08 | 1.12 | `uenedeseteallemedenetenuitnetesendeneteutenteetlesallemnteniuetentenae` |
| pareja | esq:glyph/B/rev/fr | mx_fr | 1.07 | 1.11 | `eseiledemepuesudeudenesierddecesesemettusedemetuiedetreetremetasesesed` |
| pareja_lim | esq:glyph/B/rev/fr | mx_fr | 1.06 | 1.10 | `eseiledemepuecudeudeneierddegesesemettusedemetuiedetreetremetaseseedei` |
| pareja | esq:glyph/B/rev/dum | mx_dum | 1.04 | 1.09 | `iuealedesictistdetdenemaenddeoeueuesieetuedesietaedeeneienesienuemimid` |
| pareja | esq:glyph/A/wordrev/dum | mx_dum | 1.05 | 1.09 | `uenegdeseteallemedenetenuitnetesendeneteutesteetlesallemnteniuetentena` |
| pareja | esq:glyph/A/fwd/dum | mx_dum | 1.05 | 1.09 | `cadeuenanaranallesenserewriuenersenteuereharerenalrdnallesarauiwarwart` |
| pareja_lim | esq:glyph/A/fwd/dum | mx_dum | 1.04 | 1.08 | `adeuenanaranallesenserewriuenersenteuereharerenalrdnallesarauiwarwarta` |
| pareja | esq:glyph_i/B/fwd/la_rit | mx_fr | 0.95 | 1.06 | `ctuetaeribmeaestertactuaacturaintesetuchrartua·irueraatuluaturaaturara` |
