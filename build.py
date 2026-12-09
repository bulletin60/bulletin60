#!/usr/bin/env python3
"""বুলেটিন.৬০ (Bulletin.60) — স্ট্যাটিক সাইট বিল্ডার (বাংলা + English).
GitHub-এ push করলে Actions নিজে এটা চালিয়ে সাইট লাইভ করে।
লোকালি দেখতে:  python3 build.py   → site/ ফোল্ডার"""
import json, html, os, shutil, pathlib
from datetime import datetime, timedelta, timezone

# ===== সেটিংস =====
SITE = {"bn": "বুলেটিন.৬০", "en": "Bulletin.60"}
LOGO = {"bn": ("images/logo-bn.png", 120, 34), "en": ("images/logo-en.png", 152, 24)}   # লোগো ছবি (Li Bhasa 52 ফন্টে লেখা)
SEAL = {"bn": "খ", "en": "S"}   # লোগোর ছাপের অক্ষর
TAGLINE = {"bn": "৬০ সেকেন্ডে দিনের খবর", "en": "The day's news in 60 seconds"}
SITE_URL = (os.environ.get("SITE_URL") or "https://USERNAME.github.io/REPO").rstrip("/")
# নিচের মানগুলো এখানে লিখতে পারেন, অথবা GitHub → Settings → Secrets and variables → Actions → Variables-এ
# একই নামে ভেরিয়েবল বানাতে পারেন (কোড না ছুঁয়েই বদলানো যায়)।
ADSENSE_CLIENT = os.environ.get("ADSENSE_CLIENT") or ""   # অনুমোদনের পর: "ca-pub-1234567890123456"
AD_SLOT = os.environ.get("AD_SLOT") or ""                 # AdSense-এ বানানো Display ad unit-এর slot নম্বর (না দিলে শুধু Auto ads চলবে)
GA_ID = os.environ.get("GA_ID") or ""                     # Google Analytics 4: "G-XXXXXXXXXX"
GSC_VERIFY = os.environ.get("GSC_VERIFY") or ""           # Google Search Console-এর HTML tag-এর content অংশ
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL") or "contact@example.com"

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "site"
BD = timezone(timedelta(hours=6))
e = lambda v: html.escape(str(v or ""), quote=True)

T = {
 "bn": dict(all="সব খবর", back="← সব খবর", prev="← আগের খবর", next="পরের খবর →", source="সূত্র", ad="বিজ্ঞাপন",
            home="হোম", about="আমাদের সম্পর্কে", contact="যোগাযোগ", privacy="গোপনীয়তা নীতি", other="English",
            empty="এখনো কোনো খবর নেই।", foot="প্রতিটি খবরের নিচে মূল সূত্রের লিংক দেওয়া থাকে।", theme="লাইট/ডার্ক মোড",
            notfound="পাতাটি পাওয়া যায়নি", share="শেয়ার করুন", copy="লিংক কপি", copied="কপি হয়েছে ✓", more="আরও"),
 "en": dict(all="All news", back="← All news", prev="← Previous", next="Next →", source="Source", ad="Advertisement",
            home="Home", about="About us", contact="Contact", privacy="Privacy policy", other="বাংলা",
            empty="No news yet.", foot="Every story links to its original source.", theme="Light/dark mode",
            notfound="Page not found", share="Share", copy="Copy link", copied="Copied ✓", more="More"),
}
BN_DIG = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
MONTHS = {"bn": ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন", "জুলাই", "আগস্ট", "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}


def when(iso, lang):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(BD)
    h, m = d.hour, d.minute
    if lang == "en":
        return f"{d.day} {MONTHS['en'][d.month - 1]} {d.year}", f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"
    part = "ভোর" if 4 <= h < 6 else "সকাল" if 6 <= h < 12 else "দুপুর" if 12 <= h < 15 else \
        "বিকেল" if 15 <= h < 18 else "সন্ধ্যা" if 18 <= h < 20 else "রাত"
    return (f"{d.day} {MONTHS['bn'][d.month - 1]} {d.year}".translate(BN_DIG),
            f"{part} {h % 12 or 12}:{m:02d}".translate(BN_DIG))


def L(n, field, lang):
    """খবরের নির্দিষ্ট ভাষার লেখা"""
    return n.get(f"{field}_en") if lang == "en" else n.get(field)


def has_lang(n, lang):
    return bool(L(n, "title", lang) and L(n, "summary", lang) and L(n, "body", lang))


