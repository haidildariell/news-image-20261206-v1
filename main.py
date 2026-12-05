"""The World in One Image - Sunday, 6 December 2026.

Single-file newspaper page renderer. Standard library only at runtime:
no PIL, no fontTools, no network, no external files. The font is embedded
below as a zlib-compressed, base64 subset of DejaVu Sans and parsed from
memory. Writes only /output/entry.png (1024x1024). Deterministic: no
time, no random, no dict-order dependence.
"""
import base64
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

FONT_B64 = [
    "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",
    "+7GGd6zB/wPNeLcd",
]


def _u16(d, o):
    return (d[o] << 8) | d[o + 1]


def _i16(d, o):
    v = (d[o] << 8) | d[o + 1]
    return v - 65536 if v >= 32768 else v


def _u32(d, o):
    return (d[o] << 24) | (d[o + 1] << 16) | (d[o + 2] << 8) | d[o + 3]


def _chunk(typ, data):
    c = typ + data
    return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)


def png_bytes(w, h, px):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += px[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b""))


class Font(object):
    """Minimal TrueType reader: cmap (format 4/12), hmtx, loca/glyf."""

    def __init__(self, data):
        self.d = data
        self.tables = {}
        n = _u16(data, 4)
        for i in range(n):
            off = 12 + i * 16
            tag = data[off:off + 4].decode("latin-1")
            self.tables[tag] = (_u32(data, off + 8), _u32(data, off + 12))
        head = self.table("head")
        self.upem = _u16(data, head + 18)
        self.loc_fmt = _i16(data, head + 50)
        self.num_glyphs = _u16(data, self.table("maxp") + 4)
        self.num_hmetrics = _u16(data, self.table("hhea") + 34)
        self.cmap = self._parse_cmap()
        self._ocache = {}
        self._acache = {}

    def table(self, name):
        return self.tables[name][0]

    def _parse_cmap(self):
        d = self.d
        base = self.table("cmap")
        n = _u16(d, base + 2)
        best4 = None
        best12 = None
        for i in range(n):
            off = _u32(d, base + 8 + i * 8)
            fmt = _u16(d, base + off)
            if fmt == 12:
                best12 = base + off
            elif fmt == 4 and best4 is None:
                best4 = base + off
        m = {}
        if best12 is not None:
            p = best12
            ngroups = _u32(d, p + 12)
            for i in range(ngroups):
                s = _u32(d, p + 16 + i * 12)
                e = _u32(d, p + 20 + i * 12)
                g = _u32(d, p + 24 + i * 12)
                for c in range(s, e + 1):
                    m[c] = g + (c - s)
        elif best4 is not None:
            p = best4
            seg = _u16(d, p + 6) // 2
            end_off = p + 14
            start_off = end_off + 2 * seg + 2
            delta_off = start_off + 2 * seg
            range_off = delta_off + 2 * seg
            for i in range(seg):
                e = _u16(d, end_off + 2 * i)
                s = _u16(d, start_off + 2 * i)
                dl = _i16(d, delta_off + 2 * i)
                ro = _u16(d, range_off + 2 * i)
                if e == 0xFFFF and s == 0xFFFF:
                    continue
                for c in range(s, e + 1):
                    if ro == 0:
                        g = (c + dl) & 0xFFFF
                    else:
                        gi = range_off + 2 * i + ro + 2 * (c - s)
                        g = _u16(d, gi)
                        if g != 0:
                            g = (g + dl) & 0xFFFF
                    if g:
                        m[c] = g
        return m

    def glyph_id(self, code):
        return self.cmap.get(code, 0)

    def advance(self, gid, size):
        key = (gid, size)
        if key in self._acache:
            return self._acache[key]
        hmtx = self.table("hmtx")
        if gid < self.num_hmetrics:
            adv = _u16(self.d, hmtx + gid * 4)
        else:
            adv = _u16(self.d, hmtx + (self.num_hmetrics - 1) * 4)
        v = adv * size / float(self.upem)
        self._acache[key] = v
        return v

    def outline(self, gid):
        if gid in self._ocache:
            return self._ocache[gid]
        d = self.d
        loca = self.table("loca")
        glyf = self.table("glyf")
        if self.loc_fmt == 0:
            o0 = _u16(d, loca + gid * 2) * 2
            o1 = _u16(d, loca + gid * 2 + 2) * 2
        else:
            o0 = _u32(d, loca + gid * 4)
            o1 = _u32(d, loca + gid * 4 + 4)
        if o1 <= o0:
            self._ocache[gid] = []
            return []
        p = glyf + o0
        n = _i16(d, p)
        if n >= 0:
            res = self._simple(p, n)
        else:
            res = self._composite(p)
        self._ocache[gid] = res
        return res

    def _simple(self, p, n):
        d = self.d
        ends = [_u16(d, p + 10 + 2 * i) for i in range(n)]
        npts = ends[-1] + 1 if n else 0
        ilen = _u16(d, p + 10 + 2 * n)
        fp = p + 10 + 2 * n + 2 + ilen
        flags = []
        while len(flags) < npts:
            f = d[fp]
            fp += 1
            flags.append(f)
            if f & 0x08:
                r = d[fp]
                fp += 1
                flags.extend([f] * r)
        flags = flags[:npts]
        xs = []
        x = 0
        for f in flags:
            if f & 0x02:
                dx = d[fp]
                fp += 1
                x += dx if (f & 0x10) else -dx
            elif not (f & 0x10):
                x += _i16(d, fp)
                fp += 2
            xs.append(x)
        ys = []
        y = 0
        for f in flags:
            if f & 0x04:
                dy = d[fp]
                fp += 1
                y += dy if (f & 0x20) else -dy
            elif not (f & 0x20):
                y += _i16(d, fp)
                fp += 2
            ys.append(y)
        contours = []
        s = 0
        for e in ends:
            contours.append([(xs[j], ys[j], bool(flags[j] & 1)) for j in range(s, e + 1)])
            s = e + 1
        return contours

    def _composite(self, p):
        d = self.d
        q = p + 10
        out = []
        while True:
            flags = _u16(d, q)
            gid = _u16(d, q + 2)
            q += 4
            if flags & 0x0001:
                dx = _i16(d, q)
                dy = _i16(d, q + 2)
                q += 4
            else:
                q += 2
                dx = 0
                dy = 0
            mxx, mxy, myx, myy = 1.0, 0.0, 0.0, 1.0
            if flags & 0x0008:
                s = _i16(d, q) / 16384.0
                q += 2
                mxx = myy = s
            elif flags & 0x0080:
                mxx = _i16(d, q) / 16384.0
                myy = _i16(d, q + 2) / 16384.0
                q += 4
            elif flags & 0x0040:
                mxx = _i16(d, q) / 16384.0
                mxy = _i16(d, q + 2) / 16384.0
                myx = _i16(d, q + 4) / 16384.0
                myy = _i16(d, q + 6) / 16384.0
                q += 8
            for contour in self.outline(gid):
                out.append([(x * mxx + y * mxy + dx, x * myx + y * myy + dy, on)
                            for (x, y, on) in contour])
            if not (flags & 0x0020):
                break
        return out


