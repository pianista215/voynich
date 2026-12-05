"""Control positivo: si el motor no recupera un cifrado conocido, no sirve para el Voynich.

Toma un fragmento del 10 % final del corpus (no usado para los techos), lo cifra con una
clave aleatoria y comprueba la recuperación en GPU. Variantes:
  mode mono/homo/homonull     sustitución (homófonos con nsym símbolos)
  mode multi                  además, las unidades multiletra de la lengua (qu, -us, -rum...)
                              se cifran con UN símbolo propio (como abreviaturas de escriba)
  strategy beam+sa            árbol con poda antes del recocido (se informa también del árbol solo)
  scorer anagram              las letras de cada palabra se reordenan al azar ANTES de cifrar;
                              se mide si cada palabra recupera su bolsa de letras
"""
from __future__ import annotations

import difflib
import time
from pathlib import Path

import numpy as np

from . import langmodel, scoring
from .ciphers import substitution

ROOT = Path(__file__).resolve().parent.parent


def _plain_units(text: str, units: list[str], use: int) -> list[str]:
    """Trocea el texto en unidades: las `use` primeras multiletra (greedy, la más larga) o letras."""
    mu = sorted(units[:use], key=len, reverse=True)
    out, i = [], 0
    while i < len(text):
        for u in mu:
            if text.startswith(u, i):
                out.append(u); i += len(u); break
        else:
            out.append(text[i]); i += 1
    return out


