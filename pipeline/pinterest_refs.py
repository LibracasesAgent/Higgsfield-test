"""Fresh Pinterest references for a batch's statics (owner 2026-12-08: "go to Pinterest, check for bags ... use them as references ...
you can just check into Pinterest every time"). Searches Pinterest with the pre-installed Chromium, downloads the pins (736 px) and
makes contact sheets to LOOK at before writing the statics: $OUT/refs/sheet_*.jpg. The pictures are references only (ideas for layout,
type and graphics), never put in an ad and never committed.

    python3 pipeline/pinterest_refs.py --out $OUT [--theme christmas] [--q "extra query" ...] [--max 120]
"""
import argparse
import json
import os
import urllib.request

BASE = ["handbag sale ad design", "bag product poster graphic design", "handbag instagram ad minimal typography",
        "fashion bag social media post design", "bag discount banner design", "purse sale flyer design"]


JS = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1400, height: 1000}});
  await p.goto('https://www.pinterest.com/search/pins/?q=' + encodeURIComponent(process.argv[2]), {waitUntil: 'domcontentloaded', timeout: 45000});
  await p.waitForTimeout(6000);
  for (let i = 0; i < 3; i++) { await p.mouse.wheel(0, 1500); await p.waitForTimeout(2000); }
  const imgs = await p.$$eval('img', a => a.map(i => i.src).filter(s => s.includes('pinimg')));
  console.log(JSON.stringify(imgs));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
"""


def search(q):
    """The pin image urls of one Pinterest search (the container's Chromium through Node Playwright, the pre-installed one)."""
    import subprocess
    import tempfile
    root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(JS)
    try:
        r = subprocess.run(["node", f.name, q], capture_output=True, text=True, timeout=120, cwd=tempfile.gettempdir(),
                           env=dict(os.environ, NODE_PATH=root))
    finally:
        os.remove(f.name)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return [s.replace("/236x/", "/736x/") for s in json.loads(r.stdout.strip().splitlines()[-1]) if "/236x/" in s or "/736x/" in s]


def sheets(files, dest, per=24, cols=6, W=300, H=420):
    from PIL import Image, ImageDraw
    out = []
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        sh = Image.new("RGB", (cols * W, ((len(chunk) + cols - 1) // cols) * H), "white")
        d = ImageDraw.Draw(sh)
        for i, f in enumerate(chunk):
            try:
                im = Image.open(f).convert("RGB")
            except Exception:
                continue
            im.thumbnail((W - 6, H - 26))
            x, y = (i % cols) * W, (i // cols) * H
            sh.paste(im, (x + 3, y + 22))
            d.text((x + 4, y + 4), os.path.basename(f)[:3], fill="red")
        p = os.path.join(dest, f"sheet_{s // per}.jpg")
        sh.save(p, quality=85)
        out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--theme", default="")
    ap.add_argument("--q", action="append", default=[])
    ap.add_argument("--max", type=int, default=120)
    ap.add_argument("--no-base", action="store_true", help="only the --q queries (not the default bag-ad searches)")
    a = ap.parse_args()
    dest = os.path.join(a.out, "refs")
    os.makedirs(os.path.join(dest, "img"), exist_ok=True)
    qs = ([] if a.no_base else BASE) + ([f"{a.theme} handbag sale poster", f"{a.theme} bag ad design"] if a.theme else []) + a.q
    urls, log = [], {}
    for q in qs:
        try:
            got = search(q)
        except Exception as e:  # noqa: BLE001  one failed search never stops the rest
            got = []
            print(f"search failed: {q}: {type(e).__name__}: {e}")
        log[q] = len(got)
        urls += got
    urls = list(dict.fromkeys(urls))[:a.max]
    files = []
    for i, u in enumerate(urls):
        f = os.path.join(dest, "img", f"{i:03d}.jpg")
        try:
            urllib.request.urlretrieve(u, f)
            files.append(f)
        except Exception:  # noqa: BLE001
            pass
    json.dump(dict(queries=log, urls=urls), open(os.path.join(dest, "refs.json"), "w"), indent=1)
    print(json.dumps(dict(pins=len(files), sheets=sheets(files, dest), queries=log), indent=1))


if __name__ == "__main__":
    main()
