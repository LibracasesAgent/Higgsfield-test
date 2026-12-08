"""The static reference library (owner 2026-12-08: "put a place or playbook where you will put all the references in. Take like hundreds
of references from Pinterest"). Pinterest pins of bag / product ads, deduplicated, numbered R001..., grouped by kind, as contact sheets in
the repo (docs/references/statics/: sheets + index.json, what the strategist LOOKS at before writing statics) and the full pictures in
Drive (Ad Creative Pipeline / Static References) for the team.

    python3 pipeline/static_refs.py fetch --queries docs/references/statics/queries.txt --work /tmp/refs-lib     # Pinterest (pinterest_refs)
    python3 pipeline/static_refs.py build --work /tmp/refs-lib [--drive]                                     # dedupe, number, sheets, index
    python3 pipeline/static_refs.py show [--kind poster]                                                     # what is in the library

The pins are references only (layout, type, colour and the one graphic idea): never put in an ad, never copied 1:1.
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "docs", "references", "statics")
KINDS = [   # (kind, words in the query that put a pin there): the first match wins
    ("christmas_gift", ("christmas", "gift", "mothers day", "black friday")),
    ("sale_offer", ("sale", "discount", "offer", "black friday")),
    ("flatlay_callout", ("flat lay", "callout", "handwritten", "what's in")),
    ("editorial_photo", ("editorial", "campaign", "photography", "photoshoot", "still life", "studio", "props")),
    ("typography_poster", ("typography", "poster", "bold", "minimal")),
    ("social_post", ("instagram", "social", "facebook", "dtc", "banner", "e-commerce", "post", "ad")),
]


def kind_of(q):
    ql = q.lower()
    return next((k for k, ws in KINDS if any(w in ql for w in ws)), "social_post")


def sheet(files, dest, title, cols=6, W=300, H=420):
    from PIL import Image, ImageDraw, ImageFont
    rows = (len(files) + cols - 1) // cols
    sh = Image.new("RGB", (cols * W, rows * H + 50), "white")
    d = ImageDraw.Draw(sh)
    try:
        f = ImageFont.truetype(os.path.join(HERE, "assets", "fonts", "Inter.ttf"), 22)
        fs = ImageFont.truetype(os.path.join(HERE, "assets", "fonts", "Inter.ttf"), 18)
    except OSError:
        f = fs = None
    d.text((10, 12), title, fill="black", font=f)
    for i, (rid, p) in enumerate(files):
        try:
            im = Image.open(p).convert("RGB")
        except Exception:  # noqa: BLE001
            continue
        im.thumbnail((W - 6, H - 30))
        x, y = (i % cols) * W, 50 + (i // cols) * H
        sh.paste(im, (x + 3, y + 26))
        d.text((x + 4, y + 4), rid, fill=(200, 20, 40), font=fs)
    sh.save(dest, quality=80, optimize=True)


def cmd_fetch(a):
    qs = [q.strip() for q in open(a.queries) if q.strip() and not q.startswith("#")]
    for q in qs:
        out = os.path.join(a.work, q.replace(" ", "_"))
        if os.path.isdir(os.path.join(out, "refs", "img")):
            continue
        subprocess.run([sys.executable, os.path.join(HERE, "pinterest_refs.py"), "--out", out, "--q", q, "--no-base",
                        "--max", str(a.max)], capture_output=True)
        print(q, flush=True)


def cmd_build(a):
    from PIL import Image
    old = json.load(open(os.path.join(LIB, "index.json"))) if os.path.isfile(os.path.join(LIB, "index.json")) else {"refs": []}
    seen = {r["md5"]: r for r in old["refs"]}
    for p in glob.glob(os.path.join(a.work, "*", "refs", "img", "*.jpg")):     # (a pin of an earlier build: its file again, for
        h = hashlib.md5(open(p, "rb").read()).hexdigest()                     #  the sheets and the Drive upload)
        if h in seen and not os.path.isfile(seen[h].get("file") or ""):
            seen[h]["file"] = p
    n = max([int(r["id"][1:]) for r in old["refs"]] or [0])
    new = []
    for d in sorted(glob.glob(os.path.join(a.work, "*", "refs"))):
        q = os.path.basename(os.path.dirname(d)).replace("_", " ")
        urls = json.load(open(os.path.join(d, "refs.json")))["urls"] if os.path.isfile(os.path.join(d, "refs.json")) else []
        for i, p in enumerate(sorted(glob.glob(os.path.join(d, "img", "*.jpg")))):
            try:
                im = Image.open(p)
                if min(im.size) < 300:
                    continue
            except Exception:  # noqa: BLE001
                continue
            h = hashlib.md5(open(p, "rb").read()).hexdigest()
            if h in seen:
                continue
            n += 1
            k = int(os.path.basename(p)[:3])
            r = dict(id=f"R{n:03d}", md5=h, query=q, kind=kind_of(q), url=urls[k] if k < len(urls) else "", file=p)
            seen[h] = r
            new.append(r)
    refs = old["refs"] + new
    os.makedirs(os.path.join(LIB, "sheets"), exist_ok=True)
    by = {}
    for r in refs:
        by.setdefault(r["kind"], []).append(r)
    sheets = []
    for k, rs in sorted(by.items()):
        have = [(r["id"], r["file"]) for r in rs if os.path.isfile(r.get("file") or "")]
        for j in range(0, len(have), 36):
            dest = os.path.join(LIB, "sheets", f"{k}_{j // 36 + 1}.jpg")
            sheet(have[j:j + 36], dest, f"{k.replace('_', ' ')}  ({j + 1}-{min(j + 36, len(have))} of {len(rs)})")
            sheets.append(os.path.relpath(dest, LIB))
    if a.drive:
        drive(refs)
    json.dump(dict(refs=[{x: r[x] for x in ("id", "md5", "query", "kind", "url") if x in r} | ({"drive": r["drive"]} if r.get("drive") else {})
                         for r in refs], sheets=sheets), open(os.path.join(LIB, "index.json"), "w"), indent=1)
    print(json.dumps(dict(refs=len(refs), new=len(new), kinds={k: len(v) for k, v in by.items()}, sheets=len(sheets)), indent=1))


def drive(refs):
    """The full pictures in Drive: Ad Creative Pipeline / Static References / <kind> / R001.jpg (find-or-create; never deletes)."""
    sys.path.insert(0, HERE)
    import drive_upload as du
    cfg = json.load(open(os.path.join(HERE, "config.json")))
    tok = du.access_token()
    with du.api("GET", f"{du.API}/drive/v3/files/{cfg['drive']['outputs_folder']}?fields=parents&supportsAllDrives=true", tok) as r:
        root = json.load(r)["parents"][0]

    def mkdir(name, parent):
        return subprocess.run([sys.executable, os.path.join(HERE, "drive_upload.py"), "mkdir", name, "--parent", parent],
                              capture_output=True, text=True).stdout.strip()

    def upload(path, folder, name):
        import urllib.request
        meta = json.dumps(dict(name=name, parents=[folder])).encode()
        size = os.path.getsize(path)
        st = du.api("POST", f"{du.API}/upload/drive/v3/files?uploadType=resumable&supportsAllDrives=true&fields=id,webViewLink", tok,
                    data=meta, headers={"Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "image/jpeg",
                                        "X-Upload-Content-Length": str(size)})
        with open(path, "rb") as f:
            req = urllib.request.Request(st.headers["Location"], data=f.read(), method="PUT",
                                         headers={"Content-Type": "image/jpeg", "Content-Length": str(size)})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r).get("webViewLink")
    top = mkdir("Static References (Pinterest)", root)
    sub = {}
    for r in refs:
        if r.get("drive") or not os.path.isfile(r.get("file") or ""):
            continue
        if r["kind"] not in sub:
            sub[r["kind"]] = mkdir(r["kind"], top)
            have = {x["name"] for x in du.list_children(tok, sub[r["kind"]])}
        if f"{r['id']}.jpg" in have:
            continue
        try:
            r["drive"] = upload(r["file"], sub[r["kind"]], f"{r['id']}.jpg")
        except Exception as e:  # noqa: BLE001  one failed upload never stops the library
            print(f"upload {r['id']}: {type(e).__name__}: {e}", file=sys.stderr)
    print(f"drive: https://drive.google.com/drive/folders/{top}")


def cmd_show(a):
    d = json.load(open(os.path.join(LIB, "index.json")))
    rs = [r for r in d["refs"] if not a.kind or r["kind"] == a.kind]
    print(json.dumps(dict(refs=len(rs), sheets=[s for s in d["sheets"] if not a.kind or s.startswith(a.kind)]), indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("fetch")
    f.add_argument("--queries", default=os.path.join(LIB, "queries.txt"))
    f.add_argument("--work", required=True)
    f.add_argument("--max", type=int, default=40)
    b = sp.add_parser("build")
    b.add_argument("--work", required=True)
    b.add_argument("--drive", action="store_true")
    s = sp.add_parser("show")
    s.add_argument("--kind")
    a = ap.parse_args()
    {"fetch": cmd_fetch, "build": cmd_build, "show": cmd_show}[a.cmd](a)


if __name__ == "__main__":
    main()
