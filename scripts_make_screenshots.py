"""Render terminal-style screenshots of the program output (evidence for the report).
Usage: python scripts_make_screenshots.py   (run after main.py and run_benchmarks.py)
"""
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def render(lines, path, size=15, title="Terminal", wrap=112):
    import textwrap
    wrapped = []
    for l in lines:
        wrapped.extend(textwrap.wrap(l, wrap, subsequent_indent="    ", drop_whitespace=False) or [""])
    lines = wrapped
    font = ImageFont.truetype(FONT, size)
    cw = font.getlength("M")
    lh = int(size * 1.35)
    w = int(max(len(l) for l in lines) * cw) + 40
    h = lh * len(lines) + 70
    img = Image.new("RGB", (w, h), "#1e1e2e")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 32], fill="#313244")
    for i, c in enumerate(("#f38ba8", "#f9e2af", "#a6e3a1")):
        d.ellipse([12 + i * 22, 10, 24 + i * 22, 22], fill=c)
    d.text((90, 8), title, fill="#cdd6f4", font=ImageFont.truetype(FONT, 13))
    y = 46
    for l in lines:
        col = "#cdd6f4"
        if l.startswith("---") or l.startswith("==="):
            col = "#89b4fa"
        elif "ON TIME" in l or "PASS" in l:
            col = "#a6e3a1"
        elif "LATE" in l or "FAIL" in l:
            col = "#f38ba8"
        d.text((20, y), l, fill=col, font=font)
        y += lh
    img.save(path)


def section(lines, start_marker, end_marker=None):
    s = next(i for i, l in enumerate(lines) if start_marker in l)
    e = next((i for i, l in enumerate(lines) if end_marker and end_marker in l and i > s), len(lines))
    return lines[s:e]


if __name__ == "__main__":
    t = open("outputs/output_trace.txt").read().splitlines()
    render(section(t, "PHASE 2a", "PHASE 2b"), "outputs/shot_phase2_sorting.png", title="python main.py  -  Phase 2a")
    render(section(t, "PHASE 2b", "PHASE 3a"), "outputs/shot_phase2_knapsack.png", 13, "python main.py  -  Phase 2b")
    render(section(t, "PHASE 3a", "PHASE 3c"), "outputs/shot_phase3_dijkstra.png", 14, "python main.py  -  Phase 3a/3b")
    render(section(t, "PHASE 3c", "RUNTIME OF EACH"), "outputs/shot_phase3_route.png", 13, "python main.py  -  Phase 3c")
    c = open("outputs/correctness_report.txt").read().splitlines()
    render(c, "outputs/shot_phase4_correctness.png", 14, "python run_benchmarks.py")
    print("screenshots written")
