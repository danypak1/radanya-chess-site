#!/usr/bin/env python3
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
DIST = ROOT / "dist"
SITE = "https://radanyachess.com"
VERSION = "20261205.1"
GITHUB_PAGES_PATH = "/radanya-chess-site/"


def load(name): return json.loads((CONTENT / name).read_text())
def esc(value): return html.escape(str(value), quote=True)


achievements = load("achievements.json")
training = load("training.json")
integrations = load("integrations.json")

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()


def layout(title, description, body, path="/"):
    canonical = SITE + (path if path != "/" else "/")
    cf = integrations["cloudflareAnalytics"]
    analytics = f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token":"{esc(cf["token"])}"}}\'></script>' if cf["enabled"] else ""
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base id="site-base" href="&#47;"><script>if(location.hostname.endsWith(".github.io"))document.getElementById("site-base").setAttribute("href","{GITHUB_PAGES_PATH}");</script><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{canonical}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}/assets/og.jpg"><meta name="theme-color" content="#0d352d"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/styles.css?v={VERSION}">{analytics}</head><body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="/"><span>♞</span> RADCHESS <small class="byline">BY DANIIL PAK</small></a><button class="menu-button" data-menu-button aria-label="Open navigation" aria-expanded="false">☰</button><nav data-nav><a href="/train/">Train</a><a href="/road-to-2500/">Road to 2500</a><a href="/resources/">Resources</a><a href="/achievements/">Achievements</a><a href="/about/">About</a><a class="nav-cta" href="/coaching/">Coaching</a></nav></div></header><main id="main">{body}</main><footer class="footer"><div class="wrap footer-grid"><div><div class="footer-title">Think in plans, not moves.</div><p>Practical chess for ambitious 800–1600 players.</p></div><div><a href="https://radanya.com/">Daniil Pak</a><br><a href="mailto:chess@radanya.com">chess@radanya.com</a><br><a href="/privacy/">Privacy</a></div></div></footer><script src="/assets/app.js?v={VERSION}" defer></script></body></html>'''
    return page.replace('href="/', 'href="').replace('src="/', 'src="')


def write_page(path, content):
    target = DIST / path
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_text(content)


def board_quiz(item, compact=False):
    answers = "".join(f'<button class="answer" data-answer data-correct="{str(a["correct"]).lower()}">{esc(a["text"])}</button>' for a in item["answers"])
    return f'''<div class="training-shell" data-quiz><div class="board-frame"><div class="board" data-board data-fen="{esc(item["fen"])}" role="img" aria-label="Chess training position"></div></div><div class="quiz"><div class="eyebrow">{esc(item["label"])}</div><h2>{esc(item["title"])}</h2><p class="lead">{esc(item["prompt"])}</p><div class="answer-list">{answers}</div><div class="result" data-result hidden tabindex="-1"><strong></strong><span>{esc(item["explanation"])}</span></div><small>Illustrative training position — not presented as a played game.</small></div></div>'''


def rating_cards(items):
    return "".join(f'''<article class="rating-card"><strong>{esc(a["value"])}</strong><span>{esc(a["title"])}</span><small>{esc(a["date"])} · verified {esc(a["verifiedAt"])}</small><br><a href="{esc(a["source"]["url"])}" target="_blank" rel="noopener">Verify on FIDE ↗</a></article>''' for a in items)


def signup_panel():
    ml = integrations["mailerlite"]
    if not ml["enabled"]:
        return '''<div class="panel"><div class="eyebrow">Training notes</div><h3>Useful positions, never inbox filler.</h3><p>The RadChess list is being connected. Email me now and I’ll add you when it opens.</p><a class="button primary" href="mailto:chess@radanya.com?subject=RadChess%20training%20notes">Join by email</a></div>'''
    return f'''<form class="panel" action="{esc(ml["formAction"])}" method="post"><div class="eyebrow">Training notes</div><h3>Useful positions, never inbox filler.</h3><label>Email<input required type="email" name="email" autocomplete="email"></label><input type="hidden" name="group" value="{esc(ml["group"])}"><button class="button primary" type="submit">Join RadChess</button></form>'''


