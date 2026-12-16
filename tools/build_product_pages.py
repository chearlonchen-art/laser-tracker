#!/usr/bin/env python3
"""Generate the product drill-down pages (EN / zh-TW / JA) for site_preview.

Usage:  python3 tools/build_product_pages.py [site_dir]
- writes products/<item>.html and products/<item>/<type>.html for each language
- links every sub-item on the three products.html pages to its page
- rewrites the <url> entries for product pages in sitemap.xml
Re-running is safe: products.html links are rebuilt from the original markup.
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import CATALOG, ALTS  # noqa: E402
from catalog_labels import T, t, UI, LINES, ONREQ, AVAIL  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "site_preview"))
DOMAIN = "https://www.transon-tech.com"
ROWS = json.load(open(os.path.join(HERE, "source_rows.json"), encoding="utf-8"))

LANG = {
    "en": dict(prefix="", file_dir="", html="en", hreflang="en", og="en_US", ogimg="og-en.png", suffix=" | TRANSON TECHNOLOGY",
               subj="Website Inquiry | Company | {p}",
               body="Name:\r\nCompany:\r\nEmail:\r\nProduct category: {c}\r\nProduct: {p}\r\nRequirement description (item or specifications, quantity, end use, etc.):\r\n\r\n* You can attach drawings or specification sheets to this email. Please do not submit controlled technical data.\r\n",
               more="View specifications", sep=" › "),
    "zh": dict(prefix="/zh-tw", file_dir="zh-tw", html="zh-Hant-TW", hreflang="zh-Hant-TW", og="zh_TW", ogimg="og-zh.png", suffix=" | 崇商科技 TRANSON",
               subj="網站詢價｜公司名稱｜{p}",
               body="姓名：\r\n公司：\r\nEmail：\r\n產品類別：{c}\r\n產品：{p}\r\n需求說明（品名或規格、數量、用途等）：\r\n\r\n※ 圖面或規格書可直接附加於此郵件。請勿提供受管制的技術資料。\r\n",
               more="查看規格", sep=" › "),
    "ja": dict(prefix="/ja", file_dir="ja", html="ja", hreflang="ja", og="ja_JP", ogimg="og-ja.png", suffix=" | 崇商科技 TRANSON",
               subj="ウェブサイトからのお問い合わせ｜会社名｜{p}",
               body="氏名：\r\n会社名：\r\nEmail：\r\n製品カテゴリー：{c}\r\n製品：{p}\r\n要件説明（品名または仕様、数量、用途など）：\r\n\r\n※ 図面または仕様書は、このメールに直接添付できます。規制対象の技術データは提供しないでください。\r\n",
               more="仕様を見る", sep=" › "),
}
ORDER = ["en", "zh", "ja"]


def e(s):
    return html.escape(s, quote=True)


def products_file(lang):
    d = LANG[lang]["file_dir"]
    return os.path.join(SITE, d, "products.html") if d else os.path.join(SITE, "products.html")


# ───────── template pieces lifted from each language's products page ─────────
TPL = {}
for lg in ORDER:
    src = open(products_file(lg), encoding="utf-8").read()
    head_static = re.search(r'<meta name="theme-color".*?\n', src).group(0)
    links = re.search(r'<link rel="icon".*?<script src="/assets/js/site.js" defer></script>\n', src, re.S).group(0)
    body_start = src[src.index("<body>"):src.index('<main id="main">') + len('<main id="main">')]
    cta = re.search(r'<section class="cta".*?</section>', src, re.S).group(0)
    tail = src[src.index("</main>"):]
    TPL[lg] = dict(src=src, theme=head_static, links=links, body=body_start, cta=cta, tail=tail)


def url(lang, item=None, var=None):
    p = LANG[lang]["prefix"] + "/products"
    if item:
        p += "/" + item["slug"]
    if var:
        p += "/" + var["slug"]
    return p


def mailto(lang, product, line):
    L = LANG[lang]
    return ("mailto:sales@transon-tech.com?subject=" + quote(L["subj"].format(p=product), safe="")
            + "&body=" + quote(L["body"].format(p=product, c=line), safe=""))


# ───────── spec tables ─────────
def norm(s):
    s = s.strip().replace("μ", "µ")
    if s in ("/", "-", ""):
        return "—"
    s = s.replace("~", "–").replace("&", " & ")
    s = re.sub(r"(\d)KW", r"\1 kW", s)
    s = re.sub(r"(\d)\s*(nm|mW|kW|W|µm|mA|Gb/s|dBm|mm)\b", r"\1 \2", s)
    s = s.replace("*", " × ") if "mm" in s else s.replace("*", "·")
    s = re.sub(r"Au:\s*75±5wt%", "Au 75 ± 5 wt%", s)
    s = s.replace("±", " ± ")
    s = re.sub(r"≥\s*", "≥ ", s)
    s = re.sub(r"(?<![\d.,])(\d{4,})(?=\s*(W|mW)\b)", lambda m: f"{int(m.group(1)):,}", s)
    return re.sub(r"\s+", " ", s).strip()


def numkey(s):
    m = re.search(r"[\d.,]+", s)
    v = float(m.group(0).replace(",", "")) if m else 0.0
    if re.search(r"\bkW\b", s):
        v *= 1000
    if re.search(r"\bmW\b", s):
        v /= 1000
    return v


def src_rows(spec):
    rows = [[norm(c) for c in r] for r in ROWS[spec["key"]]]
    for (ri, ci), val in (spec.get("fix") or {}).items():
        rows[ri][ci] = val
    if spec.get("drop") is not None:
        rows = [[c for i, c in enumerate(r) if i != spec["drop"]] for r in rows]
    seen, out = set(), []
    for r in rows:
        k = tuple(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    if spec.get("agg"):
        # group rows that differ only in output power (column 1); keep other columns paired
        groups = {}
        for r in out:
            k = (r[0],) + tuple(r[2:])
            groups.setdefault(k, [])
            if r[1] not in groups[k]:
                groups[k].append(r[1])
        agg = []
        for k, vals in groups.items():
            vals = sorted(vals, key=numkey)
            units = {v.split()[-1] for v in vals}
            if len(units) == 1 and all(re.fullmatch(r"[\d.,]+ \S+", v) for v in vals):
                cell = " / ".join(v.split()[0] for v in vals) + " " + units.pop()
            else:
                cell = " / ".join(vals)
            agg.append([k[0], cell] + list(k[1:]))
        agg.sort(key=lambda r: (numkey(r[0]), [numkey(c) for c in r[2:]]))
        out = agg
    return out


def table(spec, lang):
    cols = [t(c, lang) for c in spec["cols"]]
    rows = src_rows(spec) if spec["kind"] == "src" else [[t(c, lang) for c in r] for r in spec["rows"]]
    head = "<thead><tr>" + "".join(f'<th scope="col">{e(c)}</th>' for c in cols) + "</tr></thead>"
    body = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            cells.append(f'<td data-label="{e(cols[i])}">{e(c)}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    title = f'<h3 class="blk">{e(t(spec["title"], lang))}</h3>' if spec.get("title") else ""
    return title + '<div class="spec-wrap"><table class="spec' + (" narrow" if len(cols) <= 3 else "") + '">' + head + "<tbody>" + "".join(body) + "</tbody></table></div>"




# ───────── page assembly ─────────
def img_paths(key):
    if key.startswith("r7:"):
        n = key[3:]
        return f"/assets/img/products/{n}.webp", f"/assets/img/products/{n}-640.webp"
    return f"/assets/img/products/detail/{key}.webp", f"/assets/img/products/detail/{key}-640.webp"


def figure(key, lang, caption, eager=True):
    big, small = img_paths(key)
    alt = t(ALTS[key], lang)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<figure class="prod-art photo"><img src="{big}" srcset="{small} 640w, {big} 1200w" '
            f'sizes="(max-width:820px) min(calc(100vw - 32px), 480px), 420px" width="1200" height="900" alt="{e(alt)}" {load} decoding="async">'
            f"<figcaption>{e(caption)}</figcaption></figure>")


def head(lang, title, desc, path_by_lang, crumbs):
    L = LANG[lang]
    alts = "".join(f'<link rel="alternate" hreflang="{LANG[l]["hreflang"]}" href="{DOMAIN}{path_by_lang[l]}">\n' for l in ORDER)
    alts += f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{path_by_lang["en"]}">\n'
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(crumbs)]}
    full = title + L["suffix"]
    canon = DOMAIN + path_by_lang[lang]
    return (f'<!doctype html>\n<html lang="{L["html"]}" class="no-js">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{e(full)}</title>\n'
            f'<meta name="description" content="{e(desc)}">\n<link rel="canonical" href="{canon}">\n{alts}'
            f'{TPL[lang]["theme"]}<meta property="og:type" content="website">\n<meta property="og:site_name" content="TRANSON TECHNOLOGY LTD.">\n'
            f'<meta property="og:title" content="{e(full)}">\n<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:url" content="{canon}">\n<meta property="og:image" content="{DOMAIN}/assets/img/{L["ogimg"]}">\n'
            f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta property="og:locale" content="{L["og"]}">\n<meta name="twitter:card" content="summary_large_image">\n'
            f'{TPL[lang]["links"]}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>\n</head>\n')


def body_start(lang, path_by_lang):
    b = TPL[lang]["body"]
    m = re.search(r'<nav class="lang-switch".*?</nav>', b, re.S)
    nav = m.group(0)
    for l in ORDER:
        old = LANG[l]["prefix"] + "/products"
        nav = nav.replace(f'href="{old}"', f'href="{path_by_lang[l]}"')
    return b[:m.start()] + nav + b[m.end():]


def crumbs_html(lang, crumbs):
    parts = []
    for i, (n, u) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            parts.append(f'<span aria-current="page">{e(n)}</span>')
        else:
            parts.append(f'<a href="{u}">{e(n)}</a>')
    sep = '<span class="sep" aria-hidden="true">›</span>'
    return f'<nav class="crumbs" aria-label="{e(t(T("Breadcrumb", "導覽路徑", "パンくずリスト"), lang))}">' + sep.join(parts) + "</nav>"


def status_block(obj, lang):
    if obj["status"] == "sourced":
        return ""
    label = ONREQ if obj["status"] == "onreq" else AVAIL
    return (f'<h3 class="blk">{e(t(UI["specs"], lang))}</h3><p class="onreq"><span class="st" style="margin-left:0">{e(t(label, lang))}</span></p>'
            f'<p class="spec-note">{e(t(UI["note_onreq"], lang))}</p>')


def feats_html(feats, lang):
    if not feats:
        return ""
    return f'<h3 class="blk">{e(t(UI["features"], lang))}</h3><ul class="feat">' + "".join(f"<li>{e(t(f, lang))}</li>" for f in feats) + "</ul>"


def specs_html(obj, lang):
    if not obj["specs"]:
        return ""
    out = f'<h3 class="blk">{e(t(UI["specs"], lang))}</h3>' + "".join(table(s, lang) for s in obj["specs"])
    extra = "" if obj.get("line") == "pre-owned" else ("" if lang != "en" else " ") + t(UI["more_custom"], lang)
    return out + f'<p class="spec-note">{e(t(UI["note"], lang) + extra)}</p>'


def apps_html(apps, lang):
    if not apps:
        return ""
    return f'<h3 class="blk">{e(t(UI["apps"], lang))}</h3><ul class="tags">' + "".join(f"<li>{e(t(a, lang))}</li>" for a in apps) + "</ul>"


def variant_cards(item, lang, current=None):
    lis = []
    any_pic = any(v["img"] or item["img"] for v in item["variants"])
    for v in item["variants"]:
        key = v["img"] or item["img"]
        pic = ""
        if key:
            big, small = img_paths(key)
            pic = f'<img src="{small}" width="640" height="480" alt="" loading="lazy" decoding="async">'
        elif any_pic:
            pic = '<span class="vph" aria-hidden="true"></span>'
        st = ""
        if v["status"] != "sourced":
            st = f'<span class="st" style="margin-left:0">{e(t(ONREQ if v["status"] == "onreq" else AVAIL, lang))}</span>'
        cur = ' aria-current="page"' if current is v else ""
        lis.append(f'<li class="vcard"><a href="{url(lang, item, v)}"{cur}>{pic}<span class="vb"><b>{e(t(v["name"], lang))}</b>'
                   f'<span class="vd">{e(t(v["lead"], lang))}</span>{st}</span></a></li>')
    return '<ul class="vgrid">' + "".join(lis) + "</ul>"


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def out_path(lang, item, var=None):
    d = LANG[lang]["file_dir"]
    base = os.path.join(SITE, d, "products") if d else os.path.join(SITE, "products")
    if var:
        return os.path.join(base, item["slug"], var["slug"] + ".html")
    return os.path.join(base, item["slug"] + ".html")


def page(lang, obj, item, var=None):
    L = LANG[lang]
    is_var = var is not None
    name = t(obj["name"], lang)
    line_name = t(LINES[item["line"]], lang)
    paths = {l: url(l, item, var) for l in ORDER}
    crumbs = [(t(UI["home"], lang), (LANG[lang]["prefix"] or "") + "/"), (t(UI["products"], lang), url(lang)),
              (line_name, url(lang) + "#" + item["line"])]
    if is_var:
        crumbs.append((t(item["name"], lang), url(lang, item)))
    crumbs.append((name, paths[lang]))
    ld_crumbs = [(n, u.split("#")[0] if "#" not in u else u) for n, u in crumbs]
    ld_crumbs = [c for c in ld_crumbs if "#" not in c[1]]
    desc = t(obj["lead"], lang)
    if len(desc) > 300:
        desc = desc[:297] + "…"

    # photo
    key, cap = obj.get("img"), None
    if key:
        cap = t(obj["cap"], lang) if obj.get("cap") else name
    elif is_var and item.get("img"):
        key, cap = item["img"], t(UI["family_photo"], lang)
    fig = figure(key, lang, cap) if key else ""

    product_label = f'{t(item["name"], lang)} – {name}' if is_var else name
    quote_btn = f'<a class="btn" href="{e(mailto(lang, product_label, line_name))}">{e(t(UI["quote"], lang))}</a>'
    back_url, back_name = (url(lang, item), t(item["name"], lang)) if is_var else (url(lang) + "#" + item["line"], line_name)
    back = f'<a class="btn ghost" href="{back_url}">{e(t(UI["back"], lang))} {e(back_name)}</a>'

    parts = []
    if not is_var and item.get("note"):
        parts.append(f'<p class="note-box">{e(t(item["note"], lang))}</p>')
    if item["line"] == "pre-owned":
        parts.append(f'<p><span class="badge" style="margin-left:0">{e(t(LINES["pre-owned"], lang))}</span></p>')
    parts.append(feats_html(obj["feats"], lang))
    if not is_var and item["variants"]:
        parts.append(f'<h3 class="blk" id="types">{e(t(UI["select"], lang))}</h3><p class="sel-lead">{e(t(UI["select_lead"], lang))}</p>')
        parts.append(variant_cards(item, lang))
    parts.append(specs_html(obj if not is_var else dict(obj, line=item["line"]), lang))
    if not (not is_var and item["variants"]):
        parts.append(status_block(obj, lang))
    parts.append(apps_html(item["apps"], lang) if not is_var else "")
    parts.append(f'<div class="prod-cta">{quote_btn}{back}</div>')
    if is_var and len(item["variants"]) > 1:
        parts.append(f'<h3 class="blk">{e(t(UI["others"], lang))}</h3>' + variant_cards(item, lang, current=var))

    media = f'<div class="prod-media">{fig}</div>' if fig else ""
    cls = "prod detail" + ("" if fig else " no-media")
    eyebrow = e(t(item["name"], lang)) if is_var else e(line_name)
    main = (f'\n<section class="page-head"><div class="wrap">{crumbs_html(lang, crumbs)}<span class="eyebrow">{eyebrow}</span>'
            f'<h1>{e(name)}</h1><p class="lead">{e(t(obj["lead"], lang))}</p></div></section>\n'
            f'<section class="sec" style="padding-top:20px"><div class="wrap">\n<article class="{cls}">{media}'
            f'<div class="prod-body">{"".join(p for p in parts if p)}</div></article>\n</div></section>\n{TPL[lang]["cta"]}\n')
    doc = head(lang, name if not is_var else f"{name} – {t(item['name'], lang)}", desc, paths, ld_crumbs) + body_start(lang, paths) + main + TPL[lang]["tail"]
    write(out_path(lang, item, var), doc)
    return paths


# ───────── products.html: link each sub-item ─────────
def link_products_page(lang):
    p = products_file(lang)
    src = open(p, encoding="utf-8").read()
    # undo an earlier run
    src = re.sub(r'<b><a class="item-link" href="[^"]*">(.*?)</a></b>', r"<b>\1</b>", src)
    src = re.sub(r'<a class="more" href="[^"]*">[^<]*</a>', "", src)
    for item in CATALOG:
        name = e(t(item["name"], lang)).replace("&#x27;", "'")
        needle = f"<li><b>{name}</b>"
        if src.count(needle) != 1:
            raise SystemExit(f"[{lang}] sub-item not found once: {name!r}")
        u = url(lang, item)
        n = len(item["variants"])
        more_txt = LANG[lang]["more"] + (f" ({t(UI['types_n'], lang).format(n=n)})" if n else "") + " →"
        li_start = src.index(needle)
        li_end = src.index("</li>", li_start)
        li = src[li_start:li_end]
        li = li.replace(needle, f'<li><b><a class="item-link" href="{u}">{name}</a></b>', 1)
        # status tag: drop "on request" for items whose page now carries sourced specs
        if item["status"] == "sourced":
            li = re.sub(r'<span class="st"[^>]*>[^<]*</span>', "", li)
        more = f'<a class="more" href="{u}">{e(more_txt)}</a>'
        if '<span class="d">' in li:
            li = li[: li.rindex("</span>")] + more + "</span>" if li.endswith("</span>") else li + f'<span class="d">{more}</span>'
        else:
            li += f'<span class="d">{more}</span>'
        li = li.replace('<span class="d"></span>', "")
        src = src[:li_start] + li + src[li_end:]
    write(p, src)


def sitemap(all_paths):
    p = os.path.join(SITE, "sitemap.xml")
    sm = open(p, encoding="utf-8").read()
    sm = re.sub(r"  <url><loc>https://www\.transon-tech\.com(/zh-tw|/ja)?/products/[^<]*</loc>.*?</url>\n", "", sm)
    lines = []
    for paths in all_paths:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{LANG[l]["hreflang"]}" href="{DOMAIN}{paths[l]}"/>' for l in ORDER)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}{paths["en"]}"/>'
        for l in ORDER:
            lines.append(f"  <url><loc>{DOMAIN}{paths[l]}</loc>{alts}</url>\n")
    anchor = re.search(r"  <url><loc>https://www\.transon-tech\.com/ja/products</loc>.*?</url>\n", sm).group(0)
    sm = sm.replace(anchor, anchor + "".join(lines))
    write(p, sm)


def main():
    all_paths = []
    for item in CATALOG:
        for lg in ORDER:
            paths = page(lg, item, item)
        all_paths.append(paths)
        for v in item["variants"]:
            for lg in ORDER:
                paths = page(lg, v, item, v)
            all_paths.append(paths)
    for lg in ORDER:
        link_products_page(lg)
    sitemap(all_paths)
    print(f"{len(all_paths)} pages per language, {len(all_paths) * 3} files")


if __name__ == "__main__":
    main()
