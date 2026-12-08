#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_fandom.py
===============

Mengubah kanon markdown "Jianghu Tiga Meterai" menjadi paket HTML yang siap
ditempel ke wiki Fandom (MediaWiki), beserta pratinjau mandiri untuk dibuka
di peramban.

Keluaran:

  fandom/
    beranda.html                    halaman utama (daftar 100 bab)
    bab-01.html ... bab-100.html    satu halaman per bab (siap tempel)
    mediawiki-common.css            untuk MediaWiki:Common.css (opsional)
    PANDUAN-PASANG.md               langkah memasang di Fandom
  preview/
    index.html                      pratinjau mandiri (satu berkas, tanpa internet)
  site/
    index.html                      situs statis untuk GitHub Pages (beranda + 100 bab)
    assets/style.css                gaya situs (.github-*)
    assets/app.js                   pencarian, tema, navigasi bilah samping
    .nojekyll                       agar GitHub Pages tidak memproses berkas lewat Jekyll

Jalankan:  python3 tools/build_fandom.py
"""

from __future__ import annotations

import html
import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import mistune

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Jianghu_Tiga_Meterai_Lengkap (1).md"
ASSETS = ROOT / "assets"
OUT_FANDOM = ROOT / "fandom"
OUT_PREVIEW = ROOT / "preview"
OUT_SITE = ROOT / "site"
GITHUB_REPO = "trikastain/Three-Meterai"

# --------------------------------------------------------------------------- #
#  Utilitas teks
# --------------------------------------------------------------------------- #

CH_RE = re.compile(r"^##\s+(\d{2,3})\.\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*```")
ANCHOR_RE = re.compile(r'^\s*<a id="ch-\d+"></a>\s*$')


SCRIPT_STYLE_RE = re.compile(r"<(script|style)\b.*?</\1>", re.S | re.I)


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", SCRIPT_STYLE_RE.sub(" ", text))


def slugify(text: str) -> str:
    text = strip_tags(text).lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text).strip("-")
    return text or "bagian"


def plain_title(text: str) -> str:
    """Judul tanpa penanda markdown, aman untuk nama halaman MediaWiki."""
    text = re.sub(r"[*`]", "", text)
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"\s*:\s*", " - ", text)
    # buang tanda baca yang merepotkan di URL MediaWiki
    text = re.sub(r"[()\[\]{}<>&\"'?!]", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -")
    return text


def page_title(no: int, title: str) -> str:
    return f"Bab {no:02d} - {plain_title(title)}"


def page_href(no: int, title: str) -> str:
    """Tautan relatif; benar untuk /wiki/ maupun /id/wiki/."""
    return page_title(no, title).replace(" ", "_")


def num(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def word_count(fragment: str) -> int:
    return len(re.findall(r"\w+", strip_tags(fragment)))


# --------------------------------------------------------------------------- #
#  Renderer markdown -> HTML ala MediaWiki
# --------------------------------------------------------------------------- #

md_inline = mistune.create_markdown(renderer="html", escape=True)


class TMRenderer(mistune.HTMLRenderer):
    """Renderer dengan id judul, tabel wikitable, dan tanpa <style>/<script>.

    Judul bab (##) tidak dirender: halaman wiki sudah memakai judul halaman
    sebagai H1. Subbagian turun satu tingkat (### -> h2) agar masuk daftar isi
    MediaWiki, sementara hierarki h4-h6 di atlas tetap dipertahankan.
    """

    def __init__(self, chapter_no: int = 1):
        super().__init__(escape=True)
        self.chapter_no = chapter_no
        self.used_ids: set[str] = set()

    def heading(self, text: str, level: int, **attrs) -> str:
        if level <= 2:
            return ""
        plain = strip_tags(text)
        m = re.match(r"\s*(\d+(?:\.\d+)+)", plain)
        if m:
            # subbagian bernomor: "59.10" -> s-59-10 (nomor sudah memuat bab)
            hid = "s-" + m.group(1).replace(".", "-")
        else:
            hid = f"s-{self.chapter_no:02d}-{slugify(plain)}"
        base, k = hid, 2
        while hid in self.used_ids:
            hid = f"{base}-{k}"
            k += 1
        self.used_ids.add(hid)
        tag = f"h{max(2, min(6, level - 1))}"
        return f'<{tag} id="{hid}">{text}</{tag}>\n'


def render_markdown(text: str, chapter_no: int = 1) -> str:
    renderer = TMRenderer(chapter_no=chapter_no)
    md = mistune.create_markdown(renderer=renderer, plugins=["table"])
    frag = md(text)
    return finalize_html(frag)


def finalize_html(frag: str) -> str:
    frag = re.sub(r"<hr\s*/?>", "<hr>", frag)
    frag = frag.replace(
        "<table>", '<div class="tm-table-wrap"><table class="wikitable tm-table">'
    )
    frag = frag.replace("</table>", "</table></div>")
    frag = re.sub(
        r'<pre><code class="language-[^"]*">', '<pre class="tm-code"><code>', frag
    )
    frag = frag.replace("<pre><code>", '<pre class="tm-code"><code>')
    frag = re.sub(
        r'href="#ch-(\d{1,3})"',
        lambda m: f'href="#ch-{int(m.group(1)):02d}"',
        frag,
    )
    return frag.strip()


def inline(text: str) -> str:
    out = md_inline(text).strip()
    if out.startswith("<p>") and out.endswith("</p>"):
        out = out[3:-4]
    return out


# --------------------------------------------------------------------------- #
#  Model dokumen
# --------------------------------------------------------------------------- #


@dataclass
class Chapter:
    no: int
    title: str
    lines: list[str]
    body: str = ""
    subs: int = 0
    tables: int = 0
    words: int = 0
    bagian_label: str = ""
    bagian_name: str = ""
    prev: int | None = None
    nxt: int | None = None

    @property
    def display_title(self) -> str:
        return inline(self.title)

    @property
    def title_plain(self) -> str:
        return plain_title(self.title)

    @property
    def page_title(self) -> str:
        return page_title(self.no, self.title)

    @property
    def href(self) -> str:
        return page_href(self.no, self.title)


@dataclass
class Bagian:
    label: str
    name: str
    numbers: list[int] = field(default_factory=list)

    @property
    def roman(self) -> str:
        return self.label.replace("Bagian", "").strip()


@dataclass
class Document:
    title: str
    subtitle: str
    meta: str
    quote: str
    intro: str
    peta: str
    catatan: str
    chapters: list[Chapter]
    bagian: list[Bagian]
    tables_total: int


def parse_document(path: Path) -> Document:
    raw = path.read_text(encoding="utf-8")
    lines = raw.split("\n")

    # --- pisahkan bab dari materi pembuka ---------------------------------- #
    starts: list[tuple[int, int, str]] = []
    fence = False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        m = CH_RE.match(line)
        if m:
            starts.append((i, int(m.group(1)), m.group(2)))

    if not starts:
        raise SystemExit("Tidak ada bab yang ditemukan di berkas markdown.")

    front = lines[: starts[0][0]]

    # --- bagian pembuka ---------------------------------------------------- #
    title = "JIANGHU TIGA METERAI"
    subtitle = "Ensiklopedia dunia wuxia untuk novel berchapter"
    seen_h2 = False
    for line in front:
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## ") and not seen_h2:
            subtitle = line[3:].strip()
            seen_h2 = True

    # blok kutipan di awal
    q_start = next(
        (i for i, l in enumerate(front) if l.lstrip().startswith(">")), None
    )
    meta_lines: list[str] = []
    quote_lines: list[str] = []
    if q_start is not None:
        i = q_start
        while i < len(front) and (front[i].lstrip().startswith(">") or not front[i].strip()):
            if not front[i].strip() and i + 1 < len(front) and not front[i + 1].lstrip().startswith(">"):
                break
            meta_lines.append(front[i])
            i += 1
    quote_block = "\n".join(l.lstrip("> ").rstrip() for l in meta_lines).strip()
    qparts = [p.strip() for p in quote_block.split("\n") if p.strip()]
    meta = qparts[0] if qparts else ""
    quote = qparts[1] if len(qparts) > 1 else ""
    meta = re.sub(r"^>\s*", "", meta)
    meta = strip_md_bold(meta)
    quote = strip_md_bold(quote)

    # tabel peta bagian
    peta_start = next(
        (i for i, l in enumerate(front) if l.startswith("| # | Bagian")), None
    )
    peta_end = peta_start
    if peta_start is not None:
        while peta_end < len(front) and front[peta_end].startswith("|"):
            peta_end += 1
        peta_md = "\n".join(front[peta_start:peta_end])
    else:
        peta_md = ""

    # paragraf pengantar (antara kutipan dan tabel peta)
    intro_start = (q_start or 0) + len(meta_lines) if q_start is not None else 0
    intro_end = peta_start if peta_start is not None else len(front)
    intro_slice = list(front[intro_start:intro_end])
    while intro_slice and not intro_slice[-1].strip():
        intro_slice.pop()
    # buang baris pengantar tabel ("**Peta ... bagian (ringkas).**")
    while intro_slice and re.match(
        r"^\*\*Peta .*bagian.*\*\*\s*$", intro_slice[-1].strip()
    ):
        intro_slice.pop()
        while intro_slice and not intro_slice[-1].strip():
            intro_slice.pop()
    intro_md = "\n".join(intro_slice).strip()

    # catatan pencarian (setelah daftar isi)
    catatan = ""
    for i, l in enumerate(front):
        if l.startswith("**Cara cepat mencari"):
            catatan = l.strip()
            break

    # --- daftar isi -> peta bagian ----------------------------------------- #
    toc_start = next(
        (i for i, l in enumerate(front) if l.strip() == "## Daftar isi"), None
    )
    bagians: list[Bagian] = []
    if toc_start is not None:
        cur: Bagian | None = None
        for line in front[toc_start:]:
            m = re.match(r"\*\*(Bagian\s+[IVXLC]+)\s+[—\u2014-]\s+(.+?)\*\*\s*$", line)
            if m:
                cur = Bagian(label=m.group(1).strip(), name=m.group(2).strip())
                bagians.append(cur)
                continue
            m = re.match(r"-\s+\[(\d{2,3})\.", line)
            if m and cur is not None:
                cur.numbers.append(int(m.group(1)))

    # --- bab ---------------------------------------------------------------- #
    chapters: list[Chapter] = []
    for idx, (start, no, ttl) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        body_lines = [l for l in lines[start + 1 : end] if not ANCHOR_RE.match(l)]
        chapters.append(Chapter(no=no, title=ttl, lines=body_lines))

    by_no = {c.no: c for c in chapters}
    for b in bagians:
        b.numbers = sorted(set(b.numbers))
        for n in b.numbers:
            if n in by_no:
                by_no[n].bagian_label = b.label
                by_no[n].bagian_name = b.name

    numbers = sorted(by_no)
    for i, n in enumerate(numbers):
        c = by_no[n]
        c.prev = numbers[i - 1] if i > 0 else None
        c.nxt = numbers[i + 1] if i + 1 < len(numbers) else None
        if not c.bagian_label:
            c.bagian_label = "Bagian"
            c.bagian_name = "Bab lain"

    # --- hitung statistik & render isi -------------------------------------- #
    tables_total = len(re.findall(r"^\|[\s:|-]+\|$", raw, flags=re.M))
    for c in chapters:
        text = "\n".join(c.lines).strip("\n")
        c.body = render_markdown(text, chapter_no=c.no)
        c.subs = len(re.findall(r"^#{3,6}\s", text, flags=re.M))
        c.tables = len(re.findall(r"^\|[\s:|-]+\|$", text, flags=re.M))
        c.words = word_count(c.body)

    return Document(
        title=title,
        subtitle=subtitle,
        meta=meta,
        quote=quote,
        intro=render_markdown(intro_md) if intro_md else "",
        peta=render_markdown(peta_md) if peta_md else "",
        catatan=render_markdown(catatan) if catatan else "",
        chapters=chapters,
        bagian=bagians,
        tables_total=tables_total,
    )



def tidy(fragment: str) -> str:
    """Hapus baris kosong (pemutus blok HTML MediaWiki).

    Baris kosong di dalam <pre> diganti &#160; agar peta ASCII tetap utuh.
    """
    out: list[str] = []
    in_pre = False
    for line in fragment.split("\n"):
        if in_pre:
            out.append(line.rstrip("\r") if line.strip() else "&#160;")
            if "</pre>" in line:
                in_pre = False
            continue
        if not line.strip():
            continue
        out.append(line.rstrip())
        if "<pre" in line and "</pre>" not in line:
            in_pre = True
    return "\n".join(out)


def strip_md_bold(text: str) -> str:
    return re.sub(r"[*`]", "", text)


# --------------------------------------------------------------------------- #
#  Potongan HTML
# --------------------------------------------------------------------------- #

WORDS = {1: "Satu", 2: "Dua", 3: "Tiga", 4: "Empat", 5: "Lima"}


DOT = " \u00b7 "
DASH = " \u2014 "
ARROW_LEFT = "\u2190"
ARROW_RIGHT = "\u2192"


def chapter_crumb(c: Chapter, total: int, mode: str = "page") -> str:
    parts = []
    if c.bagian_label:
        bag_id = "bagian-" + c.bagian_label.replace("Bagian", "").strip().lower()
        href = f"#{bag_id}" if mode == "preview" else f"Beranda#{bag_id}"
        label = f"{c.bagian_label}{DASH}{html.escape(c.bagian_name)}"
        parts.append(f'<a href="{href}">{label}</a>')
    parts.append(f"Bab {c.no:02d} dari {total}")
    home = "#beranda" if mode == "preview" else "Beranda"
    return (
        f'<p class="tm-crumb"><a href="{home}">Beranda</a>'
        '<span class="tm-crumb-sep">\u203a</span>'
        f'<span>{DOT.join(parts)}</span></p>'
    )


def infobox(c: Chapter, total: int) -> str:
    rows = [
        ("Bagian", f"{c.bagian_label}{DASH}{html.escape(c.bagian_name)}"),
        ("Bab", f"{c.no:02d} dari {total}"),
        ("Subbagian", str(c.subs)),
        ("Tabel", str(c.tables)),
        ("Kata", "\u00b1 " + num(c.words)),
    ]
    body = "\n".join(
        f"    <tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows
    )
    return (
        '<table class="wikitable tm-infobox">\n'
        "  <tbody>\n"
        f"{body}\n"
        "  </tbody>\n"
        "</table>"
    )


def chapter_nav(
    c: Chapter,
    by_no: dict[int, Chapter],
    mode: str,
    slugs: dict[int, str] | None = None,
) -> str:
    def link(n: int | None, arrow: str, cls: str) -> str:
        if n is None or n not in by_no:
            return f'<span class="{cls} tm-nav-off"></span>'
        other = by_no[n]
        if mode == "preview":
            href = f"#ch-{n:02d}"
        elif mode == "site":
            # dari dalam <slug>/index.html menuju saudara: ../<slug-lain>/
            assert slugs is not None
            href = f"../{slugs[n]}/"
        else:
            href = other.href
        return (
            f'<a class="{cls}" href="{html.escape(href)}">'
            f'<span class="tm-nav-arrow">{arrow}</span>'
            f'<span class="tm-nav-label" title="{html.escape(other.title_plain)}">'
            f'Bab {n:02d} \u2014 {other.display_title}</span></a>'
        )

    home = '<a class="tm-nav-home" href="Beranda">Beranda</a>'
    if mode == "preview":
        home = '<a class="tm-nav-home" href="#beranda">Beranda</a>'
    elif mode == "site":
        home = '<a class="tm-nav-home" href="../">Beranda</a>'
    return (
        '<div class="tm-nav">'
        f'{link(c.prev, ARROW_LEFT, "tm-nav-prev")}'
        f"{home}"
        f'{link(c.nxt, ARROW_RIGHT, "tm-nav-next")}'
        "</div>"
    )


def cards_for(b: Bagian, by_no: dict[int, Chapter]) -> str:
    items = []
    for n in b.numbers:
        c = by_no.get(n)
        if not c:
            continue
        items.append(
            f'    <li class="tm-card"><a href="{html.escape(c.href)}">'
            f'<span class="tm-card-no">Bab {n:02d}</span>'
            f'<span class="tm-card-title">{c.display_title}</span></a>'
            f'<span class="tm-card-meta">{c.subs} subbagian \u00b7 {c.tables} tabel</span></li>'
        )
    return (
        f'<div class="tm-bagian" id="bagian-{b.roman.lower()}">\n'
        f'  <h3 class="tm-bagian-title"><span class="tm-bagian-no">{b.roman}</span>'
        f"{html.escape(b.name)}</h3>\n"
        '  <ul class="tm-cards">\n' + "\n".join(items) + "\n  </ul>\n</div>"
    )


# --------------------------------------------------------------------------- #
#  Beranda
# --------------------------------------------------------------------------- #


def build_beranda(doc: Document) -> str:
    return tidy(_build_beranda(doc))


def _build_beranda(doc: Document) -> str:
    by_no = {c.no: c for c in doc.chapters}
    total = len(doc.chapters)

    stats = [
        (str(total), "bab kanon"),
        (str(len(doc.bagian)), "bagian"),
        (num(doc.tables_total), "tabel"),
        (num(sum(c.subs for c in doc.chapters)), "subbagian"),
        (num(sum(c.words for c in doc.chapters)), "kata"),
    ]
    stat_html = "\n".join(
        f'    <li class="tm-stat"><span class="tm-stat-num">{n}</span>'
        f'<span class="tm-stat-label">{l}</span></li>'
        for n, l in stats
    )

    bagian_html = "\n".join(cards_for(b, by_no) for b in doc.bagian)

    meta = html.escape(doc.meta) if doc.meta else "Benua Tianluo \u00b7 742 TM"
    quote = inline(doc.quote) if doc.quote else ""

    return f"""<div class="tm-beranda">
  <div class="tm-hero">
    <p class="tm-hero-kicker">Ensiklopedia dunia wuxia</p>
    <p class="tm-hero-title">{inline(doc.title)}</p>
    <p class="tm-hero-sub">{inline(doc.subtitle)}</p>
    <p class="tm-hero-meta">{meta}</p>
    {f'<blockquote class="tm-hero-quote">{quote}</blockquote>' if quote else ''}
  </div>

  <ul class="tm-stats">
{stat_html}
  </ul>

  <div class="tm-section">
    <h2>Tentang dunia</h2>
    <div class="tm-prose">
{doc.intro}
    </div>
  </div>

  <div class="tm-section">
    <h2>Peta bagian</h2>
    <div class="tm-prose">
{doc.peta}
    </div>
  </div>

  <div class="tm-section">
    <h2>Daftar bab</h2>
    <p class="tm-section-lead">Seluruh {total} bab kanon, disusun menurut {len(doc.bagian)} bagian.
    Tekan judul bab untuk membuka halamannya.</p>
{bagian_html}
  </div>

  <div class="tm-note">
{doc.catatan}
  </div>
</div>"""


# --------------------------------------------------------------------------- #
#  Halaman bab
# --------------------------------------------------------------------------- #


def build_chapter_page(doc: Document, c: Chapter) -> str:
    return tidy(_build_chapter_page(doc, c)) + "\n\n[[Kategori:Bab]]"


def _build_chapter_page(doc: Document, c: Chapter) -> str:
    by_no = {ch.no: ch for ch in doc.chapters}
    total = len(doc.chapters)
    return f"""<div class="tm-page">
{chapter_crumb(c, total)}

{infobox(c, total)}

<div class="tm-body">
{c.body}
</div>

{chapter_nav(c, by_no, "page")}
</div>"""


# --------------------------------------------------------------------------- #
#  Kanon satu halaman
# --------------------------------------------------------------------------- #


# --------------------------------------------------------------------------- #
#  Pratinjau mandiri
# --------------------------------------------------------------------------- #


def build_preview(doc: Document) -> str:
    by_no = {c.no: c for c in doc.chapters}
    total = len(doc.chapters)
    css = (ASSETS / "preview.css").read_text(encoding="utf-8")
    js = (ASSETS / "preview.js").read_text(encoding="utf-8")

    # ---- sidebar ----
    side_groups = []
    for b in doc.bagian:
        items = "\n".join(
            f'        <li><a href="#ch-{n:02d}" data-no="{n:02d}">'
            f"<span class=\"nav-no\">{n:02d}</span>"
            f'<span class="nav-title">{by_no[n].display_title}</span></a></li>'
            for n in b.numbers
            if n in by_no
        )
        side_groups.append(
            f"""      <details class="nav-group" open>
        <summary><span class="nav-roman">{b.roman}</span>{html.escape(b.name)}</summary>
        <ul>
{items}
        </ul>
      </details>"""
        )

    # ---- beranda ----
    stats = [
        (str(total), "bab kanon"),
        (str(len(doc.bagian)), "bagian"),
        (num(doc.tables_total), "tabel"),
        (num(sum(c.subs for c in doc.chapters)), "subbagian"),
    ]
    stat_html = "\n".join(
        f'        <li class="stat"><span class="stat-num">{n}</span>'
        f'<span class="stat-label">{l}</span></li>'
        for n, l in stats
    )
    cards = "\n".join(
        f"""      <section class="bagian" id="bagian-{b.roman.lower()}">
        <h3 class="bagian-title"><span class="bagian-no">{b.roman}</span>{html.escape(b.name)}</h3>
        <ul class="cards">
{chr(10).join(
    f'          <li><a href="#ch-{n:02d}"><span class="card-no">Bab {n:02d}</span>'
    f'<span class="card-title">{by_no[n].display_title}</span>'
    f'<span class="card-meta">{by_no[n].subs} subbagian · {by_no[n].tables} tabel</span></a></li>'
    for n in b.numbers if n in by_no
)}
        </ul>
      </section>"""
        for b in doc.bagian
    )

    quote = inline(doc.quote) if doc.quote else ""

    # ---- bab ----
    chapters_html = []
    for c in doc.chapters:
        chapters_html.append(
            f"""  <article class="chapter" id="ch-{c.no:02d}" data-no="{c.no:02d}" data-title="{html.escape(c.title_plain)}" hidden>
    {chapter_crumb(c, total, "preview")}
    <h1 class="chapter-title"><span class="chapter-no">Bab {c.no:02d}</span>{c.display_title}</h1>
    {infobox(c, total)}
    <div class="tm-body">
{c.body}
    </div>
    {chapter_nav(c, by_no, "preview")}
  </article>"""
        )

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(strip_md_bold(doc.title).title())} — Pratinjau Kanon</title>
<meta name="description" content="{html.escape(strip_md_bold(doc.subtitle))}">
<style>
{css}
</style>
<noscript><style>.chapter[hidden] {{ display: block; }}</style></noscript>
</head>
<body>
<a class="skip" href="#isi">Lompat ke isi</a>
<header class="topbar">
  <button class="icon-btn" id="btn-menu" aria-label="Buka daftar isi" aria-expanded="false">
    <span></span><span></span><span></span>
  </button>
  <a class="brand" href="#beranda">
    <span class="brand-name">Jianghu Tiga Meterai</span>
    <span class="brand-sub">Ensiklopedia Kanon</span>
  </a>
  <div class="topbar-actions">
    <button class="icon-btn" id="btn-theme" aria-label="Ganti tema" title="Ganti tema terang/gelap">
      <span class="theme-dot"></span>
    </button>
  </div>
</header>

<div class="shell">
  <aside class="sidebar" id="sidebar">
    <div class="search">
      <input type="search" id="search" placeholder="Cari bab, tokoh, istilah…" autocomplete="off" aria-label="Cari">
      <p class="search-hint"><kbd>/</kbd> untuk mencari · <kbd>Esc</kbd> untuk menutup</p>
    </div>
    <nav class="nav" id="nav">
      <p class="nav-home-link"><a href="#beranda">Beranda kanon</a></p>
{chr(10).join(side_groups)}
      <p class="nav-empty" id="nav-empty" hidden>Tidak ada bab yang cocok.</p>
    </nav>
  </aside>

  <main class="content" id="isi">
    <section class="home" id="beranda">
      <header class="hero">
        <p class="hero-kicker">Ensiklopedia dunia wuxia</p>
        <h1 class="hero-title">{inline(doc.title)}</h1>
        <p class="hero-sub">{inline(doc.subtitle)}</p>
        <p class="hero-meta">{html.escape(doc.meta)}</p>
        {f'<blockquote class="hero-quote">{quote}</blockquote>' if quote else ''}
      </header>

      <ul class="stats">
{stat_html}
      </ul>

      <section class="section">
        <h2>Tentang dunia</h2>
        <div class="prose">
{doc.intro}
        </div>
      </section>

      <section class="section">
        <h2>Peta bagian</h2>
        <div class="prose">
{doc.peta}
        </div>
      </section>

      <section class="section">
        <h2>Daftar bab</h2>
        <p class="section-lead">Seluruh {total} bab kanon, disusun menurut {len(doc.bagian)} bagian.</p>
{cards}
      </section>

      <div class="note">
{doc.catatan}
      </div>
      <p class="foot">Dokumen fiktif. Seluruh nama, angka, bahan, dan peristiwa dibuat untuk dunia cerita.</p>
    </section>

{chr(10).join(chapters_html)}
  </main>
</div>

<script>
{js}
</script>
</body>
</html>
"""


# --------------------------------------------------------------------------- #
#  Situs statis untuk GitHub Pages
# --------------------------------------------------------------------------- #
#
# Keluaran ``site/`` memakai alamat relatif sehingga bekerja baik sebagai
# halaman proyek (…github.io/<repo>/) maupun halaman pengguna (…github.io/).
# Setiap bab menjadi satu halaman statis di ``<slug>/index.html``: bisa
# ditautkan, dibagikan, dan dibuka tanpa JavaScript. Bilah samping berisi
# pencarian judul bab dari indeks kecil yang disisipkan di beranda.

SLUG_RE = re.compile(r"[^a-z0-9]+")
SLUG_MAX = 72


def chapter_slug(c: Chapter) -> str:
    """Alamat halaman bab: ``bab-01-landasan-dan-batas-dunia``."""
    base = f"bab-{c.no:02d}-" + slugify(c.title_plain)
    base = re.sub(r"-{2,}", "-", base)
    return base[:SLUG_MAX].rstrip("-")


def chapter_slugs(chapters: list[Chapter]) -> dict[int, str]:
    """Slug unik per bab; nomor bab sudah membuatnya berbeda."""
    slugs: dict[int, str] = {}
    seen: set[str] = set()
    for c in chapters:
        slug, k = chapter_slug(c), 2
        while slug in seen:
            slug, k = f"{chapter_slug(c)}-{k}", k + 1
        seen.add(slug)
        slugs[c.no] = slug
    return slugs


def pages_base() -> str:
    owner, repo = GITHUB_REPO.split("/")
    return f"https://{owner}.github.io/{repo}/"


def absolute_url(path: str) -> str:
    return pages_base() + path


SITE_FAVICON = (
'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="10" fill="#9d2b20"/>
<rect x="6" y="6" width="52" height="52" rx="6" fill="none" stroke="#e6c07a" stroke-width="2"/>
<g fill="#f6f1e6">
<rect x="17" y="19" width="30" height="6" rx="2"/>
<rect x="17" y="29" width="30" height="6" rx="2"/>
<rect x="17" y="39" width="30" height="6" rx="2"/>
</g>
</svg>
'''
)


def site_topbar(prefix: str) -> str:
    return f"""<header class="topbar">
  <button class="icon-btn" id="btn-menu" aria-label="Buka daftar isi" aria-expanded="false">
    <span></span><span></span><span></span>
  </button>
  <a class="brand" href="{prefix}">
    <span class="brand-name">Jianghu Tiga Meterai</span>
    <span class="brand-sub">Ensiklopedia Kanon</span>
  </a>
  <div class="topbar-actions">
    <button class="icon-btn" id="btn-theme" aria-label="Ganti tema" title="Ganti tema terang/gelap">
      <span class="theme-dot"></span>
    </button>
  </div>
</header>"""


def site_nav(doc: Document, slugs: dict[int, str], prefix: str, current: int | None = None) -> str:
    """Daftar bab per bagian untuk bilah samping."""
    by_no = {c.no: c for c in doc.chapters}
    blocks = []
    for b in doc.bagian:
        items = "\n".join(
            f'          <li><a href="{prefix}{slugs[n]}/" data-no="{n:02d}"'
            + (' class="active" aria-current="page"' if n == current else "")
            + f"><span class=\"nav-no\">{n:02d}</span>"
            f'<span class="nav-title">{by_no[n].display_title}</span></a></li>'
            for n in b.numbers
            if n in by_no
        )
        blocks.append(
            f"""        <details class="nav-group" open>
          <summary><span class="nav-roman">{b.roman}</span>{html.escape(b.name)}</summary>
          <ul>
{items}
          </ul>
        </details>"""
        )
    return "\n".join(blocks)


def site_sidebar(
    doc: Document, slugs: dict[int, str], prefix: str, current: int | None = None
) -> str:
    return f"""  <aside class="sidebar" id="sidebar">
    <div class="search">
      <input type="search" id="search" placeholder="Cari bab, tokoh, istilah…" autocomplete="off" aria-label="Cari bab">
      <p class="search-hint"><kbd>/</kbd> untuk mencari · <kbd>Esc</kbd> untuk menutup</p>
    </div>
    <nav class="nav" id="nav">
      <p class="nav-home-link"><a href="{prefix}">Beranda kanon</a></p>
{site_nav(doc, slugs, prefix, current)}
      <p class="nav-empty" id="nav-empty" hidden>Tidak ada bab yang cocok.</p>
    </nav>
  </aside>"""


def site_page(
    *,
    depth: int,
    title: str,
    body: str,
    doc: Document,
    slugs: dict[int, str],
    canonical_path: str,
    current: int | None = None,
    description: str = "",
    body_class: str = "",
) -> str:
    """Bungkus satu halaman situs menjadi HTML lengkap.

    ``depth`` = jumlah tingkat folder dari akar situs (0 untuk beranda,
    1 untuk halaman bab), dipakai untuk menyusun alamat relatif.
    """
    prefix = "../" * depth if depth else "./"
    canonical = absolute_url(canonical_path)
    description = description or "Ensiklopedia dunia wuxia Jianghu Tiga Meterai."
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#9d2b20">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body{f' class="{body_class}"' if body_class else ''}>
<a class="skip" href="#isi">Lompat ke isi</a>
{site_topbar(prefix)}

<div class="shell">
{site_sidebar(doc, slugs, prefix, current)}
  <main class="content" id="isi">
{body}
  </main>
</div>

<script src="{prefix}assets/app.js"></script>
</body>
</html>
"""


def chapter_toc(c: Chapter) -> str:
    """Daftar isi kecil di atas badan bab (h2; h3 bila h2 terlalu sedikit)."""
    for level in (2, 3):
        found = re.findall(
            rf'<h{level}\s+id="([^"]+)"[^>]*>(.*?)</h{level}>', c.body, re.S
        )
        if len(found) >= 4:
            break
    else:
        return ""
    if len(found) > 24:
        found = found[:24]
    items = "\n".join(
        f'      <li><a href="#{hid}">{inline(title)}</a></li>' for hid, title in found
    )
    return f"""    <details class="chapter-toc" open>
      <summary>Di halaman ini · {len(found)} subbagian</summary>
      <ol>
{items}
      </ol>
    </details>
"""


def site_chapter_body(
    doc: Document, c: Chapter, by_no: dict[int, Chapter], slugs: dict[int, str], total: int
) -> str:
    toc = chapter_toc(c)
    bag_id = c.bagian_label.replace("Bagian", "").strip().lower()
    return f"""  <p class="breadcrumb"><a href="../">Beranda</a><span class="crumb-sep">›</span><a href="../#bagian-{bag_id}">{c.bagian_label} — {html.escape(c.bagian_name)}</a><span class="crumb-sep">›</span><span>Bab {c.no:02d}</span></p>
  <article class="chapter">
    <h1 class="chapter-title"><span class="chapter-no">Bab {c.no:02d} · {c.bagian_label}</span>{c.display_title}</h1>
{toc}    {infobox(c, total)}
    <div class="tm-body">
{c.body}
    </div>
    {chapter_nav(c, by_no, "site", slugs)}
  </article>"""


def build_site_beranda(doc: Document) -> str:
    by_no = {c.no: c for c in doc.chapters}
    total = len(doc.chapters)
    stats = [
        (str(total), "bab kanon"),
        (str(len(doc.bagian)), "bagian"),
        (num(doc.tables_total), "tabel"),
        (num(sum(c.subs for c in doc.chapters)), "subbagian"),
        (num(sum(c.words for c in doc.chapters)), "kata"),
    ]
    stat_html = "\n".join(
        f'        <li class="stat"><span class="stat-num">{n}</span>'
        f'<span class="stat-label">{l}</span></li>'
        for n, l in stats
    )
    cards = "\n".join(
        f"""      <section class="bagian" id="bagian-{b.roman.lower()}">
        <h2 class="bagian-title"><span class="bagian-no">{b.roman}</span>{html.escape(b.name)}</h2>
        <ul class="cards">
{chr(10).join(
    f'          <li><a href="{chapter_slug(by_no[n])}/"><span class="card-no">Bab {n:02d}</span>'
    f'<span class="card-title">{by_no[n].display_title}</span>'
    f'<span class="card-meta">{by_no[n].subs} subbagian · {by_no[n].tables} tabel</span></a></li>'
    for n in b.numbers if n in by_no
)}
        </ul>
      </section>"""
        for b in doc.bagian
    )
    quote = inline(doc.quote) if doc.quote else ""
    return f"""    <section class="home" id="beranda">
      <header class="hero">
        <p class="hero-kicker">Ensiklopedia dunia wuxia</p>
        <h1 class="hero-title">{inline(doc.title)}</h1>
        <p class="hero-sub">{inline(doc.subtitle)}</p>
        <p class="hero-meta">{html.escape(doc.meta)}</p>
        {f'<blockquote class="hero-quote">{quote}</blockquote>' if quote else ''}
        <p class="hero-cta"><a class="hero-btn" href="#daftar-bab">Lihat seluruh {total} bab</a></p>
      </header>

      <ul class="stats">
{stat_html}
      </ul>

      <section class="section" id="tentang">
        <h2>Tentang dunia</h2>
        <div class="prose">
{doc.intro}
        </div>
      </section>

      <section class="section" id="peta-bagian">
        <h2>Peta bagian</h2>
        <div class="prose">
{doc.peta}
        </div>
      </section>

      <section class="section" id="daftar-bab">
        <h2>Daftar bab</h2>
        <p class="section-lead">Seluruh {total} bab kanon, disusun menurut {len(doc.bagian)} bagian. Tekan judul bab untuk membuka halamannya.</p>
{cards}
      </section>

      <div class="note">
{doc.catatan}
      </div>
      <p class="foot">Dokumen fiktif. Seluruh nama, angka, bahan, dan peristiwa dibuat untuk dunia cerita.</p>
    </section>"""


ROOT_REDIRECT = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Jianghu Tiga Meterai — Ensiklopedia Kanon</title>
<link rel="canonical" href="{base}site/">
<meta http-equiv="refresh" content="0; url=site/">
<meta name="robots" content="noindex">
</head>
<body>
<p>Situs kanon ada di <a href="site/">site/</a>.</p>
</body>
</html>
"""


def build_site(doc: Document) -> None:
    """Tulis seluruh situs statis ke ``site/`` (aman bila dijalankan ulang)."""
    by_no = {c.no: c for c in doc.chapters}
    total = len(doc.chapters)
    slugs = chapter_slugs(doc.chapters)
    css = (ASSETS / "site.css").read_text(encoding="utf-8")
    js = (ASSETS / "site.js").read_text(encoding="utf-8")

    # mulai dari bersih supaya slug lama tidak tertinggal
    if OUT_SITE.exists():
        shutil.rmtree(OUT_SITE)
    (OUT_SITE / "assets").mkdir(parents=True)

    (OUT_SITE / "assets" / "style.css").write_text(css, encoding="utf-8")
    (OUT_SITE / "assets" / "app.js").write_text(js, encoding="utf-8")
    (OUT_SITE / "assets" / "favicon.svg").write_text(SITE_FAVICON, encoding="utf-8")
    (OUT_SITE / ".nojekyll").write_text("", encoding="utf-8")

    # beranda
    (OUT_SITE / "index.html").write_text(
        site_page(
            depth=0,
            title=f"{strip_md_bold(doc.title).title()} — Ensiklopedia Kanon",
            body=build_site_beranda(doc),
            doc=doc,
            slugs=slugs,
            canonical_path="",
            description=strip_md_bold(doc.subtitle),
        ),
        encoding="utf-8",
    )

    # satu halaman per bab
    for c in doc.chapters:
        slug = slugs[c.no]
        folder = OUT_SITE / slug
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(
            site_page(
                depth=1,
                title=f"Bab {c.no:02d} — {c.title_plain} · Jianghu Tiga Meterai",
                body=site_chapter_body(doc, c, by_no, slugs, total),
                doc=doc,
                slugs=slugs,
                canonical_path=f"{slug}/",
                current=c.no,
                description=f"Bab {c.no:02d} — {c.title_plain}. {c.bagian_label} — {c.bagian_name}.",
                body_class="chapter-page",
            ),
            encoding="utf-8",
        )

    # sitemap + robots untuk mesin pencari
    urls = [f"  <url><loc>{absolute_url('')}</loc></url>"]
    urls += [f"  <url><loc>{absolute_url(slugs[c.no] + '/')}</loc></url>" for c in doc.chapters]
    (OUT_SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n",
        encoding="utf-8",
    )
    (OUT_SITE / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + absolute_url("sitemap.xml") + "\n",
        encoding="utf-8",
    )

    # halaman 404 (alamat tidak dikenal) -> kembali ke beranda
    (OUT_SITE / "404.html").write_text(
        site_page(
            depth=0,
            title="Halaman tidak ditemukan · Jianghu Tiga Meterai",
            body="""    <section class="section">
      <h1>Halaman tidak ditemukan</h1>
      <p>Alamat ini tidak ada di situs kanon. Kembali ke <a href="./">beranda</a>
      atau cari bab lewat bilah samping.</p>
    </section>""",
            doc=doc,
            slugs=slugs,
            canonical_path="404.html",
            description="Halaman tidak ditemukan.",
        ),
        encoding="utf-8",
    )

    # akar repositori: arahkan ke situs bila Pages melayani dari akar main
    (ROOT / "index.html").write_text(
        ROOT_REDIRECT.format(base=pages_base()), encoding="utf-8"
    )


# --------------------------------------------------------------------------- #
#  Panduan
# --------------------------------------------------------------------------- #

PANDUAN = """# Panduan memasang kanon **Jianghu Tiga Meterai** di Fandom

Paket ini berisi HTML siap tempel untuk wiki Fandom (MediaWiki). Tidak ada
JavaScript, tidak ada `<style>`, dan tidak ada berkas luar — semuanya bisa
ditempel apa adanya lewat **editor sumber (source / wikitext)**.

Alasannya dipisah per bab: satu halaman MediaWiki dibatasi ± 2 MB, sedangkan
seluruh kanon ± 1,4 MB teks (lebih dari 2 MB setelah menjadi HTML). Halaman per
bab juga lebih mudah ditautkan, dicari, dan disunting.

---

## 1. Isi paket

| Berkas | Isi | Dipakai untuk |
|---|---|---|
| `beranda.html` | Halaman utama: kutipan, ringkasan dunia, peta bagian, dan tautan ke 100 bab | Halaman **Beranda** |
| `bab-01.html` … `bab-100.html` | Satu bab per berkas | Satu halaman wiki per bab |
| `mediawiki-common.css` | Gaya tampilan (opsional) | `MediaWiki:Common.css` |
| `PANDUAN-PASANG.md` | Berkas ini | — |

Judul halaman harus sama persis dengan yang dipakai tautan di `beranda.html`:

```
Bab 01 - Landasan dan batas dunia
Bab 02 - Bentang benua dan perjalanan
...
Bab 100 - Kalender Kehidupan 1 TM - 360 Hari dalam Setahun
```

Tidak perlu mengetik judul manual: cukup klik tautan merah di Beranda
(langkah 4).

---

## 2. Pasang CSS (sekali saja, butuh hak admin)

1. Buka `MediaWiki:Common.css` di wiki Anda:
   `https://<wiki>.fandom.com/wiki/MediaWiki:Common.css`
2. Tempel seluruh isi `mediawiki-common.css`, lalu simpan.
3. Muat ulang dengan Ctrl+F5.

Tanpa CSS pun halaman tetap terbaca: tabel memakai kelas `wikitable` bawaan
Fandom. CSS hanya menambah kartu daftar bab, kotak info, warna judul, dan
penanda bagian.

---

## 3. Buat halaman Beranda

1. Buka `https://<wiki>.fandom.com/wiki/Beranda` (atau halaman depan wiki).
2. **Edit** → pilih **Source editing / Sunting sumber** — jangan editor visual.
3. Tempel seluruh isi `beranda.html`, lalu simpan.

---

## 4. Buat 100 halaman bab

Cara paling aman adalah lewat **tautan merah di Beranda**:

1. Setelah Beranda tersimpan, semua tautan bab berwarna merah (belum ada).
2. Klik tautan **Bab 01** → editor terbuka dengan judul yang tepat.
3. **Sebelum mengetik**, pindah ke tab **Source / Sunting sumber**.
4. Tempel isi `bab-01.html`, simpan.
5. Ulangi untuk bab 02–100.

Karena judul halaman dibuat oleh tautan, tidak ada risiko salah ketik.
Alternatif: buka `...?action=edit` pada tiap judul, tempel, simpan.

---

## 5. Aturan penting saat menempel

- **Selalu mode sumber/wikitext.** Editor visual akan membuang sebagian besar HTML.
- Paket ini tidak memuat `<head>`, `<style>`, `<script>`, atau `<iframe>` — kalau
  Anda menambahkannya sendiri, MediaWiki akan menghapusnya.
- Baris `[[Kategori:Bab]]` di akhir setiap halaman menambahkan kategori otomatis.
  Untuk wiki berbahasa Inggris, ganti menjadi `[[Category:Chapters]]`.
- Tautan memakai alamat relatif (`Bab_01_-_Landasan_dan_batas_dunia`), sehingga
  benar di `/wiki/` maupun `/id/wiki/`. Bila wiki Anda memakai
  `index.php?title=`, lakukan pencarian-ganti `href="` menjadi `href="/wiki/`
  pada berkas HTML sebelum menempel.

---

## 6. Batas teknis Fandom

| Hal | Batas / perilaku |
|---|---|
| Ukuran halaman | ± 2 MB. Bab terbesar (51) ± 150 KB — aman. |
| `<style>`, `<script>`, `<iframe>` | Ditolak MediaWiki; gaya hanya lewat Common.css. |
| `class` khusus (`tm-…`) | Diizinkan, tetapi baru berfungsi setelah CSS dipasang. |
| Tabel lebar | Dibungkus `<div class="tm-table-wrap">` agar bisa digeser. |
| Subjudul | Berupa `<h2>`–`<h5>` biasa. MediaWiki hanya membuat daftar isi & tautan sunting dari sintaks `== Judul ==` (lihat bagian 7). |

---

## 7. Menyesuaikan

**Ganti nama halaman.** Bila Anda ingin judul lain (misalnya `Bab 01` saja),
lakukan pencarian-ganti pada `beranda.html` dan berkas bab, lalu sesuaikan nama
halaman di wiki. Pola tautan: `Bab_01_-_Landasan_dan_batas_dunia`.

**Warna dan tipografi.** Semua warna memakai variabel di bagian atas
`mediawiki-common.css`:

```css
.tm-page,
.tm-beranda {
  --tm-ink: #1b1814;
  --tm-red: #9d2b20;
  --tm-jade: #2c6a58;
  --tm-gold: #b3893c;
}
```

**Infobox.** Setiap halaman bab memuat kotak info (bagian, subbagian, tabel,
kata). Hapus blok `<table class="wikitable tm-infobox">…</table>` bila tidak
diinginkan.

**Navigasi.** Tombol "sebelumnya / berikutnya" ada di `<div class="tm-nav">`
paling bawah setiap halaman; boleh dihapus atau diganti.

**Daftar isi otomatis MediaWiki.** MediaWiki hanya membangun daftar isi
(termasuk tautan "sunting" per bagian) dari sintaks wikitext `== Judul ==`.
Bila Anda menginginkannya, ubah setiap `<h2 id="…">Judul</h2>` menjadi
`== Judul ==`:

```bash
cd fandom
sed -i -E 's|<h2 id="[^"]*">(.*)</h2>|= \1 =|g' bab-*.html
```

Perintah ini aman untuk berkas ini karena setiap judul berada pada satu baris.
Tanpa langkah ini pun halaman tetap normal: judul tampil, jangkar `id` bekerja,
hanya tidak muncul di kotak daftar isi.

---

## 8. Memeriksa hasil

- Buka satu bab di ponsel: tabel harus bisa digeser ke samping.
- Setiap subbagian tampil sebagai judul; tautan navigasi bawah harus menuju bab
  sebelum/sesudahnya.
- Buka `preview/index.html` di komputer untuk melihat seluruh kanon sekaligus
  sebelum diunggah (termasuk pencarian dan mode gelap).
- Atau buka situs GitHub Pages repositori ini, yang memuat kanon yang sama:
  <https://trikastain.github.io/Three-Meterai/>

---

## 9. Membangun ulang

Bila isi markdown berubah:

```bash
python3 -m venv .venv
.venv/bin/pip install mistune
.venv/bin/python tools/build_fandom.py
```

Seluruh berkas di `fandom/` dan `preview/` dihasilkan ulang dari markdown —
jangan menyunting hasilnya secara manual.
"""


# --------------------------------------------------------------------------- #
#  Main
# --------------------------------------------------------------------------- #


def main() -> None:
    doc = parse_document(SOURCE)
    by_no = {c.no: c for c in doc.chapters}
    OUT_FANDOM.mkdir(exist_ok=True)
    OUT_PREVIEW.mkdir(exist_ok=True)

    # bersihkan keluaran lama agar tidak ada berkas yatim
    for old in OUT_FANDOM.glob("bab-*.html"):
        old.unlink()
    for old in OUT_FANDOM.glob("*.html"):
        old.unlink()

    # beranda
    (OUT_FANDOM / "beranda.html").write_text(build_beranda(doc), encoding="utf-8")

    # per bab
    for c in doc.chapters:
        (OUT_FANDOM / f"bab-{c.no:02d}.html").write_text(
            build_chapter_page(doc, c), encoding="utf-8"
        )

    # css + panduan
    css = (ASSETS / "fandom.css").read_text(encoding="utf-8")
    (OUT_FANDOM / "mediawiki-common.css").write_text(css, encoding="utf-8")
    (OUT_FANDOM / "PANDUAN-PASANG.md").write_text(PANDUAN, encoding="utf-8")

    # pratinjau
    (OUT_PREVIEW / "index.html").write_text(build_preview(doc), encoding="utf-8")

    # situs GitHub Pages
    build_site(doc)

    # ringkasan
    missing = [n for n in range(1, len(doc.chapters) + 1) if n not in by_no]
    stats = {
        "bab": len(doc.chapters),
        "bagian": len(doc.bagian),
        "subbagian": sum(c.subs for c in doc.chapters),
        "tabel": doc.tables_total,
        "kata": sum(c.words for c in doc.chapters),
        "bab_tanpa_bagian": missing,
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(
        f"Keluaran: {OUT_FANDOM} ({len(doc.chapters) + 3} berkas), {OUT_PREVIEW}, {OUT_SITE}"
    )


if __name__ == "__main__":
    main()