def _flatten_contour(contour, scale):
    """TrueType contour -> polyline of (x, y) font-unit points."""
    pts = contour
    n = len(pts)
    if n == 0:
        return []
    if n == 1:
        return [(pts[0][0], pts[0][1])]
    if pts[0][2]:
        start = (pts[0][0], pts[0][1])
        seq = pts[1:] + [pts[0]]
    elif pts[-1][2]:
        start = (pts[-1][0], pts[-1][1])
        seq = list(pts)
    else:
        mx = (pts[0][0] + pts[-1][0]) / 2.0
        my = (pts[0][1] + pts[-1][1]) / 2.0
        start = (mx, my)
        seq = list(pts) + [(mx, my, True)]
    poly = [start]
    i = 0
    while i < len(seq):
        x, y, on = seq[i]
        if on:
            poly.append((x, y))
            i += 1
        else:
            if i + 1 < len(seq):
                nx, ny, non = seq[i + 1]
                if non:
                    ex, ey = nx, ny
                    nxt = i + 2
                else:
                    ex, ey = (x + nx) / 2.0, (y + ny) / 2.0
                    nxt = i + 1
            else:
                ex, ey = start
                nxt = i + 1
            x0, y0 = poly[-1]
            steps = max(2, int(math.hypot(ex - x0, ey - y0) * scale / 6.0) + 1)
            for s in range(1, steps + 1):
                t = s / float(steps)
                bx = (1 - t) * (1 - t) * x0 + 2 * (1 - t) * t * x + t * t * ex
                by = (1 - t) * (1 - t) * y0 + 2 * (1 - t) * t * y + t * t * ey
                poly.append((bx, by))
            i = nxt
    return poly


_GLYPH_CACHE = {}


