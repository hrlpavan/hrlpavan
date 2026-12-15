#!/usr/bin/env python3
"""Generate Apple HIG Liquid Glass Bento GitHub Telemetry SVGs (Light & Dark)."""
import argparse
import datetime
import json
import math
import os
import subprocess
import urllib.request

QUERY = """
{
  user(login: "hrlpavan") {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        stargazerCount
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
  }
}
"""


def fetch_stats(json_path=None):
    if json_path and os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY}).encode("utf-8"),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "hrlpavan-apple-telemetry"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    out = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={QUERY}"], text=True)
    return json.loads(out)


def compute_streaks(weeks):
    days = []
    for w in weeks:
        for d in w["contributionDays"]:
            days.append((d["date"], d["contributionCount"]))
    days.sort(key=lambda x: x[0])

    longest = 0
    cur = 0
    for _, c in days:
        if c > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    # Active streak (allow today to be 0 if day hasn't ended yet, count backwards from latest non-zero if today is 0)
    active = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        active += 1
        idx -= 1
    return active, longest, days


def aggregate_languages(repos):
    totals = {}
    colors = {}
    for repo in repos:
        for edge in repo.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            size = edge["size"]
            col = edge["node"].get("color") or "#0A84FF"
            totals[name] = totals.get(name, 0) + size
            colors[name] = col
    grand = max(1, sum(totals.values()))
    items = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:6]
    return [(name, (sz / grand) * 100.0, colors[name]) for name, sz in items]


