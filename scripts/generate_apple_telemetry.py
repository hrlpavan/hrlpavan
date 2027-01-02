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
    cc2027: contributionsCollection(from: "2027-01-01T00:00:00Z", to: "2027-12-31T23:59:59Z") {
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

    # Active streak: only consider dates up through today (UTC) so full-year
    # calendars with future zero-count days (e.g. 2027) still report accurately.
    today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    past_days = [d for d in days if d[0] <= today_str]
    active = 0
    idx = len(past_days) - 1
    if idx >= 0 and past_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and past_days[idx][1] > 0:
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


def render_svg(stats, dark=False, theme="blue", cc_key="contributionsCollection", year_label=None):
    user = stats["data"]["user"]
    cc = user[cc_key]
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
    if theme == "red":
        if dark:
            bg_base = "#0D080A"
            mesh_a, mesh_b = "#4A0F1C", "#7A0B24"
            card_fill = "rgba(38, 22, 26, 0.72)"
            card_stroke = "rgba(255, 255, 255, 0.14)"
            ink_primary = "#F5F5F7"
            ink_secondary = "#B3A1A6"
            divider = "rgba(255, 255, 255, 0.08)"
            accent = "#FF4D6A"
            hero_stops = ("#FF3B30", "#D7002D", "#8F001E")
            cell_colors = ["rgba(255,255,255,0.06)", "#5C1222", "#9E0B28", "#E6193C", "#FF6B81"]
        else:
            bg_base = "#FBF5F6"
            mesh_a, mesh_b = "#FFD6DE", "#FFB3C2"
            card_fill = "rgba(255, 255, 255, 0.80)"
            card_stroke = "rgba(255, 255, 255, 0.94)"
            ink_primary = "#1D1618"
            ink_secondary = "#6E5E62"
            divider = "rgba(80, 0, 18, 0.08)"
            accent = "#C40028"
            hero_stops = ("#FF453A", "#D7002D", "#9E0022")
            cell_colors = ["rgba(80,0,18,0.06)", "#FFC2CF", "#FF6E8A", "#E6193C", "#A30022"]
    elif dark:
        bg_base = "#090C12"
        mesh_a, mesh_b = "#0F294A", "#0A3A70"
        card_fill = "rgba(26, 31, 42, 0.72)"
        card_stroke = "rgba(255, 255, 255, 0.14)"
        ink_primary = "#F5F5F7"
        ink_secondary = "#A1A6B3"
        divider = "rgba(255, 255, 255, 0.08)"
        accent = "#389CFF"
        hero_stops = ("#0A84FF", "#0071E3", "#004AA8")
        cell_colors = ["rgba(255,255,255,0.06)", "#0E3A6E", "#005EC4", "#0A84FF", "#64B5FF"]
    else:
        bg_base = "#F5F7FB"
        mesh_a, mesh_b = "#D6EAFF", "#B8DCFF"
        card_fill = "rgba(255, 255, 255, 0.78)"
        card_stroke = "rgba(255, 255, 255, 0.92)"
        ink_primary = "#16181D"
        ink_secondary = "#5E636E"
        divider = "rgba(0, 32, 80, 0.08)"
        accent = "#0066D6"
        hero_stops = ("#0A84FF", "#0071E3", "#004AA8")
        cell_colors = ["rgba(0, 32, 80, 0.06)", "#B6DBFF", "#5CADFF", "#0A84FF", "#0051B3"]

    W, H = 980, 446
    # Heatmap grid: full calendar year (up to 53 cols) or rolling last 52 weeks
    if year_label:
        weeks = cal["weeks"][:53]
        gx0, gy0 = 42, 74
        cell_s, cell_gap = 13.4, 3.5
        title_text = f"CONTRIBUTION TELEMETRY · {year_label}"
        period_tag = year_label
        streak_label = f"{year_label} STREAK"
        unit_label = "day" if active_streak == 1 else "days"
        longest_unit = "day" if longest_streak == 1 else "days"
    else:
        weeks = cal["weeks"][-52:]
        gx0, gy0 = 42, 74
        cell_s, cell_gap = 13.5, 3.7
        title_text = "CONTRIBUTION TELEMETRY"
        period_tag = "12M"
        streak_label = "ACTIVE STREAK"
        unit_label = "day" if active_streak == 1 else "days"
        longest_unit = "day" if longest_streak == 1 else "days"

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
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w["contributionDays"]):
            row = (datetime.date.fromisoformat(d["date"]).weekday() + 1) % 7
            cx = gx0 + wi * (cell_s + cell_gap)
            cy = gy0 + row * (cell_s + cell_gap)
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
    <linearGradient id="heroGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{hero_stops[0]}"/>
      <stop offset="52%" stop-color="{hero_stops[1]}"/>
      <stop offset="100%" stop-color="{hero_stops[2]}"/>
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
    <text x="42" y="52" font-size="11.5" font-weight="700" letter-spacing="1.1" fill="{accent}">{title_text}</text>
    <text x="938" y="52" font-size="12" font-weight="600" text-anchor="end" fill="{ink_secondary}">{total_contrib:,} contributions · Updated {now_str}</text>
    {''.join(cells_svg)}

    <!-- Bottom Left: Hero Streak Card -->
    <rect x="20" y="226" width="300" height="200" rx="22" fill="url(#heroGrad)"/>
    <rect x="20" y="226" width="300" height="100" rx="22" fill="url(#glassSheen)"/>
    <rect x="20.6" y="226.6" width="298.8" height="198.8" rx="21.4" stroke="rgba(255,255,255,0.34)" stroke-width="1.2"/>
    <text x="44" y="258" font-size="11" font-weight="700" letter-spacing="1.1" fill="rgba(255,255,255,0.86)">{streak_label}</text>
    <text x="44" y="324" font-size="52" font-weight="700" letter-spacing="-1.5" fill="#FFFFFF">{active_streak} <tspan font-size="22" font-weight="600" fill="rgba(255,255,255,0.88)">{unit_label}</tspan></text>
    <line x1="44" y1="354" x2="296" y2="354" stroke="rgba(255,255,255,0.20)" stroke-width="1"/>
    <text x="44" y="382" font-size="12.5" font-weight="500" fill="rgba(255,255,255,0.86)">Longest Streak</text>
    <text x="296" y="382" font-size="12.5" font-weight="700" text-anchor="end" fill="#FFFFFF">{longest_streak} {longest_unit}</text>
    <text x="44" y="405" font-size="12.5" font-weight="500" fill="rgba(255,255,255,0.86)">Total ({period_tag})</text>
    <text x="296" y="405" font-size="12.5" font-weight="700" text-anchor="end" fill="#FFFFFF">{total_contrib:,}</text>

    <!-- Bottom Middle: Engineering Activity -->
    <rect x="338" y="226" width="302" height="200" rx="22" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>
    <text x="362" y="258" font-size="11" font-weight="700" letter-spacing="1.1" fill="{accent}">GITHUB ACTIVITY</text>
    <text x="362" y="294" font-size="13.5" font-weight="500" fill="{ink_secondary}">Commits ({period_tag})</text>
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
    # Pinned 2026 peak snapshot (re-update in April 2027).
    # Keeps top profile pills accurate instead of dipping as the rolling 12M
    # window shifts past early 2026.
    total_contrib = 12382
    active_streak = 149

    if dark:
        bg_base = "#0D080A"
        mesh_a, mesh_b = "#4A0F1C", "#7A0B24"
        card_fill = "rgba(38, 22, 26, 0.72)"
        card_stroke = "rgba(255, 255, 255, 0.14)"
        pill_fill = "rgba(255, 255, 255, 0.08)"
        pill_stroke = "rgba(255, 255, 255, 0.18)"
        ink_primary = "#F5F5F7"
        ink_secondary = "#B3A1A6"
        accent = "#FF4D6A"
        hero_stops = ("#FF3B30", "#D7002D", "#8F001E")
    else:
        bg_base = "#FBF5F6"
        mesh_a, mesh_b = "#FFD6DE", "#FFB3C2"
        card_fill = "rgba(255, 255, 255, 0.80)"
        card_stroke = "rgba(255, 255, 255, 0.94)"
        pill_fill = "rgba(255, 255, 255, 0.86)"
        pill_stroke = "rgba(80, 0, 18, 0.08)"
        ink_primary = "#1D1618"
        ink_secondary = "#6E5E62"
        accent = "#C40028"
        hero_stops = ("#FF453A", "#D7002D", "#9E0022")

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
    <linearGradient id="hRed" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{hero_stops[0]}"/>
      <stop offset="55%" stop-color="{hero_stops[1]}"/>
      <stop offset="100%" stop-color="{hero_stops[2]}"/>
    </linearGradient>
    <linearGradient id="goldVerified" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFE066"/>
      <stop offset="50%" stop-color="#F5B301"/>
      <stop offset="100%" stop-color="#C47F00"/>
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
    <rect x="738" y="42" width="200" height="32" rx="16" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <g transform="translate(750, 50) scale(0.667)">
      <path d="M 8.594 3.777 Q 12.000 0.300 15.406 3.777 Q 20.273 3.727 20.223 8.594 Q 23.700 12.000 20.223 15.406 Q 20.273 20.273 15.406 20.223 Q 12.000 23.700 8.594 20.223 Q 3.727 20.273 3.777 15.406 Q 0.300 12.000 3.777 8.594 Q 3.727 3.727 8.594 3.777 Z" fill="url(#goldVerified)"/>
      <path d="M 8.2 12.2 L 10.8 14.8 L 15.9 9.4" fill="none" stroke="#1D1618" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    <text x="772" y="62.5" font-size="12" font-weight="600" fill="{ink_primary}">Verified: Pavan Kumar S</text>

    <!-- Bottom Apple Liquid Glass Capsule Pills -->
    <rect x="42" y="122" width="192" height="34" rx="17" fill="url(#hRed)"/>
    <text x="138" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="#FFFFFF">GitLab Level 4 · 11,371 pts</text>

    <rect x="246" y="122" width="166" height="34" rx="17" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="1"/>
    <text x="329" y="143.5" font-size="12.5" font-weight="600" text-anchor="middle" fill="{ink_primary}">{active_streak}-Day Peak · 2026</text>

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
    ap.add_argument("--include-2026", action="store_true", help="Also regenerate the frozen 2026 blue telemetry SVGs")
    args = ap.parse_args()

    stats = fetch_stats(args.json)
    os.makedirs(args.out_dir, exist_ok=True)

    # Keep the 2026 blue cards frozen unless explicitly requested.
    if args.include_2026:
        for dark, name in [(False, "apple-telemetry-light.svg"), (True, "apple-telemetry-dark.svg")]:
            p = os.path.join(args.out_dir, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write(render_svg(stats, dark=dark, theme="blue", cc_key="contributionsCollection"))
            print("Wrote", p)

    # 2027 red-themed telemetry cards (auto-updated daily by GitHub Actions).
    for dark, name in [(False, "apple-telemetry-2027-light.svg"), (True, "apple-telemetry-2027-dark.svg")]:
        p = os.path.join(args.out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(render_svg(stats, dark=dark, theme="red", cc_key="cc2027", year_label="2027"))
        print("Wrote", p)

    for dark, name in [(False, "apple-profile-header-light.svg"), (True, "apple-profile-header-dark.svg")]:
        p = os.path.join(args.out_dir, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(render_header_svg(stats, dark=dark))
        print("Wrote", p)


if __name__ == "__main__":
    main()
