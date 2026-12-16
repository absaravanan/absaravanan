"""Render the most recent 30 days of GitHub's contribution calendar."""
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

weeks = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
calendar = {
    date.fromisoformat(day["date"]): day["contributionCount"]
    for week in weeks for day in week["contributionDays"]
}
end = max(calendar)
dates = [end - timedelta(days=i) for i in reversed(range(30))]
counts = [calendar[d] for d in dates]
step = max(1, math.ceil(max(counts) / 4))
points = [(48 + i * 31, 208 - 40 * count / step) for i, count in enumerate(counts)]
line = " ".join(f"{x},{y:.1f}" for x, y in points)
title = f"{sum(counts):,} contributions in 30 days"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 992 252" role="img">',
    f'<title>{title} through {end}</title>',
    '<style>text{font:15px sans-serif;fill:#656d76} @media(prefers-color-scheme:dark){text{fill:#b1bac4}}</style>',
    f'<text x="48" y="24" style="font-size:18px;font-weight:bold">{title}</text>',
]
for i in range(5):
    y = 208 - i * 40
    svg.append(f'<path d="M48 {y}H947" stroke="#8b949e" opacity=".3"/>')
    svg.append(f'<text x="38" y="{y+5}" text-anchor="end">{i*step}</text>')
svg.extend([
    f'<polygon points="48,208 {line} 947,208" fill="#39d353" opacity=".16"/>',
    f'<polyline points="{line}" fill="none" stroke="#2da44e" stroke-width="3" stroke-linejoin="round"/>',
])
for i, ((x, y), day, count) in enumerate(zip(points, dates, counts)):
    svg.append(f'<circle cx="{x}" cy="{y:.1f}" r="4" fill="#2da44e"><title>{day}: {count}</title></circle>')
    if i in (0, 5, 10, 15, 20, 25, 29):
        svg.append(f'<text x="{x}" y="236" text-anchor="middle">{day:%b %d}</text>')
svg.append("</svg>")
Path("dist/activity.svg").write_text("\n".join(svg) + "\n")
