import base64
import struct
import zlib

BG_DEEP = "#090B12"
BG_BASE = "#0D0E13"
VIOLET = "rgb(139, 110, 255)"
AZURE = "rgb(34, 211, 238)"
GREEN = "rgb(52, 211, 153)"
TEXT = "#F0F0F5"
BODY = "#B8B8C2"
SOFT = "#A5A5A5"
MUTED = "#8C8C8C"
GLASS = "rgba(255,255,255,0.08)"
TOP_EDGE = "rgba(255,255,255,0.14)"
WASH_VIOLET = "rgb(59, 47, 99)"
WASH_TEAL = "rgb(30, 78, 95)"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'SFMono-Regular', Menlo, monospace"
ACCENTS = {"violet": VIOLET, "azure": AZURE, "green": GREEN, "active": GREEN}
GRAIN_SIZE = 128
GRAIN_ALPHA = 14
GRAIN_SEED = 0x2545F491
COMMON_CSS = (
    ".og-wash,.og-orbit{transform-box:fill-box;transform-origin:center;will-change:transform,opacity}"
    ".og-wash--a{animation:og-drift-a 16s ease-in-out infinite alternate}"
    ".og-wash--b{animation:og-drift-b 19s ease-in-out infinite alternate}"
    ".og-orbit--a{animation:og-orbit-a 12s ease-in-out infinite}"
    ".og-orbit--b{animation:og-orbit-b 12s ease-in-out infinite}"
    ".og-led-core{transform-box:fill-box;transform-origin:center;animation:og-led-core 2.2s ease-in-out infinite}"
    ".og-led-ring{transform-box:fill-box;transform-origin:center;animation:og-led-ring 2.2s ease-out infinite}"
    ".og-flicker{transform-box:fill-box;transform-origin:center;animation:og-flicker 3.6s ease-in-out infinite}"
    ".og-shimmer{opacity:0;will-change:transform,opacity;animation:og-shimmer 5s cubic-bezier(.4,0,.2,1) infinite}"
    ".og-meter-fill{transform-box:fill-box;transform-origin:left center;animation:og-meter-in 1.5s cubic-bezier(.22,1,.36,1) .2s both}"
    ".og-cell{transform-box:fill-box;transform-origin:center;opacity:var(--base-op,.8);will-change:transform,opacity;animation:og-wave 6s cubic-bezier(.4,0,.2,1) infinite;animation-delay:var(--d,0s)}"
    ".og-cell--violet{--base-fill:#8B6EFF;fill:#8B6EFF}"
    ".og-cell--azure{--base-fill:#22D3EE;fill:#22D3EE}"
    ".og-cell--empty{--base-fill:rgba(255,255,255,0.07);fill:rgba(255,255,255,0.07);animation-name:og-wave-soft}"
    "@keyframes og-drift-a{0%{transform:translate(-26px,-12px) scale(0.94);opacity:.62}50%{opacity:.92}100%{transform:translate(30px,16px) scale(1.1);opacity:.72}}"
    "@keyframes og-drift-b{0%{transform:translate(24px,14px) scale(1.06);opacity:.7}50%{opacity:.96}100%{transform:translate(-30px,-16px) scale(0.92);opacity:.64}}"
    "@keyframes og-orbit-a{0%,100%{transform:translate(0,0) scale(1);opacity:.7}25%{transform:translate(28px,-10px) scale(1.08);opacity:.94}50%{transform:translate(14px,18px) scale(.96);opacity:.72}75%{transform:translate(-24px,10px) scale(1.05);opacity:.92}}"
    "@keyframes og-orbit-b{0%,100%{transform:translate(0,0) scale(1.04);opacity:.72}25%{transform:translate(-26px,12px) scale(.94);opacity:.92}50%{transform:translate(-12px,-18px) scale(1.08);opacity:.7}75%{transform:translate(24px,-8px) scale(.98);opacity:.94}}"
    "@keyframes og-led-core{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.55;transform:scale(.82)}}"
    "@keyframes og-led-ring{0%{opacity:.55;transform:scale(.7)}75%,100%{opacity:0;transform:scale(2.2)}}"
    "@keyframes og-flicker{0%,100%{opacity:1;transform:scale(1)}45%{opacity:.42;transform:scale(.82)}70%{opacity:.85;transform:scale(1.04)}}"
    "@keyframes og-shimmer{0%,58%{transform:translateX(-110px);opacity:0}62%{opacity:.95}86%{transform:translateX(310px);opacity:.95}90%,100%{transform:translateX(330px);opacity:0}}"
    "@keyframes og-meter-in{0%{transform:scaleX(0);opacity:.35}100%{transform:scaleX(1);opacity:1}}"
    "@keyframes og-wave{0%,100%{transform:scale(1);opacity:var(--base-op,.8);fill:var(--base-fill,#8B6EFF);filter:none}14%{transform:scale(1.34);opacity:1;fill:var(--wave,#22D3EE);filter:drop-shadow(0 0 4px var(--wave,#22D3EE))}28%{transform:scale(1);opacity:var(--base-op,.8);fill:var(--base-fill,#8B6EFF);filter:none}}"
    "@keyframes og-wave-soft{0%,100%{transform:scale(1);opacity:var(--base-op,.07);fill:var(--base-fill,rgba(255,255,255,0.07));filter:none}14%{transform:scale(1.18);opacity:.28;fill:var(--wave,#22D3EE);filter:none}28%{transform:scale(1);opacity:var(--base-op,.07);fill:var(--base-fill,rgba(255,255,255,0.07));filter:none}}"
    "@media (prefers-reduced-motion:reduce){.og-wash,.og-orbit,.og-led-core,.og-led-ring,.og-flicker,.og-shimmer,.og-meter-fill,.og-cell{animation:none}.og-shimmer{opacity:0}}"
)


