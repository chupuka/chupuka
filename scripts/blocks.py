from theme import (
    AZURE,
    BODY,
    GLASS,
    GREEN,
    MUTED,
    TEXT,
    VIOLET,
    WASH_TEAL,
    WASH_VIOLET,
    accent,
    card_svg,
    chip,
    glass_panel,
    glow_filter,
    led_dot,
    n,
    sans_width,
    text,
)


def wave_color(t):
    start = (34, 211, 238)
    end = (139, 110, 255)
    mixed = [round(start[index] + (end[index] - start[index]) * t) for index in range(3)]
    return "#{:02X}{:02X}{:02X}".format(*mixed)


def build_header(profile):
    width, height = 840, 150
    prefix = "header"
    role = profile["role"]
    subtitle = profile["specialization"]
    extra_defs = (
        '<filter id="header-glow" x="-80%" y="-200%" width="260%" height="500%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="24"/></filter>'
        '<linearGradient id="header-btn" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="rgb(160,136,255)"/><stop offset="1" stop-color="rgb(139,110,255)"/></linearGradient>'
        '<linearGradient id="header-btn-top" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="rgba(255,255,255,0)"/><stop offset="0.5" stop-color="rgba(255,255,255,0.42)"/><stop offset="1" stop-color="rgba(255,255,255,0)"/></linearGradient>'
        '<linearGradient id="header-shimmer" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="rgba(255,255,255,0)"/><stop offset="0.5" stop-color="rgba(255,255,255,0.85)"/><stop offset="1" stop-color="rgba(255,255,255,0)"/></linearGradient>'
        '<clipPath id="header-btn-clip"><rect x="596" y="52" width="212" height="46" rx="23"/></clipPath>'
    )
    content = [
        f'<ellipse cx="702" cy="75" rx="104" ry="30" fill="{VIOLET}" fill-opacity="0.24" filter="url(#header-glow)"/>',
        '<rect x="32" y="18" width="118" height="28" rx="14" fill="rgba(52,211,153,0.10)" stroke="rgba(52,211,153,0.28)"/>',
        led_dot(49, 32, r=3.6, color=GREEN, pulse=True),
        text(61, 36.5, "ONLINE", size=12, fill=GREEN, weight=600, mono=True, spacing="0.8"),
        text(32, 92, profile["name"], size=50, fill=TEXT, weight=700, spacing="-1.6"),
        text(33, 125, subtitle, size=14, fill=BODY, weight=500),
        '<rect x="596" y="52" width="212" height="46" rx="23" fill="url(#header-btn)" stroke="rgba(185,225,255,0.42)"/>',
        '<rect x="618" y="52.5" width="168" height="1.2" fill="url(#header-btn-top)"/>',
        '<g clip-path="url(#header-btn-clip)"><g class="og-shimmer"><polygon points="588,52 622,52 594,98 560,98" fill="url(#header-shimmer)"/></g></g>',
        '<circle cx="622" cy="75" r="3.6" fill="#0B0816"/>',
        text(716, 80.5, "chupuka.github.io ↗", size=14.5, fill="#0B0816", weight=700, anchor="middle"),
    ]
    washes = [
        (150, 16, 300, 128, WASH_VIOLET, 0.78, "og-orbit og-orbit--a"),
        (720, 142, 280, 120, WASH_TEAL, 0.72, "og-orbit og-orbit--b"),
    ]
    title = f'{profile["name"]} — {role}'
    desc = f'{profile["name"]} — {role}. {subtitle}. Ссылка на портфолио chupuka.github.io.'
    return card_svg(prefix, width, height, title, desc, "".join(content), washes, blur=44, extra_defs=extra_defs)


