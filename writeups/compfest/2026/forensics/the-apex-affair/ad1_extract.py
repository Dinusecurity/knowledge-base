from dissect.evidence.ad1.ad1 import AD1
from pathlib import Path
import sys, shutil, fnmatch

fs = AD1([Path("disk.ad1")])
root = fs.root
for _ in range(3):
    root = next(root.iterdir())


def get(parts):
    entry = root
    for part in parts:
        entry = next(x for x in entry.iterdir() if x.name.lower() == part.lower())
    return entry


def clean(name):
    return name.replace("/", "_").replace("\\", "_").replace(":", "_")


def extract(entry, out, skip_slack=True):
    if entry.is_dir():
        out.mkdir(parents=True, exist_ok=True)
        for child in entry.iterdir():
            if child.name in ("$I30", "$TXF_DATA") or (
                skip_slack and child.name.endswith(".FileSlack")
            ):
                continue
            extract(child, out / clean(child.name), skip_slack)
    elif entry.is_file():
        out.parent.mkdir(parents=True, exist_ok=True)
        print(entry.size, out, flush=True)
        with entry.open() as src, out.open("wb") as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)


action = sys.argv[1]
if action == "tree":
    parts = sys.argv[2].split("/")
    extract(get(parts), Path(sys.argv[3]))
elif action == "select":
    parts = sys.argv[2].split("/")
    entry = get(parts)
    out = Path(sys.argv[4])
    patterns = sys.argv[3].split(",")
    out.mkdir(parents=True, exist_ok=True)
    for child in entry.iterdir():
        if any(fnmatch.fnmatch(child.name, pattern) for pattern in patterns) and not child.name.endswith(".FileSlack"):
            extract(child, out / clean(child.name))