def render_glyph(font, gid, size):
    """Render one glyph to a coverage bitmap (0..4 per pixel, 2x supersampled).
    Returns (bytes, width, height, xoff, yoff, advance_px)."""
    key = (gid, size)
    if key in _GLYPH_CACHE:
        return _GLYPH_CACHE[key]
    contours = font.outline(gid)
    scale = size / float(font.upem)
    ss = 2
    edges = []
    allx = []
    ally = []
    for contour in contours:
        poly = _flatten_contour(contour, scale)
        if len(poly) < 2:
            continue
        loop = poly + [poly[0]]
        for (x0, y0), (x1, y1) in zip(loop, loop[1:]):
            X0 = x0 * scale * ss
            Y0 = -y0 * scale * ss
            X1 = x1 * scale * ss
            Y1 = -y1 * scale * ss
            edges.append((X0, Y0, X1, Y1))
            allx.append(X0)
            allx.append(X1)
            ally.append(Y0)
            ally.append(Y1)
    adv = font.advance(gid, size)
    if not edges:
        res = (b"", 0, 0, 0, 0, adv)
        _GLYPH_CACHE[key] = res
        return res
    minx = int(math.floor(min(allx))) - 1
    maxx = int(math.ceil(max(allx))) + 1
    miny = int(math.floor(min(ally))) - 1
    maxy = int(math.ceil(max(ally))) + 1
    minx -= minx % 2
    miny -= miny % 2
    bw = maxx - minx
    bh = maxy - miny
    cov = bytearray(bw * bh)
    for sy in range(bh):
        y = miny + sy + 0.5
        xs = []
        for (x0, y0, x1, y1) in edges:
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append((x0 + t * (x1 - x0), 1 if y1 > y0 else -1))
        if not xs:
            continue
        xs.sort()
        wind = 0
        start = None
        for (x, d) in xs:
            if wind == 0:
                start = x
            wind += d
            if wind == 0 and start is not None:
                xa = max(int(math.floor(start)), minx)
                xb = min(int(math.ceil(x)), maxx)
                for px in range(xa, xb):
                    cov[sy * bw + (px - minx)] = 1
                start = None
    ow = (bw + 1) // 2
    oh = (bh + 1) // 2
    out = bytearray(ow * oh)
    for yy in range(oh):
        for xx in range(ow):
            s = 0
            for dy in (0, 1):
                for dx in (0, 1):
                    sx = xx * 2 + dx
                    sy2 = yy * 2 + dy
                    if sx < bw and sy2 < bh:
                        s += cov[sy2 * bw + sx]
            out[yy * ow + xx] = s
    res = (bytes(out), ow, oh, minx // 2, miny // 2, adv)
    _GLYPH_CACHE[key] = res
    return res


def text_width(font, s, size):
    w = 0.0
    for ch in s:
        w += font.advance(font.glyph_id(ord(ch)), size)
    return w


def wrap_lines(font, text, size, maxw):
    words = text.split(" ")
    lines = []
    cur = ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if text_width(font, t, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------- palette ----------
PAPER = (247, 242, 231)
CARD = (255, 255, 255)
INK = (22, 22, 22)
MUTED = (96, 92, 82)
NAVY = (18, 33, 61)
NAVY2 = (31, 78, 121)
GOLD = (198, 154, 60)
RED = (178, 34, 34)
BORDER = (203, 195, 178)
CHIP = {
    "BREAKING": (178, 34, 34),
    "VOTE": (106, 63, 160),
    "MARKETS": (14, 124, 123),
    "SPORT": (46, 125, 50),
    "WORLD": (31, 78, 121),
    "CULTURE": (192, 86, 33),
}


class Canvas(object):
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        row = bytes(bg) * w
        self.px = bytearray(row * h)

    def rect(self, x, y, w, h, c):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x) + int(w))
        y1 = min(self.h, int(y) + int(h))
        if x1 <= x0 or y1 <= y0:
            return
        fill = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + len(fill)] = fill

    def hline(self, x0, x1, y, c):
        self.rect(x0, y, x1 - x0, 1, c)

    def circle(self, cx, cy, r, c):
        r = int(r)
        for dy in range(-r, r + 1):
            if cy + dy < 0 or cy + dy >= self.h:
                continue
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        rx = int(rx)
        ry = int(ry)
        for dy in range(-ry, ry + 1):
            if cy + dy < 0 or cy + dy >= self.h:
                continue
            t = 1.0 - (dy * dy) / float(max(1, ry * ry))
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if (yy0 <= yc < yy1) or (yy1 <= yc < yy0):
                    t = (yc - yy0) / float(yy1 - yy0)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) < 2:
                continue
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[k])))
                xb = min(self.w, int(math.ceil(xs[k + 1])))
                if xb > xa:
                    self.rect(xa, y, xb - xa, 1, c)

    def line(self, x0, y0, x1, y1, wd, c):
        dx = x1 - x0
        dy = y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 0.001:
            self.circle(int(x0), int(y0), max(1, int(wd) // 2), c)
            return
        nx = -dy / ln * wd / 2.0
        ny = dx / ln * wd / 2.0
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)
        self.circle(int(x0), int(y0), max(1, int(wd) // 2), c)
        self.circle(int(x1), int(y1), max(1, int(wd) // 2), c)

    def rrect(self, x, y, w, h, r, c):
        r = min(int(r), int(w) // 2, int(h) // 2)
        self.rect(x + r, y, w - 2 * r, h, c)
        self.rect(x, y + r, w, h - 2 * r, c)
        for (cx, cy) in ((x + r, y + r), (x + w - r - 1, y + r),
                         (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.circle(cx, cy, r, c)

    def blit(self, bmp, bw, bh, x, y, color):
        r0, g0, b0 = color
        for yy in range(bh):
            py = y + yy
            if py < 0 or py >= self.h:
                continue
            row = yy * bw
            for xx in range(bw):
                cov = bmp[row + xx]
                if cov == 0:
                    continue
                px = x + xx
                if px < 0 or px >= self.w:
                    continue
                base = (py * self.w + px) * 3
                if cov >= 4:
                    self.px[base] = r0
                    self.px[base + 1] = g0
                    self.px[base + 2] = b0
                else:
                    self.px[base] = (r0 * cov + self.px[base] * (4 - cov)) // 4
                    self.px[base + 1] = (g0 * cov + self.px[base + 1] * (4 - cov)) // 4
                    self.px[base + 2] = (b0 * cov + self.px[base + 2] * (4 - cov)) // 4

    def text(self, font, s, x, y, size, color, bold=False):
        """Draw string with baseline at y. Returns width drawn."""
        pen = float(x)
        for ch in s:
            gid = font.glyph_id(ord(ch))
            bmp, bw, bh, xoff, yoff, adv = render_glyph(font, gid, size)
            if bw and bh:
                self.blit(bmp, bw, bh, int(round(pen)) + xoff, int(y) + yoff, color)
                if bold:
                    self.blit(bmp, bw, bh, int(round(pen)) + xoff + 1, int(y) + yoff, color)
            pen += adv
        return pen - x

    def vgrad(self, x, y, w, h, top, bottom):
        for i in range(int(h)):
            t = i / float(max(1, int(h) - 1))
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.rect(x, y + i, w, 1, c)


# ---------- illustrations (flat vector scenes, 0..100 unit space) ----------
def _unit(x, y, w, h):
    u = w / 100.0
    v = h / 100.0
    return (lambda p: x + int(p * u),
            lambda p: y + int(p * v),
            lambda p: int(p * u),
            lambda p: int(p * v))


def ill_hero(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (248, 176, 96), (146, 74, 66))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.circle(X(80), Y(24), SY(11), (255, 236, 190))
    cv.circle(X(80), Y(24), SY(8), (255, 214, 130))
    cv.poly([(X(0), Y(62)), (X(28), Y(46)), (X(55), Y(62)), (X(100), Y(50)),
             (X(100), Y(100)), (X(0), Y(100))], (214, 164, 104))
    cv.poly([(X(0), Y(78)), (X(35), Y(64)), (X(70), Y(80)), (X(100), Y(68)),
             (X(100), Y(100)), (X(0), Y(100))], (178, 128, 76))
    cv.poly([(X(66), Y(62)), (X(78), Y(62)), (X(78), Y(72)), (X(88), Y(72)),
             (X(88), Y(82)), (X(100), Y(82)), (X(100), Y(100)), (X(66), Y(100))],
            (150, 108, 66))
    cv.poly([(X(74), Y(72)), (X(84), Y(72)), (X(84), Y(82)), (X(94), Y(82)),
             (X(94), Y(92)), (X(100), Y(92)), (X(100), Y(100)), (X(74), Y(100))],
            (132, 94, 58))
    cv.poly([(X(82), Y(82)), (X(90), Y(82)), (X(90), Y(92)), (X(100), Y(92)),
             (X(100), Y(100)), (X(82), Y(100))], (116, 82, 52))
    cv.rect(X(8), Y(84), SX(10), SY(5), (60, 42, 28))
    cv.rect(X(10), Y(80), SX(6), SY(4), (60, 42, 28))
    cv.circle(X(11), Y(90), SY(2), (30, 20, 14))
    cv.circle(X(16), Y(90), SY(2), (30, 20, 14))
    cv.rect(X(24), Y(86), SX(8), SY(4), (60, 42, 28))
    cv.circle(X(26), Y(91), SY(2), (30, 20, 14))
    cv.circle(X(30), Y(91), SY(2), (30, 20, 14))
    cv.line(X(42), Y(26), X(62), Y(26), 2, (60, 40, 30))
    cv.ellipse(X(52), Y(30), SX(8), SY(4), (200, 60, 50))
    cv.rect(X(50), Y(28), SX(4), SY(3), (255, 255, 255))
    cv.line(X(60), Y(30), X(68), Y(33), 2, (200, 60, 50))
    cv.line(X(68), Y(33), X(68), Y(28), 2, (200, 60, 50))
    cv.circle(X(46), Y(31), SY(1), (255, 220, 150))
    cv.poly([(X(38), Y(86)), (X(44), Y(78)), (X(50), Y(86))], (255, 255, 255))
    cv.rect(X(42), Y(81), SX(3), SY(2), (200, 60, 50))
    cv.circle(X(20), Y(70), SY(2), (240, 210, 170))
    cv.circle(X(34), Y(74), SY(2), (240, 210, 170))
    cv.circle(X(44), Y(68), SY(2), (240, 210, 170))


def ill_gambia(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (206, 232, 196))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.rect(X(10), Y(86), SX(80), SY(6), (120, 170, 110))
    cv.circle(X(50), Y(26), SY(7), (255, 255, 255))
    cv.circle(X(50), Y(26), SY(7), (255, 255, 255))
    cv.circle(X(50), Y(40), SY(3), (200, 200, 200))
    cv.circle(X(50), Y(52), SY(3), (200, 200, 200))
    cv.rect(X(34), Y(58), SX(32), SY(30), (46, 125, 70))
    cv.ellipse(X(50), Y(58), SX(16), SY(5), (30, 90, 50))
    cv.rect(X(34), Y(66), SX(32), SY(5), (178, 34, 34))
    cv.rect(X(34), Y(76), SX(32), SY(5), (31, 78, 121))
    cv.rect(X(14), Y(14), SX(20), SY(3), (178, 34, 34))
    cv.rect(X(14), Y(17), SX(20), SY(3), (31, 78, 121))
    cv.rect(X(14), Y(20), SX(20), SY(3), (46, 125, 70))


def ill_seachina(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (64, 140, 200), (24, 80, 140))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.poly([(X(0), Y(78)), (X(15), Y(70)), (X(30), Y(78)), (X(45), Y(70)),
             (X(60), Y(78)), (X(75), Y(70)), (X(90), Y(78)), (X(100), Y(72)),
             (X(100), Y(100)), (X(0), Y(100))], (220, 235, 245))
    cv.poly([(X(8), Y(52)), (X(40), Y(52)), (X(36), Y(64)), (X(12), Y(64))],
            (70, 70, 74))
    cv.rect(X(16), Y(40), SX(14), SY(12), (240, 240, 240))
    cv.rect(X(20), Y(34), SX(6), SY(6), (240, 240, 240))
    cv.poly([(X(62), Y(56)), (X(92), Y(56)), (X(88), Y(66)), (X(66), Y(66))],
            (250, 250, 250))
    cv.rect(X(72), Y(44), SX(10), SY(12), (220, 225, 230))
    cv.line(X(78), Y(44), X(78), Y(30), 2, (200, 200, 200))
    for (dx, dy) in ((46, 40), (50, 34), (54, 28), (50, 46), (56, 40), (60, 34)):
        cv.circle(X(dx), Y(dy), SY(2), (190, 225, 245))
    cv.line(X(46), Y(44), X(60), Y(30), 2, (190, 225, 245))


def ill_bitcoin(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (24, 34, 56))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.circle(X(50), Y(46), SY(30), (240, 180, 40))
    cv.circle(X(50), Y(46), SY(24), (212, 154, 20))
    bw = text_width(font, "B", 44)
    cv.text(font, "B", X(50) - int(bw / 2), Y(46) + 16, 44, (120, 80, 0), bold=True)
    cv.line(X(10), Y(24), X(26), Y(34), 3, (220, 60, 60))
    cv.line(X(26), Y(34), X(42), Y(30), 3, (220, 60, 60))
    cv.line(X(42), Y(30), X(58), Y(46), 3, (220, 60, 60))
    cv.line(X(58), Y(46), X(76), Y(42), 3, (220, 60, 60))
    cv.line(X(76), Y(42), X(90), Y(58), 3, (220, 60, 60))
    cv.circle(X(90), Y(58), SY(3), (220, 60, 60))
    cv.rect(X(8), Y(84), SX(84), SY(3), (70, 90, 120))


def ill_dgp(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (205, 226, 240), (240, 232, 210))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.rect(X(10), Y(88), SX(80), SY(6), (90, 140, 90))
    cv.rect(X(32), Y(74), SX(36), SY(14), (176, 92, 52))
    cv.rect(X(36), Y(62), SX(28), SY(12), (190, 106, 62))
    cv.rect(X(40), Y(52), SX(20), SY(10), (176, 92, 52))
    cv.rect(X(44), Y(42), SX(12), SY(10), (190, 106, 62))
    cv.rect(X(47), Y(34), SX(6), SY(8), (176, 92, 52))
    cv.circle(X(50), Y(30), SY(4), (212, 164, 40))
    cv.rect(X(46), Y(78), SX(8), SY(10), (90, 60, 40))
    cv.line(X(16), Y(88), X(16), Y(44), 2, (90, 70, 50))
    cv.rect(X(16), Y(44), SX(12), SY(4), (255, 153, 51))
    cv.rect(X(16), Y(48), SX(12), SY(4), (255, 255, 255))
    cv.rect(X(16), Y(52), SX(12), SY(4), (19, 136, 8))


def ill_canada(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (232, 238, 244))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.rect(X(8), Y(38), SX(34), SY(26), (255, 255, 255))
    cv.rect(X(8), Y(38), SX(34), SY(9), (255, 153, 51))
    cv.rect(X(8), Y(55), SX(34), SY(9), (19, 136, 8))
    cv.circle(X(25), Y(51), SY(3), (0, 0, 128))
    cv.rect(X(58), Y(38), SX(34), SY(26), (255, 255, 255))
    cv.rect(X(58), Y(38), SX(8), SY(26), (200, 30, 30))
    cv.rect(X(84), Y(38), SX(8), SY(26), (200, 30, 30))
    cv.poly([(X(75), Y(44)), (X(79), Y(52)), (X(75), Y(60)), (X(71), Y(52))],
            (200, 30, 30))
    cv.line(X(75), Y(60), X(75), Y(64), 2, (200, 30, 30))
    cv.line(X(44), Y(51), X(56), Y(51), 3, (198, 154, 60))
    cv.poly([(X(56), Y(46)), (X(56), Y(56)), (X(62), Y(51))], (198, 154, 60))
    cv.rect(X(20), Y(76), SX(60), SY(5), (120, 150, 120))


def ill_indonesia(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (252, 222, 170), (200, 225, 190))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.circle(X(50), Y(26), SY(10), (255, 200, 90))
    cv.rect(X(8), Y(86), SX(84), SY(6), (80, 140, 90))
    cv.rect(X(18), Y(58), SX(16), SY(28), (120, 100, 80))
    cv.rect(X(20), Y(48), SX(12), SY(10), (120, 100, 80))
    cv.rect(X(23), Y(40), SX(6), SY(8), (120, 100, 80))
    cv.rect(X(66), Y(58), SX(16), SY(28), (120, 100, 80))
    cv.rect(X(68), Y(48), SX(12), SY(10), (120, 100, 80))
    cv.rect(X(71), Y(40), SX(6), SY(8), (120, 100, 80))
    cv.line(X(88), Y(86), X(88), Y(56), 3, (90, 70, 50))
    cv.line(X(88), Y(56), X(74), Y(48), 2, (46, 125, 70))
    cv.line(X(88), Y(56), X(98), Y(46), 2, (46, 125, 70))
    cv.line(X(88), Y(62), X(76), Y(58), 2, (46, 125, 70))


def ill_henna(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (246, 226, 196))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.circle(X(50), Y(50), SY(30), (150, 80, 40))
    cv.circle(X(50), Y(50), SY(24), (246, 226, 196))
    cv.circle(X(50), Y(50), SY(17), (150, 80, 40))
    cv.circle(X(50), Y(50), SY(11), (246, 226, 196))
    cv.circle(X(50), Y(50), SY(6), (192, 110, 50))
    for (dx, dy) in ((50, 24), (50, 76), (24, 50), (76, 50),
                      (32, 32), (68, 32), (32, 68), (68, 68)):
        cv.circle(X(dx), Y(dy), SY(2), (150, 80, 40))
    cv.poly([(X(84), Y(84)), (X(92), Y(96)), (X(78), Y(94))], (120, 60, 30))
    cv.circle(X(14), Y(86), SY(4), (192, 110, 50))


def ill_ioc(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (214, 226, 236), (236, 238, 240))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.rect(X(10), Y(88), SX(80), SY(6), (140, 150, 140))
    cv.rect(X(14), Y(58), SX(26), SY(30), (110, 118, 128))
    cv.rect(X(42), Y(66), SX(22), SY(22), (130, 138, 148))
    cv.rect(X(66), Y(62), SX(18), SY(26), (110, 118, 128))
    cv.rect(X(18), Y(40), SX(6), SY(20), (90, 98, 108))
    cv.rect(X(28), Y(32), SX(6), SY(28), (90, 98, 108))
    cv.circle(X(21), Y(28), SY(5), (220, 225, 230))
    cv.circle(X(31), Y(20), SY(5), (220, 225, 230))
    cv.circle(X(76), Y(46), SY(10), (46, 125, 70))
    cv.ellipse(X(76), Y(38), SX(5), SY(8), (30, 90, 50))
    cv.line(X(76), Y(46), X(76), Y(56), 2, (30, 90, 50))


def ill_fiscal(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (238, 240, 242))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.line(X(16), Y(84), X(88), Y(84), 2, (60, 60, 60))
    cv.line(X(16), Y(84), X(16), Y(16), 2, (60, 60, 60))
    cv.rect(X(26), Y(66), SX(12), SY(18), (31, 78, 121))
    cv.rect(X(44), Y(52), SX(12), SY(32), (14, 124, 123))
    cv.rect(X(62), Y(38), SX(12), SY(46), (46, 125, 50))
    cv.line(X(24), Y(62), X(44), Y(48), 3, (198, 154, 60))
    cv.line(X(44), Y(48), X(62), Y(34), 3, (198, 154, 60))
    cv.line(X(62), Y(34), X(80), Y(24), 3, (198, 154, 60))
    cv.circle(X(80), Y(24), SY(3), (198, 154, 60))
    tw = text_width(font, "4.3%", 16)
    cv.text(font, "4.3%", X(84) - int(tw), Y(18), 16, (22, 22, 22), bold=True)


def ill_swim(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (40, 150, 210), (16, 90, 160))
    X, Y, SX, SY = _unit(x, y, w, h)
    for yy in (24, 48, 72):
        cv.line(X(6), Y(yy), X(94), Y(yy), 2, (255, 255, 255))
    cv.circle(X(30), Y(46), SY(7), (240, 200, 170))
    cv.ellipse(X(48), Y(52), SX(14), SY(6), (240, 200, 170))
    cv.line(X(40), Y(48), X(28), Y(36), 3, (240, 200, 170))
    cv.line(X(56), Y(52), X(68), Y(42), 3, (240, 200, 170))
    cv.circle(X(82), Y(20), SY(9), (255, 255, 255))
    cv.circle(X(82), Y(20), SY(7), (40, 60, 90))
    cv.line(X(82), Y(20), X(82), Y(13), 2, (255, 255, 255))
    cv.line(X(82), Y(20), X(86), Y(23), 2, (255, 255, 255))
    cv.circle(X(14), Y(86), SY(3), (255, 255, 255))
    cv.circle(X(24), Y(90), SY(3), (255, 255, 255))


def _ring(cv, X, Y, SY, cx, cy, r, col, bg):
    cv.circle(X(cx), Y(cy), SY(r), col)
    cv.circle(X(cx), Y(cy), SY(r - 3), bg)


def ill_narang(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (250, 250, 250))
    X, Y, SX, SY = _unit(x, y, w, h)
    bg = (250, 250, 250)
    _ring(cv, X, Y, SY, 28, 36, 10, (0, 133, 199), bg)
    _ring(cv, X, Y, SY, 50, 36, 10, (252, 177, 49), bg)
    _ring(cv, X, Y, SY, 72, 36, 10, (0, 0, 0), bg)
    _ring(cv, X, Y, SY, 39, 54, 10, (0, 166, 81), bg)
    _ring(cv, X, Y, SY, 61, 54, 10, (238, 0, 51), bg)
    cv.rect(X(80), Y(66), SX(7), SY(20), (120, 80, 50))
    cv.poly([(X(78), Y(66)), (X(89), Y(66)), (X(83), Y(50))], (255, 140, 30))
    cv.poly([(X(81), Y(64)), (X(86), Y(64)), (X(83), Y(54))], (255, 200, 60))
    cv.rect(X(10), Y(88), SX(80), SY(4), (200, 200, 200))


def ill_lebanon(cv, font, x, y, w, h):
    cv.vgrad(x, y, w, h, (222, 236, 222), (200, 220, 200))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.poly([(X(50), Y(16)), (X(62), Y(38)), (X(38), Y(38))], (30, 110, 60))
    cv.poly([(X(50), Y(30)), (X(66), Y(56)), (X(34), Y(56))], (30, 110, 60))
    cv.poly([(X(50), Y(46)), (X(70), Y(72)), (X(30), Y(72))], (30, 110, 60))
    cv.rect(X(47), Y(72), SX(6), SY(14), (120, 80, 50))
    cv.line(X(16), Y(86), X(16), Y(58), 2, (90, 70, 50))
    cv.rect(X(8), Y(42), SX(16), SY(16), (255, 255, 255))
    cv.rect(X(8), Y(42), SX(16), SY(3), (178, 34, 34))
    cv.line(X(82), Y(86), X(82), Y(62), 2, (90, 70, 50))
    cv.rect(X(74), Y(46), SX(16), SY(16), (255, 255, 255))
    cv.rect(X(74), Y(46), SX(16), SY(3), (31, 78, 121))
    cv.circle(X(26), Y(90), SY(4), (240, 200, 170))
    cv.circle(X(40), Y(92), SY(4), (200, 170, 140))
    cv.circle(X(56), Y(90), SY(4), (240, 200, 170))
    cv.circle(X(70), Y(92), SY(4), (200, 170, 140))


def ill_manutd(cv, font, x, y, w, h):
    cv.rect(x, y, w, h, (242, 205, 198))
    X, Y, SX, SY = _unit(x, y, w, h)
    cv.rrect(X(12), Y(40), SX(76), SY(34), 4, (200, 30, 30))
    cv.rect(X(18), Y(48), SX(14), SY(10), (255, 255, 255))
    cv.rect(X(36), Y(48), SX(14), SY(10), (255, 255, 255))
    cv.rect(X(54), Y(48), SX(14), SY(10), (255, 255, 255))
    cv.rect(X(72), Y(48), SX(10), SY(10), (255, 255, 255))
    cv.circle(X(26), Y(76), SY(5), (30, 30, 30))
    cv.circle(X(72), Y(76), SY(5), (30, 30, 30))
    cv.rect(X(12), Y(66), SX(76), SY(4), (150, 20, 20))
    cv.circle(X(20), Y(90), SY(5), (240, 200, 170))
    cv.circle(X(34), Y(92), SY(5), (200, 170, 140))
    cv.circle(X(48), Y(90), SY(5), (240, 200, 170))
    cv.circle(X(62), Y(92), SY(5), (200, 170, 140))
    cv.circle(X(76), Y(90), SY(5), (240, 200, 170))
    cv.line(X(20), Y(30), X(30), Y(34), 2, (120, 20, 20))
    cv.line(X(78), Y(30), X(68), Y(34), 2, (120, 20, 20))


ILLUSTRATIONS = {
    "hero": ill_hero,
    "gambia": ill_gambia,
    "seachina": ill_seachina,
    "bitcoin": ill_bitcoin,
    "dgp": ill_dgp,
    "canada": ill_canada,
    "indonesia": ill_indonesia,
    "henna": ill_henna,
    "ioc": ill_ioc,
    "fiscal": ill_fiscal,
    "swim": ill_swim,
    "narang": ill_narang,
    "lebanon": ill_lebanon,
    "manutd": ill_manutd,
}


# ---------- content (verified brief only) ----------
HERO = {
    "headline": "SEVEN GUNMEN DEAD, ~950 RESCUED AT REKO DIQ MINE",
    "sub": "Militants stormed Barrick's copper-gold mine; the rescue ended "
           "Saturday. 8 dead - 1 Australian, 2 South Africans, 5 Pakistanis "
           "incl. 1 soldier - and about 30 hostages seized.",
    "src": "AP / CNN",
}

CARDS = [
    {"ill": "gambia", "chip": "VOTE", "src": "Reuters",
     "title": "GAMBIA VOTES AS BARROW SEEKS THIRD TERM",
     "body": "Polls shut Saturday; count under way. IEC calls the result on Sunday night."},
    {"ill": "seachina", "chip": "WORLD", "src": "Reuters",
     "title": "CHINA FIRES WATER CANNON AT PHILIPPINE SHIP",
     "body": "Manila says survey ship TAN SUO ER HAO worked 9 days in its EEZ without a permit."},
    {"ill": "bitcoin", "chip": "MARKETS", "src": "Reuters",
     "title": "BITCOIN SLIDES 13.8% TO $41,399",
     "body": "Down 13.8% to $41,399 on Saturday at 13:05 GMT."},
    {"ill": "dgp", "chip": "WORLD", "src": "The Daily Jagran",
     "title": "MODI AT TOP POLICE CHIEFS' MEET IN TIRUPATI",
     "body": "PM Modi attends the 61st All-India DGP Conference in Tirupati, Andhra Pradesh."},
    {"ill": "canada", "chip": "WORLD", "src": "The Daily Jagran",
     "title": "MODI TO VISIT CANADA 11-12 DEC",
     "body": "Modi visits Canada on 11-12 Dec to seal a major trade agreement."},
    {"ill": "indonesia", "chip": "MARKETS", "src": "The Daily Jagran",
     "title": "INDONESIA SHOWS OFF $194BN PIPELINE",
     "body": "A $194bn investment pipeline shown at the first New Asia Forum in Bali."},
    {"ill": "henna", "chip": "CULTURE", "src": "The Daily Jagran",
     "title": "HENNA JOINS UNESCO HERITAGE LIST",
     "body": "Henna joins UNESCO's intangible heritage list; India's tally rises to 17."},
    {"ill": "ioc", "chip": "MARKETS", "src": "Reuters",
     "title": "IOC CLEARS $1.8BN GREEN AMMONIA PROJECT",
     "body": "A $1.8bn green ammonia and petrochemicals project, 500,000 tonnes a year."},
    {"ill": "fiscal", "chip": "MARKETS", "src": "Reuters",
     "title": "SITHARAMAN CONFIDENT ON 4.3% DEFICIT GOAL",
     "body": "Sitharaman is confident the FY27 deficit target of 4.3% of GDP will be met."},
    {"ill": "swim", "chip": "SPORT", "src": "Reuters",
     "title": "MARCHAND, DOUGLASS SMASH WORLD RECORDS",
     "body": "Marchand 3:52.23, 400m medley; Douglass 22.65, 50m free."},
    {"ill": "narang", "chip": "SPORT", "src": "Reuters",
     "title": "NARANG TO LEAD INDIAN OLYMPIC BODY",
     "body": "Narang elected IOA president; Ahmedabad's 2036 bid gains pace."},
    {"ill": "lebanon", "chip": "WORLD", "src": "Reuters",
     "title": "HEZBOLLAH CHIEF VOWS MORE PROTESTS",
     "body": "Naim Qassem vows more protests against Lebanon's government."},
    {"ill": "manutd", "chip": "SPORT", "src": "Reuters",
     "title": "UNITED FANS BLOCK TEAM BUS; KICKOFF DELAYED",
     "body": "Fans block the bus; kickoff delayed. One win in 13 league games."},
]

ALSO = [
    ("Guangdong tunnel fire kills 26", "Xinhua"),
    ("F-16 jet down in Strait of Hormuz; pilot rescued", "AP"),
    ("Trump names Mike Waltz press secretary from 1 Jan 2027", "AP"),
    ("Nvidia delays 10-Q filing; flags material weakness", "Reuters"),
    ("Gukesh draws Game 8 vs Sindarov at World Chess Championship", "Reuters"),
    ("KL Rahul named India ODI vice-captain", "The Daily Jagran"),
]

TIMELINE = [
    ("13:05 GMT Sat", "Bitcoin hits $41,399"),
    ("17:00 GMT Sat", "Gambia polls close"),
    ("17:25 GMT Sat", "Water cannon fired"),
    ("Sat night", "Reko Diq rescue ends"),
    ("Sun night", "Gambia results out"),
    ("Sunday", "Modi at DGP meet"),
]

NUMBERS = [
    ("1.14m", "Gambia voters"),
    ("1,773", "polling stations"),
    ("~950", "rescued at Reko Diq"),
    ("$194bn", "Indonesia pipeline"),
    ("$41,399", "Bitcoin price"),
    ("3:52.23", "Marchand 400m WR"),
    ("26", "tunnel fire deaths"),
    ("17", "UNESCO list, India"),
]


def row_xs(x0, total_w, n, gap):
    w = (total_w - gap * (n - 1)) // n
    out = []
    cx = x0
    for i in range(n):
        ww = w if i < n - 1 else total_w - (cx - x0)
        out.append((cx, ww))
        cx += ww + gap
    return out


def draw_chip(cv, font, x, y, label, size=10, h=15):
    col = CHIP[label]
    w = int(text_width(font, label, size)) + 14
    cv.rrect(x, y, w, h, 3, col)
    cv.text(font, label, x + 7, y + h - 4, size, (255, 255, 255), bold=True)
    return w


def draw_card(cv, font, card, x, y, w, h, narrow):
    cv.rect(x, y, w, h, BORDER)
    cv.rect(x + 1, y + 1, w - 2, h - 2, CARD)
    iw = 68 if narrow else 84
    ILLUSTRATIONS[card["ill"]](cv, font, x + 6, y + 6, iw, h - 12)
    tx = x + 12 + iw
    tw = x + w - 8 - tx
    ty = y + 16
    hlines = wrap_lines(font, card["title"], 15, tw)[:2]
    for ln in hlines:
        cv.text(font, ln, tx, ty, 15, INK, bold=True)
        ty += 16
    bs = 12 if narrow else 14
    blh = 13 if narrow else 14
    ty += 3
    for ln in wrap_lines(font, card["body"], bs, tw)[:3]:
        cv.text(font, ln, tx, ty, bs, INK)
        ty += blh
    cyw = y + h - 32
    draw_chip(cv, font, tx, cyw, card["chip"])
    cv.text(font, card["src"] + " • 6 Dec 2026", tx, cyw + 26, 11, MUTED)


def draw_page(cv, font):
    mx = 14
    cw = W - 2 * mx
    # masthead
    cv.rect(0, 0, W, 66, NAVY)
    cv.rect(0, 66, W, 3, GOLD)
    cv.text(font, "THE WORLD TODAY", mx, 47, 44, (255, 255, 255), bold=True)
    d1 = "Sunday, 6 December 2026"
    cv.text(font, d1, W - mx - int(text_width(font, d1, 17)), 34, 17,
            (255, 255, 255), bold=True)
    d2 = "EDITION 06 DEC 2026  •  20 STORIES"
    cv.text(font, d2, W - mx - int(text_width(font, d2, 11)), 52, 11, (200, 205, 215))
    # hero
    hy = 72
    hh = 192
    cv.rect(mx, hy, cw, hh, BORDER)
    cv.rect(mx + 1, hy + 1, cw - 2, hh - 2, CARD)
    ILLUSTRATIONS["hero"](cv, font, mx + 1, hy + 1, cw - 2, 106)
    cv.text(font, HERO["headline"], mx + 10, hy + 134, 30, INK, bold=True)
    sy = hy + 152
    for ln in wrap_lines(font, HERO["sub"], 14, cw - 20)[:2]:
        cv.text(font, ln, mx + 10, sy, 14, INK)
        sy += 16
    chw = draw_chip(cv, font, mx + 10, hy + 174, "BREAKING", size=11, h=16)
    cv.text(font, HERO["src"] + " • 6 Dec 2026", mx + 10 + chw + 8, hy + 186, 12, MUTED)
    # legend
    ly = 276
    cv.text(font, "CHIPS:", mx, ly + 14, 11, MUTED, bold=True)
    lx = mx + 52
    for label in ("BREAKING", "VOTE", "MARKETS", "SPORT", "WORLD", "CULTURE"):
        lx += draw_chip(cv, font, lx, ly + 2, label) + 6
    # cards
    rows = [(300, 120, 3, CARDS[0:3]), (428, 120, 3, CARDS[3:6]),
            (556, 120, 3, CARDS[6:9]), (684, 140, 4, CARDS[9:13])]
    for (ry, rh, ncol, group) in rows:
        for (cx, cwd), card in zip(row_xs(mx, cw, ncol, 10), group):
            draw_card(cv, font, card, cx, ry, cwd, rh, ncol == 4)
    # also today
    ay = 830
    cv.text(font, "ALSO TODAY", mx, ay + 12, 12, NAVY, bold=True)
    cv.rect(mx, ay + 17, cw, 2, GOLD)
    for idx, (title, src) in enumerate(ALSO):
        col = idx % 3
        r = idx // 3
        ix = mx + col * ((cw - 20) // 3 + 10)
        iw = (cw - 20) // 3
        iy = ay + 30 + r * 30
        full = title + " (" + src + ")"
        for li, ln in enumerate(wrap_lines(font, full, 13, iw)[:2]):
            cut = ln.find(" (")
            if cut >= 0:
                pre = ln[:cut]
                post = ln[cut:]
                px = ix
                px += int(cv.text(font, pre, px, iy + li * 14, 13, INK, bold=True))
                cv.text(font, post, px, iy + li * 14, 13, MUTED)
            else:
                cv.text(font, ln, ix, iy + li * 14, 13, INK, bold=True)
    # timeline
    ty = 910
    cv.text(font, "TIMELINE — UTC", mx, ty + 11, 11, NAVY, bold=True)
    cv.rect(mx, ty + 16, cw, 1, GOLD)
    for (ex, ew), (tm, label) in zip(row_xs(mx, cw, 6, 8), TIMELINE):
        cv.circle(ex + 4, ty + 16, 4, NAVY)
        cv.text(font, tm, ex, ty + 32, 12, INK, bold=True)
        cv.text(font, label, ex, ty + 45, 12, MUTED)
    # day in numbers
    ny = 960
    cv.text(font, "DAY IN NUMBERS", mx, ny + 11, 11, NAVY, bold=True)
    for (bx, bw), (num, label) in zip(row_xs(mx, cw, 8, 6), NUMBERS):
        cv.rect(bx, ny + 16, bw, 32, BORDER)
        cv.rect(bx + 1, ny + 17, bw - 2, 30, CARD)
        cv.text(font, num, bx + bw // 2 - int(text_width(font, num, 17) / 2),
                ny + 36, 17, NAVY, bold=True)
        cv.text(font, label, bx + bw // 2 - int(text_width(font, label, 10) / 2),
                ny + 45, 10, MUTED)
    # footer
    foot = "Sources: AP • CNN • Reuters • The Daily Jagran • Xinhua — All times UTC — Sunday, 6 December 2026"
    cv.text(font, foot, W // 2 - int(text_width(font, foot, 10) / 2), 1020, 10, MUTED)


def build():
    raw = zlib.decompress(base64.b64decode("".join(FONT_B64)))
    font = Font(raw)
    used = set()
    for s in [HERO["headline"], HERO["sub"], HERO["src"]]:
        used.update(s)
    for c in CARDS:
        used.update(c["title"])
        used.update(c["body"])
        used.update(c["src"])
    for (t, s) in ALSO:
        used.update(t)
        used.update(s)
    for (t, s) in TIMELINE:
        used.update(t)
        used.update(s)
    for (n, l) in NUMBERS:
        used.update(n)
        used.update(l)
    used.update("THE WORLD TODAYSunday, 6 December 2026EDITION 06 DEC  •  20 STORIES")
    used.update("CHIPS:BREAKINGVOTEMARKETSSPORTWORLDCULTUREALSO TODAYTIMELINE — UTCDAY IN NUMBERS")
    used.update("Sources: AP • CNN • Reuters • The Daily Jagran • Xinhua — All times UTC — Sunday, 6 December 2026")
    missing = sorted(ch for ch in used if ch != " " and font.glyph_id(ord(ch)) == 0)
    if missing:
        print("MISSING GLYPHS:", [hex(ord(ch)) for ch in missing])
    cv = Canvas(W, H, PAPER)
    draw_page(cv, font)
    data = png_bytes(W, H, cv.px)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    import hashlib
    print("wrote /output/entry.png", len(data), "bytes",
          "sha256", hashlib.sha256(data).hexdigest())
    print("font glyphs:", len(font.cmap), "upem:", font.upem)
    return data


if __name__ == "__main__":
    build()