def logo_img(lang, up):
    src, w, h = LOGO[lang]
    return f'<img class="wmi wmi-{lang}" src="{up}{src}" alt="{e(SITE[lang])}" width="{w}" height="{h}">'


def read_time(body, lang):
    words = sum(len(p.split()) for p in paras(body))
    m = max(1, round(words / 180))
    return f"{m} মিনিটে পড়ুন".translate(BN_DIG) if lang == "bn" else f"{m} min read"


def paras(b):
    return b if isinstance(b, list) else [p.strip() for p in str(b).split("\n\n") if p.strip()]


def ad_slot(lang, name=""):
    """ম্যানুয়াল বিজ্ঞাপনের জায়গা। AdSense বা slot না থাকলে কিছুই দেখায় না (ফাঁকা বক্স থাকবে না);
    তখন Auto ads নিজে জায়গা বেছে নেয়।"""
    if not (ADSENSE_CLIENT and AD_SLOT):
        return ""
    return (f'<div class="ad live"><ins class="adsbygoogle" style="display:block" data-ad-client="{e(ADSENSE_CLIENT)}" '
            f'data-ad-slot="{e(AD_SLOT)}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')


SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'


ICONS = {
 "fb": ('<path fill="currentColor" d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21h3.1z"/>', "#1877f2", "Facebook"),
 "ms": ('<path fill="currentColor" d="M12 2.5C6.7 2.5 2.6 6.4 2.6 11.6c0 2.7 1.1 5 2.9 6.6.2.1.2.3.2.5l.1 1.7c0 .5.6.9 1.1.7l1.9-.8c.2-.1.3-.1.5 0 .9.2 1.8.4 2.7.4 5.3 0 9.4-3.9 9.4-9.1S17.3 2.5 12 2.5zm5.6 7-2.8 4.4c-.4.7-1.4.9-2 .4l-2.2-1.7c-.2-.2-.5-.2-.7 0l-3 2.3c-.4.3-.9-.2-.6-.6l2.8-4.4c.4-.7 1.4-.9 2-.4l2.2 1.7c.2.2.5.2.7 0l3-2.3c.4-.3.9.2.6.6z"/>', "#0a7cff", "Messenger"),
 "wa": ('<path fill="currentColor" d="M12 2.5a9.4 9.4 0 0 0-8.1 14.2L2.6 21.5l4.9-1.3A9.4 9.4 0 1 0 12 2.5zm0 17.1c-1.4 0-2.8-.4-4-1.1l-.3-.2-2.9.8.8-2.8-.2-.3a7.7 7.7 0 1 1 6.6 3.6zm4.2-5.8c-.2-.1-1.4-.7-1.6-.8-.2-.1-.4-.1-.5.1l-.7.9c-.1.2-.3.2-.5.1-.2-.1-1-.4-1.9-1.2-.7-.6-1.2-1.4-1.3-1.6-.1-.2 0-.4.1-.5l.4-.4.2-.4v-.4l-.7-1.7c-.2-.5-.4-.4-.5-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 1.9s.8 2.2.9 2.4c.1.1 1.6 2.4 3.9 3.4 2 .8 2.4.7 2.8.6.5 0 1.4-.6 1.6-1.1.2-.6.2-1 .1-1.1l-.4-.2z"/>', "#25d366", "WhatsApp"),
 "tg": ('<path fill="currentColor" d="M20.7 4.3 2.9 11.2c-1.2.5-1.2 1.2-.2 1.5l4.6 1.4 1.8 5.4c.2.6.1.8.7.8.5 0 .7-.2.9-.5l2.2-2.1 4.6 3.4c.8.5 1.4.2 1.6-.8l3-14.2c.3-1.2-.5-1.8-1.4-1.4zM8.5 13.8l9.4-5.9c.4-.3.9-.1.5.2l-7.6 6.9-.3 3.3-2-4.5z"/>', "#229ed9", "Telegram"),
 "x": ('<path fill="currentColor" d="M17.8 3h3l-6.6 7.6L22 21h-6.1l-4.8-6.2L5.6 21h-3l7.1-8.1L2.2 3h6.2l4.3 5.7L17.8 3zm-1 16.2h1.7L7.3 4.7H5.5l11.3 14.5z"/>', "#111111", "X"),
 "li": ('<path fill="currentColor" d="M6.9 8.8H3.6V20h3.3V8.8zM5.3 3.5a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM20.4 13.6c0-3-1.6-5-4.4-5-1.4 0-2.4.8-2.8 1.5V8.8H10V20h3.3v-5.6c0-1.5.3-2.9 2.1-2.9s1.8 1.7 1.8 3V20h3.3l-.1-6.4z"/>', "#0a66c2", "LinkedIn"),
 "cp": ('<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>', "#5b6862", ""),
 "more": ('<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 3v12M7 8l5-5 5 5M5 14v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"/>', "#5b6862", ""),
}


