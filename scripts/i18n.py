#!/usr/bin/env python3
"""Tools for the translation packs in i18n/<lang>/.

    python3 scripts/i18n.py check [lang ...]     report missing translations
    python3 scripts/i18n.py build [lang ...]     write dist/exercises.<lang>.json
    python3 scripts/i18n.py missing <lang>       print untranslated entries as JSON
    python3 scripts/i18n.py new <lang>           create a pack with English placeholders

With no language given, check and build go through every folder in i18n/.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "i18n")
FIELDS = ("force", "level", "mechanic", "equipment", "category")
LANG_NAMES = {"it": "Italiano", "es": "Español", "fr": "Français", "de": "Deutsch", "pt": "Português", "zh": "简体中文", "ja": "日本語", "ko": "한국어", "ru": "Русский", "hi": "हिन्दी", "ar": "العربية", "id": "Bahasa Indonesia", "tr": "Türkçe"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def exercises():
    return [load(p) for p in sorted(glob.glob(os.path.join(ROOT, "exercises", "*.json")))]


def languages():
    return sorted(d for d in os.listdir(I18N) if os.path.isdir(os.path.join(I18N, d)))


def pack(lang):
    base = os.path.join(I18N, lang)
    return (load(os.path.join(base, "names.json")),
            load(os.path.join(base, "sentences.json")),
            load(os.path.join(base, "labels.json")))


def wanted(data):
    """Everything a pack has to cover, taken from the English data."""
    names = {e["id"]: e["name"] for e in data}
    sentences = {}
    labels = {k: {} for k in FIELDS + ("muscles",)}
    for e in data:
        for s in e["instructions"]:
            sentences[s] = s
        for k in FIELDS:
            if e.get(k):
                labels[k][e[k]] = e[k]
        for m in e["primaryMuscles"] + e["secondaryMuscles"]:
            labels["muscles"][m] = m
    return names, sentences, labels


def missing(lang, data):
    names, sentences, labels = pack(lang)
    w_names, w_sent, w_labels = wanted(data)
    out = {
        "names": {k: v for k, v in w_names.items() if not names.get(k)},
        "sentences": {k: v for k, v in w_sent.items() if v and not sentences.get(k)},
        "labels": {},
    }
    for group, items in w_labels.items():
        left = {k: v for k, v in items.items() if not labels.get(group, {}).get(k)}
        if left:
            out["labels"][group] = left
    return out


def cmd_check(langs):
    data = exercises()
    bad = False
    for lang in langs:
        m = missing(lang, data)
        n = len(m["names"]), len(m["sentences"]), sum(len(v) for v in m["labels"].values())
        status = "ok" if not any(n) else "INCOMPLETE"
        print(f"{lang}: {status} (missing: {n[0]} names, {n[1]} sentences, {n[2]} labels)")
        bad = bad or any(n)
    return 1 if bad else 0


def translate(e, names, sentences, labels):
    out = dict(e)
    out["name"] = names.get(e["id"]) or e["name"]
    out["instructions"] = [sentences.get(s) or s for s in e["instructions"]]
    lab = {}
    for k in FIELDS:
        if e.get(k):
            lab[k] = labels.get(k, {}).get(e[k], e[k])
    for k in ("primaryMuscles", "secondaryMuscles"):
        lab[k] = [labels["muscles"].get(m, m) for m in e[k]]
    out["labels"] = lab
    return out


def cmd_build(langs):
    data = exercises()
    for lang in langs:
        names, sentences, labels = pack(lang)
        result = [translate(e, names, sentences, labels) for e in data]
        path = os.path.join(ROOT, "dist", f"exercises.{lang}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, separators=(",", ":"))
        print(f"wrote {os.path.relpath(path, ROOT)} ({len(result)} exercises)")
    # list of everything that has a built file, read by the landing page
    built = sorted(l for l in languages()
                   if os.path.exists(os.path.join(ROOT, "dist", f"exercises.{l}.json")))
    index = [{"code": "en", "name": "English", "file": "exercises.json"}]
    index += [{"code": l, "name": LANG_NAMES.get(l, l), "file": f"exercises.{l}.json"} for l in built]
    with open(os.path.join(ROOT, "dist", "languages.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


def cmd_missing(lang):
    print(json.dumps(missing(lang, exercises()), ensure_ascii=False, indent=1))
    return 0


def cmd_new(lang):
    base = os.path.join(I18N, lang)
    if os.path.exists(base):
        print(f"{base} already exists", file=sys.stderr)
        return 1
    names, sentences, labels = wanted(exercises())
    save(os.path.join(base, "names.json"), names)
    save(os.path.join(base, "sentences.json"), sentences)
    save(os.path.join(base, "labels.json"), labels)
    print(f"created i18n/{lang}/ with English placeholders, translate the values")
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] not in ("check", "build", "missing", "new"):
        print(__doc__)
        return 2
    cmd, rest = argv[1], argv[2:]
    if cmd in ("missing", "new"):
        if len(rest) != 1:
            print(__doc__)
            return 2
        return cmd_missing(rest[0]) if cmd == "missing" else cmd_new(rest[0])
    langs = rest or languages()
    return cmd_check(langs) if cmd == "check" else cmd_build(langs)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
