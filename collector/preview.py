"""Experimental one-contributor LinkedIn Open Graph preview, generated for Pages only."""
import argparse
import html
import io
import json
import re
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1200, 627
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def render(person, meta, assets, output):
    newcomer = person.get("newcomer")
    accent = "#A4F3B9" if newcomer else "#72E4F6"
    base = Image.new("RGB", (W, H), "#112C31" if newcomer else "#101D3A")
    art = ImageOps.fit(Image.open(assets / ("journey.jpg" if newcomer else "impact.jpg")).convert("RGB"), (650, H))
    mask = Image.new("L", art.size)
    mask.putdata([int(145 * min(1, x / 220)) for y in range(H) for x in range(650)])
    base.paste(art, (550, 0), mask)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, 670, 9), fill=accent)

    def text(x, y, value, size, color="#F4F8FF", bold=False, width=None):
        value = str(value)
        f = font(size, bold)
        if width:
            while size > 15 and d.textlength(value, font=f) > width:
                size -= 1
                f = font(size, bold)
            if d.textlength(value, font=f) > width:
                while value and d.textlength(value + "…", font=f) > width:
                    value = value[:-1]
                value += "…"
        d.text((x, y), value, font=f, fill=color, anchor="lt")

    logo = Image.open(assets / "kserve-icon-preview.png").convert("RGBA")
    base.paste(logo, (50, 31), logo)
    brand_x = 127

    text(brand_x, 33, "KServe YEARBOOK " + str(meta["year"]), 34, accent, True, 1000 - brand_x)
    text(brand_x, 77, "A CNCF Project", 19, "#C4D7E5")
    d.line((55, 111, 1145, 111), fill="#476682", width=2)
    d.ellipse((55, 139, 151, 235), fill="#183951", outline=accent, width=3)
    avatar = person.get("avatar") or ""
    try:
        u = urlsplit(avatar)
        if u.scheme != "https" or u.hostname != "avatars.githubusercontent.com":
            raise ValueError("Untrusted avatar URL")
        with urlopen(avatar, timeout=5) as response:
            if urlsplit(response.geturl()).hostname != "avatars.githubusercontent.com":
                raise ValueError("Unexpected avatar redirect")
            image = ImageOps.fit(Image.open(io.BytesIO(response.read(2_000_000))).convert("RGB"), (90, 90))
        circle = Image.new("L", (90, 90))
        ImageDraw.Draw(circle).ellipse((0, 0, 89, 89), fill=255)
        base.paste(image, (58, 142), circle)
    except (OSError, ValueError):
        d.text((103, 187), person["login"][:2].upper(), font=font(33, True), fill=accent, anchor="mm")

    text(173, 145, person.get("name") or person["login"], 51, bold=True, width=940)
    text(175, 207, "@" + person["login"], 24, "#C4D7E5", width=930)
    badges = person.get("badges") or ["Open Source Contributor"]
    for i, badge in enumerate(badges[:2]):
        text(58, 267 + 50 * i, badge, 34 if i == 0 else 29, accent if i == 0 else "#F4F8FF", True, 1090)
    d.line((55, 365, 1145, 365), fill="#476682", width=2)
    stats = person["stats"]
    choices = [(stats.get("merged", 0), "PRs merged"), (stats.get("reviewed", 0), "PRs reviewed"),
               (stats.get("collaborators", 0), "Collaborators"), (stats.get("issues", 0), "Issues opened"),
               (stats.get("opened", 0), "PRs opened"), (stats.get("weeks", 0), "Active weeks")]
    for i, (value, label) in enumerate([v for v in choices if v[0] > 0][:3]):
        x = 58 + i * 365
        text(x, 391, f"{value:,}", 60, accent, True, 340)
        text(x, 463, label, 24, "#D4E1EE", width=330)
    d.line((55, 511, 1145, 511), fill="#476682", width=2)
    text(58, 532, "Thank you for building KServe.", 32, bold=True, width=1080)
    text(58, 580, "#KServeWrapped" + str(meta["year"]), 21, accent, True)
    text(750, 580, "cncf.io/projects/kserve/", 21, "#D4E1EE", width=390)
    if meta.get("demo"):
        text(890, 40, "DEMO", 27, "#FFDE88", True)
    base.save(output, "JPEG", quality=86, optimize=True)


def page(person, meta, base_url, slug):
    url = base_url + "preview/" + slug + "/"
    image = url + "card.jpg"
    yearbook = base_url + "?" + urlencode({"user": person["login"]})
    title = f'{person.get("name") or person["login"]} · KServe Yearbook {meta["year"]}'
    description = "Celebrating a year of contributions to the KServe open source community."
    if meta.get("demo"):
        title = "DEMO — " + title
    caption = (f"I'm proud to be part of the KServe open source community in {meta['year']}! "
               f"Thank you to everyone building the future of open AI inference together.\n\n"
               f"My KServe Yearbook: {url}\n\n"
               f"#KServe #KServeWrapped{meta['year']} #OpenSource #CNCF #Kubernetes #AIInference")
    linkedin = "https://www.linkedin.com/feed/?" + urlencode({"shareActive": "true", "text": caption})
    e = lambda s: html.escape(s, quote=True)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(image)}">
<meta property="og:image:secure_url" content="{e(image)}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="{e(title)}">
<link rel="canonical" href="{e(url)}">
<style>body{{margin:0;background:#101d3a;color:#f4f8ff;font:16px system-ui;padding:24px}}main{{max-width:1000px;margin:auto}}img{{width:100%;height:auto;display:block;border-radius:12px}}a{{display:inline-block;margin:18px 18px 0 0;color:#72e4f6;font-weight:600}}</style>
</head><body><main><img src="card.jpg" width="1200" height="627" alt="{e(title)}">
<a href="{e(yearbook)}">View full Yearbook / download PNG</a>
<a href="{e(linkedin)}" target="_blank" rel="noopener noreferrer">Test LinkedIn sharing</a>
</main></body></html>"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--login", required=True)
    p.add_argument("--base-url", required=True)
    p.add_argument("--site", type=Path, default=Path("site"))
    p.add_argument("--allow-demo", action="store_true")
    args = p.parse_args()
    base = args.base_url.rstrip("/") + "/"
    if urlsplit(base).scheme != "https" or not urlsplit(base).netloc:
        p.error("Public HTTPS base URL required")
    edition = json.loads((args.site / "data/edition.json").read_text())
    if edition["meta"].get("demo") and not args.allow_demo:
        p.error("Refusing to publish demo statistics")
    person = next((v for v in edition["people"] if v["login"].lower() == args.login.lower()), None)
    if not person:
        print("Pilot contributor absent from this edition; skipping preview.")
        return
    slug = person["login"].lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,38}", slug):
        p.error("Invalid GitHub login")
    output = args.site / "preview" / slug
    output.mkdir(parents=True, exist_ok=True)
    render(person, edition["meta"], args.site / "assets", output / "card.jpg")
    (output / "index.html").write_text(page(person, edition["meta"], base, slug), encoding="utf-8")
    print("Preview:", base + "preview/" + slug + "/")


if __name__ == "__main__":
    main()
