import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ad_montar", ROOT / "scripts" / "ad_montar.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

PHRASES = [
    {"say": "Cada pote sai por quatro reais e noventa.", "show": "Cada pote sai por R$ 4,90.", "start": 1.0, "end": 3.0},
    {"say": "É método.", "start": 3.5, "end": 4.2},
]


def test_word_events_cover_phrase_and_use_display_text():
    events = mod.word_events(PHRASES)
    first = [e for e in events if e["phrase"] == 0]
    assert [e["word"] for e in first][-2:] == ["R$", "4,90."]
    assert abs(first[0]["start"] - 1.0) < 1e-6 and abs(first[-1]["end"] - 3.0) < 1e-6
    assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(events, events[1:]))


def test_groups_glue_short_tokens_and_never_cross_phrases():
    groups = mod.groups(mod.word_events(PHRASES))
    assert any([w["word"] for w in g] == ["R$", "4,90."] for g in groups)
    assert all(len({w["phrase"] for w in g}) == 1 for g in groups)


def test_ass_marks_keywords_hot(tmp_path):
    out = tmp_path / "c.ass"
    mod.captions_ass(mod.word_events(PHRASES), "Poppins", out, 10.0)
    text = out.read_text(encoding="utf-8")
    assert "MÉTODO" in text and ",Hot," in text


def test_anchor_reads_phrase_edges_and_offsets():
    T = lambda pid, edge: {"g1": {"start": 0.0, "end": 2.5}, "m7": {"start": 10.0, "end": 12.0}}[pid][edge]
    assert mod.anchor("g1:end+0.6", T) == 3.1
    assert mod.anchor("m7:start-0.1", T) == 9.9
    assert mod.anchor("0", T) == 0.0


def test_overlay_overlap_is_reported(tmp_path, capsys):
    art = mod.Art(str(ROOT / "fonts" / "Poppins-Bold.ttf"))
    pill = {"fundo": "branco", "texto": "preto", "tamanho": 60}
    gr = [{"id": "a", "de": "0", "ate": "5", "pills": [{**pill, "linhas": ["UM"], "y": 700}]},
          {"id": "b", "de": "3", "ate": "6", "pills": [{**pill, "linhas": ["DOIS"], "y": 710}]}]
    mod.build_overlays(art, lambda p, e: 0.0, tmp_path, gr)
    assert "AVISO" in capsys.readouterr().out