item = training[0]
featured = [a for a in achievements if a["featured"] and a["status"] == "verified"]
home = f'''<section class="hero"><div class="wrap hero-grid"><div><div class="eyebrow">Practical chess for ambitious 800–1600 players</div><h1>See the position before you search for a move.</h1><p class="lead">Borrow the decision process of a 2005 FIDE Rapid player: notice what changed, name the threat, build candidates, then decide.</p><div class="actions"><a class="button primary" href="#challenge">Try the 30-second challenge</a><a class="button light" href="/road-to-2500/">Follow the road to 2500</a></div></div><div class="portrait-card"><img src="/assets/daniil.png" alt="Daniil Pak, creator of RadChess"></div></div></section><section class="section" id="challenge"><div class="wrap">{board_quiz(item)}</div></section><section class="section alt"><div class="wrap"><div class="section-head"><div><div class="eyebrow">The method</div><h2>Four questions before every move.</h2></div><p>Calculation starts after the position has been read. Use the same scan for seven games and mark the first move where you skipped it.</p></div><div class="scan-grid"><article class="scan-step"><b>1</b><h3>What changed?</h3><p>Square, line, defender or piece.</p></article><article class="scan-step"><b>2</b><h3>What is the threat?</h3><p>Checks, captures and direct threats.</p></article><article class="scan-step"><b>3</b><h3>My candidates</h3><p>Name two or three replies.</p></article><article class="scan-step"><b>4</b><h3>Blunder check</h3><p>Their next check, capture or attack.</p></article></div></div></section><section class="section"><div class="wrap"><div class="section-head"><div><div class="eyebrow">Verified chess record</div><h2>The format always matters.</h2></div><p>FIDE Rapid and FIDE Blitz are dated official ratings. Chess.com Blitz is a separate live online number.</p></div><div class="rating-grid">{rating_cards(featured)}<article class="rating-card online" data-online-card><strong data-chesscom-rating>—</strong><span>Chess.com Blitz</span><small data-online-date>Loading public online rating…</small><br><a href="https://www.chess.com/member/radchess_yt">View online profile ↗</a></article></div></div></section><section class="section dark"><div class="wrap road-grid"><div><div class="eyebrow">The long story</div><h2>Road to 2500.</h2><p class="lead">The rating journey supplies stakes. Every episode still has to teach one reusable idea.</p><div class="progress" aria-label="Progress from 2000 to 2500"><span></span></div><p><b>2005 FIDE Rapid</b> · next milestone 2100</p><a class="button light" href="/road-to-2500/">See the roadmap</a></div><div class="milestones"><article class="milestone"><small>Now</small><h3>Make the thinking visible</h3><p>Positions, questions and honest post-mortems.</p></article><article class="milestone"><small>Next</small><h3>Turn recurring mistakes into training</h3><p>Short exercises connected to real explanations.</p></article><article class="milestone"><small>Goal</small><h3>Reach 2500 without hiding the misses</h3><p>Results stay factual; lessons stay useful.</p></article></div></div></section><section class="section"><div class="wrap split"><div><div class="eyebrow">Free resource</div><h2>The 30-Second Threat Scan</h2><p class="lead">A printable card, phone wallpaper and seven-game practice method.</p><a class="button" href="/resources/">Get the free card</a></div>{signup_panel()}</div></section>'''
write_page(".", layout("RadChess — Think in plans, not moves", "Practical chess training for ambitious 800–1600 players by Daniil Pak.", home))

train = f'''<section class="page-hero"><div class="wrap"><div class="eyebrow">Train</div><h1>Read first. Calculate second.</h1><p class="lead">Short positions built around the decision process, not random tactical guessing.</p></div></section><section class="section"><div class="wrap">{board_quiz(item)}</div></section><section class="section alt"><div class="wrap"><div class="notice"><b>One position is live in the first release.</b><br>New positions will be added only with checked FENs, an explicit source type and an explanation that matches the board.</div></div></section>'''
write_page("train", layout("Train — RadChess", "Interactive RadChess positions that train the decision process before the move.", train, "/train/"))

road = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">Road to 2500</div><h1>A rating goal with a reason to watch.</h1><p class="lead">The journey is the spine. Each episode still tests one chess constraint or teaches one reusable plan.</p></div></section><section class="section dark"><div class="wrap road-grid"><div><h2>2005 → 2500</h2><div class="progress"><span></span></div><p>The starting point is the verified FIDE Rapid rating. Online rating climbs are labelled separately.</p></div><div class="milestones"><article class="milestone"><small>Phase 01 · active</small><h3>Thinking before moving</h3><p>Threat scans, candidate moves and post-game turning points.</p></article><article class="milestone"><small>Phase 02</small><h3>Style under constraint</h3><p>Historical and practical challenges that change the chess experiment, not just the costume.</p></article><article class="milestone"><small>Phase 03</small><h3>2500 attempt</h3><p>A measurable result with the complete record intact.</p></article></div></div></section><section class="section"><div class="wrap"><div class="notice"><b>No invented progress chart.</b><br>New official milestones are added only after they appear in the FIDE record. Individual episode results must match the source footage.</div></div></section>'''
write_page("road-to-2500", layout("Road to 2500 — RadChess", "Daniil Pak's verified chess journey from 2005 FIDE Rapid toward 2500.", road, "/road-to-2500/"))

rows = "".join(f'''<article class="achievement"><div class="achievement-value">{esc(a["value"])}</div><div><h3>{esc(a["title"])}</h3><p>{esc(a["context"])}</p><small>Period: {esc(a["date"])} · verified {esc(a["verifiedAt"])}</small></div><a class="verify" href="{esc(a["source"]["url"])}" target="_blank" rel="noopener">Verify ↗</a></article>''' for a in achievements if a["status"] == "verified")
ach_page = f'''<section class="page-hero"><div class="wrap"><div class="eyebrow">Achievements</div><h1>Ratings with labels, dates and proof.</h1><p class="lead">Official and online ratings are never blended. Standard is omitted from the headline record because the official profile marks it inactive.</p></div></section><section class="section"><div class="wrap achievement-list">{rows}</div></section>'''
write_page("achievements", layout("Chess achievements — RadChess", "Verified FIDE Rapid and Blitz achievements for Daniil Pak.", ach_page, "/achievements/"))

resources = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">Resources</div><h1>Small tools for the next game.</h1><p class="lead">No giant library. Each resource exists to change one repeatable decision.</p></div></section><section class="section"><div class="wrap resource-grid"><a class="resource featured" href="mailto:chess@radanya.com?subject=30-Second%20Threat%20Scan"><div class="eyebrow">Free</div><h3>30-Second Threat Scan</h3><p>A4 printable card, phone wallpaper and a seven-game practice method.</p><span class="arrow">Request the card →</span></a><a class="resource" href="/train/"><div class="eyebrow">Interactive</div><h3>What changed?</h3><p>Practise finding the threat before searching for your move.</p><span class="arrow">Train now →</span></a><a class="resource" href="https://www.youtube.com/@radchessyt"><div class="eyebrow">Video</div><h3>RadChess on YouTube</h3><p>Challenges, turning points and the thinking behind the move.</p><span class="arrow">Watch →</span></a></div></section>'''
write_page("resources", layout("Free chess resources — RadChess", "Free practical chess resources from RadChess.", resources, "/resources/"))

tally = integrations["tally"]
form = f'<iframe title="Coaching interest form" src="{esc(tally["embedUrl"])}" width="100%" height="800" frameborder="0"></iframe>' if tally["enabled"] else '''<div class="panel"><h3>The coaching form is being connected.</h3><p>For now, include your rating, platform, timezone and the position type you struggle with most.</p><a class="button primary" href="mailto:chess@radanya.com?subject=COACHING">Email COACHING</a></div>'''
coaching = f'''<section class="page-hero"><div class="wrap"><div class="eyebrow">Coaching</div><h1>For players who want a decision process.</h1><p class="lead">Future English lessons for ambitious 800–1600 players. The game comes first; the pitch does not.</p></div></section><section class="section"><div class="wrap split"><div><h2>What a useful lesson should produce</h2><ul><li>A small number of turning points from your own games.</li><li>A plain-language explanation of what you missed.</li><li>One routine to use in the next games.</li><li>Homework that tests the same decision again.</li></ul><p>Interest does not guarantee a place. No payment is collected on this page.</p></div>{form}</div></section>'''
write_page("coaching", layout("Chess coaching — RadChess", "Future English chess coaching for ambitious 800–1600 players.", coaching, "/coaching/"))

about = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">About</div><h1>RadChess is Daniil Pak thinking out loud.</h1><p class="lead">A FIDE-rated player showing ambitious improvers what happens before the move — including the misses.</p></div></section><section class="section"><div class="wrap split"><div class="portrait-card"><img src="/assets/daniil.png" alt="Daniil Pak"></div><div><h2>Think in plans, not moves.</h2><p class="lead">The promise is not that every move will be perfect. It is that the decision process will be visible, reusable and tied to the actual position.</p><p>RadChess is one project inside the broader work of Daniil Pak, which includes building educational web products.</p><div class="socials"><a href="https://www.youtube.com/@radchessyt">YouTube</a><a href="https://www.instagram.com/radchess1/">Instagram</a><a href="https://www.tiktok.com/@radchess1">TikTok</a><a href="https://www.twitch.tv/radchesslive">Twitch</a><a href="https://www.chess.com/member/radchess_yt">Chess.com</a><a href="https://radanya.com/">Daniil Pak</a></div></div></div></section>'''
write_page("about", layout("About — RadChess", "About RadChess and its creator, Daniil Pak.", about, "/about/"))
privacy = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">Privacy</div><h1>Privacy policy</h1><p class="lead">RadChess Publisher and this website. Last updated 5 December 2026.</p></div></section><section class="section"><div class="wrap"><h2>RadChess Publisher</h2><p>RadChess Publisher is a private tool used only by Daniil Pak to upload videos to, and manage, his own YouTube channel RadChess (@radchessyt). It uses YouTube API Services and Google OAuth.</p><ul><li>It accesses YouTube data only for the RadChess channel, with the permission its owner grants on Google's consent screen: uploading and editing videos, thumbnails, captions and playlists, and reading the channel's own analytics.</li><li>The access token is stored only on the owner's computer. No data is sent to any server other than Google's.</li><li>It does not collect, store, share or sell personal data about anyone else, and it does not access other people's YouTube accounts.</li></ul><p>By using a YouTube API client you agree to the <a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a>. Google's handling of data is described in the <a href="https://policies.google.com/privacy">Google Privacy Policy</a>. Access can be revoked at any time at <a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</p><h2>This website</h2><p>If you write to us by email or through a form, your message is used only to reply to you and is never sold or shared.</p><h2>Contact</h2><p><a href="mailto:chess@radanya.com">chess@radanya.com</a></p></div></section>'''
write_page("privacy", layout("Privacy policy — RadChess", "Privacy policy for RadChess Publisher and the RadChess website.", privacy, "/privacy/"))

not_found = '''<section class="page-hero"><div class="wrap"><div class="eyebrow">404</div><h1>That square is empty.</h1><p class="lead">Return to the training board.</p><a class="button primary" href="/train/">Train now</a></div></section>'''
(DIST / "404.html").write_text(layout("Not found — RadChess", "Page not found.", not_found, "/404.html"))

(DIST / "assets").mkdir()
for asset in ("styles.css", "app.js", "favicon.svg", "daniil.png", "threat-scan.jpg", "og.jpg"):
    shutil.copy2(STATIC / asset, DIST / "assets" / asset)
(DIST / "CNAME").write_text("radanyachess.com\n")
(DIST / ".nojekyll").write_text("")
(DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://radanyachess.com/sitemap.xml\n")
urls = ["/", "/train/", "/road-to-2500/", "/achievements/", "/resources/", "/coaching/", "/about/"]
(DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>')
manifest = sorted(str(p.relative_to(DIST)) for p in DIST.rglob("*") if p.is_file())
(DIST / "public-manifest.json").write_text(json.dumps(manifest, indent=2))
print(f"Built {len(manifest)} public files")

