"""Render the course's message sequences as offline, accessible SVG at build time."""
import logging
import re
from dataclasses import dataclass
from html import escape, unescape
from unicodedata import east_asian_width

BLOCK = re.compile(r'<pre class="mermaid"><code>(sequenceDiagram\b.*?)</code></pre>', re.S)
ACTOR = re.compile(r"participant\s+(\w+)(?:\s+as\s+(.+))?")
MESSAGE = re.compile(r"(\w+)\s*(--?>>)\s*(\w+)\s*:\s*(.+)")
NOTE = re.compile(r"Note\s+over\s+(\w+)(?:\s*,\s*(\w+))?\s*:\s*(.+)", re.I)
GROUP = re.compile(r"(loop|opt)\s+(.+)")
LOG = logging.getLogger("mkdocs.course_sequences")
WIDTH = 720


@dataclass
class Event:
    kind: str
    label: str = ""
    start: str = ""
    end: str = ""


def parse(code):
    """Only draw constructs whose entire visual meaning is supported."""
    raw = code.strip().splitlines()
    if not raw or raw[0].strip() != "sequenceDiagram":
        return None
    actors, events = {}, []
    group_open = False
    for line in raw[1:]:
        line = line.strip()
        if not line or (line.startswith("%%") and not line.startswith("%%{")):
            continue
        if match := ACTOR.fullmatch(line):
            key, label = match.groups()
            if key in actors or events:
                return None
            actors[key] = label or key
        elif match := MESSAGE.fullmatch(line):
            start, arrow, end, label = match.groups()
            if start not in actors or end not in actors:
                return None
            events.append(Event("dashed" if arrow == "-->>" else "solid", label, start, end))
        elif match := NOTE.fullmatch(line):
            start, end, label = match.groups()
            if start not in actors or (end or start) not in actors:
                return None
            events.append(Event("note", label, start, end or start))
        elif match := GROUP.fullmatch(line):
            if group_open:
                return None
            group_open = True
            events.append(Event(*match.groups()))
        elif line == "end" and group_open:
            group_open = False
            events.append(Event("end"))
        else:
            return None

    # Rich inline markup, custom directives and activation/deactivation need Mermaid.
    if group_open or len(actors) < 2 or len(actors) > 5 or not events:
        return None
    if any(re.search(r"<|>|#\d+;|;", label) for label in [*actors.values(), *(e.label for e in events)]):
        return None
    return actors, events


def em_width(text):
    return sum(1 if east_asian_width(c) in "FW" else .34 if c.isspace() else .65 for c in text)


def wrap(text, pixels, size=16):
    """Keep Latin names and protocol fields together where space permits."""
    limit = pixels / size
    parts = re.findall(r"[A-Za-z0-9_.=+-]+|\s+|.", text)
    lines = [""]
    for token in parts:
        line = lines[-1]
        if line.strip() and em_width(line + token) > limit and token.strip() and token not in "，。、？！（）：":
            lines.append(token)
        else:
            lines[-1] += token
    return [line.strip() for line in lines if line.strip()]


def text_lines(lines, x, y, css, anchor="middle"):
    spans = "".join(f'<tspan x="{x:g}" dy="{0 if i == 0 else 20}">{escape(line)}</tspan>'
                    for i, line in enumerate(lines))
    return f'<text class="{css}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{spans}</text>'


def svg_rect(x, y, width, height, css, radius=3):
    return (f'<rect class="{css}" x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}"'
            f' rx="{radius:g}"/>')