def accent(name):
    return ACCENTS.get(name, VIOLET)


def esc(value):
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def n(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def text(x, y, value, size=13, fill=BODY, weight=500, mono=False, anchor="start", spacing=None, cls=None, opacity=None):
    parts = [
        f'x="{n(x)}"',
        f'y="{n(y)}"',
        f'fill="{fill}"',
        f'font-family="{MONO if mono else SANS}"',
        f'font-size="{n(size)}"',
        f'font-weight="{weight}"',
    ]
    if anchor != "start":
        parts.append(f'text-anchor="{anchor}"')
    if spacing is not None:
        parts.append(f'letter-spacing="{spacing}"')
    if cls:
        parts.append(f'class="{cls}"')
    if opacity is not None:
        parts.append(f'opacity="{opacity}"')
    return f'<text {" ".join(parts)}>{esc(value)}</text>'


def sans_width(value, size, weight=500):
    factor = 0.58 if weight >= 600 else 0.54
    return len(str(value)) * size * factor


def _png_chunk(tag, payload):
    body = tag + payload
    return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def grain_png():
    state = GRAIN_SEED
    rows = bytearray()
    for _ in range(GRAIN_SIZE):
        rows.append(0)
        for _ in range(GRAIN_SIZE):
            state ^= (state << 13) & 0xFFFFFFFF
            state ^= state >> 17
            state ^= (state << 5) & 0xFFFFFFFF
            value = 235 if (state % 100) < 55 else 16
            rows.extend((value, value, value, GRAIN_ALPHA))
    header = struct.pack(">IIBBBBB", GRAIN_SIZE, GRAIN_SIZE, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", header)
        + _png_chunk(b"IDAT", zlib.compress(bytes(rows), 9))
        + _png_chunk(b"IEND", b"")
    )


GRAIN_BASE64 = base64.b64encode(grain_png()).decode("ascii")
GRAIN_PATTERN = (
    f'<pattern id="grain" width="{GRAIN_SIZE}" height="{GRAIN_SIZE}" patternUnits="userSpaceOnUse">'
    f'<image href="data:image/png;base64,{GRAIN_BASE64}" width="{GRAIN_SIZE}" height="{GRAIN_SIZE}" image-rendering="pixelated"/>'
    '</pattern>'
)


def chip(x, y, label, size=12.5, accent_color=None, height=34):
    h = height
    pad = 40 if accent_color else 28
    w = round(len(str(label)) * size * 0.62 + pad)
    parts = [
        f'<rect x="{n(x)}" y="{n(y)}" width="{w}" height="{n(h)}" rx="{round(h / 2)}" fill="rgba(255,255,255,0.055)" stroke="{GLASS}"/>'
    ]
    if accent_color:
        parts.append(f'<circle cx="{n(x + 14)}" cy="{n(y + h / 2)}" r="3" fill="{accent_color}"/>')
        parts.append(text(x + 24, y + h / 2 + size * 0.36, label, size=size, fill=TEXT, mono=True, weight=500))
    else:
        parts.append(text(x + w / 2, y + h / 2 + size * 0.36, label, size=size, fill=BODY, mono=True, anchor="middle", weight=500))
    return "".join(parts), w


def led_dot(cx, cy, r=3.2, color=GREEN, pulse=True):
    if not pulse:
        return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{color}"/>'
    return (
        f'<circle class="og-led-ring" cx="{n(cx)}" cy="{n(cy)}" r="{n(r * 1.25)}" fill="{color}" opacity="0.3"/>'
        f'<circle class="og-led-core" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{color}"/>'
    )


def glass_panel(x, y, w, h, rx=10, fill="rgba(255,255,255,0.035)", stroke=GLASS):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(rx)}" fill="{fill}" stroke="{stroke}"/>'


