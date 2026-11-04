"""Italian voiceover rules: size, pronunciation, who is speaking, and the AI-voice label."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import build as build_cli
from tests.helpers import make_product
from zel.channels import (
    AI_LABEL,
    ChannelError,
    estimate_seconds,
    lint_voiceover,
    render_channels,
    video_script,
    write_channels,
)
from zel.config import ConfigError, load_config
from zel.guards import lint_text
from zel.pronunciation import apply_respellings, load_pronunciation, write_pls

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "catalogue" / "pronunciation.csv"
NS = {"p": "http://www.w3.org/2005/01/pronunciation-lexicon"}


def config(tmp_path, video=""):
    f = tmp_path / "site.toml"
    f.write_text('[terms]\n"fine wool" = "lana fine"\n"wool" = "lana"\n' + video, encoding="utf-8")
    return load_config(f, base_url="https://shop.example")


@pytest.fixture
def rows():
    return load_pronunciation(CSV)


def products():
    return [
        make_product(sku="ZL-1", technique="sozni", name_it="Stola con ricamo sozni", name_en="Sozni stole"),
        make_product(sku="ZL-2", technique="aari", name_it="Stola con ricamo aari", name_en="Aari stole"),
        make_product(sku="ZL-3", technique="kani", name_it="Stola kani", name_en="Kani stole"),
        make_product(sku="ZL-4", tier="halo", technique="plain", material="pashmina", composition_pct="100% pashmina",
                     gi_certified="true", gi_cert_ref="REF-1", name_it="Stola in pashmina", name_en="Pashmina stole",
                     desc_it="Stola in pashmina certificata GI.", desc_en="A GI-certified pashmina stole."),
        make_product(sku="ZL-5", technique="plain", category="muffler", name_it="Muffler in lana", name_en="Wool muffler"),
    ]


# ---- pronunciation.csv -------------------------------------------------------------------
def test_pronunciation_csv_covers_the_required_words(rows):
    words = {r.word.lower() for r in rows}
    assert {"sozni", "aari", "kani", "tilla", "pashmina", "zoon e luna", "srinagar"} <= words
    assert all(r.respelling and r.respelling.lower() != r.word.lower() for r in rows)


def test_apply_respellings_is_whole_word_and_keeps_capitals(rows):
    out = apply_respellings("Sozni e pashmina, ma non pashminas. SOZNI! Zoon e Luna.", rows)
    resp = {r.word.lower(): r.respelling for r in rows}
    assert resp["sozni"].capitalize() in out and resp["pashmina"] in out
    assert "pashminas" in out                      # not a whole-word match, left alone
    assert resp["sozni"].upper() in out
    assert resp["zoon e luna"] in out and "Zoon e Luna" not in out


def test_apply_respellings_prefers_the_longest_match():
    from zel.pronunciation import Respelling
    rows = [Respelling("Luna", "Lùna", ""), Respelling("Zoon e Luna", "Zun e Luna", "")]
    assert apply_respellings("Zoon e Luna e Luna", rows) == "Zun e Luna e Lùna"


def test_elevenlabs_dictionary_export(tmp_path, rows):
    out = tmp_path / "d.pls"
    write_pls(rows, out)
    root = ET.parse(out).getroot()
    assert root.tag.endswith("lexicon") and root.attrib["version"] == "1.0"
    assert root.attrib["{http://www.w3.org/XML/1998/namespace}lang"] == "it-IT"
    pairs = {(l.find("p:grapheme", NS).text, l.find("p:alias", NS).text) for l in root.findall("p:lexeme", NS)}
    resp = {r.word: r.respelling for r in rows}
    for word, alias in resp.items():
        assert (word, alias) in pairs
    # ElevenLabs matching is case sensitive: lower, Capitalised and UPPER variants are included
    assert ("sozni", resp["sozni"]) in pairs
    assert ("Sozni", resp["sozni"][:1].upper() + resp["sozni"][1:]) in pairs
    assert ("SOZNI", resp["sozni"].upper()) in pairs


# ---- Italian script size, printed at the top of the file ---------------------------------------
@pytest.mark.parametrize("voice", ["brand", "founder"])
def test_every_italian_script_is_20_to_30_seconds(tmp_path, rows, voice):
    cfg = config(tmp_path, f'[video]\nvoice = "{voice}"\n')
    for p in products():
        s = video_script(p, "it", cfg, rows)
        assert 20 <= s.seconds <= 30, (p.sku, voice, s.seconds, s.voiceover)
        assert s.words == len(s.voiceover.split())
        assert estimate_seconds(s.voiceover) == s.seconds


def test_count_and_duration_are_the_first_line_of_each_video_file(tmp_path, rows):
    cfg = config(tmp_path)
    p = products()[0]
    files = render_channels(p, cfg, rows)
    it = video_script(p, "it", cfg, rows)
    en = video_script(p, "en", cfg, rows)
    first_it = files["video_script_it.txt"].splitlines()[0]
    first_en = files["video_script_en.txt"].splitlines()[0]
    assert first_it == f"PAROLE: {it.words}, DURATA STIMATA: {it.seconds} s (obiettivo da 20 a 30 s)"
    assert first_en == f"WORDS: {en.words}, ESTIMATED DURATION: {en.seconds} s (target 20 to 30 s)"


# ---- pronunciation used in the Italian script -----------------------------------------------------
def test_italian_script_uses_respellings_and_english_does_not(tmp_path, rows):
    cfg = config(tmp_path)
    resp = {r.word.lower(): r.respelling for r in rows}
    sozni, aari, kani, pashmina = products()[0], products()[1], products()[2], products()[3]
    assert resp["sozni"] in video_script(sozni, "it", cfg, rows).voiceover
    assert resp["aari"] in video_script(aari, "it", cfg, rows).voiceover
    assert resp["kani"] in video_script(kani, "it", cfg, rows).voiceover
    it_cert = video_script(pashmina, "it", cfg, rows).voiceover
    assert resp["pashmina"] in it_cert and "pashmina" not in it_cert.lower().replace(resp["pashmina"].lower(), "")
    assert resp["zoon e luna"] in video_script(sozni, "it", cfg, rows).voiceover
    en = video_script(sozni, "en", cfg, rows)
    assert "sozni" in en.voiceover.lower() and resp["sozni"] not in en.voiceover


def test_honest_lint_runs_on_the_text_before_respelling(tmp_path, rows):
    cfg = config(tmp_path)
    s = video_script(products()[3], "it", cfg, rows)
    assert "pashmina" in s.plain.lower() and lint_text(s.plain, True, "100% pashmina") == []
    blend = make_product(technique="aari", material="pashmina blend with wool", composition_pct="70% wool, 30% pashmina",
                         name_it="Stola in misto pashmina", name_en="Pashmina blend stole",
                         desc_it="Misto pashmina e lana.", desc_en="A pashmina blend with wool.")
    assert lint_text(video_script(blend, "it", cfg, rows).plain, False, blend.composition_pct) == []


# ---- who is speaking ---------------------------------------------------------------------------------
def test_default_voice_is_the_brand_never_a_person(tmp_path, rows):
    cfg = config(tmp_path)
    assert cfg["video"]["voice"] == "brand"
    for p in products():
        vo = video_script(p, "it", cfg, rows).voiceover
        assert "Zun e Luna" in vo and "Hissan" not in vo and "Issàn" not in vo


def test_founder_voice_speaks_as_hissan_in_first_person(tmp_path, rows):
    cfg = config(tmp_path, '[video]\nvoice = "founder"\n')
    vo = video_script(products()[0], "it", cfg, rows).voiceover
    assert vo.startswith("Sono Issàn, di Zun e Luna.") and "Scrivimi su WhatsApp" in vo
    en = video_script(products()[0], "en", cfg, rows).voiceover
    assert en.startswith("I am Hissan, from Zoon e Luna.") and "Message me" in en


def test_brand_voice_uses_we_and_us(tmp_path, rows):
    cfg = config(tmp_path)
    vo = video_script(products()[0], "it", cfg, rows).voiceover
    assert "Scrivici su WhatsApp" in vo and "Scrivimi" not in vo


def test_voice_setting_is_validated(tmp_path):
    with pytest.raises(ConfigError):
        config(tmp_path, '[video]\nvoice = "artisan"\n')


@pytest.mark.parametrize(
    "text",
    [
        "Ho ricamato questa stola a mano.",
        "Ho tessuto ogni filo.",
        "I embroidered this myself.",
        "I wove this stole.",
        "Una cliente ha detto: bellissima.",
        'Come dice il nostro artigiano: "è unica".',
        "Our customer loves it.",
        "Un'ottima recensione.",
    ],
)
def test_voiceover_lint_rejects_artisan_customer_or_quoted_speakers(text):
    assert lint_voiceover(text) != []


def test_all_generated_voiceovers_pass_the_speaker_lint(tmp_path, rows):
    for voice in ("brand", "founder"):
        cfg = config(tmp_path, f'[video]\nvoice = "{voice}"\n')
        for p in products():
            for lang in ("it", "en"):
                assert lint_voiceover(video_script(p, lang, cfg, rows).plain) == [], (voice, p.sku, lang)


def test_generator_refuses_a_voiceover_that_speaks_as_someone_else(tmp_path, rows):
    cfg = config(tmp_path)
    bad = make_product(care_it="Ho ricamato io questo pezzo.", care_en="I embroidered this myself.")
    with pytest.raises(ChannelError, match="voiceover"):
        render_channels(bad, cfg, rows)


# ---- AI voice label ------------------------------------------------------------------------------------------
def test_captions_end_with_the_ai_voice_label(tmp_path, rows):
    cfg = config(tmp_path)
    assert AI_LABEL == "Voce generata con AI / AI-generated voice"
    for p in products():
        files = render_channels(p, cfg, rows)
        for name in ("instagram_it.txt", "instagram_en.txt", "whatsapp_status.txt"):
            assert files[name].rstrip("\n").splitlines()[-1] == AI_LABEL, (p.sku, name)
        for name in ("etsy.txt", "vinted.txt", "subito.txt"):
            assert AI_LABEL not in files[name]            # listings, not captions of an AI-voiced video


def test_label_can_be_switched_off_when_no_ai_voice_is_used(tmp_path, rows):
    cfg = config(tmp_path, "[video]\nai_voice = false\n")
    files = render_channels(products()[0], cfg, rows)
    assert all("AI" not in files[n].splitlines()[-1] for n in ("instagram_it.txt", "instagram_en.txt"))


def test_video_files_state_the_voice_and_that_it_is_artificial(tmp_path, rows):
    files = render_channels(products()[0], config(tmp_path), rows)
    it, en = files["video_script_it.txt"], files["video_script_en.txt"]
    assert "eleven_multilingual_v2" in it and "Voce: brand" in it and AI_LABEL in it
    assert "not decided yet" in en.lower() and "Voice: brand" in en


# ---- the whole set -----------------------------------------------------------------------------------------------
def test_no_dashes_in_generated_text(tmp_path, rows):
    cfg = config(tmp_path)
    for p in products():
        for name, text in render_channels(p, cfg, rows).items():
            assert "\u2014" not in text and "\u2013" not in text, (p.sku, name)


def test_write_channels_also_exports_the_dictionary(tmp_path, rows):
    cfg = config(tmp_path)
    written = write_channels([make_product(sku="ZL-A")], cfg, tmp_path / "ch", respellings=rows)
    assert (tmp_path / "ch" / "pronunciation_it.pls") in written
    assert ET.parse(tmp_path / "ch" / "pronunciation_it.pls").getroot().findall("p:lexeme", NS)


def test_cli_uses_the_real_pronunciation_file(tmp_path):
    out = tmp_path / "ch"
    assert build_cli.main(["--channels", "--include-draft", "--out", str(out)]) == 0
    assert (out / "pronunciation_it.pls").is_file()
    text = (out / "ZL-SAMPLE-006" / "video_script_it.txt").read_text(encoding="utf-8")
    assert re.match(r"PAROLE: \d+, DURATA STIMATA: [\d.]+ s", text)
    assert "pashmìna" in text and "Zun e Luna" in text
