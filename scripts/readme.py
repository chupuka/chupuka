from html import escape


def link_img(href, src, alt, width, height):
    return (
        f'<a href="{escape(href, quote=True)}">'
        f'<img src="{escape(src, quote=True)}" alt="{escape(alt, quote=True)}" width="{width}" height="{height}">'
        '</a>'
    )


def centered(content):
    return f'<p align="center">\n  {content}\n</p>'


def build_readme(config, data):
    profile = config["profile"]
    status = config["status"]
    activity = config["activity"]
    site = profile["site"]
    blocks = []

    header_alt = f'{profile["name"]} — {profile["role"]}. {profile["specialization"]}'
    blocks.append(centered(link_img(site, "assets/header.svg", header_alt, 840, 150)))

    status_alt = (
        f'Статус: {status["class"]}. Стек: {", ".join(status["stack"])}. '
        f'Репозиториев: {data["repos"]}, коммитов: {data["commits"]}, RAM {status["ram_label"]}.'
    )
    blocks.append(centered(link_img(site, "assets/status.svg", status_alt, 840, 145)))

    activity_alt = (
        f'Активность за {activity["window"]}. События: {data["events"]}, контрибуции: {data["contributions"]}, '
        f'активные дни: {data["active_days"]}, лучший день: {data["best_day"]}.'
    )
    blocks.append(centered(link_img(site, "assets/activity.svg", activity_alt, 840, 140)))

    return "\n\n".join(blocks) + "\n"