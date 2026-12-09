#!/usr/bin/env python3
"""Render a semantically-authored PR flow JSON into an animated SVG plus optional GIF/PNG.

Usage: python scripts/render_diagram.py path/to/diagram.json --out ./pr-visual
No repository code or content is executed. SVG uses CSS animation and safe escaped text.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

COLORS = {
    "input": "#65d2db",
    "process": "#8ab6ff",
    "decision": "#ffcb80",
    "store": "#c5adff",
    "effect": "#83e6b5",
    "output": "#9fd5ff",
    "external": "#f8a6be",
}
BG = "#0c1424"
NODE_BG = "#17233a"
TEXT = "#edf3ff"
MUTED = "#aebdd4"
EDGE = "#6c7c98"
HILITE = "#eaf4ff"
NODE_W, NODE_H, STEP_X, HEIGHT = 188, 112, 256, 530
NODE_Y = 236
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def clean(value: str) -> str:
    """Keep SVG and raster labels XML-safe while leaving human-readable text."""
    return "".join(ch for ch in value if ord(ch) >= 32 or ch in "\n\t\r")


def xml(value: str) -> str:
    return escape(clean(value), quote=True)


def require_text(obj, key, max_len, required=True):
    val = obj.get(key)
    if val is None and not required:
        return ""
    if not isinstance(val, str) or (required and not val.strip()) or len(val) > max_len:
        raise ValueError(f"{key} must be {'nonempty ' if required else ''}text <= {max_len} chars")
    return clean(val)


def validate(flow):
    if not isinstance(flow, dict):
        raise ValueError("Flow JSON must be an object")
    require_text(flow, "title", 80)
    require_text(flow, "subtitle", 100, required=False)
    nodes = flow.get("nodes", [])
    edges = flow.get("edges", [])
    steps = flow.get("steps", [])
    if not isinstance(nodes, list) or not 2 <= len(nodes) <= 7:
        raise ValueError("nodes must contain 2-7 entries")
    if not isinstance(edges, list) or not 1 <= len(edges) <= 12:
        raise ValueError("edges must contain 1-12 entries")
    if not isinstance(steps, list) or not 2 <= len(steps) <= 9:
        raise ValueError("steps must contain 2-9 entries")
    ids = set()
    for n in nodes:
        if not isinstance(n, dict):
            raise ValueError("each node must be an object")
        nid = require_text(n, "id", 48)
        if not ID_RE.fullmatch(nid) or nid in ids:
            raise ValueError(f"Invalid or duplicate node id: {nid}")
        ids.add(nid)
        require_text(n, "label", 28)
        require_text(n, "detail", 34, required=False)
        require_text(n, "source", 250, required=False)
        if n.get("kind") not in COLORS:
            raise ValueError(f"Node {nid}: unknown kind")
        if n.get("certainty", "observed") not in ("observed", "inferred", "unknown"):
            raise ValueError(f"Node {nid}: invalid certainty")
    for i, e in enumerate(edges):
        if not isinstance(e, dict):
            raise ValueError("each edge must be an object")
        if e.get("from") not in ids or e.get("to") not in ids or e["from"] == e["to"]:
            raise ValueError(f"Edge {i}: bad endpoints")
        require_text(e, "label", 24, required=False)
        require_text(e, "source", 250, required=False)
        if e.get("certainty", "observed") not in ("observed", "inferred", "unknown"):
            raise ValueError(f"Edge {i}: invalid certainty")
    for i, s in enumerate(steps):
        if not isinstance(s, dict) or s.get("node") not in ids:
            raise ValueError(f"Step {i}: bad node")
        require_text(s, "caption", 110)
        edge_idx = s.get("edge")
        if edge_idx is not None and (type(edge_idx) is not int or edge_idx < 0 or edge_idx >= len(edges)):
            raise ValueError(f"Step {i}: bad edge index")
        if edge_idx is not None and edges[edge_idx]["to"] != s["node"]:
            raise ValueError(f"Step {i}: highlighted edge should point at its active node")
    limitations = flow.get("limitations", [])
    if not isinstance(limitations, list) or any(not isinstance(x, str) or len(x)>300 for x in limitations):
        raise ValueError("limitations must be short strings")


def geometry(flow):
    nodes = flow["nodes"]
    base_width = 240 + STEP_X * (len(nodes) - 1)
    width = max(900, base_width)
    x_offset = (width - base_width) / 2
    centers = {n["id"]: (120 + x_offset + i * STEP_X, NODE_Y) for i, n in enumerate(nodes)}
    positions = {n["id"]: i for i, n in enumerate(nodes)}
    paths = []
    for edge in flow["edges"]:
        a, b = edge["from"], edge["to"]
        ia, ib = positions[a], positions[b]
        ax, ay = centers[a]
        bx, by = centers[b]
        if ib > ia:
            start = (ax + NODE_W/2 + 8, ay)
            end = (bx - NODE_W/2 - 13, by)
            distance = ib - ia
            lift = (-72 if distance > 1 else 0)
            p1 = (start[0] + (end[0]-start[0])*0.35, ay + lift)
            p2 = (start[0] + (end[0]-start[0])*0.65, by + lift)
        else:
            start = (ax - NODE_W/2 - 8, ay)
            end = (bx + NODE_W/2 + 13, by)
            p1 = (start[0] - 36, ay + 150)
            p2 = (end[0] + 36, by + 150)
        paths.append((start, p1, p2, end))
    return width, centers, paths


def pstr(v):
    return f"{v:.1f}"


def shorten(s, max_chars):
    return s if len(s) <= max_chars else s[:max_chars-1].rstrip() + "…"


def svg_path(points):
    s, c1, c2, e = points
    return f"M {pstr(s[0])} {pstr(s[1])} C {pstr(c1[0])} {pstr(c1[1])}, {pstr(c2[0])} {pstr(c2[1])}, {pstr(e[0])} {pstr(e[1])}"


def timeline_keyframes(i, count):
    start = 100 * i / count
    stop = 100 * (i+1) / count
    # A short fade at the start/end of each highlighted beat.
    pre = max(0, start - 0.05)
    begin = min(stop, start + 0.8)
    last = max(begin, stop - 0.8)
    def fmt(n): return f"{n:.3f}%"
    return f"@keyframes beat{i} {{ {fmt(pre)} {{opacity:0}} {fmt(begin)} {{opacity:1}} {fmt(last)} {{opacity:1}} {fmt(stop)} {{opacity:0}} }}"


def render_svg(flow, width, centers, paths):
    beats = len(flow["steps"])
    duration = 1.28 * beats
    title = xml(flow["title"])
    display_title = xml(shorten(flow["title"], max(24, int((width-405)/14))))
    subtitle = xml(shorten(flow.get("subtitle", ""), max(30, int((width-140)/8))))
    styles = [
        ".node{fill:#17233a;stroke:#54647d;stroke-width:1.5}",
        ".edge{fill:none;stroke:#6c7c98;stroke-width:3;stroke-linecap:round}",
        ".highlight{fill:none;stroke:#eaf4ff;stroke-width:5;stroke-linecap:round;stroke-dasharray:13 9;animation:flow 0.9s linear infinite}",
        "@keyframes flow{to{stroke-dashoffset:-44}}",
        ".beat{opacity:0}",
    ]
    for i in range(beats):
        styles.append(timeline_keyframes(i, beats))
        styles.append(f".beat{i}{{animation:beat{i} {duration:.2f}s linear infinite}}")
    styles.append("@media (prefers-reduced-motion: reduce){ .beat,.highlight{animation:none!important;opacity:0!important} .first{opacity:1!important} }")
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{HEIGHT}" viewBox="0 0 {width} {HEIGHT}" role="img" aria-labelledby="title desc">',
        f"<title id=\"title\">{title}</title>",
        f"<desc id=\"desc\">{xml('Illustrative step-by-step diagram: ' + '; '.join(s['caption'] for s in flow['steps']))}</desc>",
        f'<rect width="{width}" height="{HEIGHT}" rx="24" fill="{BG}"/>',
        f'<style>{" ".join(styles)}</style>',
        '<defs>',
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#7789a8"/></marker>',
        '<marker id="arrowBright" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#eaf4ff"/></marker>',
        '</defs>',
        f'<text x="54" y="65" fill="{TEXT}" font-family="DejaVu Sans,Arial,sans-serif" font-size="27" font-weight="700">{display_title}</text>',
        f'<text x="54" y="99" fill="{MUTED}" font-family="DejaVu Sans,Arial,sans-serif" font-size="15">{subtitle}</text>',
        f'<text x="{width-54}" y="64" fill="{MUTED}" text-anchor="end" font-family="DejaVu Sans,Arial,sans-serif" font-size="13">CODE REVIEW / CHANGED FLOW</text>',
        f'<rect x="20" y="130" width="{width-40}" height="224" rx="22" fill="#101c30" stroke="#293a55" stroke-width="1.5"/>',
    ]
    for i, e in enumerate(flow["edges"]):
        d = svg_path(paths[i])
        stroke_dash = ' stroke-dasharray="5 7"' if e.get("certainty", "observed") != "observed" else ''
        out.append(f'<path id="edge-{i}" class="edge" d="{d}" marker-end="url(#arrow)"{stroke_dash}/>')
        if e.get("label"):
            a, c1, c2, b = paths[i]
            mx = (a[0]+b[0])/2
            # Most labels appear above the edge. For long jump edges, position above arc.
            my = 161 if abs(b[0]-a[0]) < 180 else 145
            out.append(f'<text x="{pstr(mx)}" y="{my}" text-anchor="middle" fill="{MUTED}" font-size="11" font-family="DejaVu Sans,Arial,sans-serif">{xml(e["label"])}</text>')
    for n in flow["nodes"]:
        cx, cy = centers[n["id"]]
        x, y = cx - NODE_W/2, cy - NODE_H/2
        color = COLORS[n["kind"]]
        detail = n.get("detail", "")
        marker = n.get("certainty", "observed")
        out.extend([
            f'<rect class="node" x="{pstr(x)}" y="{pstr(y)}" width="{NODE_W}" height="{NODE_H}" rx="14"/>',
            f'<rect x="{pstr(x+12)}" y="{pstr(y+13)}" width="5" height="{NODE_H-26}" rx="2.5" fill="{color}"/>',
            f'<text x="{pstr(x+27)}" y="{pstr(y+39)}" font-family="DejaVu Sans,Arial,sans-serif" font-size="16" font-weight="700" fill="{TEXT}">{xml(shorten(n["label"], 18))}</text>',
            f'<text x="{pstr(x+27)}" y="{pstr(y+66)}" font-family="DejaVu Sans,Arial,sans-serif" font-size="12" fill="{MUTED}">{xml(shorten(detail, 22))}</text>',
            f'<text x="{pstr(x+27)}" y="{pstr(y+92)}" font-family="DejaVu Sans,Arial,sans-serif" font-size="10" fill="{color}">{xml(marker.upper())}</text>',
        ])
    for i, step in enumerate(flow["steps"]):
        node = next(n for n in flow["nodes"] if n["id"] == step["node"])
        cx, cy = centers[node["id"]]
        color = COLORS[node["kind"]]
        stroke_x = cx - NODE_W/2 - 5
        stroke_y = cy - NODE_H/2 - 5
        cls = f"beat beat{i}" + (" first" if i == 0 else "")
        out.append(f'<g class="{cls}" opacity="0" aria-label="Step {i+1}">')
        if step.get("edge") is not None:
            out.append(f'<path class="highlight" d="{svg_path(paths[step["edge"]])}" marker-end="url(#arrowBright)"/>')
        out.append(f'<rect x="{pstr(stroke_x)}" y="{pstr(stroke_y)}" width="{NODE_W+10}" height="{NODE_H+10}" rx="18" fill="none" stroke="{color}" stroke-width="4"/>')
        out.append(f'<text x="{width/2:.1f}" y="420" text-anchor="middle" fill="{TEXT}" font-family="DejaVu Sans,Arial,sans-serif" font-size="19" font-weight="600">{xml(shorten(step["caption"], max(48, (width-90)//11)))}</text>')
        out.append(f'<text x="{width/2:.1f}" y="452" text-anchor="middle" fill="{MUTED}" font-family="DejaVu Sans,Arial,sans-serif" font-size="13">STEP {i+1} OF {beats}</text>')
        out.append('</g>')
    out.append(f'<text x="{width/2:.1f}" y="503" text-anchor="middle" fill="{MUTED}" font-family="DejaVu Sans,Arial,sans-serif" font-size="12">Illustration based on source diff — not a measured runtime trace</text>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def cubic(p, t):
    a, b, c, d = p
    nt = 1 - t
    return (nt**3*a[0]+3*nt*nt*t*b[0]+3*nt*t*t*c[0]+t**3*d[0],
            nt**3*a[1]+3*nt*nt*t*b[1]+3*nt*t*t*c[1]+t**3*d[1])


def render_raster(flow, width, centers, paths, outdir):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    fontfile = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    boldfile = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    def font(size, bold=False):
        path = boldfile if bold else fontfile
        return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()
    fonts = {k: font(k) for k in (11,12,13,14,15,16,18,20,27)}
    fb16 = font(16, True)
    fb27 = font(27, True)
    fx = lambda s, maxw, f: s if ImageDraw.Draw(Image.new('RGB',(1,1))).textbbox((0,0),s,font=f)[2]<=maxw else s[:max(1, maxw//9-1)]+'…'

    def text_center(draw, x, y, value, size=16, fill=TEXT):
        draw.text((x,y), clean(value), fill=fill, font=fonts[size], anchor='mt')

    def arrow(draw, p, fill=EDGE, widthpx=3):
        pts = [cubic(p, i/30) for i in range(31)]
        draw.line(pts, fill=fill, width=widthpx, joint='curve')
        a,b=pts[-3],pts[-1]
        angle = math.atan2(b[1]-a[1],b[0]-a[0])
        L=10
        p1=(b[0]-L*math.cos(angle-0.55),b[1]-L*math.sin(angle-0.55))
        p2=(b[0]-L*math.cos(angle+0.55),b[1]-L*math.sin(angle+0.55))
        draw.polygon((b,p1,p2),fill=fill)

    def frame(step_i, progress):
        im = Image.new('RGB',(width,HEIGHT),BG)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((20,130,width-20,354), radius=22, fill='#101c30',outline='#293a55',width=2)
        d.text((54,40),clean(shorten(flow['title'], max(24, int((width-405)/14)))),fill=TEXT,font=fb27)
        d.text((54,83),clean(shorten(flow.get('subtitle',''), max(30, int((width-140)/8)))),fill=MUTED,font=fonts[15])
        d.text((width-54,55),'CODE REVIEW / CHANGED FLOW',fill=MUTED,font=fonts[13],anchor='ra')
        for ix,e in enumerate(flow['edges']):
            arrow(d,paths[ix], EDGE if e.get('certainty','observed') == 'observed' else '#4b6286')
            if e.get('label'):
                aa,_,_,bb=paths[ix]
                mx=(aa[0]+bb[0])/2
                my=153 if abs(bb[0]-aa[0]) < 180 else 140
                text_center(d,mx,my,fx(e['label'],110,fonts[11]),11,MUTED)
        step=flow['steps'][step_i]
        active_edge=step.get('edge')
        if active_edge is not None:
            arrow(d,paths[active_edge],HILITE,5)
            px,py=cubic(paths[active_edge],progress)
            d.ellipse((px-7,py-7,px+7,py+7),fill='#eaf4ff')
        for n in flow['nodes']:
            cx,cy=centers[n['id']]
            x0,y0=cx-NODE_W/2,cy-NODE_H/2
            active=n['id']==step['node']
            col=COLORS[n['kind']]
            d.rounded_rectangle((x0,y0,x0+NODE_W,y0+NODE_H),radius=14,fill='#203554' if active else NODE_BG,
                                outline=col if active else '#54647d',width=4 if active else 2)
            d.rounded_rectangle((x0+12,y0+13,x0+17,y0+NODE_H-13),radius=2,fill=col)
            d.text((x0+27,y0+21),fx(n['label'],145,fb16),fill=TEXT,font=fb16)
            d.text((x0+27,y0+55),fx(n.get('detail',''),145,fonts[12]),fill=MUTED,font=fonts[12])
            d.text((x0+27,y0+88),n.get('certainty','observed').upper(),fill=col,font=fonts[11])
        text_center(d,width/2,397,fx(step['caption'],width-100,fonts[20]),20,TEXT)
        text_center(d,width/2,443,f'STEP {step_i+1} OF {len(flow["steps"])}',13,MUTED)
        text_center(d,width/2,496,'Illustration based on source diff — not a measured runtime trace',12,MUTED)
        return im

    render_png = frame(0,0.5)
    render_png.save(outdir/'preview.png')
    frames=[]
    for i in range(len(flow['steps'])):
        for k in range(5):
            frames.append(frame(i,(k+1)/6).convert('P',palette=Image.Palette.ADAPTIVE,colors=64))
    frames[0].save(outdir/'animation.gif',save_all=True,append_images=frames[1:],duration=240,loop=0,disposal=2,optimize=False)
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('diagram_json',type=Path)
    parser.add_argument('--out',type=Path,default=Path('pr-visual'))
    args=parser.parse_args()
    if args.diagram_json.stat().st_size>2_000_000:
        parser.error('diagram JSON is too large')
    flow=json.loads(args.diagram_json.read_text(encoding='utf-8'))
    validate(flow)
    width,centers,paths=geometry(flow)
    args.out.mkdir(parents=True,exist_ok=True)
    svg=render_svg(flow,width,centers,paths)
    ET.fromstring(svg)  # fail loudly if XML is malformed
    (args.out/'diagram.svg').write_text(svg,encoding='utf-8')
    if args.diagram_json.resolve() != (args.out/'diagram.json').resolve():
        shutil.copyfile(args.diagram_json,args.out/'diagram.json')
    print('Created',args.out/'diagram.svg')
    if render_raster(flow,width,centers,paths,args.out):
        print('Created',args.out/'animation.gif')
        print('Created',args.out/'preview.png')
    else:
        print('Pillow unavailable: only diagram.svg + diagram.json created',file=sys.stderr)
    for note in flow.get('limitations',[]):
        print('Limitation:',note)


if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,IndexError) as ex:
        print('Invalid flow:',ex,file=sys.stderr)
        sys.exit(2)
