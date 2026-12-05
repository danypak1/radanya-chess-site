#!/usr/bin/env python3
"""RadChess channel site (trimmed 5.12.2026 to what the YouTube channel needs: home, about, privacy for the YouTube API app)."""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DIST = ROOT / "dist"
SITE = "https://radanyachess.com"
VERSION = "20261205.2"
GITHUB_PAGES_PATH = "/radanya-chess-site/"
SOCIAL = [("YouTube", "https://www.youtube.com/@radchessyt"), ("Instagram", "https://www.instagram.com/radchess1/"),
          ("TikTok", "https://www.tiktok.com/@radchess1"), ("Twitch", "https://www.twitch.tv/radchesslive"),
          ("Chess.com", "https://www.chess.com/member/radchess_yt"), ("Ko-fi", "https://ko-fi.com/radchess")]


def esc(value): return html.escape(str(value), quote=True)


if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()


def layout(title, description, body, path="/"):
    canonical = SITE + (path if path != "/" else "/")
    analytics = ""
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base id="site-base" href="&#47;"><script>if(location.hostname.endsWith(".github.io"))document.getElementById("site-base").setAttribute("href","{GITHUB_PAGES_PATH}");</script><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}/assets/og.jpg"><meta name="theme-color" content="#0d352d"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/styles.css?v={VERSION}">{analytics}</head><body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="/"><span>♞</span> RADCHESS <small class="byline">BY DANIIL PAK</small></a><button class="menu-button" data-menu-button aria-label="Open navigation" aria-expanded="false">☰</button><nav data-nav><a href="/about/">About</a><a href="https://www.youtube.com/@radchessyt">YouTube</a><a class="nav-cta" href="https://ko-fi.com/radchess">Support</a></nav></div></header><main id="main">{body}</main><footer class="footer"><div class="wrap footer-grid"><div><div class="footer-title">RadChess on YouTube</div><p>Chess stories, explained.</p></div><div><a href="https://radanya.com/">Daniil Pak</a><br><a href="mailto:chess@radanya.com">chess@radanya.com</a><br><a href="/privacy/">Privacy</a></div></div></footer><script src="/assets/app.js?v={VERSION}" defer></script></body></html>'''
    return page.replace('href="/', 'href="').replace('src="/', 'src="')


def write_page(path, content):
    target = DIST / path
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_text(content)


home = f'''<section class="hero"><div class="wrap hero-grid"><div><div class="eyebrow">RadChess on YouTube</div><h1>Chess stories, explained.</h1><p class="lead">The games, the players and the drama behind them, told by Daniil Pak, a FIDE-rated player: world championship matches, scandals and the moments that decided them.</p><div class="actions"><a class="button primary" href="https://www.youtube.com/@radchessyt">Watch on YouTube</a><a class="button light" href="https://ko-fi.com/radchess">Support the channel</a></div></div><div class="portrait-card"><img src="/assets/daniil.png" alt="Daniil Pak, creator of RadChess"></div></div></section><section class="section"><div class="wrap"><div class="eyebrow">Follow</div><h2>Long videos on YouTube, short ones everywhere.</h2><div class="socials">{"".join(f'<a href="{esc(u)}">{esc(n)}</a>' for n, u in SOCIAL)}</div><p>Lessons and collaborations: <a href="mailto:chess@radanya.com">chess@radanya.com</a></p></div></section>'''
write_page(".", layout("RadChess — chess stories, explained", "RadChess: chess stories explained on YouTube by Daniil Pak.", home))

about = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">About</div><h1>RadChess is Daniil Pak thinking out loud.</h1><p class="lead">A FIDE-rated player showing ambitious improvers what happens before the move — including the misses.</p></div></section><section class="section"><div class="wrap split"><div class="portrait-card"><img src="/assets/daniil.png" alt="Daniil Pak"></div><div><h2>Think in plans, not moves.</h2><p class="lead">The promise is not that every move will be perfect. It is that the decision process will be visible, reusable and tied to the actual position.</p><p>RadChess is one project inside the broader work of Daniil Pak, which includes building educational web products.</p><div class="socials"><a href="https://www.youtube.com/@radchessyt">YouTube</a><a href="https://www.instagram.com/radchess1/">Instagram</a><a href="https://www.tiktok.com/@radchess1">TikTok</a><a href="https://www.twitch.tv/radchesslive">Twitch</a><a href="https://www.chess.com/member/radchess_yt">Chess.com</a><a href="https://radanya.com/">Daniil Pak</a></div></div></div></section>'''
write_page("about", layout("About — RadChess", "About RadChess and its creator, Daniil Pak.", about, "/about/"))
privacy = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">Privacy</div><h1>Privacy policy</h1><p class="lead">RadChess Publisher, the tool behind the RadChess YouTube channel. Last updated 5 December 2026.</p></div></section><section class="section"><div class="wrap"><h2>RadChess Publisher</h2><p>RadChess Publisher is a private tool used only by Daniil Pak to upload videos to, and manage, his own YouTube channel RadChess (@radchessyt). It uses YouTube API Services and Google OAuth.</p><ul><li>It accesses YouTube data only for the RadChess channel, with the permission its owner grants on Google's consent screen: uploading and editing videos, thumbnails, captions and playlists, and reading the channel's own analytics.</li><li>The access token is stored only on the owner's computer. No data is sent to any server other than Google's.</li><li>It does not collect, store, share or sell personal data about anyone else, and it does not access other people's YouTube accounts.</li></ul><p>By using a YouTube API client you agree to the <a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a>. Google's handling of data is described in the <a href="https://policies.google.com/privacy">Google Privacy Policy</a>. Access can be revoked at any time at <a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</p><h2>Contact</h2><p><a href="mailto:chess@radanya.com">chess@radanya.com</a></p></div></section>'''
write_page("privacy", layout("Privacy policy — RadChess", "Privacy policy for RadChess Publisher, the tool behind the RadChess YouTube channel.", privacy, "/privacy/"))

not_found = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">404</div><h1>That square is empty.</h1><p class="lead">The page you wanted is not here.</p><a class="button primary" href="/">Back to RadChess</a></div></section>'''
(DIST / "404.html").write_text(layout("Not found — RadChess", "Page not found.", not_found, "/404.html"))

(DIST / "assets").mkdir()
for asset in ("styles.css", "app.js", "favicon.svg", "daniil.png", "og.jpg"):
    shutil.copy2(STATIC / asset, DIST / "assets" / asset)
(DIST / "CNAME").write_text("radanyachess.com\n")
(DIST / ".nojekyll").write_text("")
(DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://radanyachess.com/sitemap.xml\n")
urls = ["/", "/about/", "/privacy/"]
(DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>\n')
manifest = sorted(str(p.relative_to(DIST)) for p in DIST.rglob("*") if p.is_file())
(DIST / "public-manifest.json").write_text(json.dumps(manifest, indent=2))
print(f"Built {len(manifest)} public files")