def build_status(profile, status, data):
    width, height = 840, 145
    prefix = "status"
    panel_y, panel_h = 12, 121
    left_x, left_w = 24, 388
    right_x, right_w = 428, 388
    extra_defs = (
        '<linearGradient id="status-meter" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8B6EFF"/><stop offset="1" stop-color="#22D3EE"/></linearGradient>'
    )
    content = [
        glass_panel(left_x, panel_y, left_w, panel_h, rx=12),
        glass_panel(right_x, panel_y, right_w, panel_h, rx=12),
        text(left_x + 18, panel_y + 28, "STACK", size=11.5, fill=MUTED, mono=True, spacing="1.2"),
        text(right_x + 18, panel_y + 28, "GITHUB", size=11.5, fill=MUTED, mono=True, spacing="1.2"),
    ]
    cursor_x = left_x + 18
    row_y = panel_y + 40
    for index, label in enumerate(status["stack"]):
        if index == 3:
            cursor_x = left_x + 18
            row_y = panel_y + 82
        svg, chip_width = chip(cursor_x, row_y, label, size=12.5)
        content.append(svg)
        cursor_x += chip_width + 8
    metrics = [
        ("REPOS", data["repos"], "violet", 0, 24),
        ("COMMITS", data["commits"], "azure", 1, 24),
        ("RAM", status["ram_label"], "green", 2, 20),
    ]
    cell_w = 352 / 3
    for label, value, color_name, index, value_size in metrics:
        cell_x = right_x + 18 + round(index * cell_w)
        if index:
            content.append(f'<line x1="{cell_x - 8}" y1="{panel_y + 44}" x2="{cell_x - 8}" y2="{panel_y + 100}" stroke="rgba(255,255,255,0.08)"/>')
        color = accent(color_name)
        content.append(f'<circle class="og-flicker" style="animation-delay:{index * 0.55:.2f}s" cx="{cell_x + 4}" cy="{panel_y + 61}" r="3" fill="{color}"/>')
        content.append(text(cell_x + 14, panel_y + 65, label, size=11.5, fill=MUTED, mono=True, spacing="0.9"))
        content.append(text(cell_x, panel_y + 104, value, size=value_size, fill=TEXT, weight=700, mono=True))
    fill_ratio = max(0.0, min(1.0, float(status.get("ram_fill", 0.68))))
    meter_x = right_x + 18
    meter_y = panel_y + 109
    meter_width = round(352 * fill_ratio, 2)
    content.append(f'<rect x="{meter_x}" y="{meter_y}" width="352" height="3" rx="1.5" fill="rgba(255,255,255,0.07)"/>')
    content.append(
        f'<rect class="og-meter-fill" x="{meter_x}" y="{meter_y}" width="{n(meter_width)}" height="3" rx="1.5" fill="url(#status-meter)"/>'
    )
    washes = [
        (60, 0, 260, 120, WASH_VIOLET, 0.68, "og-wash og-wash--a"),
        (790, 145, 260, 120, WASH_TEAL, 0.64, "og-wash og-wash--b"),
    ]
    desc = (
        f'Статус: {status["class"]}. Стек: {", ".join(status["stack"])}. '
        f'Репозиториев: {data["repos"]}, коммитов: {data["commits"]}, RAM {status["ram_label"]}.'
    )
    return card_svg(prefix, width, height, "Статус — стек и GitHub", desc, "".join(content), washes, blur=40, extra_defs=extra_defs)


def build_activity(profile, activity_config, data):
    width, height = 840, 140
    prefix = "activity"
    title = activity_config.get("title", "Активность")
    window = activity_config.get("window", "26 недель")
    extra_defs = glow_filter("activity", blur=2.4, pad=140)
    content = [
        text(30, 32, title, size=17, fill=TEXT, weight=700),
        text(30 + round(sans_width(title, 17, 700)) + 12, 32, f"· {window.upper()}", size=12, fill=MUTED, mono=True, spacing="0.9"),
    ]
    grid = data["grid"][-26:]
    pitch = 13
    x0, y0, radius = 30, 52, 3.2
    styles = {1: 0.38, 2: 0.62, 3: 0.88, 4: 0.96}
    groups = {1: [], 2: [], 3: [], 4: []}
    span = max(1, len(grid) - 1)
    for column_index, column in enumerate(grid):
        delay = column_index * 0.09
        wave = wave_color(column_index / span)
        for row_index, level in enumerate(column[:7]):
            cx = x0 + column_index * pitch
            cy = y0 + row_index * pitch
            if level <= 0:
                content.append(
                    f'<circle class="og-cell og-cell--empty" style="--d:{delay:.2f}s;--wave:{wave};--base-op:0.07" cx="{n(cx)}" cy="{n(cy)}" r="{radius}" fill="rgba(255,255,255,0.07)"/>'
                )
            else:
                bucket = min(level, 4)
                tone = "azure" if bucket >= 4 else "violet"
                fill = "#22D3EE" if bucket >= 4 else "#8B6EFF"
                groups[bucket].append(
                    f'<circle class="og-cell og-cell--{tone}" style="--d:{delay:.2f}s;--wave:{wave};--base-op:{styles[bucket]}" cx="{n(cx)}" cy="{n(cy)}" r="{radius}" fill="{fill}"/>'
                )
    for level in (1, 2, 3, 4):
        if groups[level]:
            content.append('<g filter="url(#activity-glow)">' + "".join(groups[level]) + '</g>')
    content.append('<line x1="392" y1="24" x2="392" y2="118" stroke="rgba(255,255,255,0.08)"/>')
    stats = [
        ("EVENTS", data["events"], "violet", 420),
        ("CONTRIB", data["contributions"], "azure", 624),
    ]
    for stat_index, (label, value, color_name, sx) in enumerate(stats):
        color = accent(color_name)
        content.append(f'<circle class="og-flicker" style="animation-delay:{stat_index * 0.6:.2f}s" cx="{sx + 4}" cy="46" r="3.2" fill="{color}"/>')
        content.append(text(sx + 15, 50, label, size=12, fill=MUTED, mono=True, spacing="1.0"))
        content.append(text(sx, 104, value, size=46, fill=TEXT, weight=700, mono=True))
    content.append(text(420, 126, f'активных дней: {data["active_days"]} · лучший день: {data["best_day"]}', size=13, fill=BODY, weight=500))
    washes = [
        (120, 10, 280, 112, WASH_VIOLET, 0.64, "og-wash og-wash--a"),
        (760, 140, 260, 110, WASH_TEAL, 0.66, "og-wash og-wash--b"),
    ]
    desc = (
        f'LED-матрица активности за {window}: {data["events"]} событий, {data["contributions"]} контрибуций, '
        f'{data["active_days"]} активных дней, лучший день — {data["best_day"]}.'
    )
    return card_svg(prefix, width, height, f"{title} — {window}", desc, "".join(content), washes, blur=40, extra_defs=extra_defs)