def render(actors, events, key):
    step = (WIDTH - 44) / len(actors)
    x = {actor: 22 + (i + .5) * step for i, actor in enumerate(actors)}
    heads = [wrap(label, min(step - 20, 210), 17) for label in actors.values()]
    header_height = 26 + max(map(len, heads)) * 20
    body, frames, frame_titles, labels, headings = [], [], [], [], []
    for i, (actor, label) in enumerate(actors.items()):
        ix = x[actor]
        width = min(step - 8, max(103, 21 + 17*max(em_width(line) for line in heads[i])))
        headings.append(svg_rect(ix - width/2, 8, width, header_height - 6, "sq-participant"))
        label_y = 12 + header_height/2 - (len(heads[i])-1)*10
        headings.append(text_lines(heads[i], ix, label_y, "sq-name"))
    y = header_height + 21
    frame = None
    for event in events:
        if event.kind in ("opt", "loop"):
            frame = {"start": y, "event": event, "actors": []}
            y += 32
            continue
        if event.kind == "end":
            if not frame or not frame["actors"]:
                return None
            # The frame encloses both its participants and every label in its events.
            left, right = min(frame["actors"]), max(frame["actors"])
            prefix = "可选" if frame["event"].kind == "opt" else "循环"
            title = prefix + " · " + frame["event"].label
            frame_width = max(right-left + step*.92, em_width(title)*15+45)
            frame_width = min(WIDTH-16, frame_width)
            frame_x = max(8, min((left+right-frame_width)/2, WIDTH-8-frame_width))
            frames.append(svg_rect(frame_x, frame["start"],frame_width,y-frame["start"]+2,"sq-frame",5))
            frame_titles.append(text_lines([title], frame_x+8, frame["start"]+21, "sq-group-name","start"))
            y += 12
            frame = None
            continue

        a, b = x[event.start], x[event.end]
        if frame:
            frame["actors"].extend((a,b))
        if event.kind == "note":
            low, high = sorted((a,b))
            room = min(WIDTH-24, max(high-low+step*.82, min(237, step*1.35)))
            middle = (low+high)/2
            lines = wrap(event.label, room-24, 15)
            width = min(room, max(65, high-low+28, max(map(em_width,lines))*15 + 24))
            lx = max(10, min(middle-width/2, WIDTH-width-10))
            height = 16+len(lines)*20
            drawing = svg_rect(lx,y,width,height,"sq-note")
            drawing += text_lines(lines,lx+width/2,y+22,"sq-note-text")
            y += height + 10
            owner = actors[event.start] + ("、" + actors[event.end] if a != b else "")
            description = "注记 · " + owner + "：" + event.label
        else:
            css = "sq-message" + (" sq-dash" if event.kind=="dashed" else "")
            marker = key + ("-d" if event.kind=="dashed" else "-s")
            if a == b:
                # Keep the self arrow and text on the side with room in this figure.
                sign = 1 if a < WIDTH/2 else -1
                room = min(330, (WIDTH-12-a if sign==1 else a-12) - 57)
                lines = wrap(event.label, room)
                height = max(30, 20*len(lines))
                arrow_y = y + (height - 15)/2
                drawing = (f'<path class="{css}" d="M{a:g} {arrow_y:g}h{sign*41}v15h{-sign*41}" '
                           f'marker-end="url(#{marker})"/>')
                drawing += text_lines(lines, a+sign*52, y+height/2-(len(lines)-1)*10+5,
                                      "sq-label","start" if sign==1 else "end")
                y += height+15
            else:
                lines = wrap(event.label, max(98, abs(b-a)-10))
                arrow_y = y+20*len(lines)+3
                drawing = text_lines(lines,(a+b)/2,y+14,"sq-label")
                drawing += (f'<path class="{css}" d="M{a:g} {arrow_y:g}H{b:g}" '
                            f'marker-end="url(#{marker})"/>')
                origin = "sq-dash-tip" if event.kind == "dashed" else "sq-origin"
                drawing += f'<circle class="{origin}" cx="{a:g}" cy="{arrow_y:g}" r="2.8"/>'
                y = arrow_y+18
            description = actors[event.start] + " → " + actors[event.end] + "：" + event.label
        if frame:
            description = ("条件" if frame["event"].kind == "opt" else "循环") + "「" + frame["event"].label + "」 " + description
        labels.append(description)
        body.append(f'<g class="sq-event" data-description="{escape(description,quote=True)}">{drawing}</g>')

    rails = "".join(f'<path class="sq-rail" d="M{pos:g} {header_height:g}V{y:g}"/>'
                    for pos in x.values())
    arrows = "".join(f'<marker id="{key}-{suffix}" viewBox="0 0 9 9" refX="8" refY="4.5" '
                     f'markerWidth="7" markerHeight="7" orient="auto"><path class="{css}" '
                     f'd="M0 0 L9 4.5 L0 9 L2 4.5 Z"/></marker>'
                     for suffix,css in [("s","sq-solid-tip"),("d","sq-dash-tip")])
    title = "消息时序 · " + "、".join(actors.values())
    description = " 按图从上向下阅读。" + "；".join(labels)
    return (f'<figure class="course-sequence" aria-label="{escape(title,quote=True)}">'
            f'<svg class="sq-svg" viewBox="0 0 {WIDTH} {y+10:g}" role="img" '
            f'aria-labelledby="{key}-title {key}-desc"><title id="{key}-title">{escape(title)}</title>'
            f'<desc id="{key}-desc">{escape(description)}</desc><defs>{arrows}</defs>'
            + "".join(frames) + rails + "".join(frame_titles) + "".join(body) + "".join(headings) + "</svg></figure>")


def on_env(env, config, files):
    count = 0
    for file in files.documentation_pages():
        page = file.page
        if not page or not page.content:
            continue
        number = 0
        def replace(match):
            nonlocal number, count
            parsed = parse(unescape(match[1]))
            if parsed:
                number += 1
                svg = render(*parsed, f"course-seq-{number}")
                if svg:
                    count += 1
                    return svg
            return match[0]
        page.content = BLOCK.sub(replace, page.content)
    LOG.info("生成 %d 幅可离线阅读的 SVG 消息时序图", count)
    return env