def share_links(url, title):
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(title, safe="")
    return {"fb": f"https://www.facebook.com/sharer/sharer.php?u={u}",
            "ms": f"fb-messenger://share/?link={u}",
            "wa": f"https://api.whatsapp.com/send?text={t}%20{u}",
            "tg": f"https://t.me/share/url?url={u}&text={t}",
            "x": f"https://twitter.com/intent/tweet?url={u}&text={t}",
            "li": f"https://www.linkedin.com/sharing/share-offsite/?url={u}"}


def share_bar(lang, url, title):
    t = T[lang]
    links = share_links(url, title)
    svg = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k][0]}</svg>'
    items = "".join(
        f'<a class="sh" data-net="{k}" style="--b:{ICONS[k][1]}" href="{e(h)}" target="_blank" rel="noopener" aria-label="{ICONS[k][2]}" title="{ICONS[k][2]}">{svg(k)}</a>'
        for k, h in links.items())
    return f"""<div class="share" data-title="{e(title)}" data-copied="{t['copied']}">
    <span class="share-l">{t['share']}</span>
    <div class="shrow">{items}
      <button class="sh cp" type="button" style="--b:{ICONS['cp'][1]}" aria-label="{t['copy']}" title="{t['copy']}">{svg('cp')}</button>
      <button class="sh nat" type="button" style="--b:{ICONS['more'][1]}" hidden aria-label="{t['more']}" title="{t['more']}">{svg('more')}</button>
    </div>
    <span class="sh-ok" role="status" aria-live="polite"></span>
  </div>"""


