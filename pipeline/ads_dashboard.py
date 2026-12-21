#!/usr/bin/env python3
"""Build the public "Libra ads delivered" page from the batch ledger.

Counts the ad tracker (the Drive sheet the media buyer launches from, pipeline/tracker.py; rows marked Skip
left out), takes each batch's product from the batch ledger on every branch, and writes one self-contained HTML
page: ads per month (statics + video files) and every batch, newest first. No requests, no links, no
internal notes: the page is meant for a public link.

    python3 pipeline/ads_dashboard.py --out /path/libra_ads.html [--no-fetch]

An ad = one static image or one video file (each hook version of a video project is its own file).
"""
import argparse, collections, datetime as dt, html, json, re, subprocess, sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = 'pipeline/data/batch_ledger.json'
PIPE = {'winners': 'Winners remix', 'new-product': 'New product', 'catalog': 'Catalog', 'daily': 'Catalog'}


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True).stdout


def ledger_info(fetch=True):
    """{batch id: ledger row} from the batch ledger on every remote branch: only for each batch's product and type."""
    if fetch:
        subprocess.run(['git', '-C', str(ROOT), 'fetch', '-q', 'origin', '+refs/heads/*:refs/remotes/origin/*'],
                       capture_output=True)
    refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/').split() + ['HEAD']
    info = {}
    for r in refs:
        try:
            d = json.loads(git('show', f'{r}:{LEDGER}'))
        except Exception:
            continue
        for b in d.get('batches', []):
            rev = b.get('rev') or 1
            info[b['id'] + (f'r{rev}' if rev > 1 else '')] = b
    return info


def batches(fetch=True):
    """One row per batch of the ad tracker (Drive sheet): its statics and video files. The tracker is the count."""
    sys.path.insert(0, str(ROOT / 'pipeline'))
    import tracker as t
    du, tok = t.token()
    _, keyed, _ = t.read_tracker(t.export(du, tok, t.load_cfg()['sheet_id']))
    led = ledger_info(fetch)
    acc = {}
    for key, r in keyed.items():
        bid, name = key.split('|', 1)
        if str(r.get('Status') or '').startswith('\u26d4'):       # Skip: not an ad
            continue
        proj = str(r.get('Project') or '')
        b = acc.setdefault(bid, dict(batch=bid, dates=[], names=[], themes=collections.Counter(), statics=0, videos=0))
        d = r.get('Date')
        if isinstance(d, (dt.datetime, dt.date)):
            b['dates'].append(d.date() if isinstance(d, dt.datetime) else d)
        b['names'].append(name)
        if r.get('Holiday'):
            b['themes'][str(r['Holiday']).strip()] += 1
        if re.fullmatch(r'P\d+', name):                        # a video project: one row, N hook versions
            m = re.search(r'(\d+) hooks?', proj)
            b['videos'] += int(m.group(1)) if m else 1
        elif 'motion video' in proj:                            # a static's motion version: not counted twice
            continue
        elif re.search(r'(?:^|_)V\d+', name):
            b['videos'] += 1
        elif re.search(r'(?:^|_)S\d+', name):
            b['statics'] += 1
    rows = []
    for bid, b in acc.items():
        if not b['dates'] or b['statics'] + b['videos'] == 0:
            continue
        l = led.get(bid, {})
        names = [n for n in b['names'] if not re.fullmatch(r'P\d+', n)]
        product = l.get('product') or (t.product_of(names[0], '') if names else '')
        theme = b['themes'].most_common(1)[0][0] if b['themes'] else (l.get('theme') or '')
        pipe = PIPE.get(l.get('pipeline') or '', (l.get('pipeline') or '').title())
        n = int(re.search(r'\d+', bid).group())
        rows.append(dict(batch=bid, n=n, date=min(b['dates']).isoformat(), product=product, theme=theme.strip(),
                         pipeline=pipe, statics=b['statics'], videos=b['videos'], total=b['statics'] + b['videos']))
    rows.sort(key=lambda r: (r['date'], r['n'], r['batch']), reverse=True)
    return rows


def fmt_day(s):
    d = dt.date.fromisoformat(s)
    return f"{d:%b} {d.day}, {d.year}"


def month_name(m):
    return dt.date.fromisoformat(m + '-01').strftime('%B %Y')


