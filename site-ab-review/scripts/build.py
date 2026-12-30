"""Generate an offline review from two trusted static site exports."""
import argparse
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def check(value, message):
    if not value:
        raise ValueError(message)


def build(config, output):
    data = json.loads(config.read_text(encoding="utf-8-sig"))
    pages = data["pages"]
    key = data["id"]
    check(re.fullmatch(r"[\w.-]+", key) and pages, "Need project id and pages")
    roots = {side: (config.parent / data["roots"][side]).resolve() for side in "AB"}
    seen = set()
    paths = set()
    count = 0
    for root in roots.values():
        check(root.is_dir() and not output.is_relative_to(root), f"Invalid source or nested output: {root}")
        for file in root.rglob("*"):
            check(not file.is_symlink() and file.name not in {".git", "node_modules"} and not file.name.startswith(".env"),
                  f"Use clean static exports only: {file}")
    for page in pages:
        check(page["paths"] and page["label"], "Empty page")
        for entry in [page, *page.get("items", [])]:
            uid = entry["id"]
            check(re.fullmatch(r"[\w.-]+", uid) and uid not in seen and entry["label"], f"Invalid or duplicate id: {uid}")
            seen.add(uid)
        for side, path in page["paths"].items():
            root = roots[side]
            file = root / path
            check(re.fullmatch(r"[\w./ -]+\.html", path) and file.resolve().is_relative_to(root)
                  and file.is_file() and file.relative_to(root).as_posix() == path
                  and ".." not in Path(path).parts and (side, path) not in paths, f"Invalid or duplicate page: {path}")
            paths.add((side, path))
            for item in page.get("items", []):
                selector = item.get("targets", {}).get(side) or item.get("target")
                check(isinstance(selector, str) and 0 < len(selector.strip()) <= 240, f"Missing selector: {item['id']} {side}")
        count += len(page.get("items", []))
    check(count, "No changes to review")
    check(not output.exists(), "Use a new output folder to preserve existing work")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        dest = Path(tmp) / "review"
        for side, root in roots.items():
            shutil.copytree(root, dest / side)
        for side, path in sorted(paths):
            file = dest / side / path
            html = file.read_text(encoding="utf-8")
            match = list(re.finditer(r"</body\s*>", html, re.I))
            check(match and "data-review-root=" not in html, f"Need clean HTML with closing body: {file}")
            prefix = "../" * (len(Path(path).parts) - 1) or "./"
            tag = f'<script src="{prefix}../review-bridge.js" data-review-root="{prefix}"></script>'
            i = match[-1].start()
            file.write_text(html[:i] + tag + html[i:], encoding="utf-8")
        for name in ["changes.js", "review-bridge.js"]:
            shutil.copy(ASSETS / name, dest)
        template = (ASSETS / "compare.html").read_text(encoding="utf-8")
        template = template.replace("example.site-review.v1", "wolfdiff." + key)
        a = template.index("const pages = ")
        b = template.index("const $ =", a)
        payload = json.dumps(pages, ensure_ascii=False).replace("<", "\\u003c")
        html = template[:a] + "const pages = " + payload + ";\n    " + template[b:]
        (dest / "index.html").write_text(html, encoding="utf-8")
        dest.rename(output)
    print(f"{len(pages)} pages / {count} changes -> {output / 'index.html'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.config.resolve(), args.output.resolve())