def render_svg(stats, dark=False):
    user = stats["data"]["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    commits = cc["totalCommitContributions"]
    prs = cc["totalPullRequestContributions"]
    issues = cc["totalIssueContributions"]
    contributed_repos = cc["totalRepositoriesWithContributedCommits"]
    stars = sum(r["stargazerCount"] for r in user["repositories"]["nodes"])

    active_streak, longest_streak, days = compute_streaks(cal["weeks"])
    langs = aggregate_languages(user["repositories"]["nodes"])

    # Theme tokens
    if dark:
        bg_base = "#090C12"
        mesh_a, mesh_b, mesh_c = "#0F294A", "#0A3A70", "#131C2E"
        card_fill = "rgba(26, 31, 42, 0.72)"
        card_stroke = "rgba(255, 255, 255, 0.14)"
        ink_primary = "#F5F5F7"
        ink_secondary = "#A1A6B3"
        ink_tertiary = "#737987"
        divider = "rgba(255, 255, 255, 0.08)"
        accent = "#389CFF"
        cell_colors = ["rgba(255,255,255,0.06)", "#0E3A6E", "#005EC4", "#0A84FF", "#64B5FF"]
    else:
        bg_base = "#F5F7FB"
        mesh_a, mesh_b, mesh_c = "#D6EAFF", "#B8DCFF", "#EBF3FF"
        card_fill = "rgba(255, 255, 255, 0.78)"
        card_stroke = "rgba(255, 255, 255, 0.92)"
        ink_primary = "#16181D"
        ink_secondary = "#5E636E"
        ink_tertiary = "#808691"
        divider = "rgba(0, 32, 80, 0.08)"
        accent = "#0066D6"
        cell_colors = ["rgba(0, 32, 80, 0.06)", "#B6DBFF", "#5CADFF", "#0A84FF", "#0051B3"]

    W, H = 980, 446
    # Heatmap grid (last 52 weeks x 7 days)
    weeks = cal["weeks"][-52:]
    max_c = max(1, max(d["contributionCount"] for w in weeks for d in w["contributionDays"]))

    def cell_color(c):
        if c <= 0:
            return cell_colors[0]
        r = math.log1p(c) / math.log1p(max_c)
        if r < 0.30:
            return cell_colors[1]
        if r < 0.55:
            return cell_colors[2]
        if r < 0.78:
            return cell_colors[3]
        return cell_colors[4]

    cells_svg = []
    gx0, gy0 = 42, 74
    cell_s, cell_gap = 13.5, 3.7
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w["contributionDays"]):
            cx = gx0 + wi * (cell_s + cell_gap)
            cy = gy0 + di * (cell_s + cell_gap)
            col = cell_color(d["contributionCount"])
            cells_svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_s}" height="{cell_s}" rx="3.5" fill="{col}"/>')

    # Language bar + 2-col legend
    bar_x, bar_y, bar_w, bar_h = 682, 294, 252, 10
    total_pct = max(0.01, sum(p for _, p, _ in langs))
    lang_bars = []
    cur_bx = bar_x
    for idx_l, (name, pct, col) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx_l == len(langs) - 1:
            seg_w = (bar_x + bar_w) - cur_bx
        lang_bars.append(f'<rect x="{cur_bx:.1f}" y="{bar_y}" width="{max(2.0, seg_w):.1f}" height="{bar_h}" fill="{col}"/>')
        cur_bx += seg_w

    lang_legend = []
    for i, (name, pct, col) in enumerate(langs):
        col_i = i % 2
        row_i = i // 2
        lx = 682 + col_i * 128
        ly = 330 + row_i * 28
        lang_legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{col}"/>')
        lang_legend.append(f'<text x="{lx + 15}" y="{ly}" font-size="12" font-weight="500" fill="{ink_primary}">{name} <tspan fill="{ink_secondary}">{pct:.1f}%</tspan></text>')

    now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%b %d, %Y")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">
  <defs>
    <style>
      text {{ font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Segoe UI", Roboto, sans-serif; }}
    </style>
    <radialGradient id="mesh1" cx="0.82" cy="0.18" r="0.65">
      <stop offset="0%" stop-color="{mesh_b}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{bg_base}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mesh2" cx="0.18" cy="0.85" r="0.65">
      <stop offset="0%" stop-color="{mesh_a}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{bg_base}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="appleBlue" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0A84FF"/>
      <stop offset="52%" stop-color="#0071E3"/>
      <stop offset="100%" stop-color="#004AA8"/>
    </linearGradient>
    <linearGradient id="glassSheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="outerClip"><rect width="{W}" height="{H}" rx="28"/></clipPath>
    <clipPath id="langBarClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>
  </defs>

  <g clip-path="url(#outerClip)">
    <rect width="{W}" height="{H}" fill="{bg_base}"/>
    <rect width="{W}" height="{H}" fill="url(#mesh1)"/>
    <rect width="{W}" height="{H}" fill="url(#mesh2)"/>

    <!-- Top Heatmap Bento Card -->
    <rect x="20" y="20" width="940" height="190" rx="22" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>
    <text x="42" y="52" font-size="11.5" font-weight="700" letter-spacing="1.1" fill="{accent}">CONTRIBUTION TELEMETRY</text>
    <text x="938" y="52" font-size="12" font-weight="600" text-anchor="end" fill="{ink_secondary}">{total_contrib:,} contributions · Updated {now_str}</text>
    {''.join(cells_svg)}

    <!-- Bottom Left: Apple System Blue Hero Streak Card -->
    <rect x="20" y="226" width="300" height="200" rx="22" fill="url(#appleBlue)"/>
    <rect x="20" y="226" width="300" height="100" rx="22" fill="url(#glassSheen)"/>
    <rect x="20.6" y="226.6" width="298.8" height="198.8" rx="21.4" stroke="rgba(255,255,255,0.34)" stroke-width="1.2"/>
    <text x="44" y="258" font-size="11" font-weight="700" letter-spacing="1.1" fill="rgba(255,255,255,0.86)">ACTIVE STREAK</text>
    <text x="44" y="324" font-size="52" font-weight="700" letter-spacing="-1.5" fill="#FFFFFF">{active_streak} <tspan font-size="22" font-weight="600" fill="rgba(255,255,255,0.88)">days</tspan></text>
    <line x1="44" y1="354" x2="296" y2="354" stroke="rgba(255,255,255,0.20)" stroke-width="1"/>
    <text x="44" y="382" font-size="12.5" font-weight="500" fill="rgba(255,255,255,0.86)">Longest Streak</text>
    <text x="296" y="382" font-size="12.5" font-weight="700" text-anchor="end" fill="#FFFFFF">{longest_streak} days</text>
    <text x="44" y="405" font-size="12.5" font-weight="500" fill="rgba(255,255,255,0.86)">Total (12M)</text>
    <text x="296" y="405" font-size="12.5" font-weight="700" text-anchor="end" fill="#FFFFFF">{total_contrib:,}</text>

    <!-- Bottom Middle: Engineering Activity -->
    <rect x="338" y="226" width="302" height="200" rx="22" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>
    <text x="362" y="258" font-size="11" font-weight="700" letter-spacing="1.1" fill="{accent}">GITHUB ACTIVITY</text>
    <text x="362" y="294" font-size="13.5" font-weight="500" fill="{ink_secondary}">Commits (12M)</text>
    <text x="616" y="294" font-size="14" font-weight="700" text-anchor="end" fill="{ink_primary}">{commits:,}</text>
    <line x1="362" y1="306" x2="616" y2="306" stroke="{divider}" stroke-width="1"/>
    <text x="362" y="328" font-size="13.5" font-weight="500" fill="{ink_secondary}">Contributed Repos</text>
    <text x="616" y="328" font-size="14" font-weight="700" text-anchor="end" fill="{ink_primary}">{contributed_repos}</text>
    <line x1="362" y1="340" x2="616" y2="340" stroke="{divider}" stroke-width="1"/>
    <text x="362" y="362" font-size="13.5" font-weight="500" fill="{ink_secondary}">Stars Earned</text>
    <text x="616" y="362" font-size="14" font-weight="700" text-anchor="end" fill="{ink_primary}">{stars}</text>
    <line x1="362" y1="374" x2="616" y2="374" stroke="{divider}" stroke-width="1"/>
    <text x="362" y="396" font-size="13.5" font-weight="500" fill="{ink_secondary}">PRs &amp; Issues</text>
    <text x="616" y="396" font-size="14" font-weight="700" text-anchor="end" fill="{ink_primary}">{prs} PRs · {issues} Issues</text>

    <!-- Bottom Right: Language Distribution -->
    <rect x="658" y="226" width="302" height="200" rx="22" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>
    <text x="682" y="258" font-size="11" font-weight="700" letter-spacing="1.1" fill="{accent}">LANGUAGE MIX</text>
    <g clip-path="url(#langBarClip)">{''.join(lang_bars)}</g>
    {''.join(lang_legend)}
  </g>
</svg>'''
    return svg


def render_header_svg(stats, dark=False):
    user = stats["data"]["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    active_streak, _, _ = compute_streaks(cal["weeks"])

    if dark:
        bg_base = "#090C12"
        mesh_a, mesh_b = "#0F294A", "#0A3A70"
        card_fill = "rgba(26, 31, 42, 0.72)"
        card_stroke = "rgba(255, 255, 255, 0.14)"
        pill_fill = "rgba(255, 255, 255, 0.08)"
        pill_stroke = "rgba(255, 255, 255, 0.18)"
        ink_primary = "#F5F5F7"
        ink_secondary = "#A1A6B3"
        accent = "#389CFF"
    else:
        bg_base = "#F5F7FB"
        mesh_a, mesh_b = "#D6EAFF", "#B8DCFF"
        card_fill = "rgba(255, 255, 255, 0.80)"
        card_stroke = "rgba(255, 255, 255, 0.94)"
        pill_fill = "rgba(255, 255, 255, 0.86)"
        pill_stroke = "rgba(0, 32, 80, 0.08)"
        ink_primary = "#16181D"
        ink_secondary = "#5E636E"
        accent = "#0066D6"

    W, H = 980, 196
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">
  <defs>
    <style>
      text {{ font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Segoe UI", Roboto, sans-serif; }}
    </style>
    <radialGradient id="hMesh1" cx="0.86" cy="0.18" r="0.62">
      <stop offset="0%" stop-color="{mesh_b}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{bg_base}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hMesh2" cx="0.12" cy="0.88" r="0.58">
      <stop offset="0%" stop-color="{mesh_a}" stop-opacity="0.70"/>
      <stop offset="100%" stop-color="{bg_base}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hBlue" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0A84FF"/>
      <stop offset="55%" stop-color="#0071E3"/>
      <stop offset="100%" stop-color="#004AA8"/>
    </linearGradient>
    <clipPath id="hClip"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  </defs>

  <g clip-path="url(#hClip)">
    <rect width="{W}" height="{H}" fill="{bg_base}"/>
    <rect width="{W}" height="{H}" fill="url(#hMesh1)"/>
    <rect width="{W}" height="{H}" fill="url(#hMesh2)"/>

    <rect x="16" y="16" width="948" height="164" rx="20" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>

    <!-- Top Left Identity -->
    <text x="42" y="54" font-size="11" font-weight="700" letter-spacing="1.1" fill="{accent}">SYSTEMS ARCHITECT · HRL INTERNATIONAL</text>
    <text x="42" y="92" font-size="32" font-weight="700" letter-spacing="-0.8" fill="{ink_primary}">Pavan Kumar S <tspan font-size="18" font-weight="500" fill="{ink_secondary}">@hrlpavan</tspan></text>

    <!-- Top Right Verified Capsule -->
    <rect x="742" y="42" width="196" height="32" rx="16" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <circle cx="760" cy="58" r="4.5" fill="#30D158"/>
    <text x="772" y="62.5" font-size="12" font-weight="600" fill="{ink_primary}">Verified: Pavan Kumar S</text>

    <!-- Bottom Apple Liquid Glass Capsule Pills -->
    <rect x="42" y="122" width="192" height="34" rx="17" fill="url(#hBlue)"/>
    <text x="138" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="#FFFFFF">GitLab Level 4 · 11,371 pts</text>

    <rect x="246" y="122" width="166" height="34" rx="17" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <text x="329" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="{ink_primary}">{active_streak}-Day Active Streak</text>

    <rect x="424" y="122" width="218" height="34" rx="17" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <text x="533" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="{ink_primary}">GitLab Highlight · Oct 2026</text>

    <rect x="654" y="122" width="214" height="34" rx="17" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <text x="761" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="{ink_primary}">41 Merged MRs · {total_contrib:,} Contrib</text>
  </g>
</svg>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="Optional cached GraphQL JSON")
    ap.add_argument("--out-dir", default="assets")
    args = ap.parse_args()

    stats = fetch_stats(args.json)
    os.makedirs(args.out_dir, exist_ok=True)
    for dark, name in [(False, "apple-telemetry-light.svg"), (True, "apple-telemetry-dark.svg")]:
        p = os.path.join(args.out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(render_svg(stats, dark=dark))
        print("Wrote", p)
    for dark, name in [(False, "apple-profile-header-light.svg"), (True, "apple-profile-header-dark.svg")]:
        p = os.path.join(args.out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(render_header_svg(stats, dark=dark))
        print("Wrote", p)


if __name__ == "__main__":
    main()
