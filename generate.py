"""Builds dark_mode.svg and light_mode.svg for the GitHub profile README.

Edit INFO below to change the text. Put a photo named photo.jpg or photo.png
next to this file to replace the rocket with ASCII art of your picture.
"""
import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = "amangautam6274-hue"
TITLE = "aman@gautam"

# (label, value). None = blank line. A single string = section heading.
INFO = [
    ("OS", "Windows 11"),
    ("Host", "IIT Patna, Computer Science"),
    ("Kernel", "DSA & Competitive Programming"),
    ("Learning", "ML, Deep Learning, Computer Vision"),
    None,
    ("Languages", "C, C++, Python, HTML"),
    ("ML", "PyTorch, TensorFlow, scikit-learn"),
    ("Data", "NumPy, Pandas, Matplotlib"),
    ("Tools", "MLflow, Anaconda, Vercel, Figma"),
    None,
    "Projects",
    ("Featured", "California House Price Prediction"),
    ("Open to", "Open-source projects & hackathons"),
    None,
    "Contact",
    ("Email", "amangautam6274@gmail.com"),
    ("GitHub", USER),
    None,
    "GitHub Stats",
]

# Shown until the GitHub Action fetches live numbers.
STATS = {"Repos": "--", "Stars": "--", "Followers": "1", "Contributions": "75"}

ROCKET = r"""
        .                    *
                  /\
    *            /  \                 .
                /    \
               /      \
              /   __   \        +
              |  /  \  |
     .        | ( () ) |
              |  \__/  |            *
              |        |
              |        |
              |   ||   |
   +         /|   ||   |\
            / |   ||   | \       .
           /  |   ||   |  \
          /   |   ||   |   \
         /____|___||___|____\
              |________|
      *         \####/          +
                 *##*
                 :**:
          .       ::                 *
                  ..
    .                       .
"""

COLS, ROWS, WIDTH = 42, 25, 62          # art size, info width in characters
FONT, CW, LH = 14, 8.4, 20              # font size, char width, line height
THEMES = {
    "dark": dict(bg="#161b22", text="#c9d1d9", key="#ffa657", val="#a5d6ff", dim="#616e7f"),
    "light": dict(bg="#f6f8fa", text="#24292f", key="#953800", val="#0a3069", dim="#8c959f"),
}


def art_lines(theme):
    photo = next((p for p in map(Path, ("photo.jpg", "photo.png")) if p.exists()), None)
    if photo is None:
        return ROCKET.strip("\n").split("\n")
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(photo)).convert("RGBA")
    back = Image.new("RGBA", img.size, "black" if theme == "dark" else "white")
    img = Image.alpha_composite(back, img).convert("L")
    # Crop to the panel's shape so the face is not stretched.
    size = (round(COLS * CW), ROWS * LH)
    img = ImageOps.autocontrast(ImageOps.fit(img, size, centering=(0.5, 0.3)), cutoff=2)
    img = img.resize((COLS, ROWS), Image.LANCZOS)
    ramp = " .:-=+*#%@" if theme == "dark" else "@%#*+=-:. "
    px = img.tobytes()
    return ["".join(ramp[px[r * COLS + c] * 9 // 255] for c in range(COLS)) for r in range(ROWS)]


def live_stats():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("No GITHUB_TOKEN, using the saved numbers")
        return STATS
    query = """query($u:String!){user(login:$u){followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount}}
      contributionsCollection{contributionCalendar{totalContributions}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": USER},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    u = body["data"]["user"]
    return {
        "Repos": f"{u['repositories']['totalCount']:,}",
        "Stars": f"{sum(n['stargazerCount'] for n in u['repositories']['nodes']):,}",
        "Followers": f"{u['followers']['totalCount']:,}",
        "Contributions": f"{u['contributionsCollection']['contributionCalendar']['totalContributions']:,}",
    }


def pair(label, value, width):
    dots = width - len(label) - len(value) - 3
    if dots < 1:
        raise SystemExit(f"Too long by {1 - dots} characters, shorten: {label}: {value}")
    return [("key", label), ("text", ":"), ("dim", " " + "." * dots + " "), ("val", value)]


def text(x, y, spans):
    n = sum(len(s) for _, s in spans)
    body = "".join(f'<tspan class="{c}">{escape(s)}</tspan>' for c, s in spans)
    return f'<text x="{x}" y="{y}" textLength="{n * CW:.1f}" xml:space="preserve">{body}</text>'


def build(theme, stats):
    c = THEMES[theme]
    rows = [[("text", TITLE + " "), ("dim", "-" * (WIDTH - len(TITLE) - 1))]]
    for item in INFO:
        if item is None:
            rows.append(None)
        elif isinstance(item, str):
            rows.append([("text", f"- {item} "), ("dim", "-" * (WIDTH - len(item) - 3))])
        else:
            rows.append(pair(*item, WIDTH))
    k, half = list(stats.items()), (WIDTH - 3) // 2
    for a, b in ((k[0], k[1]), (k[2], k[3])):
        rows.append(pair(*a, half) + [("dim", " | ")] + pair(*b, WIDTH - 3 - half))

    art = art_lines(theme)
    n = max(len(rows), len(art))
    h, right = n * LH + 40, 24 + COLS * CW + 28
    w = round(right + WIDTH * CW + 24)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Profile card for {USER}">',
        f"<style>text{{font:{FONT}px Consolas,Menlo,'DejaVu Sans Mono',monospace;white-space:pre}}"
        + "".join(f".{k}{{fill:{c[k]}}}" for k in ("text", "key", "val", "dim")) + "</style>",
        f'<rect width="{w}" height="{h}" rx="12" fill="{c["bg"]}"/>',
    ]
    for lines, x in (([[("text", a)] if a.strip() else None for a in art], 24), (rows, round(right, 1))):
        top = 34 + (n - len(lines)) * LH // 2
        out += [text(x, top + i * LH, s) for i, s in enumerate(lines) if s]
    Path(f"{theme}_mode.svg").write_text("\n".join(out + ["</svg>\n"]), encoding="utf-8")


if __name__ == "__main__":
    numbers = live_stats()
    for t in THEMES:
        build(t, numbers)
    print("Wrote dark_mode.svg and light_mode.svg")
