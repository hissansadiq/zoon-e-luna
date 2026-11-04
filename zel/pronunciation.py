"""Pronunciation help for the Italian voiceover.

catalogue/pronunciation.csv lists words an Italian voice will get wrong, each with a phonetic respelling.
The Italian video scripts use the respellings directly, and write_pls() exports the same list as an
ElevenLabs pronunciation dictionary (W3C .pls file, alias rules, which work with every ElevenLabs model).
ElevenLabs matches case sensitively, so the export includes lower, Capitalised and UPPER variants.
"""
from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

PLS_NS = "http://www.w3.org/2005/01/pronunciation-lexicon"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


@dataclass(frozen=True)
class Respelling:
    word: str
    respelling: str
    note: str = ""


def load_pronunciation(path) -> list[Respelling]:
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for line, row in enumerate(csv.DictReader(fh), start=2):
            word, resp = (row.get("word") or "").strip(), (row.get("respelling_it") or "").strip()
            if not word and not resp:
                continue
            if not word or not resp:
                raise ValueError(f"pronunciation.csv line {line}: both 'word' and 'respelling_it' are needed")
            rows.append(Respelling(word, resp, (row.get("note") or "").strip()))
    return rows


def _match_case(source: str, respelling: str) -> str:
    if len(source) > 1 and source.isupper():
        return respelling.upper()
    if source[:1].isupper():
        return respelling[:1].upper() + respelling[1:]
    return respelling


def apply_respellings(text: str, rows) -> str:
    """One pass over the text, longest word first, so a respelling is never respelled again."""
    if not rows:
        return text
    by_word = {r.word.lower(): r.respelling for r in rows}
    words = sorted(by_word, key=len, reverse=True)
    pattern = re.compile(r"(?<!\w)(" + "|".join(re.escape(w) for w in words) + r")(?!\w)", re.IGNORECASE)
    return pattern.sub(lambda m: _match_case(m.group(0), by_word[m.group(0).lower()]), text)


def write_pls(rows, path, lang: str = "it-IT") -> None:
    ET.register_namespace("", PLS_NS)
    root = ET.Element(f"{{{PLS_NS}}}lexicon", {"version": "1.0", "alphabet": "ipa", XML_LANG: lang})
    seen = set()
    for r in rows:
        for variant in (r.word, r.word.lower(), r.word[:1].upper() + r.word[1:], r.word.upper()):
            if variant in seen:
                continue
            seen.add(variant)
            alias = r.respelling if variant == r.word else (
                r.respelling.upper() if variant.isupper() and len(variant) > 1
                else r.respelling[:1].upper() + r.respelling[1:] if variant[:1].isupper()
                else r.respelling.lower())
            lexeme = ET.SubElement(root, f"{{{PLS_NS}}}lexeme")
            ET.SubElement(lexeme, f"{{{PLS_NS}}}grapheme").text = variant
            ET.SubElement(lexeme, f"{{{PLS_NS}}}alias").text = alias
    ET.indent(root)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