def build(rows, today):
    e = html.escape
    months = OrderedDict()
    for r in rows:
        m = months.setdefault(r['date'][:7], dict(statics=0, videos=0, batches=0))
        m['statics'] += r['statics']; m['videos'] += r['videos']; m['batches'] += 1
    tot_s = sum(r['statics'] for r in rows); tot_v = sum(r['videos'] for r in rows); tot = tot_s + tot_v
    first = min(r['date'] for r in rows)
    peak = max((m['statics'] + m['videos'] for m in months.values()), default=1) or 1
    cur = today.strftime('%Y-%m')
    cm = months.get(cur, dict(statics=0, videos=0, batches=0))
    full = [k for k in months if k != cur]
    avg = round(sum(months[k]['statics'] + months[k]['videos'] for k in full) / len(full)) if full else 0

    mrows = []
    for k, m in months.items():
        t = m['statics'] + m['videos']
        so_far = ' <small>so far</small>' if k == cur else ''
        mrows.append(
            f'<li><div class="mh"><b>{e(month_name(k))}{so_far}</b><span class="mt">{t:,}</span></div>'
            f'<div class="bar" role="img" aria-label="{e(month_name(k))}: {m["statics"]} statics, {m["videos"]} videos">'
            f'<i class="s" style="width:{100 * m["statics"] / peak:.2f}%"></i>'
            f'<i class="v" style="width:{100 * m["videos"] / peak:.2f}%"></i></div>'
            f'<div class="md">{m["statics"]:,} statics · {m["videos"]:,} videos · {m["batches"]} batch{"es" if m["batches"] != 1 else ""}</div></li>')

    opts = ''.join(f'<option value="{k}">{e(month_name(k))}</option>' for k in months)
    trs = []
    for r in rows:
        what = r['theme'].capitalize() if r['theme'] else r['pipeline']
        trs.append(f'<tr data-m="{r["date"][:7]}"><td><b>{e(r["batch"])}</b></td><td>{e(fmt_day(r["date"]))}</td>'
                   f'<td>{e(r["product"])}</td><td>{e(what)}</td><td class="n">{r["statics"]}</td>'
                   f'<td class="n">{r["videos"]}</td><td class="n"><b>{r["total"]}</b></td></tr>')

    return TEMPLATE.format(
        total=f'{tot:,}', first=e(fmt_day(first)), batches=len(rows), statics=f'{tot_s:,}', videos=f'{tot_v:,}',
        updated=e(fmt_day(today.isoformat())), cur_name=e(month_name(cur)), cur_total=f'{cm["statics"] + cm["videos"]:,}',
        cur_detail=f'{cm["statics"]:,} statics · {cm["videos"]:,} videos', avg=f'{avg:,}', nmonths=f"{len(full)} full month{'s' if len(full) != 1 else ''}",
        months=''.join(mrows), opts=opts, trs=''.join(trs))


