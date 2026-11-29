#!/usr/bin/env python3
"""Generate catalogue.html (Neo Blythe release list) for dollzukan.com.

Data source : catalogue-all.csv in the Blythe project files (never edited
              by hand here; every name/date/price comes from the CSV).
Style source: index.html — its <style> blocks and SVG icon defs are reused
              verbatim so the catalogue page always matches the site design.

Usage: python3 build_catalogue.py [path-to-catalogue-all.csv]
Output: catalogue.html next to this script.
"""
import csv
import html as htmllib
import re
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CSV = Path(
    "/home/hatch/workspace/goals/blythe-doll-information-site"
    "/files/blythe-project/catalogue-all.csv"
)

EXTRA_CSS = """
      /* ---------- catalogue page (generated) ---------- */
      .sub-nav.cat-nav4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
      .cat-year-nav {
        display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 8px;
      }
      .cat-year-nav a {
        display: inline-flex; align-items: center;
        padding: 5px 14px;
        border: 1px solid var(--line); border-radius: 999px;
        background: var(--surface);
        font-size: 0.82rem; font-weight: 700; letter-spacing: 0.06em;
        color: var(--violet); text-decoration: none;
        font-variant-numeric: tabular-nums;
      }
      .cat-year-nav a:hover { border-color: var(--gold); color: var(--ink); }
      .cat-year { margin-top: 40px; }
      .cat-year:first-of-type { margin-top: 28px; }
      .cat-table-wrap {
        overflow-x: auto;
        border: 1px solid var(--line);
        border-radius: var(--radius);
        background: var(--surface);
      }
      table.cat-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
      }
      .cat-table th {
        text-align: left;
        font-size: 0.7rem; letter-spacing: 0.24em; font-weight: 700;
        color: var(--ink-faint);
        padding: 12px 16px 8px;
        border-bottom: 1px solid var(--line);
        white-space: nowrap;
      }
      .cat-table th.price, .cat-table td.price { text-align: right; }
      .cat-table td {
        padding: 10px 16px;
        border-bottom: 1px dashed var(--line);
        vertical-align: top;
      }
      .cat-table tr:last-child td { border-bottom: none; }
      .cat-table td.name { white-space: nowrap; font-weight: 700; }
      .cat-table td.name .en-name {
        display: block;
        font-size: 0.74rem; font-weight: 500; color: var(--ink-faint);
        letter-spacing: 0.02em;
      }
      .cat-table td.date { white-space: nowrap; color: var(--ink-soft); font-variant-numeric: tabular-nums; }
      .cat-table td.price { white-space: nowrap; font-variant-numeric: tabular-nums; }
      .cat-table td.price .tax { font-size: 0.72rem; color: var(--ink-faint); margin-left: 4px; }
      .cat-table td .tag-note { margin-left: 8px; vertical-align: 2px; }
      .cat-note { font-size: 0.8rem; color: var(--ink-soft); margin: 14px 0 0; }
"""


def esc(s: str) -> str:
    return htmllib.escape(s.strip(), quote=True)


def fmt_date(raw: str) -> str:
    raw = raw.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if m:
        return f"{m.group(1)}年{int(m.group(2))}月{int(m.group(3))}日"
    m = re.fullmatch(r"(\d{4})-(\d{2})", raw)
    if m:
        return f"{m.group(1)}年{int(m.group(2))}月"
    m = re.fullmatch(r"(\d{4})", raw)
    if m:
        return f"{m.group(1)}年"
    return raw  # unknown format: show as recorded, never invent


