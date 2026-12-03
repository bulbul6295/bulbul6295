#!/usr/bin/env python3
"""Refresh profile cards from public GitHub REST data, without repository-scoped credentials."""
from html import escape
from pathlib import Path
import json
import urllib.request
import time

USER = "bulbul6295"
PROJECTS = ["fake-vgc-emulator","kernel-driver","Crackme-for-beginners","imgui-cheat-menu"]
OUT = Path(__file__).resolve().parent.parent / "assets" / "v2"

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "User-Agent": "bulbul6295-profile-graphics",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                return json.load(response)
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

def text(x, y, value, size=13, color="#f8f8f2", weight=400):
    return f'<text x="{x}" y="{y}" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'

def card(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="5" fill="#282a36" stroke="#44475a"/>{body}</svg>'

repos = []
page = 1
while True:
    batch = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
    repos.extend(r for r in batch if not r["private"])
    if len(batch) < 100:
        break
    page += 1
by_name = {r["name"]: r for r in repos}
assert all(n in by_name for n in PROJECTS), "Featured repository missing from public API"
rows = [("Public repositories", len(repos)), ("Total stars", sum(r["stargazers_count"] for r in repos)), ("Total forks", sum(r["forks_count"] for r in repos))]
body = text(20, 33, f"{USER}'s GitHub Stats", 17, "#ff79c6", 600)
for i, (k, v) in enumerate(rows):
    body += text(20, 68+i*30, k, 14) + text(235, 68+i*30, v, 14, "#8be9fd", 600)
cards = {"stats.svg": card(380, 160, body)}
for name in PROJECTS:
    r = by_name[name]
    desc = r.get("description") or "Open repository for details"
    if len(desc) > 48:
        desc = desc[:47] + "…"
    lang = r.get("language") or "Other"
    color = "#555555" if lang == "C" else "#f34b7d" if lang == "C++" else "#bd93f9"
    body = text(20,32,name,17,"#ff79c6",600) + text(20,60,desc) + f'<circle cx="25" cy="87" r="5" fill="{color}"/>' + text(37,91,lang) + text(300,91,"★ " + str(r["stargazers_count"]),13,"#8be9fd")
    cards[name+".svg"] = card(380,110,body)
OUT.mkdir(parents=True, exist_ok=True)
for name, svg in cards.items():
    (OUT / name).write_text(svg, encoding="utf-8")
print("Generated", len(cards), "cards from public API")
