"""Download the public Lumière site as a standalone static snapshot."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
source = root / "dist"
target = root / "online-preview"
domain = "https://lumiereaustralia.com.au"

def download(path):
    rel = path.relative_to(source)
    url_path = rel.as_posix()
    if rel.name == "index.html":
        url_path = rel.parent.as_posix().strip(".")
        url_path = (url_path + "/") if url_path else ""
    dest = target / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "60",
                    domain + "/" + url_path, "-o", str(dest)], check=True)
    if rel.suffix == ".html":
        html = dest.read_text(encoding="utf-8")
        def decode(match):
            data = bytes.fromhex(match.group(1))
            return "mailto:" + "".join(chr(b ^ data[0]) for b in data[1:])
        html = re.sub(r"/cdn-cgi/l/email-protection#([0-9a-f]+)", decode, html)
        html = re.sub(r'<span class="__cf_email__" data-cfemail="([0-9a-f]+)">.*?</span>',
                      lambda m: decode(m).removeprefix("mailto:"), html)
        html = re.sub(r'<script[^>]*src="/cdn-cgi/[^"]*"[^>]*></script>', "", html)
        dest.write_text(html, encoding="utf-8")
    return str(rel)

files = [p for p in source.rglob("*") if p.is_file() and
         (p.name == "index.html" or p.is_relative_to(source / "assets") or
          p.name in {"404.html", "sitemap.xml", "robots.txt"})]
with ThreadPoolExecutor(max_workers=6) as pool:
    for name in pool.map(download, files):
        print(name)
