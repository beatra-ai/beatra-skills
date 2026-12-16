#!/usr/bin/env python3
"""Build stroke-drawable SVG groups for on-screen words.

Chinese characters come from hanzi-writer-data medians (the verified hanzi
path, unchanged). Japanese kana and Joyo/Jinmeiyo kanji come from the bundled
animCJK stroke medians in assets/animcjk-ja-medians.json (Arphic Public
License; see assets/ARPHICPL.TXT), in the same 1024-unit y-up coordinate
system. When a word contains kana, Japanese stroke data is used first so both
kana and kanji follow Japanese glyph shapes and stroke order; otherwise
Chinese stroke data is used first and characters missing from it (such as
経, 図, 駅) fall back to Japanese stroke data. Only Han and kana characters
need those two data sets; a word without them never loads either.

Latin-unit glyphs share the Hershey grid (cap height 21 units, baseline 0,
y-up, x centred) and their own advance widths. ASCII letters, digits, and
punctuation come from the bundled Hershey simplex stroke data in
assets/hershey-simplex.json. Accented Latin letters (Spanish, Portuguese,
French, German, Vietnamese, ...) are the Hershey base letter plus combining
mark strokes placed by assets/latin-marks.json, which also holds the letters
that do not decompose (ß đ æ œ ø ...) and typographic punctuation. Thai
consonants, vowels, signs, and digits come from assets/thai.json; combining
vowels and tone marks have zero advance and sit over the preceding letter.

Korean Hangul syllables (all 11,172) and compatibility jamo are composed at
run time from the jamo strokes and layout boxes in assets/hangul-jamo.json, in
the 1024-unit y-up cell of the CJK medians, one full cell per syllable.

Every glyph goes through the same per-char translate/scale/stroke-width math
and the same drawKids stroke-dashoffset animation. Missing characters fail the
build. Do not fall back to system fonts; for a word this tool cannot cover,
draw it with a Georgia <text> wipe instead.
"""
from __future__ import annotations

import argparse
import itertools
import json
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

SKILL_ROOT = Path(__file__).resolve().parents[1]
VISUAL_STROKE = 3.2
DEFAULT_GAP = 4.0
# Hershey simplex grid: cap height 21 units, baseline 0, y-up, x centered.
LATIN_UNITS = 21.0
CJK_PUNCT = "，、。"
JA_DATA_PATH = SKILL_ROOT / "assets" / "animcjk-ja-medians.json"
LATIN_MARKS_PATH = SKILL_ROOT / "assets" / "latin-marks.json"
HANGUL_PATH = SKILL_ROOT / "assets" / "hangul-jamo.json"
THAI_PATH = SKILL_ROOT / "assets" / "thai.json"
# Stands in for the nikhahit that Thai sara am (U+0E33) carries over the
# preceding consonant; it never appears in input text.
_AM_RING = chr(0xE4D0)
_THAI_TONES = "".join(chr(cp) for cp in range(0x0E48, 0x0E4C))
_SARA_AM = chr(0x0E33)
_SARA_AA = chr(0x0E32)
_HANGUL_FILLER = chr(0x3164)


def data_dir() -> Path:
    nm = SKILL_ROOT / "node_modules" / "hanzi-writer-data"
    if not nm.exists():
        raise SystemExit(
            f"hanzi-writer-data missing. Run npm install in {SKILL_ROOT}"
        )
    return nm


def optional_data_dir() -> Path | None:
    nm = SKILL_ROOT / "node_modules" / "hanzi-writer-data"
    return nm if nm.exists() else None