TEMPLATE = r'''<title>Libra ads delivered</title>
<meta name="claude:search" content="A public tracker of every ad the Libra Cases ad pipeline has delivered: a headline total, ads per month split into statics and videos as bars, and a table of every batch with its date, product and counts, filterable by month. Newspaper style with a red tab, serif headline and slate and red bars. Also an ad delivery log, creative output report or monthly ads count.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#eef2f4);--mute:light-dark(#5b6670,#9fb0ba);--red:#e3120b;--slate:light-dark(#2e6f8e,#6fb0cf);--panel:light-dark(#e3ecf0,#182730);--rule:light-dark(#d5dde2,#2a3b45)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip;margin:0}}
.band{{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1240px;margin:0 auto}}
.tab{{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:14px;padding:6px 12px;margin-bottom:18px}}
h1{{font:600 clamp(34px,5.4vw,56px)/1.05 "Source Serif 4",Georgia,serif;margin:0 0 12px;letter-spacing:-.01em}}
.lede{{font-size:17px;color:var(--mute);margin:0;max-width:70ch}}
.figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:0;margin-top:28px;border-top:2px solid var(--ink)}}
.fig{{padding:16px 20px 16px 0;border-bottom:1px solid var(--rule)}}
.fig .k{{font-size:14px;color:var(--mute)}}
.fig .v{{font:600 clamp(32px,4vw,44px)/1.1 "Source Serif 4",Georgia,serif;font-variant-numeric:tabular-nums}}
.fig .d{{font-size:14px;color:var(--mute)}}
.panel{{background:var(--panel)}}
h2{{font:600 clamp(24px,3vw,32px)/1.15 "Source Serif 4",Georgia,serif;margin:0 0 6px}}
.sub{{color:var(--mute);margin:0 0 20px;font-size:15px}}
.key{{display:flex;gap:18px;flex-wrap:wrap;font-size:14px;margin-bottom:14px}}
.key span::before{{content:"";display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px}}
.key .ks::before{{background:var(--red)}}.key .kv::before{{background:var(--slate)}}
ol{{list-style:none;margin:0;padding:0}}
ol li{{padding:14px 0;border-top:1px solid var(--rule)}}
.mh{{display:flex;justify-content:space-between;align-items:baseline;gap:12px}}
.mh small{{font-weight:400;color:var(--mute);font-size:13px}}
.mt{{font:600 26px/1 "Source Serif 4",Georgia,serif;font-variant-numeric:tabular-nums}}
.bar{{display:flex;height:22px;margin:8px 0 6px;background:transparent}}
.bar i{{display:block;height:100%}}.bar .s{{background:var(--red)}}.bar .v{{background:var(--slate)}}
.md{{font-size:14px;color:var(--mute);font-variant-numeric:tabular-nums}}
.tools{{display:flex;justify-content:space-between;align-items:end;gap:12px;flex-wrap:wrap;margin-bottom:12px}}
label{{font-size:14px;color:var(--mute);display:block}}
select{{font:16px Inter,system-ui,sans-serif;min-height:44px;padding:0 12px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:4px;margin-top:4px}}
select:focus-visible{{outline:2px solid var(--slate);outline-offset:2px}}
#cnt{{font-size:14px;color:var(--mute)}}
.scroll{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;font-size:15px}}
th{{text-align:left;font-weight:600;font-size:13px;color:var(--mute);border-bottom:2px solid var(--ink);padding:8px 10px 8px 0}}
td{{border-bottom:1px solid var(--rule);padding:9px 10px 9px 0;vertical-align:top}}
.n{{text-align:right;font-variant-numeric:tabular-nums}}th.n{{text-align:right}}
footer{{font-size:14px;color:var(--mute)}}
footer p{{margin:0 0 6px;max-width:75ch}}
@media(max-width:600px){{table{{font-size:14px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}}.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start}}.stack td::before{{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute)}}.stack td:empty{{display:none}}}}
</style>

<header class="band"><div class="wrap">
<div class="tab">Libra Cases · ad pipeline</div>
<h1>{total} ads delivered since {first}</h1>
<p class="lede">{batches} batches in the ad tracker: {statics} statics and {videos} videos. Updated {updated}.</p>
<div class="figs">
<div class="fig"><div class="k">{cur_name}, so far</div><div class="v">{cur_total}</div><div class="d">{cur_detail}</div></div>
<div class="fig"><div class="k">Average per full month</div><div class="v">{avg}</div><div class="d">over {nmonths}</div></div>
<div class="fig"><div class="k">All time</div><div class="v">{total}</div><div class="d">{statics} statics · {videos} videos</div></div>
</div>
</div></header>

<section class="band panel" id="months"><div class="wrap">
<h2>Ads per month</h2>
<p class="sub">Each bar is one month, newest on top.</p>
<div class="key"><span class="ks">Statics</span><span class="kv">Videos</span></div>
<ol>{months}</ol>
</div></section>

<section class="band" id="batches"><div class="wrap">
<div class="tools"><div><h2>Every batch</h2><span id="cnt"></span></div>
<div><label for="mf">Month</label><select id="mf"><option value="">All months</option>{opts}</select></div></div>
<div class="scroll"><table class="stack" id="bt"><thead><tr><th>Batch</th><th>Date</th><th>Product</th><th>Type</th><th class="n">Statics</th><th class="n">Videos</th><th class="n">Ads</th></tr></thead>
<tbody>{trs}</tbody></table></div>
</div></section>

<footer class="band"><div class="wrap">
<p>How ads are counted: every static image is one ad, and every video file is one ad. A video project usually comes as 4 versions with different opening hooks, so it counts as 4 ads.</p>
<p>The numbers come from the Libra Cases ad tracker: every row in it is counted, except rows marked Skip. A motion version of a static is not counted twice.</p>
</div></footer>

<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
<script>{{
const sel=document.getElementById('mf'),cnt=document.getElementById('cnt'),rows=[...document.querySelectorAll('#bt tbody tr')];
function apply(){{let n=0,a=0;for(const r of rows){{const on=!sel.value||r.dataset.m===sel.value;r.hidden=!on;if(on){{n++;a+=+r.cells[6].textContent}}}}cnt.textContent=n+' batch'+(n===1?'':'es')+' · '+a.toLocaleString('en-US')+' ads'}}
sel.addEventListener('change',apply);apply();
}}</script>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--no-fetch', action='store_true')
    a = ap.parse_args()
    rows = batches(not a.no_fetch)
    if not rows:
        sys.exit('no uploaded batches found')
    Path(a.out).write_text(build(rows, dt.date.today()))
    print(json.dumps(dict(out=a.out, batches=len(rows), ads=sum(r['total'] for r in rows))))


if __name__ == '__main__':
    main()
