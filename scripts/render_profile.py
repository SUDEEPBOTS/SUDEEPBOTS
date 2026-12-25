#!/usr/bin/env python3
"""Render modern dark & light adaptive SVG profile cards for SUDEEPBOTS.

Uses only Python standard library so it runs anywhere (local or GitHub Actions)
with zero third-party dependencies.
"""

from __future__ import annotations

import html
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USER", "SUDEEPBOTS")
OUT_DIR = Path(__file__).resolve().parent.parent / "profile" / "cards"

FEATURED_REPOS = [
    {
        "name": "VCFighter-Rust",
        "desc": "Multi-client Telegram VC & real-time 128k Opus DSP engine in Rust.",
        "tags": ["Rust", "Ferogram", "NTgCalls"],
        "accent": "violet",
    },
    {
        "name": "velox-bot",
        "desc": "Bot API 10.1 Rich Messages portal, D1 key manager & AI assistant.",
        "tags": ["Rust", "Cloudflare D1", "AI"],
        "accent": "blue",
    },
    {
        "name": "py-calls",
        "desc": "Turbo drop-in py-tgcalls 0.9.7 fork with inbuilt Velox API client.",
        "tags": ["Python", "PyPI", "fastvc"],
        "accent": "emerald",
    },
    {
        "name": "fastvc",
        "desc": "Ultra-fast Telegram VC streaming engine with Rust PyO3 prebuffer.",
        "tags": ["Rust", "PyO3", "WebRTC"],
        "accent": "amber",
    },
    {
        "name": "velox-client",
        "desc": "Official async Rust SDK for the Velox Media API.",
        "tags": ["Rust", "Tokio", "MIT"],
        "accent": "blue",
    },
    {
        "name": "wirefetch",
        "desc": "High-throughput pure Rust HTTP/2 networking SDK with N-API bindings.",
        "tags": ["Rust", "HTTP/2", "N-API"],
        "accent": "violet",
    },
]

STACK_GROUPS = [
    ("LANGUAGES", ["Rust", "Python", "Go", "C++", "TypeScript", "Java"]),
    ("TELEGRAM & MEDIA", ["Ferogram", "NTgCalls", "Pyrogram", "FFmpeg", "Opus", "Bot API 10.1"]),
    ("EDGE & DATA", ["Cloudflare Workers", "D1 / SQLite", "MongoDB", "Redis", "PostgreSQL"]),
    ("INFRA & RUNTIME", ["Tokio", "Axum", "Docker", "Linux", "GitHub Actions", "Git"]),
]

LINKS = [
    ("yukiapi", "Velox API", "yukiapi.site", "https://yukiapi.site", "blue"),
    ("yukisbox", "Yukisbox", "yukisbox.com", "https://yukisbox.com", "emerald"),
    ("channel", "Updates", "@HellfireDevs", "https://t.me/HellfireDevs", "violet"),
    ("telegram", "Contact", "@SUDEEPBOTS", "https://t.me/SUDEEPBOTS", "amber"),
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "bg2": "#161b22",
        "panel": "#11161d",
        "border": "#262c36",
        "border_soft": "#1f242c",
        "text": "#f0f6fc",
        "sub": "#9198a1",
        "muted": "#6e7681",
        "pill_bg": "#161b22",
        "pill_border": "#30363d",
        "blue": "#58a6ff",
        "emerald": "#3fb950",
        "violet": "#a371f7",
        "amber": "#f0883e",
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "glow_opacity": "0.14",
        "grid_opacity": "0.06",
    },
    "light": {
        "bg": "#ffffff",
        "bg2": "#f6f8fa",
        "panel": "#f6f8fa",
        "border": "#d0d7de",
        "border_soft": "#e5e9ee",
        "text": "#1f2328",
        "sub": "#59636e",
        "muted": "#6e7781",
        "pill_bg": "#f3f5f7",
        "pill_border": "#d0d7de",
        "blue": "#0969da",
        "emerald": "#1a7f37",
        "violet": "#8250df",
        "amber": "#bc4c00",
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "glow_opacity": "0.08",
        "grid_opacity": "0.05",
    },
}

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def fmt_num(n: int) -> str:
    return f"{n:,}"


