import hashlib
import os
import re
from html import escape
from pathlib import Path

IGNORE_DIRS = {".git", ".github", "node_modules", "assets"}
IGNORE_FILES = {"index.html", ".nojekyll", "ga-snippet.html", "404.html"}

PALETTES = [
    ("#6366f1", "#ec4899", "#f59e0b"),
    ("#0ea5e9", "#10b981", "#6366f1"),
    ("#f97316", "#ef4444", "#eab308"),
    ("#8b5cf6", "#06b6d4", "#3b82f6"),
    ("#14b8a6", "#84cc16", "#06b6d4"),
]


def humanize_title(rel_path: str) -> str:
    stem = Path(rel_path).stem
    stem = re.sub(r"[-_]+", " ", stem).strip()
    return stem.title() if stem else rel_path


def make_game_svg(seed_text: str, title: str) -> str:
    digest = hashlib.md5(seed_text.encode("utf-8")).hexdigest()
    c1, c2, c3 = PALETTES[int(digest[:2], 16) % len(PALETTES)]
    x1 = 35 + (int(digest[2:4], 16) % 190)
    y1 = 25 + (int(digest[4:6], 16) % 70)
    r1 = 18 + (int(digest[6:8], 16) % 24)
    x2 = 50 + (int(digest[8:10], 16) % 180)
    y2 = 30 + (int(digest[10:12], 16) % 65)
    angle = int(digest[12:14], 16) % 360
    badge = escape(title[:2].upper() if title else "GM")

    return f"""<svg class="thumb-svg" viewBox="0 0 280 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="g_{digest[:8]}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c1}" />
      <stop offset="100%" stop-color="{c2}" />
    </linearGradient>
  </defs>
  <rect width="280" height="120" fill="url(#g_{digest[:8]})" />
  <circle cx="{x1}" cy="{y1}" r="{r1}" fill="{c3}" fill-opacity="0.35" />
  <rect x="{x2 - 18}" y="{y2 - 18}" width="36" height="36" rx="8"
        transform="rotate({angle} {x2} {y2})"
        fill="#ffffff" fill-opacity="0.2" />
  <circle cx="140" cy="60" r="24" fill="#0f172a" fill-opacity="0.35" />
  <text x="140" y="67" text-anchor="middle" fill="#ffffff"
        font-family="system-ui, sans-serif" font-size="18" font-weight="800" letter-spacing="1">{badge}</text>
</svg>"""


