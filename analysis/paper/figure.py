"""Build the standalone editorial chart from capacity.csv, using the Taza mark."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent


def generate():
    with (ROOT / "capacity.csv").open(encoding="utf-8") as file:
        data = {int(row["slots"]): row for row in csv.DictReader(file)
                if row["model"] == "Snowflake__snowflake-arctic-embed-l-v2.0"}
    navy, ink, teal, rust = "#0E2A33", "#425F6C", "#00766F", "#B53D1D"
    white, orange = "#FFFFFF", "#EF6138"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 700" width="1200" height="700" role="img" aria-labelledby="title desc">',
           '<title id="title">A spelling match gains ground in the third slot</title>',
           '<desc id="desc">Of 1,207 UAE place-name queries, 21 fewer succeed with the spelling rule in a two-name list and 31 more succeed with it in a three-name list. Results for Snowflake Arctic Embed L v2.0.</desc>']

    def box(x, y, w, h, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(x, y, value, size=22, color=navy, bold=False, align="start"):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{escape(str(value))}</text>')

    box(0, 0, 1200, 700, white)
    box(0, 0, 1200, 82, navy)
    logo = (ROOT / "mark.svg").read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0]
    svg.append('<g transform="translate(36 8) scale(0.33)">' + logo + '</g>')
    text(106, 55, "taza.", 43, white, True)
    text(202, 55, "ae", 43, orange, True)
    box(278, 16, 2, 50, "#52707B")
    text(305, 36, "Taza Research", 26, white, True)
    text(305, 62, "Arabic and English place names", 20, "#C5DDDE")
    text(1150, 48, "UNITED ARAB EMIRATES", 20, white, True, "end")
    text(48, 149, "Which names should a map suggest?", 48, navy, True)
    text(50, 194, "We tested a spelling rule for the final suggestion on 1,207 queries.", 27, ink)
    text(50, 230, "The same rule helped or hurt depending on how many names fit on screen.", 24, ink)
    text(637, 289, "LOST A MATCH", 19, rust, True, "end")
    text(673, 289, "GAINED A MATCH", 19, teal, True)
    text(1150, 289, "NET", 19, ink, True, "end")
    for k, top in [(2, 319), (3, 415)]:
        row = data[k]
        gained, lost = int(row["gain"]), int(row["loss"])
        text(50, top+31, f"{k} names", 28, navy, True)
        text(50, top+62, f"{int(row['original']):,} to {int(row['mixed']):,} matches", 19, ink)
        box(655-lost*3.7, top, lost*3.7, 47, "#D4532C")
        box(655, top, gained*3.7, 47, teal)
        text(655-lost*3.7-14, top+33, lost, 28, rust, True, "end")
        text(655+gained*3.7+14, top+33, gained, 28, teal, True)
        text(1150, top+35, f"{int(row['net']):+d}", 38, teal if gained > lost else rust, True, "end")
    box(654, 299, 2, 184, navy)
    box(50, 505, 1100, 100, "#EEF4F4")
    text(70, 541, "A match means the list contains a correct name for the place.", 25, navy, True)
    text(70, 578, "We kept the first choices. A new spelling match replaced the last suggestion only.", 21, ink)
    box(50, 628, 1100, 1, "#C7D5D6")
    text(50, 657, "Source: Taza Research  /  UAE Place Names Bench  /  Snowflake Arctic Embed L v2.0", 20, navy, True)
    text(50, 684, "Official spelling variants, no user traffic.   CC BY 4.0   ·   github.com/taza-ae/uae-place-names-bench", 19, ink)
    text(1150, 657, "30 DEC 2026", 18, ink, True, "end")
    return "\n".join(svg + ["</svg>", ""])


if __name__ == "__main__":
    (ROOT / "last-slot.svg").write_text(generate(), encoding="utf-8")