def fmt_price(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    try:
        return f"{int(raw):,}円"
    except ValueError:
        return esc(raw)


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    index_html = (HERE / "index.html").read_text(encoding="utf-8")

    styles = re.findall(r"<style>.*?</style>", index_html, flags=re.S)
    assert styles, "no <style> blocks found in index.html"
    defs_match = re.search(
        r'<svg width="0" height="0".*?</svg>', index_html, flags=re.S
    )
    assert defs_match, "SVG icon defs not found in index.html"
    svg_defs = defs_match.group(0)

    with csv_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows, "catalogue CSV is empty"

    by_year: "OrderedDict[str, list[dict]]" = OrderedDict()
    for r in rows:
        year = r["発売日"].strip()[:4]
        by_year.setdefault(year, []).append(r)
    years_desc = sorted(by_year.keys(), reverse=True)
    for y in years_desc:
        by_year[y].sort(key=lambda r: r["発売日"].strip())

    year_min, year_max = min(by_year), max(by_year)
    total = len(rows)

    year_chips = "\n            ".join(
        f'<a href="#year-{y}">{y}年</a>' for y in years_desc
    )

    sections = []
    for y in years_desc:
        trs = []
        for r in by_year[y]:
            wa = r["商品名(和名)"].strip()
            en = r["英語名"].strip()
            if wa and wa != "未確認":
                name_html = esc(wa)
                if en and en != wa:
                    name_html += f'<span class="en-name">{esc(en)}</span>'
            else:
                name_html = esc(en)
            if "要確認" in r["確認状態"]:
                name_html += '<span class="tag-note">要確認</span>'
            tax = r["税表記"].strip()
            tax_html = (
                f'<span class="tax">（{esc(tax)}）</span>' if tax in ("税込", "税抜") else ""
            )
            trs.append(
                "              <tr>"
                f'<td class="name">{name_html}</td>'
                f'<td class="date">{esc(fmt_date(r["発売日"]))}</td>'
                f'<td class="price">{fmt_price(r["定価(円)"])}{tax_html}</td>'
                "</tr>"
            )
        sections.append(
            f'''        <div class="cat-year" id="year-{y}">
          <div class="section-head">
            <h2 class="decol">{y}年</h2>
            <span class="en">{len(by_year[y])} ITEMS</span>
          </div>
          <div class="cat-table-wrap">
            <table class="cat-table">
              <thead><tr><th>商品名</th><th>発売日</th><th class="price">定価</th></tr></thead>
              <tbody>
{chr(10).join(trs)}
              </tbody>
            </table>
          </div>
        </div>'''
        )

    page = f"""<!doctype html>
<html lang="ja">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light dark" />
    <link rel="icon" type="image/svg+xml" href="favicon.svg" />
    <title>カタログ｜ドール図鑑</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Hina+Mincho&family=Kaisei+Decol:wght@400;500;700&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap"
      rel="stylesheet"
    />
{chr(10).join(styles)}
    <style>{EXTRA_CSS}    </style>
  </head>
  <body>
    {svg_defs}

    <main>
      <div class="sub-header">
        <div class="sub-header-top"><a class="back-link" href="index.html">← トップへ戻る</a><span class="page-crumb">CATALOGUE</span></div>
        <div class="sub-tile-head">
          <span class="sub-tile-icon"><svg width="30" height="30" aria-hidden="true"><use href="#ic-book"/></svg></span>
          <div>
            <h1 class="sub-tile-title">カタログ</h1>
            <p class="sub-tile-en">CATALOGUE</p>
            <p class="sub-tile-desc">ネオブライスの発売一覧をまとめたページです</p>
          </div>
        </div>
        <nav class="sub-nav cat-nav4" aria-label="ページ移動">
          <a class="sub-nav-tile" href="index.html"><span class="sub-nav-icon"><svg width="18" height="18" aria-hidden="true"><use href="#ic-rose"/></svg></span>トップ</a>
          <a class="sub-nav-tile" href="index.html#/calendar"><span class="sub-nav-icon"><svg width="18" height="18" aria-hidden="true"><use href="#ic-cal"/></svg></span>締切カレンダー</a>
          <a class="sub-nav-tile" href="index.html#/market"><span class="sub-nav-icon"><svg width="18" height="18" aria-hidden="true"><use href="#ic-chart"/></svg></span>相場記録</a>
          <a class="sub-nav-tile" href="index.html#/guide"><span class="sub-nav-icon"><svg width="18" height="18" aria-hidden="true"><use href="#ic-eye"/></svg></span>見分けガイド</a>
        </nav>
      </div>

      <section class="section">
        <p class="section-lede">ネオブライス全{total}件（{year_min}年〜{year_max}年）の発売一覧です。価格は発売時の定価で、税表記が確認できたものは併記しています。和名が未確認のものは英語名のみで表示しています。</p>
        <nav class="cat-year-nav" aria-label="年別ジャンプ">
            {year_chips}
        </nav>
        <p class="cat-note">「要確認」の印がある項目は、出典の間で情報が一致していない、または確認が済んでいない項目です。</p>
{chr(10).join(sections)}
      </section>
    </main>

    <footer>
      <div class="footer-inner">
        <span class="footer-brand">ドール図鑑</span>
        <nav class="footer-links" aria-label="フッターメニュー">
          <a href="index.html#/about">運営者情報</a>
        </nav>
        <div class="lang-switch" role="group" aria-label="表示言語">
          <span class="lang-current" aria-current="true">日本語</span>
          <span class="lang-sep" aria-hidden="true">|</span>
          <span class="lang-soon" aria-disabled="true">EN<span class="lang-soon-tag">準備中</span></span>
        </div>
        <p>dollzukan.com ／ 本サイトは個人運営の非公式ファンサイトです。製品名・ブランド名は各権利者の商標です。価格と日程は確認日時点の情報です。</p>
      </div>
    </footer>
  </body>
</html>
"""
    out = HERE / "catalogue.html"
    out.write_text(page, encoding="utf-8")
    print(f"catalogue.html written: {total} rows, years {year_min}-{year_max}")


if __name__ == "__main__":
    main()
