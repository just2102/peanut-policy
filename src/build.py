"""Builds the Peanut policy pages: privacy, terms and support in every language in content/.

    python build.py   -> writes the HTML files into the folder given as the first argument (default: out/)
"""
import html
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out"
ORDER = ["en", "ja", "ko", "fr", "de"]
PAGES = ["privacy", "terms", "support"]
EMAIL = "thesixteensaltines@gmail.com"

URLS = {
    "revenuecat": "https://www.revenuecat.com/",
    "revenuecat_privacy": "https://www.revenuecat.com/privacy",
    "expo_privacy": "https://expo.dev/privacy",
    "eula": "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/",
    "refund": "https://reportaproblem.apple.com",
    "apple_terms": "https://www.apple.com/legal/internet-services/itunes/",
    "revenuecat_terms": "https://www.revenuecat.com/terms",
    "expo_terms": "https://expo.dev/terms",
}

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #eceff1; color: #1d293d; line-height: 1.65; padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Hiragino Sans",
    "Apple SD Gothic Neo", "Noto Sans JP", "Noto Sans KR", Helvetica, Arial, sans-serif; }
.container { max-width: 800px; margin: 0 auto; background: #fff; padding: 40px;
  border-radius: 12px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); }
nav { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 16px;
  font-size: 0.9rem; margin-bottom: 28px; }
nav .langs a, nav .pages a { margin-right: 10px; }
nav .current { font-weight: 700; color: #1d293d; }
.app { font-size: 0.95rem; color: #64748b; font-weight: 600; }
h1 { font-size: 2rem; line-height: 1.3; margin: 2px 0 8px; }
.last-updated { display: block; font-size: 0.9rem; color: #64748b; margin-bottom: 32px; }
h2 { font-size: 1.25rem; margin: 32px 0 12px; color: #12898a; }
h2.first { margin-top: 0; }
h3 { font-size: 1.05rem; margin: 22px 0 6px; }
p, ul { margin-bottom: 16px; }
ul { margin-left: 24px; }
li { margin-bottom: 8px; }
a { color: #12898a; text-decoration: none; font-weight: 500; }
a:hover { text-decoration: underline; }
.box { background: #eef8f8; border-left: 4px solid #3ecfcf; border-radius: 8px;
  padding: 18px 20px; margin: 24px 0; }
.box p:last-child, .box ul:last-child, .last { margin-bottom: 0; }
html[lang="ko"] body { word-break: keep-all; }
hr { border: 0; height: 1px; background: #e2e8f0; margin: 32px 0; }
footer { font-size: 0.8rem; color: #64748b; text-align: center; }
@media (max-width: 600px) { body { padding: 10px; } .container { padding: 24px; } h1 { font-size: 1.75rem; } }
"""


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, ROOT / "content" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fname(page, lang):
    return f"{page}.html" if lang == "en" else f"{page}-{lang}.html"


def a(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{html.escape(text)}</a>'


langs = {l: load(l) for l in ORDER}
OUT.mkdir(parents=True, exist_ok=True)

for lang, c in langs.items():
    fills = {key: a(url, c.LINKS[key]) for key, url in URLS.items() if key in c.LINKS}
    fills["revenuecat"] = a(URLS["revenuecat"], "RevenueCat")
    fills["email"] = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    for page in PAGES:
        fills["privacy_link"] = f'<a href="{fname("privacy", lang)}">{html.escape(c.LINKS["privacy_link"])}</a>'
        body = getattr(c, page.upper()).format(**fills)
        lang_links = " ".join(
            f'<a href="{fname(page, l)}"{" class=current" if l == lang else ""} hreflang="{l}">{langs[l].LABEL}</a>'
            for l in ORDER
        )
        page_links = " ".join(
            f'<a href="{fname(p, lang)}"{" class=current" if p == page else ""}>{c.NAV[p]}</a>' for p in PAGES
        )
        alternates = "\n    ".join(
            f'<link rel="alternate" hreflang="{l}" href="{fname(page, l)}" />' for l in ORDER
        )
        sub = c.UPDATED if page != "support" else c.APP
        doc = f"""<!doctype html>
<html lang="{lang}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{c.TITLES[page]} - {c.APP}</title>
    {alternates}
    <style>{CSS}</style>
  </head>
  <body>
    <div class="container">
      <nav><span class="pages">{page_links}</span><span class="langs">{lang_links}</span></nav>
      {"" if page == "support" else f'<div class="app">{c.APP}</div>'}
      <h1>{c.TITLES[page]}</h1>
      <span class="last-updated">{sub}</span>
{body}
      <hr />
      <footer>{c.FOOTER}</footer>
    </div>
  </body>
</html>
"""
        (OUT / fname(page, lang)).write_text(doc, encoding="utf-8")
        print(fname(page, lang))

(OUT / "index.html").write_text(
    """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta http-equiv="refresh" content="0; url=support.html" />
    <title>Peanut: Attention Span</title>
  </head>
  <body><a href="support.html">Peanut support</a></body>
</html>
""",
    encoding="utf-8",
)