def gh_json(url: str, token: str | None, method: str = "GET", body: dict | None = None) -> dict:
    headers = {"User-Agent": "SUDEEPBOTS-profile-renderer", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def fetch_profile_data(token: str | None) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        name
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: STARGAZERS, direction: DESC}) {
          totalCount
          nodes {
            name
            stargazerCount
            forkCount
            primaryLanguage { name color }
            languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name color } }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays { contributionCount date }
            }
          }
        }
      }
    }
    """
    gql = gh_json("https://api.github.com/graphql", token, method="POST", body={"query": query, "variables": {"login": USERNAME}})
    u = gql["data"]["user"]
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    longest = tmp = 0
    for d in days:
        if d["contributionCount"] > 0:
            tmp += 1
            if tmp > longest:
                longest = tmp
        else:
            tmp = 0

    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i == 0:
            continue
        else:
            break

    repo_nodes = u["repositories"]["nodes"]
    total_stars = sum(r["stargazerCount"] for r in repo_nodes)

    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    for r in repo_nodes:
        for edge in r["languages"]["edges"]:
            nm = edge["node"]["name"]
            lang_bytes[nm] = lang_bytes.get(nm, 0) + edge["size"]
            if edge["node"].get("color"):
                lang_colors[nm] = edge["node"]["color"]

    # Top 6 languages by byte share + Other
    ranked = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    total_b = sum(lang_bytes.values()) or 1
    langs = []
    used = 0
    for nm, b in ranked[:5]:
        pct = round(b * 100.0 / total_b, 1)
        used += b
        langs.append((nm, pct, lang_colors.get(nm, "#8b949e")))
    rem = max(0, total_b - used)
    if rem > 0:
        langs.append(("Other", round(rem * 100.0 / total_b, 1), "#6e7681"))

    # Map stars/forks for featured repos
    repo_meta = {}
    for repo in FEATURED_REPOS:
        nm = repo["name"]
        try:
            rd = gh_json(f"https://api.github.com/repos/{USERNAME}/{nm}", token)
            repo_meta[nm] = (rd.get("stargazers_count", 0), rd.get("forks_count", 0))
        except Exception:
            repo_meta[nm] = (0, 0)

    # Fetch latest commit per flagship repo for live ship log
    ship_log = []
    for repo in FEATURED_REPOS[:5]:
        nm = repo["name"]
        try:
            cs = gh_json(f"https://api.github.com/repos/{USERNAME}/{nm}/commits?per_page=1", token)
            if cs:
                c = cs[0]["commit"]
                date_str = c["author"]["date"][:10]
                msg = c["message"].splitlines()[0].strip()
                if len(msg) > 64:
                    msg = msg[:61] + "..."
                ship_log.append((date_str, nm, msg))
        except Exception:
            pass
    ship_log.sort(key=lambda x: x[0], reverse=True)
    ship_log = ship_log[:4]

    return {
        "name": (u.get("name") or "SUDEEP MANDAL").strip(),
        "login": u["login"],
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": total_stars,
        "contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "current_streak": current,
        "longest_streak": longest,
        "date_start": days[0]["date"] if days else "",
        "date_end": days[-1]["date"] if days else "",
        "weeks": weeks[-52:],
        "langs": langs,
        "repo_meta": repo_meta,
        "ship_log": ship_log,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_hero(data: dict, t: dict, tid: str) -> str:
    w, h = 900, 210
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="SUDEEP MANDAL - Systems, Bots &amp; Edge Infrastructure">
  <defs>
    <radialGradient id="g1-{tid}" cx="15%" cy="0%" r="70%">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2-{tid}" cx="90%" cy="100%" r="60%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent-{tid}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="50%" stop-color="{t['violet']}"/>
      <stop offset="100%" stop-color="{t['emerald']}"/>
    </linearGradient>
    <pattern id="grid-{tid}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['sub']}" stroke-opacity="{t['grid_opacity']}" stroke-width="1"/>
    </pattern>
    <style>
      .pulse-{tid} {{ animation: pulse-{tid} 2.2s ease-in-out infinite; }}
      @keyframes pulse-{tid} {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="16" fill="url(#grid-{tid})"/>
  <rect width="{w}" height="{h}" rx="16" fill="url(#g1-{tid})"/>
  <rect width="{w}" height="{h}" rx="16" fill="url(#g2-{tid})"/>
  <rect x="0" y="0" width="{w}" height="3" rx="1.5" fill="url(#accent-{tid})"/>

  <!-- Top status pill -->
  <rect x="34" y="28" width="166" height="26" rx="13" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <circle class="pulse-{tid}" cx="50" cy="41" r="4" fill="{t['emerald']}"/>
  <text x="62" y="45" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['sub']}">@{esc(data['login'])} · ONLINE</text>

  <!-- Right corner meta -->
  <text x="{w - 34}" y="45" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">INDIA · UPDATED {esc(data['updated_at'])}</text>

  <!-- Main Heading -->
  <text x="34" y="106" font-family="{FONT_SANS}" font-size="42" font-weight="800" letter-spacing="-1.2" fill="{t['text']}">{esc(data['name'])}</text>
  <text x="34" y="138" font-family="{FONT_SANS}" font-size="16" font-weight="400" fill="{t['sub']}">Rust Systems Engineer  ·  Telegram MTProto &amp; WebRTC  ·  Edge Media APIs</text>

  <!-- Highlight badges -->
  <g transform="translate(34, 158)">
    <rect x="0" y="0" width="136" height="26" rx="8" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <circle cx="14" cy="13" r="3.5" fill="{t['amber']}"/>
    <text x="25" y="17" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['text']}">{fmt_num(data['contributions'])} / yr</text>

    <rect x="146" y="0" width="122" height="26" rx="8" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <circle cx="160" cy="13" r="3.5" fill="{t['blue']}"/>
    <text x="171" y="17" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['text']}">{data['repos']} Repos</text>

    <rect x="278" y="0" width="152" height="26" rx="8" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <circle cx="292" cy="13" r="3.5" fill="{t['emerald']}"/>
    <text x="303" y="17" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['text']}">{data['longest_streak']}d Best Streak</text>

    <rect x="440" y="0" width="120" height="26" rx="8" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <circle cx="454" cy="13" r="3.5" fill="{t['violet']}"/>
    <text x="465" y="17" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['text']}">{data['followers']} Followers</text>
  </g>
</svg>'''


def render_activity(data: dict, t: dict, tid: str) -> str:
    w, h = 900, 152
    rows = []
    colors = [t["emerald"], t["blue"], t["violet"], t["amber"]]
    for i, (dt, repo, msg) in enumerate(data["ship_log"]):
        y = 66 + i * 22
        col = colors[i % len(colors)]
        rows.append(
            f'<circle cx="38" cy="{y - 4}" r="3" fill="{col}"/>'
            f'<text x="52" y="{y}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{esc(dt)}</text>'
            f'<text x="142" y="{y}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{col}">{esc(repo)}</text>'
            f'<text x="272" y="{y}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["sub"]}">{esc(msg)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Recent shipping log">
  <rect width="{w}" height="{h}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="0" y="0" width="{w}" height="38" rx="14" fill="{t['bg2']}"/>
  <rect x="0" y="24" width="{w}" height="14" fill="{t['bg2']}"/>
  <line x1="0" y1="38" x2="{w}" y2="38" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="24" cy="19" r="5" fill="#ff5f56"/>
  <circle cx="42" cy="19" r="5" fill="#ffbd2e"/>
  <circle cx="60" cy="19" r="5" fill="#27c93f"/>
  <text x="82" y="23" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['sub']}">recent-ship-log  —  live commits</text>
  {''.join(rows)}
</svg>'''


def render_stack(t: dict, tid: str) -> str:
    w, h = 900, 198
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech stack">',
        f'<rect width="{w}" height="{h}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>',
        f'<text x="28" y="32" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["muted"]}">TECH STACK &amp; INFRASTRUCTURE</text>',
    ]
    accent_cycle = [t["blue"], t["violet"], t["emerald"], t["amber"]]
    for row_i, (label, items) in enumerate(STACK_GROUPS):
        y = 58 + row_i * 34
        parts.append(
            f'<text x="28" y="{y + 15}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["sub"]}">{esc(label)}</text>'
        )
        x = 180
        ac = accent_cycle[row_i % len(accent_cycle)]
        for item in items:
            pw = max(62, int(len(item) * 7.2 + 28))
            parts.append(
                f'<rect x="{x}" y="{y - 2}" width="{pw}" height="24" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
                f'<circle cx="{x + 11}" cy="{y + 10}" r="2.6" fill="{ac}"/>'
                f'<text x="{x + 20}" y="{y + 14}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(item)}</text>'
            )
            x += pw + 8
    parts.append("</svg>")
    return "\n".join(parts)


def render_stats(data: dict, t: dict, tid: str) -> str:
    w, h = 442, 212
    metrics = [
        ("CONTRIBUTIONS", fmt_num(data["contributions"]), t["emerald"]),
        ("COMMITS", fmt_num(data["commits"]), t["blue"]),
        ("PULL REQUESTS", fmt_num(data["prs"]), t["violet"]),
        ("PUBLIC REPOS", fmt_num(data["repos"]), t["amber"]),
        ("STARS (TOP 100)", fmt_num(data["stars"]), t["amber"]),
        ("FOLLOWERS", fmt_num(data["followers"]), t["blue"]),
    ]
    cells = []
    for i, (lbl, val, col) in enumerate(metrics):
        cx = 24 + (i % 3) * 136
        cy = 56 + (i // 3) * 72
        cells.append(
            f'<rect x="{cx}" y="{cy}" width="126" height="60" rx="10" fill="{t["panel"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<circle cx="{cx + 14}" cy="{cy + 18}" r="3" fill="{col}"/>'
            f'<text x="{cx + 24}" y="{cy + 21}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["muted"]}">{esc(lbl)}</text>'
            f'<text x="{cx + 14}" y="{cy + 46}" font-family="{FONT_SANS}" font-size="21" font-weight="800" fill="{t["text"]}">{esc(val)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub stats">
  <rect width="{w}" height="{h}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">GITHUB METRICS</text>
  <text x="{w - 24}" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t['emerald']}">● LIVE</text>
  {''.join(cells)}
</svg>'''


def render_langs(data: dict, t: dict, tid: str) -> str:
    w, h = 442, 212
    bar_x, bar_y, bar_w, bar_h = 24, 58, 394, 14
    segs = []
    cur_x = bar_x
    for i, (nm, pct, col) in enumerate(data["langs"]):
        sw = max(4, round(bar_w * (pct / 100.0)))
        if i == len(data["langs"]) - 1:
            sw = max(2, (bar_x + bar_w) - cur_x)
        segs.append(f'<rect x="{cur_x}" y="{bar_y}" width="{sw}" height="{bar_h}" fill="{col}"/>')
        cur_x += sw

    legend = []
    for i, (nm, pct, col) in enumerate(data["langs"]):
        lx = 24 + (i % 2) * 200
        ly = 104 + (i // 2) * 32
        legend.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 18}" y="{ly}" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{t["text"]}">{esc(nm)}</text>'
            f'<text x="{lx + 178}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["sub"]}">{pct:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Language distribution">
  <defs>
    <clipPath id="bar-{tid}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/></clipPath>
  </defs>
  <rect width="{w}" height="{h}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">TOP LANGUAGES</text>
  <text x="{w - 24}" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t['sub']}">BYTE SHARE</text>
  <g clip-path="url(#bar-{tid})">{''.join(segs)}</g>
  {''.join(legend)}
</svg>'''


def render_streak(data: dict, t: dict, tid: str) -> str:
    w, h = 900, 198
    # Mini 52-week contribution heatmap on the right, bold stats on the left
    heat_x, heat_y = 330, 56
    cell, gap = 8, 2.6
    cells = []
    for wi, wk in enumerate(data["weeks"][-52:]):
        for di, day in enumerate(wk["contributionDays"]):
            cnt = day["contributionCount"]
            lvl = 0 if cnt == 0 else (1 if cnt <= 3 else (2 if cnt <= 8 else (3 if cnt <= 18 else 4)))
            cx = heat_x + wi * (cell + gap)
            cy = heat_y + di * (cell + gap)
            cells.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{t["heat"][lvl]}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Contribution heatmap and streaks">
  <rect width="{w}" height="{h}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="28" y="32" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t['muted']}">CONTRIBUTION ACTIVITY  ({esc(data['date_start'])} → {esc(data['date_end'])})</text>
  <text x="{w - 28}" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t['emerald']}">52 WEEKS</text>

  <!-- Left stats column -->
  <g transform="translate(28, 56)">
    <text x="0" y="12" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['muted']}">TOTAL (1Y)</text>
    <text x="0" y="38" font-family="{FONT_SANS}" font-size="28" font-weight="800" fill="{t['text']}">{fmt_num(data['contributions'])}</text>

    <line x1="0" y1="54" x2="260" y2="54" stroke="{t['border_soft']}" stroke-width="1"/>

    <text x="0" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['muted']}">LONGEST STREAK</text>
    <text x="0" y="102" font-family="{FONT_SANS}" font-size="24" font-weight="800" fill="{t['emerald']}">{data['longest_streak']} days</text>

    <text x="148" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['muted']}">CURRENT</text>
    <text x="148" y="102" font-family="{FONT_SANS}" font-size="24" font-weight="800" fill="{t['blue']}">{data['current_streak']} days</text>
  </g>

  <!-- Divider -->
  <line x1="306" y1="52" x2="306" y2="168" stroke="{t['border_soft']}" stroke-width="1"/>

  <!-- Heatmap -->
  {''.join(cells)}
  <text x="{heat_x}" y="158" font-family="{FONT_MONO}" font-size="10" fill="{t['muted']}">Less</text>
  <rect x="{heat_x + 32}" y="150" width="8" height="8" rx="2" fill="{t['heat'][0]}"/>
  <rect x="{heat_x + 43}" y="150" width="8" height="8" rx="2" fill="{t['heat'][1]}"/>
  <rect x="{heat_x + 54}" y="150" width="8" height="8" rx="2" fill="{t['heat'][2]}"/>
  <rect x="{heat_x + 65}" y="150" width="8" height="8" rx="2" fill="{t['heat'][3]}"/>
  <rect x="{heat_x + 76}" y="150" width="8" height="8" rx="2" fill="{t['heat'][4]}"/>
  <text x="{heat_x + 91}" y="158" font-family="{FONT_MONO}" font-size="10" fill="{t['muted']}">More</text>
</svg>'''


def render_section_header(title: str, subtitle: str, t: dict) -> str:
    w, h = 900, 48
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <rect x="0" y="14" width="4" height="20" rx="2" fill="{t['blue']}"/>
  <text x="16" y="29" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" letter-spacing="1.4" fill="{t['text']}">{esc(title)}</text>
  <text x="{w - 4}" y="29" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">{esc(subtitle)}</text>
  <line x1="0" y1="44" x2="{w}" y2="44" stroke="{t['border_soft']}" stroke-width="1"/>
</svg>'''


def render_repo_card(repo: dict, stars: int, forks: int, t: dict, tid: str) -> str:
    w, h = 442, 134
    ac = t[repo["accent"]]
    tags_svg = []
    tx = 22
    for tag in repo["tags"]:
        tw = max(54, int(len(tag) * 6.8 + 20))
        tags_svg.append(
            f'<rect x="{tx}" y="94" width="{tw}" height="22" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{tx + tw / 2}" y="109" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t["sub"]}">{esc(tag)}</text>'
        )
        tx += tw + 8

    desc = repo["desc"]
    if len(desc) > 62:
        desc = desc[:59] + "..."

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(repo['name'])}">
  <rect width="{w}" height="{h}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="0" y="18" width="3" height="28" rx="1.5" fill="{ac}"/>
  <text x="22" y="37" font-family="{FONT_SANS}" font-size="17" font-weight="700" fill="{t['text']}">{esc(repo['name'])}</text>
  <text x="{w - 22}" y="36" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['sub']}">★ {stars}   ⑂ {forks}</text>
  <text x="22" y="68" font-family="{FONT_SANS}" font-size="12.5" fill="{t['sub']}">{esc(desc)}</text>
  {''.join(tags_svg)}
  <text x="{w - 22}" y="109" text-anchor="end" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{ac}">↗</text>
</svg>'''


def render_link_pill(title: str, sub: str, accent_key: str, t: dict) -> str:
    w, h = 216, 64
    ac = t[accent_key]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <rect width="{w}" height="{h}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="24" cy="32" r="5" fill="{ac}"/>
  <text x="40" y="28" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{t['text']}">{esc(title)}</text>
  <text x="40" y="46" font-family="{FONT_MONO}" font-size="11" fill="{t['sub']}">{esc(sub)}</text>
  <text x="{w - 18}" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="13" fill="{ac}">↗</text>
</svg>'''


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_profile_data(token)

    for mode, t in THEMES.items():
        (OUT_DIR / f"hero-{mode}.svg").write_text(render_hero(data, t, mode), encoding="utf-8")
        (OUT_DIR / f"activity-{mode}.svg").write_text(render_activity(data, t, mode), encoding="utf-8")
        (OUT_DIR / f"stack-{mode}.svg").write_text(render_stack(t, mode), encoding="utf-8")
        (OUT_DIR / f"stats-{mode}.svg").write_text(render_stats(data, t, mode), encoding="utf-8")
        (OUT_DIR / f"langs-{mode}.svg").write_text(render_langs(data, t, mode), encoding="utf-8")
        (OUT_DIR / f"streak-{mode}.svg").write_text(render_streak(data, t, mode), encoding="utf-8")
        (OUT_DIR / f"projects-header-{mode}.svg").write_text(
            render_section_header("FEATURED PROJECTS", "RUST · PYTHON · EDGE · MTPROTO", t),
            encoding="utf-8",
        )
        for i, repo in enumerate(FEATURED_REPOS, start=1):
            st, fk = data["repo_meta"].get(repo["name"], (0, 0))
            (OUT_DIR / f"repo-{i}-{mode}.svg").write_text(
                render_repo_card(repo, st, fk, t, f"{mode}-{i}"), encoding="utf-8"
            )
        for key, title, sub, _, ac in LINKS:
            (OUT_DIR / f"link-{key}-{mode}.svg").write_text(
                render_link_pill(title, sub, ac, t), encoding="utf-8"
            )

    print(
        f"Rendered {len(list(OUT_DIR.glob('*.svg')))} SVG cards for {data['login']} "
        f"(contribs={data['contributions']}, longest={data['longest_streak']}d, repos={data['repos']})"
    )


if __name__ == "__main__":
    main()