def collect_html(folder_name: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    folder = Path(folder_name)
    if not folder.exists():
        return items

    for root, dirs, filenames in os.walk(folder):
        dirs[:] = sorted(
            d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")
        )
        for fname in sorted(filenames):
            if fname in IGNORE_FILES or fname.startswith("."):
                continue
            if not fname.lower().endswith(".html"):
                continue

            rel_path = os.path.normpath(os.path.join(root, fname)).replace("\\", "/")
            if rel_path.startswith("./"):
                rel_path = rel_path[2:]

            content = Path(rel_path).read_text(encoding="utf-8", errors="ignore")
            title_match = re.search(
                r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL
            )
            raw_title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
            display_title = raw_title or humanize_title(rel_path)

            items.append(
                {
                    "path": rel_path,
                    "title": display_title,
                    "svg": make_game_svg(rel_path, display_title),
                }
            )

    return items


def generate_index_html() -> None:
    games = collect_html("games")
    utilz = collect_html("utilz")

    games_html = "\n".join(
        f"""      <a class="card game-card" href="{escape(item['path'])}">
        <div class="thumb">{item['svg']}</div>
        <div class="card-body">
          <div class="card-title">{escape(item['title'])}</div>
          <div class="card-path">{escape(item['path'])}</div>
        </div>
      </a>"""
        for item in games
    ) or '      <p class="empty">אין כרגע משחקים בתיקיית games.</p>'

    utilz_html = "\n".join(
        f"""      <a class="card util-card" href="{escape(item['path'])}">
        <div class="util-badge">UTIL</div>
        <div class="card-body">
          <div class="card-title">{escape(item['title'])}</div>
          <div class="card-path">{escape(item['path'])}</div>
        </div>
      </a>"""
        for item in utilz
    ) or '      <p class="empty">אין כרגע כלים בתיקיית utilz.</p>'

    html = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Games &amp; Utilz</title>
  <style>
    :root {{
      --bg: #0b1020;
      --surface: #131b33;
      --surface-hover: #1a2544;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --border: rgba(148, 163, 184, 0.16);
      --accent: #818cf8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top, #172242 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
    }}
    .container {{
      max-width: 1040px;
      margin: 0 auto;
      padding: 2.5rem 1.25rem 4rem;
    }}
    header {{ margin-bottom: 2.5rem; }}
    header h1 {{ margin: 0 0 0.4rem; font-size: 2rem; letter-spacing: -0.02em; }}
    header p {{ margin: 0; color: var(--muted); }}
    section {{ margin-bottom: 2.75rem; }}
    .section-header {{
      display: flex;
      align-items: center;
      gap: 0.6rem;
      margin-bottom: 1.15rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid var(--border);
    }}
    .section-header h2 {{ margin: 0; font-size: 1.3rem; }}
    .count {{
      font-size: 0.8rem;
      color: var(--muted);
      background: rgba(255, 255, 255, 0.06);
      padding: 0.15rem 0.55rem;
      border-radius: 999px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
      gap: 1rem;
    }}
    .card {{
      display: flex;
      flex-direction: column;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
      text-decoration: none;
      color: inherit;
      transition: transform 0.16s ease, background 0.16s ease, border-color 0.16s ease;
    }}
    .card:hover {{
      transform: translateY(-3px);
      background: var(--surface-hover);
      border-color: var(--accent);
    }}
    .thumb {{ width: 100%; aspect-ratio: 7 / 3; overflow: hidden; }}
    .thumb-svg {{ width: 100%; height: 100%; display: block; }}
    .util-card {{
      flex-direction: row;
      align-items: center;
      padding: 0.9rem 1rem;
      gap: 0.85rem;
    }}
    .util-badge {{
      flex: 0 0 auto;
      font-family: ui-monospace, SFMono-Regular, monospace;
      font-size: 0.72rem;
      font-weight: 700;
      color: #a5b4fc;
      background: rgba(129, 140, 248, 0.14);
      border: 1px solid rgba(129, 140, 248, 0.3);
      padding: 0.45rem 0.55rem;
      border-radius: 8px;
    }}
    .card-body {{ padding: 0.85rem 1rem; min-width: 0; }}
    .util-card .card-body {{ padding: 0; }}
    .card-title {{
      font-weight: 650;
      font-size: 1rem;
      margin-bottom: 0.25rem;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .card-path {{
      font-size: 0.78rem;
      color: var(--muted);
      direction: ltr;
      text-align: right;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .empty {{ color: var(--muted); font-size: 0.95rem; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>ארגז כלים ומשחקים</h1>
      <p>משחקונים, ניסויים וכלים שימושיים</p>
    </header>

    <section>
      <div class="section-header">
        <h2>משחקים</h2>
        <span class="count">{len(games)}</span>
      </div>
      <div class="grid">
{games_html}
      </div>
    </section>

    <section>
      <div class="section-header">
        <h2>כלים שימושיים (utilz)</h2>
        <span class="count">{len(utilz)}</span>
      </div>
      <div class="grid">
{utilz_html}
      </div>
    </section>
  </div>
</body>
</html>
"""

    Path("index.html").write_text(html, encoding="utf-8")


def inject_ga_snippet(snippet_path: str = "assets/ga-snippet.html") -> None:
    snippet_file = Path(snippet_path)
    if not snippet_file.exists():
        print(f"Skipped GA injection (missing snippet): {snippet_file}")
        return

    snippet = snippet_file.read_text(encoding="utf-8").strip("\n")
    pattern = re.compile(r"(<head\b[^>]*>)", re.IGNORECASE)

    for html_file in sorted(Path(".").rglob("*.html")):
        normalized = html_file.as_posix().lstrip("./")
        if normalized == snippet_path or any(part.startswith(".") for part in html_file.parts):
            continue

        content = html_file.read_text(encoding="utf-8")
        new_content, count = pattern.subn(rf"\1\n{snippet}", content, count=1)
        if count > 0:
            html_file.write_text(new_content, encoding="utf-8")
            print(f"Injected into: {html_file}")
        else:
            print(f"Skipped (no <head>): {html_file}")


def main() -> None:
    generate_index_html()
    inject_ga_snippet()


if __name__ == "__main__":
    main()
