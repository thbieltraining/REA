"""Generate the README SVG summary from the repository's Git history."""

from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "commit-activity.svg"
DAYS = 30


def main() -> None:
    raw = subprocess.check_output(
        ["git", "log", "--all", "--format=%aI%x09%an"],
        cwd=ROOT,
        text=True,
    )
    today = date.today()
    start = today - timedelta(days=DAYS - 1)
    daily: Counter[date] = Counter()
    authors: Counter[str] = Counter()

    for line in raw.splitlines():
        timestamp, author = line.split("\t", 1)
        commit_day = datetime.fromisoformat(timestamp).date()
        if start <= commit_day <= today:
            daily[commit_day] += 1
            authors[author] += 1

    values = [daily[start + timedelta(days=offset)] for offset in range(DAYS)]
    max_value = max(values, default=0)
    chart_x, chart_y, chart_w, chart_h = 40, 139, 680, 104
    gap = 5
    bar_w = (chart_w - gap * (DAYS - 1)) / DAYS
    bars = []
    for index, value in enumerate(values):
        height = 0 if max_value == 0 else max(3, chart_h * value / max_value)
        x = chart_x + index * (bar_w + gap)
        y = chart_y + chart_h - height
        color = "#39d98a" if value else "#263238"
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" '
            f'height="{height:.1f}" rx="2" fill="{color}"/>'
        )

    top_authors = authors.most_common(4)
    contributor_rows = []
    for index, (author, count) in enumerate(top_authors):
        y = 167 + index * 25
        label = escape(author)
        contributor_rows.append(
            f'<text x="758" y="{y}" class="author">{label}</text>'
            f'<text x="916" y="{y}" class="count" text-anchor="end">{count}</text>'
        )
    if not contributor_rows:
        contributor_rows.append('<text x="758" y="167" class="muted">Sem commits neste período</text>')

    total = sum(values)
    author_count = len(authors)
    first_label = start.strftime("%d %b")
    last_label = today.strftime("%d %b %Y")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="310" viewBox="0 0 960 310" role="img" aria-labelledby="title desc">
  <title id="title">Atividade de commits nos últimos 30 dias</title>
  <desc id="desc">{total} commits de {author_count} autores entre {escape(first_label)} e {escape(last_label)}.</desc>
  <style>
    text {{ font-family: Segoe UI, Arial, sans-serif; }}
    .title {{ fill: #f0f6fc; font-size: 18px; font-weight: 700; }}
    .muted {{ fill: #8b949e; font-size: 12px; }}
    .metric {{ fill: #39d98a; font-size: 28px; font-weight: 700; }}
    .metric-label {{ fill: #8b949e; font-size: 11px; letter-spacing: 1px; }}
    .author {{ fill: #c9d1d9; font-size: 13px; }}
    .count {{ fill: #39d98a; font-size: 13px; font-weight: 700; }}
  </style>
  <rect x="1" y="1" width="958" height="308" rx="12" fill="#0d1117" stroke="#30363d"/>
  <text x="32" y="38" class="title">📈 ATIVIDADE DO REPOSITÓRIO</text>
  <text x="32" y="60" class="muted">{escape(first_label)} — {escape(last_label)}</text>
  <rect x="32" y="76" width="150" height="45" rx="7" fill="#161b22" stroke="#30363d"/>
  <text x="46" y="106" class="metric">{total}</text>
  <text x="91" y="103" class="metric-label">COMMITS</text>
  <rect x="192" y="76" width="150" height="45" rx="7" fill="#161b22" stroke="#30363d"/>
  <text x="206" y="106" class="metric">{author_count}</text>
  <text x="251" y="103" class="metric-label">AUTORES</text>
  <line x1="32" y1="244" x2="720" y2="244" stroke="#30363d"/>
  {''.join(bars)}
  <text x="32" y="268" class="muted">Commits por dia</text>
  <line x1="739" y1="78" x2="739" y2="278" stroke="#30363d"/>
  <text x="758" y="105" class="title" style="font-size:14px">AUTORES MAIS ATIVOS</text>
  {''.join(contributor_rows)}
  <text x="32" y="292" class="muted">Gerado a partir do histórico Git local · execute scripts/generate_commit_chart.py para atualizar</text>
</svg>
'''
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"Gráfico atualizado: {OUTPUT.relative_to(ROOT)} ({total} commits, {author_count} autores)")


if __name__ == "__main__":
    main()
#Para atualizar o gráfico de commits, execute este script no terminal:

# python scripts/generate_commit_chart.py
# git add assets/commit-activity.svg
# git commit -m "Atualiza gráfico de atividade"
# git push

# Só fazer isso se você tiver certeza de que o histórico Git local está atualizado com o remoto, para evitar inconsistências no gráfico.