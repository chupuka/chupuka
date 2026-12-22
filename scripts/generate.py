import json
import os

from blocks import build_activity, build_header, build_status
from github_data import fetch_github
from readme import build_readme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
CONFIG_PATH = os.path.join(ROOT, "data", "profile.json")


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def write_file(path, content):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def clean_assets(keep):
    if not os.path.isdir(ASSETS):
        return
    for name in os.listdir(ASSETS):
        if name.endswith(".svg") and name not in keep:
            os.remove(os.path.join(ASSETS, name))


def main():
    config = load_config()
    data = fetch_github(config)
    files = {
        "header.svg": build_header(config["profile"]),
        "status.svg": build_status(config["profile"], config["status"], data),
        "activity.svg": build_activity(config["profile"], config["activity"], data),
    }
    os.makedirs(ASSETS, exist_ok=True)
    clean_assets(files)
    for name, content in files.items():
        write_file(os.path.join(ASSETS, name), content)
        print(f"wrote assets/{name} ({len(content.encode('utf-8'))} bytes)")
    write_file(os.path.join(ROOT, "README.md"), build_readme(config, data))
    print("wrote README.md")
    print(
        f"github: repos={data['repos']} stars={data['stars']} commits={data['commits']} "
        f"events={data['events']} contributions={data['contributions']} "
        f"active_days={data['active_days']} best_day={data['best_day']} "
        f"languages={', '.join(data['languages'][:6])} live={','.join(data['live'])}"
    )


if __name__ == "__main__":
    main()
