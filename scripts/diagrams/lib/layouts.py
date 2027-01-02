"""Shared layout helpers for lesson diagrams (same shapes as ccdv.py)."""
from types import SimpleNamespace

W = 680


def layouts(api):
    Diagram = api["Diagram"]
    SLATE4 = api["SLATE4"]

    # ------------------------------------------------------------------ helpers
    def new(f, title, subtitle, desc):
        D = Diagram(f, 0, title, subtitle, desc)
        lines = len(f.wrap("body", subtitle, 14, W - 48)) if subtitle else 0
        return D, 62 + lines * 18 + 26

    def need(D, w, title, body=None, sub=None):
        f = D.f
        tl = f.wrap("title", title, 16, w - 24)
        sl = f.wrap("label", sub, 13, w - 24) if sub else []
        bl = f.wrap("body", body, 13, w - 24) if body else []
        return max(48, len(tl) * 18 + len(sl) * 16 + (4 + len(bl) * 16 if bl else 0) + 26)

    def cell(it):
        it = [it] if isinstance(it, str) else list(it)  # a bare title is allowed
        it += [None] * 4
        return it[0], it[1], it[2] or "neutral", it[3]

    def caption(D, x, y, s, anchor="start"):
        # `code` captions keep their case: uppercasing a path or glob changes its meaning
        if s.startswith("`"):
            D.text(x, y, s.strip("`"), "label", 13, SLATE4, anchor)
        else:
            D.text(x, y, s.upper(), "title", 12.5, SLATE4, anchor, track=0.1)

    def cap_w(D, s, size=12.5):
        """Width of a tracked caption (letter-spacing 0.1em)."""
        return D.f.width("title", s, size) + len(s) * size * 0.1

    def cap_wrap(D, s, maxw, size=12.5):
        lines, cur = [], ""
        for w in s.upper().split(" "):
            t = (cur + " " + w).strip()
            if cur and cap_w(D, t, size) > maxw:
                lines.append(cur); cur = w
            else:
                cur = t
        return lines + [cur]

    def cue(D, x, y, s, direction):
        """A caption followed by a short hot arrow (the fonts have no arrow glyphs)."""
        caption(D, x, y, s)
        ax = x + cap_w(D, s.upper()) + 12
        a, b = (y - 12, y + 3) if direction == "down" else (y + 3, y - 12)
        D.edge([(ax, a), (ax, b)], hot=True)

    def finish(D, y, legend):
        if legend:
            rows, cur, used = [], [], 0
            for k, t in legend:
                iw = (30 if k in ("solid", "dashed") else 20) + D.f.width("title", t.upper(), 11.5) + len(t) * 11.5 * 0.12
                if cur and used + iw > W - 48:
                    rows.append(cur); cur, used = [], 0
                cur.append((k, t)); used += iw + 22
            rows.append(cur)
            y += 26
            for i, r in enumerate(rows):
                if i:
                    y += 20
                D.legend(y, r)
        D.h = int(y + 22)
        return D

    def lanes(D, y, spec, gap=30):
        """spec: [(caption, [cells], hot)]; cells are (title, body, kind, sub).
        hot: True hot path, False plain arrows, None dashed, "apart" alternatives with no arrows."""
        for cap, steps, hot in spec:
            if cap:
                caption(D, 24, y, cap); y += 14
            n = len(steps); w = (W - 48 - (n - 1) * gap) / n
            h = max(need(D, w, *cell(s)[:2], cell(s)[3]) for s in steps)
            cy = y + h / 2
            bs = []
            for i, s in enumerate(steps):
                t, b, k, sub = cell(s)
                bs.append(D.box(24 + w / 2 + i * (w + gap), cy, w, t, b, kind=k, sub=sub, h=h))
            for a, b2 in zip(bs, bs[1:]):
                if hot != "apart":
                    D.edge([(a["r"], cy), (b2["l"], cy)], hot=hot, dashed=(hot is None))
            D.last_row = bs
            y += h + 26
        return y - 10

    def pairs(D, y, rows, lw=230, gap=80, heads=None, hot_kind="focus"):
        """rows: [(left cell, right cell, label)]."""
        rw = W - 48 - lw - gap
        lx, rx = 24 + lw / 2, W - 24 - rw / 2
        if heads:
            caption(D, 24, y, heads[0]); caption(D, rx - rw / 2, y, heads[1]); y += 14
        for left, right, label in rows:
            lt, lb, lk, ls = cell(left); rt, rb, rk, rs = cell(right)
            h = max(need(D, lw, lt, lb, ls), need(D, rw, rt, rb, rs))
            cy = y + h / 2
            a = D.box(lx, cy, lw, lt, lb, kind=lk, sub=ls, h=h)
            b = D.box(rx, cy, rw, rt, rb, kind=rk, sub=rs, h=h)
            D.edge([(a["r"], cy), (b["l"], cy)], hot=(rk == hot_kind),
                   label=label, at=((a["r"] + b["l"]) / 2, cy - 8) if label else None)
            y += h + 12
        return y

    def table(D, y, heads, rows, first_w=170, gap=12):
        """heads: [cells] for each column; rows: [[cells]] (first cell is the row label)."""
        n = len(heads); rest = (W - 48 - first_w - (n - 1) * gap) / (n - 1)
        ws = [first_w] + [rest] * (n - 1)
        xs, x = [], 24
        for w in ws:
            xs.append(x + w / 2); x += w + gap
        h = max(need(D, w, *cell(c)[:2], cell(c)[3]) for w, c in zip(ws, heads))
        for x, w, c in zip(xs, ws, heads):
            t, b, k, s = cell(c); D.box(x, y + h / 2, w, t, b, kind=k, sub=s, h=h)
        y += h + 10
        for r in rows:
            h = max(need(D, w, *cell(c)[:2], cell(c)[3]) for w, c in zip(ws, r))
            for x, w, c in zip(xs, ws, r):
                t, b, k, s = cell(c); D.box(x, y + h / 2, w, t, b, kind=k, sub=s, h=h)
            y += h + 10
        return y

    def funnel(D, y, top, gates, bottom):
        """top/bottom: cells spanning the width; gates: a row of cells that all lead to the outcome."""
        tt, tb, tk, ts = cell(top)
        th = need(D, W - 48, tt, tb, ts)
        a = D.box(W / 2, y + th / 2, W - 48, tt, tb, kind=tk, sub=ts, h=th)
        y += th + 46
        n, gap = len(gates), 14
        gw = (W - 48 - (n - 1) * gap) / n
        gh = max(need(D, gw, *cell(g)[:2], cell(g)[3]) for g in gates)
        gs = []
        for i, g in enumerate(gates):
            t, b, k, s = cell(g)
            gs.append(D.box(24 + gw / 2 + i * (gw + gap), y + gh / 2, gw, t, b, kind=k, sub=s, h=gh))
        mid = y - 24
        for g in gs:
            D.edge([(a["cx"], a["b"]), (a["cx"], mid), (g["cx"], mid), (g["cx"], g["t"])])
        y += gh + 46
        bt, bb, bk, bs = cell(bottom)
        bh = need(D, W - 48, bt, bb, bs)
        z = D.box(W / 2, y + bh / 2, W - 48, bt, bb, kind=bk, sub=bs, h=bh)
        mid2 = y - 22
        for g in gs:
            D.edge([(g["cx"], g["b"]), (g["cx"], mid2), (W / 2, mid2), (W / 2, z["t"])], hot=True)
        return y + bh

    def converge(D, y, inputs, outcome):
        """A row of inputs that all feed one outcome below (no source box above)."""
        n, gap = len(inputs), 14
        gw = (W - 48 - (n - 1) * gap) / n
        gh = max(need(D, gw, *cell(g)[:2], cell(g)[3]) for g in inputs)
        gs = []
        for i, g in enumerate(inputs):
            t, b, k, s = cell(g)
            gs.append(D.box(24 + gw / 2 + i * (gw + gap), y + gh / 2, gw, t, b, kind=k, sub=s, h=gh))
        y += gh + 46
        bt, bb, bk, bs = cell(outcome)
        bh = need(D, W - 48, bt, bb, bs)
        z = D.box(W / 2, y + bh / 2, W - 48, bt, bb, kind=bk, sub=bs, h=bh)
        mid = y - 22
        for g in gs:
            D.edge([(g["cx"], g["b"]), (g["cx"], mid), (W / 2, mid), (W / 2, z["t"])], hot=True)
        return y + bh

    def stack(D, y, layers, gap=10, arrows=None):
        """layers: [cells] drawn top to bottom, full width. arrows="down" links each layer to the next;
        arrows="up" points from each layer to the one above, so a ladder listed top-down is climbed from the bottom."""
        if arrows:
            gap = max(gap, 30)
        bs = []
        for c in layers:
            t, b, k, s = cell(c)
            h = need(D, W - 48, t, b, s)
            bs.append(D.box(W / 2, y + h / 2, W - 48, t, b, kind=k, sub=s, h=h))
            y += h + gap
        for a, b2 in zip(bs, bs[1:]):
            if arrows == "down":
                D.edge([(W / 2, a["b"]), (W / 2, b2["t"])], hot=True)
            elif arrows == "up":
                D.edge([(W / 2, b2["t"]), (W / 2, a["b"])], hot=True)
        D.last_row = bs
        return y

    def fan(D, src, dsts):
        """Plain edges from one box's bottom to the tops of several boxes ((cx, top) pairs)."""
        mid = (src["b"] + min(t for _, t in dsts)) / 2
        for cx, t in dsts:
            D.edge([(src["cx"], src["b"]), (src["cx"], mid), (cx, mid), (cx, t)])

    def gather(D, srcs, dst):
        """Hot edges from several bottoms ((cx, bottom) pairs) into one box's top."""
        mid = (max(b for _, b in srcs) + dst["t"]) / 2
        for cx, b in srcs:
            D.edge([(cx, b), (cx, mid), (dst["cx"], mid), (dst["cx"], dst["t"])], hot=True)

    def chip(D, x, y, s, kind, anchor="start"):
        """A small tag: rounded rect at top y, 18 high, text through D.text."""
        fill, stroke, ink, _ = D.kinds[kind]
        w = D.f.width("label", s, 12.5) + 14
        x0 = x - w if anchor == "end" else x
        D.front.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{w:.1f}" height="18" rx="5" '
                       f'fill="{fill}" stroke="{stroke}" stroke-width="1.25"/>')
        tc = ink if kind == "focus" else (SLATE4 if kind in ("neutral", "start") else stroke)
        D.text(x0 + 7, y + 13.5, s, "label", 12.5, tc)
        return w

    def head_ink(D, kind):
        fill, stroke, ink, ink2 = D.kinds[kind]
        return ink2 if kind == "focus" else (SLATE4 if kind in ("neutral", "start") else stroke)

    def snippet(D, x, y, w, heading, lines, kind="neutral", marks=None, mono=False, tags="right", h=None, draw=True):
        """A rounded panel of literal text (a prompt, a draft, CSV rows) with optional marked spans.
        marks: [(line index, substring, kind, tag or None)]. tags="right" puts each tag chip at the right of
        the line where its span starts; tags="below" puts chips on a row under that line, at the span.
        Returns the bottom y (draw=False only measures)."""
        f = D.f
        face = "label" if mono else "body"
        marks = marks or []
        fill, stroke, ink, ink2 = D.kinds[kind]
        cw = lambda s: f.width("label", s, 12.5) + 14
        right = tags == "right"
        reserve = (max((cw(m[3]) for m in marks if m[3]), default=0) + 14) if right and any(m[3] for m in marks) else 0
        tw = w - 24 - reserve
        heads = cap_wrap(D, heading, w - 24) if heading else []
        out = []  # deferred drawing calls, run once the panel height is known
        ty = y + 12 + len(heads) * 16 + (6 if heads else 0)
        for i, hl in enumerate(heads):
            out.append(("text", x + 12, y + 24 + i * 16, hl, "title", 12.5, head_ink(D, kind), 0.1))
        spans = []
        for li, sub, mk, tag in marks:
            s0 = lines[li].find(sub)
            if s0 < 0:
                raise ValueError(f"mark {sub!r} not in line {li}")
            spans.append((li, s0, s0 + len(sub), mk, tag))
        for i, s in enumerate(lines):
            off = 0
            for ln in f.wrap(face, s, 13, tw):
                base = ty + 14
                out.append(("text", x + 12, base, ln, face, 13, ink, None))
                ls, le = off, off + len(ln)
                below = []
                for li, s0, s1, mk, tag in spans:
                    if li != i:
                        continue
                    a, b = max(s0, ls), min(s1, le)
                    if a < b:
                        x0 = x + 12 + f.width(face, ln[:a - ls], 13)
                        x1 = x + 12 + f.width(face, ln[:b - ls], 13)
                        out.append(("rect", x0, base + 3.5, x1 - x0, 2, D.kinds[mk][1]))
                    if tag and ls <= s0 <= le:
                        if right:
                            out.append(("chip", x + w - 12, ty + 0.5, tag, mk, "end"))
                        else:
                            below.append((x + 12 + f.width(face, ln[:s0 - ls], 13), tag, mk))
                ty += 19
                if below:
                    cx = None
                    for bx, tag, mk in sorted(below):
                        bx = max(bx, cx or bx)
                        if bx + cw(tag) > x + w - 12:
                            bx = x + w - 12 - cw(tag)
                            if cx and bx < cx:
                                ty += 22; bx = x + 12
                        out.append(("chip", bx, ty + 1, tag, mk, "start"))
                        cx = bx + cw(tag) + 8
                    ty += 24
                off = le + 1
        hh = max(h or 0, ty - y + 10)
        if draw:
            D.front.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{hh:.1f}" rx="10" '
                           f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
            for op in out:
                if op[0] == "text":
                    _, tx, tyy, s, fc, sz, col, tr = op
                    D.text(tx, tyy, s, fc, sz, col, track=tr)
                elif op[0] == "rect":
                    _, rx, ry, rw, rh, col = op
                    D.front.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh}" fill="{col}"/>')
                else:
                    _, cx2, cy2, s, mk, anc = op
                    chip(D, cx2, cy2, s, mk, anc)
        return y + hh

    def snip_row(D, y, specs, widths=None, gap=16):
        """specs: [dict(heading, lines, kind, marks, mono, tags)] side by side at equal height.
        Returns (bottom, [(cx, top, bottom)])."""
        n = len(specs)
        widths = widths or [(W - 48 - (n - 1) * gap) / n] * n
        h = max(snippet(D, 0, 0, w, draw=False, **s) for w, s in zip(widths, specs))
        x, pos = 24, []
        for w, s in zip(widths, specs):
            snippet(D, x, y, w, h=h, **s)
            pos.append((x + w / 2, y, y + h)); x += w + gap
        return y + h, pos

    def decide(D, y, steps, end, x=150, dw=250, yes_right=False, src=None):
        """A vertical chain of yes/no diamonds at x. Standard: "no" goes right (dashed) to a fix box and
        "yes" continues down (solid, hot). yes_right=True swaps them: "yes" goes right (solid, hot) to the
        answer and "no" continues down (dashed). steps: [(question, cell)]; end: the cell after the last
        diamond. src: an optional (x, y) point to link into the first diamond. Returns the bottom y."""
        f = D.f
        n = max(len(f.wrap("title", q, 15, dw * 0.56)) for q, _ in steps)
        dh = max(92, int(n * 17 / 0.5) + 2)
        fl = x + dw / 2 + 56
        fw = W - 24 - fl
        rlab, dlab = ("yes", "no") if yes_right else ("no", "yes")
        prev = None
        for q, fix in steps:
            t, b, k, s = cell(fix)
            fh = need(D, fw, t, b, s)
            rowh = max(dh, fh)
            cy = y + rowh / 2
            d = D.diamond(x, cy, dw, dh, q)
            if prev is None and src:
                D.edge([src, (x, d["t"])], hot=True)
            if prev:
                D.edge([(x, prev["b"]), (x, d["t"])], hot=not yes_right, dashed=yes_right,
                       label=dlab, at=(x + 12, (prev["b"] + d["t"]) / 2 + 5), anchor="start")
            bx = D.box(fl + fw / 2, cy, fw, t, b, kind=k, sub=s, h=fh)
            D.edge([(d["r"], cy), (bx["l"], cy)], hot=yes_right, dashed=not yes_right,
                   label=rlab, at=((d["r"] + bx["l"]) / 2, cy - 8))
            prev = d
            y += rowh + 40
        t, b, k, s = cell(end)
        eh = need(D, dw, t, b, s)
        e = D.box(x, y + eh / 2, dw, t, b, kind=k, sub=s, h=eh)
        D.edge([(x, prev["b"]), (x, e["t"])], hot=not yes_right, dashed=yes_right,
               label=dlab, at=(x + 12, (prev["b"] + e["t"]) / 2 + 5), anchor="start")
        D.last_end = e
        D.fix_left = fl
        return y + eh

    def sheet(D, y, cols, rows, struck=(), keep_kind="good", strike_kind="risk", notes=None):
        """A mini spreadsheet. Struck columns take strike_kind's colour, a line through every data cell
        and "removed" under the header; kept columns take keep_kind and "kept". notes: {column: text}
        drawn under the sheet at that column. Returns the bottom y."""
        f = D.f
        n = len(cols); cw = (W - 48) / n
        hls = [f.wrap("title", c, 13.5, cw - 12) for c in cols]
        nh = max(len(h) for h in hls)
        hh = 12 + nh * 15 + 22
        rh = 28
        for j, c in enumerate(cols):
            gone = c in struck
            fill, stroke, ink, _ = D.kinds[strike_kind if gone else keep_kind]
            cx, x0 = 24 + j * cw + cw / 2, 24 + j * cw
            D.front.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{hh:.1f}" '
                           f'fill="{fill}" stroke="{stroke}" stroke-width="1.25"/>')
            top = y + 12 + (nh - len(hls[j])) * 7.5
            for i, ln in enumerate(hls[j]):
                D.text(cx, top + 11 + i * 15, ln, "title", 13.5, ink, "middle")
            D.text(cx, y + hh - 9, "removed" if gone else "kept", "label", 12, stroke, "middle")
            for r, row in enumerate(rows):
                ry = y + hh + r * rh
                D.front.append(f'<rect x="{x0:.1f}" y="{ry:.1f}" width="{cw:.1f}" height="{rh}" '
                               f'fill="{fill}" stroke="{stroke}" stroke-width="1.25"/>')
                D.text(cx, ry + 18.5, row[j], "body", 12.5, SLATE4 if gone else ink, "middle")
                if gone:
                    D.front.append(f'<line x1="{x0 + 6:.1f}" y1="{ry + 14:.1f}" x2="{x0 + cw - 6:.1f}" y2="{ry + 14:.1f}" '
                                   f'stroke="{stroke}" stroke-width="1.75"/>')
        y += hh + len(rows) * rh
        if notes:
            for c, s in notes.items():
                j = cols.index(c)
                k = strike_kind if c in struck else keep_kind
                D.text(24 + j * cw + cw / 2, y + 18, s, "label", 12.5, D.kinds[k][1], "middle")
            y += 24
        return y

    def nest(D, y, layers, side=None, inset=22):
        """Concentric rounded rects, outermost first: layers = [(title, sub, kind)], each title top-left.
        side: an optional cell drawn as a column on the right with a dashed edge into the innermost rect.
        Returns the bottom y."""
        f = D.f
        n = len(layers)
        right = W - 24 - (214 if side else 0)
        geo, ty = [], y
        for i, (t, sub, k) in enumerate(layers):
            l, r = 24 + inset * i, right - inset * i
            sl = f.wrap("body", sub, 13, r - l - 28) if sub else []
            band = 14 + 16 + len(sl) * 16 + 12
            geo.append((l, r, ty, sl, t, k)); ty += band
        inner_b = ty
        for i, (l, r, top, sl, t, k) in enumerate(geo):
            fill, stroke, ink, ink2 = D.kinds[k or "neutral"]
            bot = inner_b + 14 * (n - 1 - i)
            D.front.append(f'<rect x="{l:.1f}" y="{top:.1f}" width="{r - l:.1f}" height="{bot - top:.1f}" rx="12" '
                           f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
            D.text(l + 14, top + 26, t, "title", 16, ink)
            for j, ln in enumerate(sl):
                D.text(l + 14, top + 44 + j * 16, ln, "body", 13, ink2)
        y = inner_b + 14 * (n - 1)
        if side:
            l, r, top, *_ = geo[-1]
            cy = (top + inner_b) / 2
            t, b, k, s = cell(side)
            sw = 180
            sb = D.box(W - 24 - sw / 2, cy, sw, t, b, kind=k, sub=s)
            D.edge([(sb["l"], cy), (r, cy)], dashed=True)
            D.front.append(D.back.pop())  # over the outer layers' fills, not under them
            y = max(y, sb["b"])
        return y

    # ------------------------------------------------------------------ ccdv-only helpers
    def nd(D, w, c):
        t, b, k, s = cell(c)
        return need(D, w, t, b, s)

    def colpairs(D, y, tops, bottoms, gap=16, labels=None):
        """Two rows of equal columns; each top cell has a solid edge down to the cell below it."""
        n = len(tops)
        w = (W - 48 - (n - 1) * gap) / n
        ht = max(nd(D, w, c) for c in tops)
        hb = max(nd(D, w, c) for c in bottoms)
        gapy = 44
        out = []
        for i, (a, b) in enumerate(zip(tops, bottoms)):
            cx = 24 + w / 2 + i * (w + gap)
            ta, ba, ka, sa = cell(a)
            tb, bb, kb, sb = cell(b)
            top = D.box(cx, y + ht / 2, w, ta, ba, kind=ka, sub=sa, h=ht)
            bot = D.box(cx, y + ht + gapy + hb / 2, w, tb, bb, kind=kb, sub=sb, h=hb)
            lab = labels[i] if labels else None
            D.edge([(cx, top["b"]), (cx, bot["t"])], hot=(kb == "focus"), label=lab,
                   at=(cx + 8, (top["b"] + bot["t"]) / 2 + 5) if lab else None, anchor="start")
            out.append((top, bot))
        return y + ht + gapy + hb + 14, out

    def rows3(D, y, heads, rows, widths, gap=40):
        """Rows of boxes joined left to right by solid edges. heads: captions above each column."""
        xs, x = [], 24
        for w in widths:
            xs.append(x); x += w + gap
        for hx, h in zip(xs, heads):
            caption(D, hx, y, h)
        y += 14
        for r in rows:
            h = max(nd(D, w, c) for w, c in zip(widths, r))
            bs = []
            for x0, w, c in zip(xs, widths, r):
                t, b, k, s = cell(c)
                bs.append(D.box(x0 + w / 2, y + h / 2, w, t, b, kind=k, sub=s, h=h))
            for a, b2 in zip(bs, bs[1:]):
                D.edge([(a["r"], y + h / 2), (b2["l"], y + h / 2)], hot=(cell(r[bs.index(b2)])[2] == "focus"))
            y += h + 12
        return y + 2

    # ================================================================== D1 (agents)

    return SimpleNamespace(new=new, need=need, cell=cell, caption=caption, cap_w=cap_w, cap_wrap=cap_wrap, cue=cue, finish=finish, lanes=lanes, pairs=pairs, table=table, funnel=funnel, converge=converge, stack=stack, fan=fan, gather=gather, chip=chip, head_ink=head_ink, snippet=snippet, snip_row=snip_row, decide=decide, sheet=sheet, nest=nest, nd=nd, colpairs=colpairs, rows3=rows3)