def glow_filter(prefix, blur=4.5, pad=120):
    return (
        f'<filter id="{prefix}-glow" x="-{pad}%" y="-{pad}%" width="{100 + pad * 2}%" height="{100 + pad * 2}%" color-interpolation-filters="sRGB">'
        f'<feGaussianBlur stdDeviation="{n(blur)}" result="blur"/>'
        '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
        '</filter>'
    )


def card_svg(prefix, width, height, title, desc, content, washes, blur=38, extra_defs="", extra_css=""):
    defs = [
        f'<clipPath id="{prefix}-frame"><rect width="{width}" height="{height}" rx="14"/></clipPath>',
        f'<linearGradient id="{prefix}-base" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG_DEEP}"/><stop offset="1" stop-color="{BG_BASE}"/></linearGradient>',
        f'<linearGradient id="{prefix}-top" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="rgba(255,255,255,0)"/><stop offset="0.5" stop-color="{TOP_EDGE}"/><stop offset="1" stop-color="rgba(255,255,255,0)"/></linearGradient>',
        f'<filter id="{prefix}-blur" x="-80%" y="-200%" width="260%" height="500%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{n(blur)}"/></filter>',
        GRAIN_PATTERN,
        extra_defs,
        f'<style>{COMMON_CSS}{extra_css}</style>',
    ]
    wash_parts = []
    for cx, cy, rx, ry, color, opacity, cls in washes:
        ellipse = f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}" fill="{color}" fill-opacity="{opacity}" filter="url(#{prefix}-blur)"/>'
        if cls:
            wash_parts.append(f'<g class="{cls}">{ellipse}</g>')
        else:
            wash_parts.append(ellipse)
    body = [
        f'<g clip-path="url(#{prefix}-frame)">',
        f'<rect width="{width}" height="{height}" fill="url(#{prefix}-base)"/>',
        "".join(wash_parts),
        f'<rect width="{width}" height="{height}" fill="url(#grain)"/>',
        f'<rect x="20" y="1" width="{width - 40}" height="1" fill="url(#{prefix}-top)"/>',
        content,
        '</g>',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" fill="none" stroke="{GLASS}"/>',
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{prefix}-title {prefix}-desc">'
        f'<title id="{prefix}-title">{esc(title)}</title>'
        f'<desc id="{prefix}-desc">{esc(desc)}</desc>'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(body)}'
        '</svg>'
    )