def latin_glyphs() -> dict:
    path = SKILL_ROOT / "assets" / "hershey-simplex.json"
    if not path.is_file():
        raise SystemExit(f"latin stroke data missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))["glyphs"]


@lru_cache(maxsize=4)
def japanese_glyphs(path: Path = JA_DATA_PATH) -> dict[str, list]:
    if not path.is_file():
        raise SystemExit(f"japanese stroke data missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))["glyphs"]


@lru_cache(maxsize=8)
def _asset(path: Path, label: str) -> dict:
    if not path.is_file():
        raise SystemExit(f"{label} stroke data missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def latin_marks() -> dict:
    return _asset(LATIN_MARKS_PATH, "latin marks")


def hangul_data() -> dict:
    return _asset(HANGUL_PATH, "hangul")


def thai_data() -> dict:
    return _asset(THAI_PATH, "thai")


def is_kana(ch: str) -> bool:
    cp = ord(ch)
    return (
        0x3040 <= cp <= 0x309F
        or (0x30A0 <= cp <= 0x30FF and cp != 0x30FB)
        or 0x31F0 <= cp <= 0x31FF
    )


def has_kana(text: str) -> bool:
    return any(is_kana(ch) for ch in text)


def stroke_width(size: float, visual: float = VISUAL_STROKE, units: float = 1024.0) -> float:
    return visual * units / size


def load_char(ch: str, root: Path) -> dict:
    path = root / f"{ch}.json"
    if not path.exists():
        if ord(ch) < 0x3400:
            raise SystemExit(
                f"no stroke data for {ch!r}; use a Georgia <text> wipe for this word"
            )
        raise SystemExit(f"missing hanzi data for {ch!r} ({path})")
    return json.loads(path.read_text(encoding="utf-8"))


def load_medians(
    ch: str,
    *,
    use_ja: bool,
    hanzi_root: Path | None,
    ja_glyphs: dict[str, list],
) -> list:
    if use_ja:
        medians = ja_glyphs.get(ch)
        if medians is not None:
            return medians
        if hanzi_root is not None:
            path = hanzi_root / f"{ch}.json"
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))["medians"]
        raise SystemExit(
            f"no stroke data for {ch!r}; use a Georgia <text> wipe for this word"
        )

    assert hanzi_root is not None
    path = hanzi_root / f"{ch}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["medians"]
    medians = ja_glyphs.get(ch)
    if medians is not None:
        return medians
    if ord(ch) < 0x3400:
        raise SystemExit(
            f"no stroke data for {ch!r}; use a Georgia <text> wipe for this word"
        )
    raise SystemExit(f"missing hanzi data for {ch!r} ({path})")


def _fmt(value: float) -> str:
    # Composed Latin and Thai glyphs may carry a second decimal; integer data
    # (Hershey letters) keeps its one-decimal form.
    if isinstance(value, int):
        return f"{value:.1f}"
    text = f"{value:.2f}"
    return text[:-1] if text.endswith("0") else text


def median_d(median: list, *, fine: bool = False) -> str:
    # Full-cell glyphs (Chinese, Japanese, Hangul) print one decimal, exactly as
    # before; `fine` keeps the second decimal of composed Latin and Thai glyphs.
    parts = []
    for i, pt in enumerate(median):
        x, y = (_fmt(pt[0]), _fmt(pt[1])) if fine else (f"{pt[0]:.1f}", f"{pt[1]:.1f}")
        parts.append(f"{'M' if i == 0 else 'L'}{x},{y}")
    return " ".join(parts)


class Glyph(NamedTuple):
    """One drawn character.

    kind "latin": strokes in the 21-unit Hershey space, own advance in units.
    kind "cjk": strokes in the 1024-unit cell, advance is one full cell.
    kind "dot": the CJK punctuation dot, drawn as a circle in a full cell.
    attach: zero advance, drawn in the previous character's frame.
    """

    kind: str
    advance: float
    strokes: list
    attach: bool = False


def _no_data(ch: str) -> SystemExit:
    return SystemExit(f"no stroke data for {ch!r}; use a Georgia <text> wipe for this word")


def _script(c: str) -> str:
    if c in CJK_PUNCT:
        return "punct"
    if c.isascii():
        return "ascii"
    cp = ord(c[0])
    if 0xAC00 <= cp <= 0xD7A3 or 0x1100 <= cp <= 0x11FF or 0x3131 <= cp <= 0x318E:
        return "hangul"
    if 0x0E00 <= cp <= 0x0E7F or c == _AM_RING:
        return "thai"
    if 0x2E80 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x3FFFF:
        return "cjk"
    return "latin"


def _clusters(text: str) -> list[str]:
    """Split text into characters, keeping a Latin letter with its combining
    marks and composing conjoining Hangul jamo (NFC), so decomposed input
    renders like precomposed input."""
    out: list[str] = []
    for ch in text:
        cp = ord(ch)
        if out:
            head = out[-1][0]
            hcp = ord(head)
            if 0x0300 <= cp <= 0x036F and head.isalpha() and (hcp < 0x250 or 0x1E00 <= hcp <= 0x1EFF):
                out[-1] += ch
                continue
            if 0x1160 <= cp <= 0x11FF and (0x1100 <= hcp <= 0x115F or 0xAC00 <= hcp <= 0xD7A3):
                out[-1] += ch
                continue
        out.append(ch)
    result: list[str] = []
    for c in out:
        if len(c) > 1:
            c = unicodedata.normalize("NFC", c)
            if _script(c) != "latin":
                result.extend(c)
                continue
        result.append(c)
    return result


# --- accented Latin ---------------------------------------------------------


def _bbox(strokes: list) -> tuple[float, float, float, float]:
    pts = [p for s in strokes for p in s]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _shift(strokes: list, dx: float, dy: float) -> list:
    return [[[round(p[0] + dx, 2), round(p[1] + dy, 2)] for p in s] for s in strokes]


def _x_at(strokes: list, y: float) -> float | None:
    """Rightmost x where the strokes cross the horizontal line at y."""
    best: float | None = None
    for s in strokes:
        for (x0, y0), (x1, y1) in itertools.pairwise(s):
            if (y0 - y) * (y1 - y) > 0 or y0 == y1:
                continue
            x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            if best is None or x > best:
                best = x
    return best


def _compose_marked(base: dict, base_ch: str, marks: list[str], md: dict) -> list:
    """The base letter's strokes plus its combining marks, base first.

    Above marks sit a fixed gap over the base's top, centred on its visual
    centre, and stack upward. A Vietnamese tone mark on a circumflex or breve
    sits beside it instead. Below marks sit under the baseline (or the
    descender); the horn is attached to the upper right.
    """
    cfg = md["layout"]
    table = md["marks"]
    strokes = [[list(p) for p in s] for s in base["strokes"]]
    above = [m for m in marks if table[m]["zone"] == "above"]
    if above and base_ch in cfg["dotless"]:
        strokes = strokes[1:]
    x0, y0, x1, y1 = _bbox(strokes)
    cx = (x0 + x1) / 2.0
    top = y1
    bottom = min(0.0, y0)
    out = list(strokes)

    for m in marks:
        if table[m]["zone"] == "horn":
            ax = _x_at(strokes, top - cfg["horn_drop"])
            if ax is None:
                ax = x1
            out += _shift(table[m]["strokes"], ax, top - cfg["horn_drop"])

    level = top + cfg["above_gap"]
    carrier: tuple[str, float] | None = None
    for m in above:
        mark = table[m]
        _, my0, _, my1 = _bbox(mark["strokes"])
        offset = cfg["tone_offset"].get(carrier[0], {}).get(m) if carrier else None
        if offset is not None and carrier is not None:
            ox, oy = cx + offset[0], carrier[1] + offset[1]
        else:
            ox, oy = cx, level
            if m in cfg["carriers"]:
                carrier = (m, oy)
        out += _shift(mark["strokes"], ox, oy)
        level = max(level, oy + my1 + cfg["stack_gap"])

    level = bottom - cfg["below_gap"]
    for m in marks:
        mark = table[m]
        if mark["zone"] != "below":
            continue
        _, my0, _, _ = _bbox(mark["strokes"])
        anchor = x1 - cfg["ogonek_inset"] if mark.get("anchor") == "right" else cx
        touch = bottom if mark.get("touch") else level
        out += _shift(mark["strokes"], anchor, touch)
        level = min(level, touch + my0 - cfg["stack_gap"])
    return out


def _latin_glyph(c: str, latin: dict) -> Glyph | None:
    md = latin_marks()
    direct = md["glyphs"].get(c)
    if direct is not None:
        return Glyph("latin", direct["width"], direct["strokes"])
    decomposed = unicodedata.normalize("NFD", c)
    base, marks = decomposed[0], list(decomposed[1:])
    if not marks or not (base.isascii() and base.isalpha()) or base not in latin:
        return None
    if any(m not in md["marks"] for m in marks):
        return None
    glyph = latin[base]
    return Glyph("latin", glyph["width"], _compose_marked(glyph, base, marks, md))


# --- Korean Hangul ----------------------------------------------------------


def _map_box(strokes: list, box: list[float]) -> list:
    """Map strokes from the 100-unit jamo box into a box of the 1024 cell."""
    x0, y0, x1, y1 = box
    sx = (x1 - x0) / 100.0
    sy = (y1 - y0) / 100.0
    return [[[round(x0 + p[0] * sx, 1), round(y0 + p[1] * sy, 1)] for p in s] for s in strokes]


def _abs_box(box: list[float], body: list[float]) -> list[float]:
    bx0, by0, bx1, by1 = body
    return [
        bx0 + box[0] * (bx1 - bx0),
        by0 + box[1] * (by1 - by0),
        bx0 + box[2] * (bx1 - bx0),
        by0 + box[3] * (by1 - by0),
    ]


def _consonant(jamo: str, box: list[float], data: dict, variant: str | None) -> list:
    """Strokes of one consonant (or two or three of them side by side) in a box."""
    pair = data["pairs"].get(jamo)
    if pair is not None:
        x0, y0, x1, y1 = box
        gap = (x1 - x0) * data["pair_gap"]
        part = (x1 - x0 - gap * (len(pair) - 1)) / len(pair)
        out: list = []
        for i, member in enumerate(pair):
            left = x0 + i * (part + gap)
            out += _consonant(member, [left, y0, left + part, y1], data, variant)
        return out
    shape = data["variants"].get(jamo, {}).get(variant) if variant else None
    if shape is None:
        shape = data["consonants"].get(jamo)
    if shape is None:
        raise _no_data(jamo)
    return _map_box(shape, box)


def _vowel(jamo: str, boxes: dict[str, list[float]], data: dict) -> list:
    parts = data["parts"].get(jamo)
    if parts is not None:
        return _map_box(data["vowel_strokes"][parts[0]], boxes["vh"]) + _map_box(
            data["vowel_strokes"][parts[1]], boxes["vv"]
        )
    return _map_box(data["vowel_strokes"][jamo], boxes["v"])


def _vowel_class(jamo: str, data: dict) -> str:
    for name, members in data["classes"].items():
        if jamo in members:
            return name
    raise _no_data(jamo)


def _syllable(lead: int, vowel: int, tail: int, data: dict) -> list:
    initial = data["initials"][lead]
    nucleus = data["vowels"][vowel]
    final = data["finals"][tail]
    kind = {"vertical": "V", "horizontal": "H", "compound": "C"}[_vowel_class(nucleus, data)]
    layout = data["layouts"][kind + ("1" if final else "0")]
    body = data["body"]
    side = "side" if kind != "H" else None
    i_key = "initial2" if initial in data["pairs"] else "initial"
    out = _consonant(initial, _abs_box(layout[i_key], body), data, side)
    out += _vowel(nucleus, {k: _abs_box(v, body) for k, v in layout.items() if k in ("v", "vh", "vv")}, data)
    if final:
        f_key = "final2" if final in data["pairs"] else "final"
        out += _consonant(final, _abs_box(layout[f_key], body), data, None)
    return out


_CONJOINING_TO_COMPAT: dict[int, str] = {}


def _compat_of(ch: str) -> str:
    cp = ord(ch)
    if 0x3131 <= cp <= 0x318E:
        return ch
    if not _CONJOINING_TO_COMPAT:
        for code in range(0x3131, 0x318F):
            parts = unicodedata.decomposition(chr(code)).split()
            if len(parts) == 2:
                _CONJOINING_TO_COMPAT.setdefault(int(parts[1], 16), chr(code))
    compat = _CONJOINING_TO_COMPAT.get(cp)
    if compat is None:
        raise _no_data(ch)
    return compat


def hangul_strokes(ch: str) -> list:
    """Strokes of a Hangul syllable or standalone jamo in the 1024-unit cell."""
    data = hangul_data()
    cp = ord(ch)
    if 0xAC00 <= cp <= 0xD7A3:
        index = cp - 0xAC00
        return _syllable(index // 588, (index % 588) // 28, index % 28, data)
    jamo = _compat_of(ch)
    if jamo == _HANGUL_FILLER:
        return []
    body = data["body"]
    alone = data["alone"]
    if jamo in data["vowel_strokes"] or jamo in data["parts"]:
        kind = _vowel_class(jamo, data)
        boxes = {k: _abs_box(v, body) for k, v in alone[kind].items()}
        return _vowel(jamo, boxes, data)
    return _consonant(jamo, _abs_box(alone["consonant"], body), data, None)


# --- Thai -------------------------------------------------------------------


class _ThaiBase:
    """Stacking state of the last Thai letter: where marks go over and under it."""

    def __init__(self, glyph: dict, layout: dict) -> None:
        self.width = glyph["width"]
        self.mx = glyph.get("mx", 0.0)
        self.above = glyph.get("top", layout["top"]) + layout["above_gap"]
        self.below = glyph.get("bottom", 0.0) - layout["below_gap"]
        # a tall consonant's ascender (x): marks above stay left of it
        self.clear = glyph.get("clear")


def _thai_prepare(chars: list[str]) -> list[str]:
    """Sara am is the nikhahit ring over the consonant plus a spacing aa; a tone
    mark written before it stays above the ring."""
    out: list[str] = []
    for ch in chars:
        if ch == _SARA_AM:
            tones: list[str] = []
            while out and out[-1] in _THAI_TONES:
                tones.insert(0, out.pop())
            out.append(_AM_RING)
            out.extend(tones)
            out.append(_SARA_AA)
        else:
            out.append(ch)
    return out


def _thai_glyph(ch: str, state: _ThaiBase | None, data: dict) -> tuple[Glyph, _ThaiBase | None]:
    layout = data["layout"]
    mark = data["marks"].get(ch)
    if mark is not None:
        strokes = mark["strokes"]
        _, _, mx1, my1 = _bbox(strokes)
        if state is None:
            # no letter before it: a spacing glyph at the height it would have over a letter
            lift = layout["top"] + layout["above_gap"] if mark["zone"] == "above" else -layout["below_gap"]
            return Glyph("latin", mark["width"], _shift(strokes, 0.0, lift)), None
        if mark["zone"] == "above":
            if mark.get("align") == "right":
                ox = state.width / 2.0 - mark["width"] / 2.0 - layout["ring_inset"]
            else:
                ox = state.mx + mark.get("dx", 0.0)
            if state.clear is not None:
                ox = min(ox, state.clear - layout["clear_gap"] - mx1)
            placed = _shift(strokes, ox, state.above)
            state.above += my1 + layout["stack_gap"]
        else:
            _, my0, _, _ = _bbox(strokes)
            placed = _shift(strokes, state.mx + mark.get("dx", 0.0), state.below)
            state.below += my0 - layout["stack_gap"]
        return Glyph("latin", 0.0, placed, attach=True), state
    glyph = data["glyphs"].get(ch)
    if glyph is None:
        raise _no_data(ch)
    return Glyph("latin", glyph["width"], glyph["strokes"]), _ThaiBase(glyph, layout)


# --- resolving a word -------------------------------------------------------


def _glyphs_for(text: str, *, root: Path | None, ja_path: Path) -> list[Glyph]:
    latin = latin_glyphs()
    chars = _clusters(text)
    if any(_SARA_AM in c for c in chars):
        chars = _thai_prepare(chars)
    scripts = [_script(c) for c in chars]
    use_ja = has_kana(text)
    needs_cjk = "cjk" in scripts
    ja_glyphs: dict[str, list] = {}
    hanzi_root: Path | None = root
    if needs_cjk:
        ja_glyphs = japanese_glyphs(ja_path)
        if use_ja:
            if hanzi_root is None:
                hanzi_root = optional_data_dir()
        else:
            hanzi_root = hanzi_root or data_dir()

    glyphs: list[Glyph] = []
    thai_state: _ThaiBase | None = None
    for c, script in zip(chars, scripts, strict=True):
        if script != "thai":
            thai_state = None
        if script == "punct":
            glyphs.append(Glyph("dot", 0.0, []))
        elif script == "ascii":
            glyph = latin.get(c)
            if glyph is None:
                raise _no_data(c)
            glyphs.append(Glyph("latin", glyph["width"], glyph["strokes"]))
        elif script == "latin":
            composed = _latin_glyph(c, latin)
            if composed is None:
                raise _no_data(c)
            glyphs.append(composed)
        elif script == "hangul":
            glyphs.append(Glyph("cjk", 1024.0, hangul_strokes(c)))
        elif script == "thai":
            glyph, thai_state = _thai_glyph(c, thai_state, thai_data())
            glyphs.append(glyph)
        else:
            medians = load_medians(c, use_ja=use_ja, hanzi_root=hanzi_root, ja_glyphs=ja_glyphs)
            glyphs.append(Glyph("cjk", 1024.0, medians))
    return glyphs


def _cells(glyphs: list[Glyph], size: float) -> tuple[list[int], list[float]]:
    """Cell index per glyph (attached glyphs share their base's cell) and cell widths."""
    latin_scale = size / LATIN_UNITS
    owner: list[int] = []
    widths: list[float] = []
    for g in glyphs:
        if g.attach and widths:
            owner.append(len(widths) - 1)
            continue
        widths.append(g.advance * latin_scale if g.kind == "latin" else size)
        owner.append(len(widths) - 1)
    return owner, widths


def text_width(
    text: str,
    size: float,
    *,
    gap: float = DEFAULT_GAP,
    root: Path | None = None,
    ja_path: Path = JA_DATA_PATH,
) -> float:
    """Total advance of a word as text_line lays it out."""
    glyphs = _glyphs_for(text, root=root, ja_path=ja_path)
    _, widths = _cells(glyphs, size)
    return sum(widths) + max(0, len(widths) - 1) * gap


def text_line(
    text: str,
    gid: str,
    cx: float,
    cy: float,
    size: float,
    *,
    gap: float = DEFAULT_GAP,
    visual: float = VISUAL_STROKE,
    root: Path | None = None,
    ja_path: Path = JA_DATA_PATH,
) -> str:
    glyphs = _glyphs_for(text, root=root, ja_path=ja_path)
    latin_scale = size / LATIN_UNITS
    # Per-character advance: CJK/kana/Hangul cells span the full size box; latin
    # glyphs advance by their own width. This keeps a pure-Chinese word's
    # layout identical to the original hanzi-only emission. Zero-advance
    # combining glyphs share the cell of the letter they sit on.
    owner, widths = _cells(glyphs, size)
    width = sum(widths) + max(0, len(widths) - 1) * gap
    x0 = cx - width / 2
    y0 = cy - size / 2
    s = size / 1024.0
    lefts = []
    x = x0
    for w in widths:
        lefts.append(x)
        x += w + gap
    chunks = [f'<g class="text" id="{gid}">']
    for g, cell in zip(glyphs, owner, strict=True):
        x = lefts[cell]
        w = widths[cell]
        if g.kind == "dot":
            chunks.append(
                f'<circle cx="{x + size / 2:.1f}" cy="{cy + size * 0.18:.1f}" '
                f'r="{max(2.5, size * 0.06):.1f}" fill="#111" stroke="none"/>'
            )
        elif g.kind == "latin":
            sw = stroke_width(size, visual, LATIN_UNITS)
            paths = "".join(f'<path d="{median_d(stroke, fine=True)}"/>' for stroke in g.strokes)
            chunks.append(
                f'<g transform="translate({x + w / 2:.1f} {y0 + size:.1f}) '
                f'scale({latin_scale:.5f} {-latin_scale:.5f})" '
                f'fill="none" stroke="#111" stroke-width="{sw:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round">{paths}</g>'
            )
        else:
            sw = stroke_width(size, visual)
            paths = "".join(f'<path d="{median_d(m)}"/>' for m in g.strokes)
            chunks.append(
                f'<g transform="translate({x:.1f} {y0 + size:.1f}) scale({s:.5f} {-s:.5f})" '
                f'fill="none" stroke="#111" stroke-width="{sw:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round">{paths}</g>'
            )
    chunks.append("</g>")
    return "\n".join(chunks)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Emit a stroke-drawable SVG group for a word (Chinese, Japanese, Korean, Thai, and/or Latin script)"
    )
    p.add_argument("text")
    p.add_argument("--id", required=True)
    p.add_argument("--cx", type=float, required=True)
    p.add_argument("--cy", type=float, required=True)
    p.add_argument("--size", type=float, required=True)
    p.add_argument("--gap", type=float, default=DEFAULT_GAP)
    args = p.parse_args()
    print(text_line(args.text, args.id, args.cx, args.cy, args.size, gap=args.gap))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