def positive_control(lang="la", mode="homo", nsym=30, period=1, length=2000, iters=20000,
                     blocks=8, t0=None, seed=1, verbose=True, kl_weight=None,
                     strategy="sa", scorer="quad", multi_use=12, pos="none") -> dict:
    from .gpu.engine import Batch, JobSpec, beam_search
    import yaml
    cfg = yaml.safe_load((ROOT / "config" / "search.yaml").read_text())
    lm = langmodel.load(ROOT / "data" / "lang" / lang)
    lm["words"] = scoring.load_words(lang)
    corpus_words = (ROOT / "data" / "lang" / lang / "corpus.txt").read_text().split()
    hold_words = corpus_words[int(len(corpus_words) * 0.9):]
    rng = np.random.default_rng(seed)
    hp = cfg["modes_params"][mode]
    klw = cfg["engine"]["kl_weight"] if kl_weight is None else kl_weight
    multi = mode.startswith("multi")

    pinfo = None
    if pos != "none":
        # cifrado posicional sobre palabras reales (las clases dependen de las palabras)
        from .ciphers import positional
        start = int(rng.integers(0, max(1, len(hold_words) - 800)))
        words, tot = [], 0
        for w in hold_words[start:]:
            words.append(w); tot += len(w)
            if tot >= length:
                break
        lens = [len(w) for w in words]
        plain = langmodel.to_ids("".join(words))
        truth_text = "".join(words)
        if pos == "slots":
            cls = np.concatenate([[3] if L == 1 else [0] + [1] * (L - 2) + [2] for L in lens])
            perms = [rng.permutation(langmodel.NL) for _ in range(4)]
            sym = np.array([c * langmodel.NL + perms[c][l] for c, l in zip(cls, plain)])
            uniq, inv = np.unique(sym, return_inverse=True)
            freq = np.bincount(inv)
            keep = np.argsort(-freq)[:64]                     # máx. 64 símbolos
            remap_k = -np.ones(len(uniq), dtype=int); remap_k[keep] = np.arange(len(keep))
            ok = remap_k[inv] >= 0
            ct = remap_k[inv][ok].astype(np.uint8)
            truth_text = "".join(langmodel.ALPHABET[l] for l in plain[ok])
            ntok = len(keep)
            mode = "homo"
        else:
            pcls, ncls, fixed = positional.classes(lens, pos)
            shifts = np.array(fixed) if fixed is not None else np.concatenate(
                [[0], rng.integers(0, langmodel.NL, ncls - 1)])
            adj = (plain.astype(int) - shifts[pcls]) % langmodel.NL
            nsym_eff = langmodel.NL if mode == "mono" else nsym
            ct, key_true, _ = substitution.encrypt_homophonic(adj.astype(np.uint8), nsym_eff, rng, 1)
            ntok = nsym_eff
            pinfo = {"period": ncls, "pclass": pcls, "fixed": fixed}
        hp = cfg["modes_params"][mode]
    elif scorer == "anagram":
        # palabras reales con las letras barajadas dentro de cada palabra
        start = int(rng.integers(0, max(1, len(hold_words) - 600)))
        words = [w for w in hold_words[start:start + 600]][: max(50, length // 5)]
        scr = ["".join(rng.permutation(list(w))) for w in words]
        nsym_eff = langmodel.NL if mode == "mono" else nsym
        flat = langmodel.to_ids("".join(scr))
        ct_flat, key_true, _ = substitution.encrypt_homophonic(flat, nsym_eff, rng, 1)
        ct, pos = [], 0
        for w in scr:
            ct.extend(ct_flat[pos:pos + len(w)]); pos += len(w); ct.append(substitution.WB)
        ct = np.array(ct, dtype=np.uint8)
        ntok = nsym_eff
        truth_words = words
    else:
        cont = "".join(hold_words)
        start = int(rng.integers(0, max(1, len(cont) - length)))
        text = cont[start:start + length]
        if multi:
            ustr = langmodel.unit_strings(lm)[25:]
            pu = _plain_units(text, ustr, multi_use)
            sym_of: dict[str, list[int]] = {}
            nxt = 0
            letters_needed = sorted(set(pu))
            for u in letters_needed:  # un símbolo por unidad (+ homófono extra para las letras)
                sym_of[u] = [nxt]; nxt += 1
            extra = max(0, nsym - nxt)
            freq_letters = [u for u in letters_needed if len(u) == 1]
            for k in range(min(extra, len(freq_letters))):
                sym_of[freq_letters[k]].append(nxt); nxt += 1
            ct = np.array([rng.choice(sym_of[u]) for u in pu], dtype=np.uint8)
            ntok = nxt
        else:
            plain = langmodel.to_ids(text)
            nsym_eff = langmodel.NL if mode == "mono" else nsym
            ct, key_true, _ = substitution.encrypt_homophonic(plain, nsym_eff, rng, period)
            ntok = nsym_eff
        truth_text = text
    # reordenar símbolos por frecuencia como hace el pipeline real
    nz = ct[ct != substitution.WB]
    order = np.argsort(-np.bincount(nz, minlength=ntok), kind="stable")
    remap = np.empty(256, dtype=np.uint8)
    remap[:] = substitution.WB
    remap[order] = np.arange(ntok)
    ct = remap[ct]

    spec = JobSpec(job_id=0, ct=ct, ntok=ntok, lang=lang, mode=mode, period=period, iters=iters,
                   t0=t0 if t0 is not None else hp["t0"], max_null_types=hp.get("max_null_types", 0),
                   max_null_frac=hp.get("max_null_frac", 1.0), seed=seed, kl_weight=klw,
                   scorer=scorer, multi_prob=hp.get("multi_prob", 0.0) if multi else 0.0,
                   kl2_weight=cfg["engine"].get("kl2_weight", 0.0) if scorer == "quad" else 0.0,
                   nunits=int(lm["nunits"]) if multi else 25)
    if pinfo:
        spec.period, spec.pclass, spec.fixed_shifts = pinfo["period"], pinfo["pclass"], pinfo["fixed"]
    t = time.time()
    beam_acc = None
    if strategy == "beam+sa" and scorer == "quad":
        spec.init_keys = beam_search(spec, lm, width=blocks * 128)
        bw = substitution.decrypt(ct, spec.init_keys[0], [0], 1, lm["units"])
        beam_acc = difflib.SequenceMatcher(None, substitution.ids_to_str(bw)[:800],
                                           truth_text[:800], autojunk=False).ratio()
    tb = time.time() - t
    b = Batch([spec], {lang: lm}, blocks)
    b.init_state()
    while not b.done():
        b.step(2000)
    dt = time.time() - t
    res = b.results()[0]
    if pinfo:
        shf = pinfo["fixed"] if pinfo["fixed"] is not None else res["shifts"]
        words_out = substitution.decrypt_words(ct, res["key"], shf, pinfo["period"], lm["units"],
                                               pinfo["pclass"])
    else:
        words_out = substitution.decrypt_words(ct, res["key"], res["shifts"] or [0], period, lm["units"])
    if scorer == "anagram":
        ok = sum(1 for a, w in zip(words_out, truth_words)
                 if sorted(substitution.ids_to_str(a)) == sorted(w))
        acc = ok / len(truth_words)
        ev = scoring.evaluate_anagram(words_out, lm, klw)
        shown = " ".join(substitution.ids_to_str(w) for w in words_out[:20])
        orig = " ".join(scr[:20]) + "   [original: " + " ".join(truth_words[:20]) + "]"
        true_leg = scoring.evaluate_anagram([list(langmodel.to_ids(w)) for w in scr], lm, klw)["legibility"]
    else:
        rec = np.array([l for w in words_out for l in w], dtype=np.uint8)
        rs = substitution.ids_to_str(rec)
        acc = difflib.SequenceMatcher(None, rs[:800], truth_text[:800], autojunk=False).ratio()
        k2 = spec.kl2_weight
        ev = scoring.evaluate(rec, lm, klw, k2)
        true_leg = scoring.evaluate(langmodel.to_ids(truth_text), lm, klw, k2)["legibility"]
        shown, orig = rs[:120], truth_text[:120]
    out = {"accuracy": acc, "legibility": ev["legibility"], "true_legibility": true_leg,
           "seconds": dt, "beam_seconds": tb, "beam_accuracy": beam_acc,
           "hits_best": res["hits_best"], "restarts": blocks * 128}
    if verbose:
        extra = f"  árbol solo={beam_acc*100:.1f}% ({tb:.1f}s)" if beam_acc is not None else ""
        print(f"[{lang} {mode} {scorer} {strategy} pos={pos} nsym={ntok} p={period} len={length} iters={iters}] "
              f"acierto={acc*100:.1f}%{extra}  L={ev['legibility']:.3f} (real {true_leg:.3f})  "
              f"{dt:.1f}s  convergidas={res['hits_best']}/{blocks*128}")
        print("   original  :", orig[:200])
        print("   recuperado:", shown[:200])
    return out