def page(lang, path, title, desc, body, alt_path=None, og_image="", og_type="website", img_alt="", ld=None, extra_meta=""):
    """path: সাইটের রুট থেকে এই পেজের ঠিকানা (যেমন en/news/x.html)"""
    depth = path.count("/")
    up = "../" * depth
    home = up + ("en/" if lang == "en" else "") + "index.html"
    lroot = up + ("en/" if lang == "en" else "")
    other = "bn" if lang == "en" else "en"
    alt_href = up + (alt_path if alt_path else ("" if other == "bn" else "en/") + "index.html")
    full = title if title == SITE[lang] else f"{title} | {SITE[lang]}"
    canon = f"{SITE_URL}/{path}".replace("/index.html", "/")
    alt_tag = ""
    if alt_path:
        alt_tag = (f'<link rel="alternate" hreflang="{lang}" href="{e(canon)}">'
                   f'<link rel="alternate" hreflang="{other}" href="{e((SITE_URL + "/" + alt_path).replace("/index.html", "/"))}">')
    img = og_image or "images/og-default.png"
    og = (f'\n<meta property="og:image" content="{e(SITE_URL + "/" + img)}">'
          + ('' if og_image else '\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
          + f'\n<meta property="og:image:alt" content="{e(img_alt or title)}">'
          + f'\n<meta name="twitter:card" content="summary_large_image">'
          + f'\n<meta name="twitter:image" content="{e(SITE_URL + "/" + img)}">')
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={e(GA_ID)}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{e(GA_ID)}');</script>"
          if GA_ID else "")
    gsc = f'<meta name="google-site-verification" content="{e(GSC_VERIFY)}">' if GSC_VERIFY else ""
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<\\/")}</script>' for x in (ld or []))
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(ADSENSE_CLIENT)}" crossorigin="anonymous"></script>'
           if ADSENSE_CLIENT else "")
    t = T[lang]
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:locale" content="{"bn_BD" if lang == "bn" else "en_US"}">
<meta property="og:title" content="{e(title)}">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:site_name" content="{e(SITE[lang])}">{og}
<link rel="canonical" href="{e(canon)}">{alt_tag}{extra_meta}
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#25287a">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
{gsc}{lds}
<script>try{{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anek+Bangla:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">
{ga}{ads}
</head>
<body class="l-{lang}">
<header class="mast"><div class="wrap">
  <div><a class="logo" href="{home}" aria-label="{e(SITE[lang])}">{logo_img(lang, up)}</a><p>{e(TAGLINE[lang])}</p></div>
  <div class="tools">
    <span class="date" id="today"></span>
    <a class="lang" href="{e(alt_href)}" hreflang="{other}" lang="{other}">{t['other']}</a>
    <button class="theme" id="theme" type="button" aria-label="{t['theme']}" title="{t['theme']}"><span class="i-sun">{SUN}</span><span class="i-moon">{MOON}</span></button>
  </div>
</div></header>
{body}
<footer class="foot"><div class="wrap">
  <div class="fname">{logo_img(lang, up)}<span class="ftag">{e(TAGLINE[lang])}</span></div>
  <nav><a href="{home}">{t['home']}</a><a href="{lroot}about.html">{t['about']}</a><a href="{lroot}contact.html">{t['contact']}</a><a href="{lroot}privacy.html">{t['privacy']}</a></nav>
  <p>© {e(SITE[lang])} · {t['foot']}</p>
</div></footer>
<script>{{
const r=document.documentElement,b=document.getElementById('theme');
const dark=()=>r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
b.addEventListener('click',()=>{{const t=dark()?'light':'dark';r.dataset.theme=t;try{{localStorage.setItem('theme',t)}}catch(e){{}}}});
const sh=document.querySelector('.share');
if(sh){{
  const url=location.href.split('#')[0],title=sh.dataset.title,u=encodeURIComponent(url),tt=encodeURIComponent(title);
  const L={{fb:'https://www.facebook.com/sharer/sharer.php?u='+u,ms:'fb-messenger://share/?link='+u,
    wa:'https://api.whatsapp.com/send?text='+tt+'%20'+u,tg:'https://t.me/share/url?url='+u+'&text='+tt,
    x:'https://twitter.com/intent/tweet?url='+u+'&text='+tt,li:'https://www.linkedin.com/sharing/share-offsite/?url='+u}};
  if(location.protocol.startsWith('http'))for(const a of sh.querySelectorAll('[data-net]'))a.href=L[a.dataset.net];
  if(!/Android|iPhone|iPad|iPod/i.test(navigator.userAgent))sh.querySelector('[data-net=ms]').hidden=true;
  const ok=sh.querySelector('.sh-ok'),say=m=>{{ok.textContent=m;clearTimeout(say.t);say.t=setTimeout(()=>ok.textContent='',2000)}};
  sh.querySelector('.cp').addEventListener('click',async()=>{{
    let done=false;
    try{{await navigator.clipboard.writeText(url);done=true}}catch(e){{}}
    if(!done){{const ta=document.createElement('textarea');ta.value=url;ta.setAttribute('readonly','');ta.style.cssText='position:fixed;opacity:0';
      document.body.appendChild(ta);ta.select();try{{done=document.execCommand('copy')}}catch(e){{}}ta.remove()}}
    say(done?sh.dataset.copied:url);
  }});
  const nat=sh.querySelector('.nat');
  if(navigator.share){{nat.hidden=false;nat.addEventListener('click',()=>navigator.share({{title,url}}).catch(()=>{{}}))}}
}}
const d=document.getElementById('today');
if(d)d.textContent=new Date().toLocaleDateString('{"bn-BD" if lang == "bn" else "en-GB"}',{{weekday:'long',day:'numeric',month:'long',year:'numeric'}});
}}</script>
</body>
</html>
"""


def build():
    cats = json.loads((ROOT / "categories.json").read_text(encoding="utf-8"))
    C = {c["slug"]: c for c in cats}
    allnews = json.loads((ROOT / "news.json").read_text(encoding="utf-8"))
    pub = sorted([n for n in allnews if n.get("published", True)], key=lambda n: n.get("created", ""), reverse=True)

    def cat(slug):
        return C.get(slug) or {"slug": slug, "bn": slug, "en": slug, "color": "#25287a"}

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy(ROOT / "style.css", OUT / "style.css")
    shutil.copytree(ROOT / "admin", OUT / "admin")
    if (ROOT / "images").exists():
        shutil.copytree(ROOT / "images", OUT / "images")
    (OUT / ".nojekyll").write_text("")
    shutil.copy(ROOT / "favicon.svg", OUT / "favicon.svg")
    urls = []

    def write(path, text, lastmod=None):
        p = OUT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        urls.append((f"{SITE_URL}/{path}".replace("/index.html", "/"), lastmod))

    for lang in ("bn", "en"):
        t = T[lang]
        pre = "en/" if lang == "en" else ""
        items = [n for n in pub if has_lang(n, lang)]
        used = list(dict.fromkeys(n["cat"] for n in items))
        used = [c["slug"] for c in cats if c["slug"] in used] + [u for u in used if u not in C]

        # ---- তালিকা পেজ (হোম + প্রতিটি বিভাগ) ----
        def list_page(active=None):
            path = f"{pre}category/{active}.html" if active else f"{pre}index.html"
            up = "../" * path.count("/")
            lroot = up + pre
            chips = f'<a class="chip{" on" if not active else ""}" data-c="all" href="{lroot}index.html">{t["all"]}</a>' + "".join(
                f'<a class="chip{" on" if s == active else ""}" style="--c:{cat(s)["color"]}" href="{lroot}category/{e(s)}.html">{e(cat(s)[lang])}</a>'
                for s in used)
            rows = []
            shown = [n for n in items if not active or n["cat"] == active]
            for i, n in enumerate(shown):
                c = cat(n["cat"])
                rows.append(f"""<li class="item" style="--c:{c['color']}">
  <div class="meta"><span class="cat">{e(c[lang])}</span><i></i><span>{when(n['created'], lang)[0]}</span></div>
  <h2><a href="{lroot}news/{e(n['slug'])}.html">{e(L(n, 'title', lang))}</a></h2>
  <p>{e(' '.join(paras(L(n, 'body', lang))))}</p>
</li>""")
                if i == 2 and ad_slot(lang):
                    rows.append(f'<li class="adrow">{ad_slot(lang)}</li>')
            head = f'<h1 class="cathead" style="--c:{cat(active)["color"]}">{e(cat(active)[lang])}</h1>' if active else ""
            body = f"""<nav class="chips" aria-label="categories"><div class="wrap">{chips}</div></nav>
<main class="wrap">
  {head}
  {ad_slot(lang)}
  <ul class="list">{''.join(rows) or f'<li class="empty">{t["empty"]}</li>'}</ul>
</main>"""
            alt = ("" if lang == "en" else "en/") + (f"category/{active}.html" if active else "index.html")
            title = cat(active)[lang] if active else SITE[lang]
            desc = ((f"{cat(active)['bn']} বিভাগের সর্বশেষ সংক্ষিপ্ত খবর — {SITE['bn']}" if lang == "bn"
                     else f"Latest {cat(active)['en']} news in brief — {SITE['en']}") if active else TAGLINE[lang])
            ld = None if active else [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE[lang],
                                       "url": f"{SITE_URL}/{pre}", "inLanguage": lang},
                                      {"@context": "https://schema.org", "@type": "NewsMediaOrganization", "name": SITE[lang],
                                       "url": SITE_URL + "/", "logo": f"{SITE_URL}/images/logo.png", "email": CONTACT_EMAIL}]
            write(path, page(lang, path, title, desc, body, alt_path=alt, ld=ld))

        list_page()
        for s in used:
            list_page(s)

        # ---- খবরের পেজ ----
        for i, n in enumerate(items):
            path = f"{pre}news/{n['slug']}.html"
            up = "../" * path.count("/")
            lroot = up + pre
            c = cat(n["cat"])
            date, tm = when(n["created"], lang)
            prev_n = items[i - 1] if i > 0 else None
            next_n = items[i + 1] if i < len(items) - 1 else None
            nav = (f'<a class="pn" href="{e(prev_n["slug"])}.html">{t["prev"]}</a>' if prev_n else f'<span class="pn off">{t["prev"]}</span>') + \
                  (f'<a class="pn" href="{e(next_n["slug"])}.html">{t["next"]}</a>' if next_n else f'<span class="pn off">{t["next"]}</span>')
            fig = ""
            if n.get("image"):
                cap = L(n, "caption", lang) or ""
                fig = (f'<figure class="pic"><img src="{up}{e(n["image"])}" alt="{e(cap or L(n, "title", lang))}" width="1200" height="675" loading="eager">'
                       + (f'<figcaption>{e(cap)}</figcaption>' if cap else "") + "</figure>")
            body_html = "".join(f"<p>{e(p)}</p>" for p in paras(L(n, "body", lang)))
            art = f"""<article class="story" style="--c:{c['color']}">
  <div class="art" data-art="{e(c['slug'])}" aria-hidden="true"></div>
  <div class="bar"><a class="back" href="{lroot}index.html">{t['back']}</a>
    <a class="catlink" href="{lroot}category/{e(c['slug'])}.html">{e(c[lang])}</a></div>
  <h1>{e(L(n, 'title', lang))}</h1>
  <p class="when">{date} · {tm} · {read_time(L(n, 'body', lang), lang)}</p>
  {fig}
  <div class="txt">{body_html}</div>
  {ad_slot(lang)}
  <div class="src"><b>{t['source']}:</b> <a href="{e(n['source']['url'])}" target="_blank" rel="noopener nofollow">{e(n['source']['name'])}</a></div>
  {share_bar(lang, f"{SITE_URL}/{path}", L(n, 'title', lang))}
  <nav class="pnav">{nav}</nav>
</article>"""
            other = "bn" if lang == "en" else "en"
            alt = (("" if other == "bn" else "en/") + f"news/{n['slug']}.html") if has_lang(n, other) else None
            pub_iso = n["created"]
            mod_iso = n.get("updated") or n["created"]
            ld = [{"@context": "https://schema.org", "@type": "NewsArticle",
                   "headline": L(n, "title", lang)[:110], "description": L(n, "summary", lang),
                   "inLanguage": lang, "datePublished": pub_iso, "dateModified": mod_iso,
                   "mainEntityOfPage": f"{SITE_URL}/{path}", "articleSection": c[lang],
                   "image": [f"{SITE_URL}/{n['image']}"] if n.get("image") else [f"{SITE_URL}/images/og-default.png"],
                   "author": {"@type": "Organization", "name": SITE[lang], "url": SITE_URL + "/"},
                   "publisher": {"@type": "Organization", "name": SITE[lang],
                                 "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/images/logo.png"}},
                   "isBasedOn": n["source"]["url"]},
                  {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": SITE[lang], "item": f"{SITE_URL}/{pre}"},
                      {"@type": "ListItem", "position": 2, "name": c[lang], "item": f"{SITE_URL}/{pre}category/{c['slug']}.html"},
                      {"@type": "ListItem", "position": 3, "name": L(n, "title", lang)}]}]
            meta = (f'\n<meta property="article:published_time" content="{e(pub_iso)}">'
                    f'\n<meta property="article:modified_time" content="{e(mod_iso)}">'
                    f'\n<meta property="article:section" content="{e(c[lang])}">')
            write(path, page(lang, path, L(n, "title", lang), L(n, "summary", lang), art, alt_path=alt,
                             og_image=n.get("image", ""), og_type="article", img_alt=L(n, "caption", lang), ld=ld, extra_meta=meta), lastmod=mod_iso)

        # ---- সাধারণ পেজ ----
        S = {
         "bn": {
          "about": f"<p>{e(SITE['bn'])} একটি বাংলা ও ইংরেজি সংক্ষিপ্ত সংবাদ ওয়েবসাইট। ব্যস্ত পাঠকের জন্য আমরা দিনের গুরুত্বপূর্ণ খবর এমনভাবে তুলে ধরি, যাতে এক মিনিটেই পড়া হয়ে যায়।</p><p>প্রতিটি খবর আমাদের নিজস্ব ভাষায় লেখা সারসংক্ষেপ। বিস্তারিত জানতে প্রতিটি খবরের নিচে মূল সূত্রের লিংক দেওয়া থাকে।</p>",
          "contact": f'<p>খবর, সংশোধন বা বিজ্ঞাপন সংক্রান্ত যেকোনো বিষয়ে ইমেইল করুন:</p><p class="big"><a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a></p>',
          "privacy": f'<p>{e(SITE["bn"])} পাঠকের গোপনীয়তাকে গুরুত্ব দেয়।</p><h3>কুকি ও বিজ্ঞাপন</h3><p>এই সাইটে Google AdSense-এর মাধ্যমে বিজ্ঞাপন দেখানো হয়। Google-সহ তৃতীয় পক্ষের বিক্রেতারা কুকি ব্যবহার করে আপনার এই সাইট বা অন্য সাইটে আগের ভিজিটের ভিত্তিতে বিজ্ঞাপন দেখাতে পারে। Google-এর বিজ্ঞাপন কুকি ব্যবহারের ফলে Google ও তার অংশীদাররা আপনাকে বিজ্ঞাপন দেখাতে পারে।</p><p>ব্যক্তিগতকৃত বিজ্ঞাপন বন্ধ করতে <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google বিজ্ঞাপন সেটিংস</a> ব্যবহার করুন।</p><h3>আমরা যা সংগ্রহ করি না</h3><p>এই সাইটে পাঠকের জন্য কোনো অ্যাকাউন্ট বা ফর্ম নেই। আমরা নিজে থেকে আপনার ব্যক্তিগত তথ্য সংগ্রহ করি না। লাইট/ডার্ক মোডের পছন্দ শুধু আপনার ব্রাউজারে রাখা হয়।</p><h3>ভিজিটর পরিসংখ্যান</h3><p>সাইটের উন্নতির জন্য আমরা Google Analytics ব্যবহার করতে পারি, যা কুকির মাধ্যমে কতজন পাঠক কোন পাতা দেখছেন তার মতো সামগ্রিক তথ্য সংগ্রহ করে। Google কীভাবে এই তথ্য ব্যবহার করে তা জানতে <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">Google-এর নীতি</a> দেখুন।</p><h3>যোগাযোগ</h3><p>প্রশ্ন থাকলে লিখুন: {e(CONTACT_EMAIL)}</p>',
         },
         "en": {
          "about": f"<p>{e(SITE['en'])} is a Bangla and English short-news website. We bring busy readers the day's important news, each story short enough to read in a minute.</p><p>Every story is a summary written in our own words, with a link to the original source below it.</p>",
          "contact": f'<p>For news tips, corrections or advertising, email us:</p><p class="big"><a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a></p>',
          "privacy": f'<p>{e(SITE["en"])} respects your privacy.</p><h3>Cookies and advertising</h3><p>This site shows ads through Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this website or other websites. Google\'s use of advertising cookies enables it and its partners to serve ads to you based on your visits to this and other sites.</p><p>You can opt out of personalised advertising in <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google Ads Settings</a>.</p><h3>What we do not collect</h3><p>There are no reader accounts or forms on this site. We do not collect your personal information ourselves. Your light/dark mode choice is stored only in your browser.</p><h3>Analytics</h3><p>We may use Google Analytics, which uses cookies to collect aggregate information such as how many readers view each page. See <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">how Google uses this data</a>.</p><h3>Contact</h3><p>Questions? Email {e(CONTACT_EMAIL)}</p>',
         },
        }[lang]
        for slug, content in S.items():
            path = f"{pre}{slug}.html"
            up = "../" * path.count("/")
            body = f'<main class="wrap plain"><a class="back" href="{up}{pre}index.html">{t["back"]}</a><h1>{t[slug]}</h1>{content}</main>'
            alt = ("" if lang == "en" else "en/") + f"{slug}.html"
            write(path, page(lang, path, t[slug], t[slug], body, alt_path=alt))

    nf = page("bn", "404.html", T["bn"]["notfound"], T["bn"]["notfound"],
              f'<main class="wrap plain"><h1>{T["bn"]["notfound"]}</h1><p>আপনি যে পাতাটি খুঁজছেন সেটি নেই বা সরিয়ে ফেলা হয়েছে। · {T["en"]["notfound"]}.</p>'
              f'<p><a class="back" href="{SITE_URL}/">{T["bn"]["back"]}</a></p></main>')
    nf = nf.replace('href="style.css"', f'href="{SITE_URL}/style.css"').replace('href="favicon.svg"', f'href="{SITE_URL}/favicon.svg"') \
           .replace('href="index.html"', f'href="{SITE_URL}/"').replace('href="en/index.html"', f'href="{SITE_URL}/en/"') \
           .replace('href="about.html"', f'href="{SITE_URL}/about.html"').replace('href="contact.html"', f'href="{SITE_URL}/contact.html"') \
           .replace('href="privacy.html"', f'href="{SITE_URL}/privacy.html"').replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">')
    (OUT / "404.html").write_text(nf, encoding="utf-8")

    if ADSENSE_CLIENT:
        (OUT / "ads.txt").write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{e(u)}</loc>" + (f"<lastmod>{lm[:10]}</lastmod>" if lm else "") + "</url>\n" for u, lm in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /admin/\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"তৈরি হয়েছে: {len(urls)}টি পেজ → {OUT}")


if __name__ == "__main__":
    build()
