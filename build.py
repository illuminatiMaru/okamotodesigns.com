"""Builds okamotodesigns.com from work/manifest.json and the content below.

Run: uv run --no-project python -I build.py
Edit copy here, never in the generated .html files. No em dashes in copy.
"""
import html
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://okamotodesigns.com"
EMAIL = "shadow@okamotodesigns.com"
LANES = ["Lighting Design and Programming", "Media and Sceptron", "Electrics and Production"]

# Official store badges (2026-12-12, Shadow's go), in assets/badges/, used unaltered:
#   app-store.svg = Apple's black "Download on the App Store" badge, from toolbox.marketingtools.apple.com
#     (the old tools.applemarketingtools.com host no longer resolves).
#   google-play.png = Google's en_badge_web_generic.png (646x250, 41 px transparent padding all round, visible 564x168).
# Every app page shows them in one row right under the app's name, same spot on every page.
# Sizing: Apple at 48 px tall; Google scaled so its visible badge is also 48 px (71.4 px with a -11.7 px margin).
# The width/height attributes keep the size right even if a stale style.css is cached.
def store_badges(up, appstore, play):
    return (f'<div class="stores">'
            f'<a href="{appstore}"><img src="{up}assets/badges/app-store.svg" alt="Download on the App Store" width="144" height="48"></a>'
            f'<a href="{play}"><img class="gp" src="{up}assets/badges/google-play.png" alt="Get it on Google Play" width="184" height="71"></a>'
            f'</div>')

FIXTURES_APPSTORE = "https://apps.apple.com/us/app/photon-fixtures/id6835563139"
FIXTURES_PLAY = "https://play.google.com/store/apps/details?id=com.okamotodesigns.photonfixtures"
BEAMCALC_APPSTORE = "https://apps.apple.com/us/app/photon-beamcalc/id6835239986"
BEAMCALC_PLAY = "https://play.google.com/store/apps/details?id=com.okamotodesigns.photonbeamcalc"
SCANNER_APPSTORE = "https://apps.apple.com/us/app/photon-scanner/id6846445780"  # live 2026-12-12, verified 200
SCANNER_PLAY = "https://play.google.com/store/apps/details?id=com.okamotodesigns.scanner"  # production 1.0 (4), live 2026-12-12

# Show copy keyed by work/ folder slug. Roles are exactly as Shadow confirmed them.
SHOWS = {
    "awhonn-2026": ("AWHONN 2026 Convention", "LD and Programmer", "2026", "General session lighting for the AWHONN national convention."),
    "sibos-miami-2026": ("Sibos Miami", "LD and Programmer", "2026", "Session lighting for Sibos in Miami."),
    "fnce-2025": ("FNCE 2025", "LD and Programmer", "2025", "General session lighting, from the keynote stage to the full room and ceiling."),
    "omnis-awards-2015": ("Omnis Sales Excellence Awards", "Lighting Designer", "2015", "Awards dinner and dance party in the Magnolia Ballroom at Omni Amelia Island, from the design renders to the room."),
    "nea-2014": ("National Education Association", "LD and Programmer", "2014", "Convention general session."),
    "ucf-go-for-launch-2026": ("UCF Go For Launch", "Sceptron Tech", "2026", "LED tube tunnels in the arena hallways and the ballroom LED wall."),
    "organogenesis-live-2025": ("Organogenesis LIVE", "Sceptron Tech", "2025", "Sceptron LED across the general session sets, including the Sky Full of Stars and JCB sessions."),
    "cornerstone-young-living-2022": ("Young Living", "Media Servers", "2017 to 2022", "Media servers for Young Living, from the outdoor stage at Rice-Eccles Stadium in 2017 and 2019 to the Legends general session in 2022."),
    "mtn-dew-nba-all-star-2020": ("Mtn Dew at NBA All-Star", "Sceptron Tech", "2020", "Sceptron LED for the Mtn Dew activation in Chicago."),
    "hpe-partner-summit-2019": ("HPE Partner Summit", "Sceptron Tech", "2019", "150+ Sceptron LED fixtures for the overhead squares and the lines on the walls, at The Venetian, Las Vegas."),
    "immersive-van-gogh": ("Immersive Van Gogh", "Production Electrician and EIC", "2020 to 2023", "Lighting and video power, network, and signal for immersive venues across the US and Canada, including the mirror forest in Denver."),
    "immersive-disney-animation": ("Immersive Disney Animation", "Production Electrician and EIC", "2023", "Power, network, and signal for the projection rooms."),
    "stadium-shows": ("Stadium Shows", "Master Electrician", "2023 to 2024", "Stadium and arena stages with LED towers, screens, and beam rigs."),
}
ORDER = ["awhonn-2026", "sibos-miami-2026", "fnce-2025", "omnis-awards-2015", "nea-2014",
         "ucf-go-for-launch-2026", "organogenesis-live-2025", "cornerstone-young-living-2022", "mtn-dew-nba-all-star-2020",
         "hpe-partner-summit-2019", "immersive-van-gogh", "immersive-disney-animation"]
# Hidden for now (Shadow, 2026-11-09: it sat alone in the last row). Copy and media stay;
# add it back to the end of ORDER and rebuild to show it again.
HIDDEN = ["stadium-shows"]

CLIENTS = ["National Education Association", "Lighthouse Immersive", "PRG", "4Wall", "LMG", "Christie Lites", "Cornerstone",
           "NFL Kickoff", "NFL Super Bowl", "MLB All-Star Game", "General Electric", "Bentley Motors", "SpaceX",
           "Manhattan School of Music", "Steppenwolf Theatre Company", "Philadelphia Eagles", "Universal Studios",
           "Hard Rock", "Walt Disney Entertainment"]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Tilt+Neon&display=swap" rel="stylesheet">'
e = html.escape

# Cache-buster for style.css (2026-12-12, Shadow's go): GitHub Pages serves it with max-age=600, so after a CSS
# change a browser could pair new HTML with the old stylesheet for 10 minutes (Edge stacked the new store badges).
# The ?v= fingerprint changes whenever the file does, so browsers fetch the new one at once.
import hashlib
CSS_VER = hashlib.sha256(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:10]


def page(title, desc, body, depth, head_class="page", path="", noindex=False):
    up = "../" * depth
    robots = '\n<meta name="robots" content="noindex, nofollow">' if noindex else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{robots}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/work/hero-poster.jpg">
<meta name="theme-color" content="#08090b">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{up}assets/style.css?v={CSS_VER}">
</head>
<body>
<header class="site-head {head_class}"><div class="wrap">
<a class="brand" href="{up}">okamoto<span>designs</span></a>
<nav class="nav"><a href="{up}#work">Work</a><a href="{up}#about">About</a><a href="{up}#tools">Tools</a><a href="{up}#contact">Contact</a></nav>
</div></header>
{body}
<footer><div class="wrap"><span>&copy; okamotodesigns. Michael "Shadow" Okamoto, Orlando, Florida.</span><span><a href="mailto:{EMAIL}">{EMAIL}</a></span></div></footer>
</body>
</html>
"""


def media(item, base, cls=""):
    c = f' class="{cls}"' if cls else ""
    if item["type"] == "video":
        return f'<video{c} src="{base}{item["src"]}" poster="{base}{item["poster"]}" autoplay muted loop playsinline preload="metadata"></video>'
    return f'<img{c} src="{base}{item["src"]}" width="{item["w"]}" height="{item["h"]}" loading="lazy" alt="">'


def cover(item, base):
    src = item["poster"] if item["type"] == "video" else item["sm"]
    return f'<img src="{base}{src}" loading="lazy" alt="">'


def build():
    man = {m["slug"]: m for m in json.load(open(os.path.join(ROOT, "work", "manifest.json")))}
    missing = set(man) ^ set(SHOWS)
    assert not missing, f"manifest and SHOWS disagree: {missing}"

    tiles = []
    for slug in ORDER:
        title, role, year, _ = SHOWS[slug]
        lane = man[slug]["lane"]
        first = man[slug]["items"][0]
        alt_cover = next((i for i in man[slug]["items"] if i["type"] == "image"), first)
        tiles.append(f'<a class="tile" data-lane="{e(lane)}" href="work/{slug}/">{cover(alt_cover, f"work/{slug}/")}'
                     f'<div class="cap"><strong>{e(title)}</strong><span>{e(role)} &middot; {e(year)}</span></div></a>')

    filters = '<button type="button" aria-pressed="true" data-f="all">All work</button>' + "".join(
        f'<button type="button" aria-pressed="false" data-f="{e(l)}">{e(l)}</button>' for l in LANES)

    index = f"""
<section class="hero">
<img class="poster" src="work/hero-poster.jpg" alt="">
<video src="work/hero.mp4" poster="work/hero-poster.jpg" autoplay muted loop playsinline></video>
<div class="copy"><div class="wrap">
<p class="eyebrow">Orlando, Florida &middot; Working nationally</p>
<h1>Michael <em>&ldquo;Shadow&rdquo;</em> Okamoto</h1>
<p class="lede">Lighting designer, lighting programmer, and media systems for corporate events, conventions, immersive venues, and arenas.</p>
<div class="btns"><a class="btn primary" href="#work">See the work</a><a class="btn" href="#contact">Get in touch</a></div>
</div></div>
</section>

<section id="work"><div class="wrap">
<h2>Work</h2>
<p class="sub">Selected shows, sorted by what I did on them.</p>
<div class="filters" role="group" aria-label="Filter work">{filters}</div>
<div class="grid">{''.join(tiles)}</div>
</div></section>

<section id="about" class="alt"><div class="wrap two">
<div class="about">
<h2>About</h2>
<p>I've designed, programmed, and run lighting and media systems since the early 1990s: automated lighting at Walt Disney World, national tours as lighting director, and freelance design and programming for conventions, corporate events, television, museums, and theme parks since 1998.</p>
<p>From 2020 to 2023 I was Production Electrician and EIC for Immersive Van Gogh and Immersive Disney Animation, building lighting and video power, network, and signal for more than 20 venues across the US and Canada.</p>
<p>Today I work as a lighting designer and programmer, media server operator, Sceptron tech, and master electrician, based in Orlando and available to travel.</p>
<p><a href="assets/michael-okamoto-resume.pdf">Download my resume (PDF)</a></p>
</div>
<ul class="facts">
<li><b>Consoles</b><span>grandMA3, grandMA2, Wholehog 4, ChamSys MagicQ, ETC</span></li>
<li><b>Media</b><span>Pixera, disguise, Green Hippo, Resolume</span></li>
<li><b>Paperwork</b><span>Vectorworks, AutoCAD, Lightwright 6, WYSIWYG</span></li>
<li><b>Roles</b><span>Lighting Designer, Programmer, Media Server Operator, Sceptron Tech, Master Electrician, Production Electrician, EIC</span></li>
<li><b>Training</b><span>disguise Essentials, Fundamentals, and Workflow Specialist; OSHA 30; Aerial Work Platforms; IATSE</span></li>
</ul>
</div></section>

<section><div class="wrap">
<h2>Clients and projects</h2>
<p class="sub">A partial list from over thirty years of shows.</p>
<ul class="clients">{''.join(f'<li>{e(c)}</li>' for c in CLIENTS)}</ul>
</div></section>

<section id="tools" class="alt"><div class="wrap">
<h2>Apps I build</h2>
<p class="sub">Small apps for the job, made by a working LD, and one for the family table.</p>
<div class="apps">
<a class="app" href="beamcalc/"><img src="beamcalc/img/icon.png" alt=""><div><h3>Photon BeamCalc</h3><p>Throw distance, beam size, lens angle, and raked floor pools. On the App Store for iPhone and Google Play for Android.</p></div></a>
<a class="app" href="fixtures/"><img src="fixtures/img/icon.png" alt=""><div><h3>Photon Fixtures</h3><p>Fixture modes, DMX charts, chain math, and patch sheets on your phone, from GDTF Share and the Open Fixture Library, with MVR export for grandMA3 and Vectorworks. On the App Store for iPhone and Google Play for Android.</p></div></a>
<a class="app" href="scanner/"><img src="scanner/img/icon.png" alt=""><div><h3>Photon Scanner</h3><p>See every sACN and Art-Net source on the network, check universes and levels, and test a fixture by name. On the App Store for iPhone and Google Play for Android.</p></div></a>
</div>
<h3 class="apps-h">For the family table</h3>
<div class="apps">
<a class="app" href="hanafuda/"><img src="hanafuda/img/icon.png" alt=""><div><h3>Hanafuda Sensei</h3><p>Learn and play Koi-Koi, Sakura, Hachi-Hachi and Go-Stop, four classic games with flower cards. Free, no ads, with a coach. On the App Store and Google Play.</p></div></a>
</div>
</div></section>

<section id="contact" class="contact"><div class="wrap">
<h2>Let's work together</h2>
<p class="sub">Booking a show, need a programmer, or want to talk about a rig? Send me a note.</p>
<div class="btns"><a class="btn primary" href="mailto:{EMAIL}">{EMAIL}</a></div>
</div></section>

<script>
const head = document.querySelector('.site-head');
const onScroll = () => head.classList.toggle('solid', scrollY > 40);
addEventListener('scroll', onScroll, {{passive: true}}); onScroll();
document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('.filters button').forEach(x => x.setAttribute('aria-pressed', x === b));
  document.querySelectorAll('.tile').forEach(t => t.hidden = b.dataset.f !== 'all' && t.dataset.lane !== b.dataset.f);
}}));
</script>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
        page("Michael \"Shadow\" Okamoto | Lighting Designer and Programmer | okamotodesigns",
             "Lighting design, programming, and media systems for live events. Orlando, Florida.", index, 0, head_class="", path=""))

    # Project pages, in ORDER so prev/next walks the grid.
    for k, slug in enumerate(ORDER):
        title, role, year, blurb = SHOWS[slug]
        items = man[slug]["items"]
        # First item and panoramas span the row. A half-width item that would sit alone
        # (before a wide one, or last with an odd count) spans too, so no row has a hole.
        wide = [i == 0 or (it["type"] == "image" and it["w"] / it["h"] > 2.1) for i, it in enumerate(items)]
        cells, col = [], 0
        for i, it in enumerate(items):
            w = wide[i] or (col == 0 and (i + 1 == len(items) or wide[i + 1]))
            cells.append(f'<div class="wide">{media(it, "")}</div>' if w else media(it, ""))
            col = 0 if w else (col + 1) % 2
        prev_s, next_s = ORDER[k - 1], ORDER[(k + 1) % len(ORDER)]
        body = f"""
<div class="wrap project-head">
<a class="back" href="../../#work">&larr; All work</a>
<h1>{e(title)}</h1>
<p class="meta"><b>{e(role)}</b> &middot; {e(year)} &middot; {e(man[slug]["lane"])}</p>
<p class="sub">{e(blurb)}</p>
</div>
<div class="wrap gallery">{''.join(cells)}</div>
<div class="wrap next"><a href="../{prev_s}/">&larr; {e(SHOWS[prev_s][0])}</a><a href="../{next_s}/">{e(SHOWS[next_s][0])} &rarr;</a></div>
<div class="lb" id="lb"><img alt=""></div>
<script>
const lb = document.getElementById('lb'), lbi = lb.querySelector('img');
document.querySelectorAll('.gallery img').forEach(i => i.addEventListener('click', () => {{ lbi.src = i.src; lb.classList.add('open'); }}));
lb.addEventListener('click', () => lb.classList.remove('open'));
addEventListener('keydown', ev => {{ if (ev.key === 'Escape') lb.classList.remove('open'); }});
</script>
"""
        open(os.path.join(ROOT, "work", slug, "index.html"), "w", encoding="utf-8").write(
            page(f"{title} | {role} | okamotodesigns", f"{title}, {year}. {role}. {blurb}", body, 2, path=f"work/{slug}/"))

    # Photon Fixtures page. GDTF cleared commercial use, app stores, and offline saves by email 2026-11-12 (Daniel, info@gdtf-share.com).
    fx = f"""
<div class="wrap prose">
<p><a href="../">&larr; okamotodesigns</a></p>
<div class="app" style="border:0;padding:0;background:none"><img src="img/icon.png" alt=""><div><h1>Photon Fixtures</h1><p class="date">A fixture and patch app from okamotodesigns</p></div></div>
{store_badges("../", FIXTURES_APPSTORE, FIXTURES_PLAY)}
<p>For iPhone and Android. Free to download, with a one-time unlock for MVR export, show files, multiple Shows, Sections, and the Patched and Favorites filters.</p>
<p>The answers you go hunting for in a PDF manual at load-in, on your phone: what a fixture's modes are, what every channel does, how many fit in a universe, and where each one lands in the patch.</p>
<h2>What it does</h2>
<ul>
<li>Search the built-in library offline, or sign in with your own free GDTF Share account to reach more than 10,000 fixture types, with manufacturer uploads marked. Pick a mode to see every DMX channel, its default, and its value ranges.</li>
<li>Chain math: how many fit in a universe with no fixture split, and the total channels for any count.</li>
<li>Build a patch: add fixtures by quantity and position, start new universes, and get each unit's address and fixture number.</li>
<li>Export a clean patch sheet as a PDF for the crew, plus a CSV with one row per fixture (number, universe, address, mode, position, notes) that you can import into Lightwright.</li>
<li>MVR export (unlock): send the patch to grandMA3, Vectorworks and other MVR tools, each section as a layer, with the GDTF files and a starting 3D layout. Works with fixtures from GDTF Share.</li>
<li>Sections, multiple shows, and show files (unlock): split a big rig into positions or zones, keep a patch for every show, and send a whole show to another phone or keep a backup.</li>
<li>Works offline. Save GDTF fixtures to your phone before you head into a venue with no signal. No ads, and the built-in library needs no account.</li>
</ul>
<div class="shots" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))"><img src="img/fixture.jpg" alt="Fixture screen with mode, chain math, and connectors"><img src="img/patch.jpg" alt="Patch screen showing one section of a three-section show"><img src="img/export.jpg" alt="Export menu with patch sheet, MVR for grandMA3 and Vectorworks, and show file"></div>
<h2>Patch sheet export</h2>
<p><img src="img/patch-pdf.png" alt="Exported patch sheet, Universe 1" style="border-radius:8px;background:#fff"></p>
<p>Open library definitions are community-written, and GDTF files are labeled as a manufacturer or user upload. Check any of them against the manufacturer's chart before you trust it on a show.</p>
<h2>Feedback</h2>
<p>If you program or patch rigs and something is wrong or missing, <a href="mailto:{EMAIL}?subject=Photon%20Fixtures%20feedback">send me a note</a>.</p>
<h2>Credits</h2>
<p class="date"><img src="img/gdtf.svg" alt="GDTF logo" style="height:28px;width:28px;vertical-align:middle;margin-right:8px">Powered by GDTF. GDTF fixture files come from <a href="https://gdtf-share.com/">GDTF Share</a>, downloaded by each user with their own account.</p>
<p class="date">Built-in fixture library from the <a href="https://open-fixture-library.org/">Open Fixture Library</a>, used under the MIT License.</p>
<p class="date"><a href="privacy/">Privacy policy</a></p>
</div>
"""
    os.makedirs(os.path.join(ROOT, "fixtures"), exist_ok=True)
    open(os.path.join(ROOT, "fixtures", "index.html"), "w", encoding="utf-8").write(
        page("Photon Fixtures | okamotodesigns", "Fixture modes, DMX charts, chain math, and patch sheets on your phone.", fx, 1, path="fixtures/"))

    # Photon Fixtures privacy policy (drafted 2026-11-14 for the Play listing). Facts checked against the app code:
    # GDTF Share at gdtf-share.com (password AES-GCM in Android Keystore / iPhone Keychain), OFL sync from GitHub,
    # Play Billing unlock, no analytics or ads.
    fpp = f"""
<div class="wrap prose">
<p><a href="../">&larr; Photon Fixtures</a></p>
<h1>Photon Fixtures Privacy Policy</h1>
<p class="date">Effective December 28, 2026</p>
<p>Photon Fixtures is a lighting fixture library and patch app from okamotodesigns, for Android and iPhone.</p>
<h2>The short version</h2>
<p>okamotodesigns doesn't collect your data. The app has no ads, no analytics, and no okamotodesigns account. What you build in it stays on your device.</p>
<h2>What stays on your device</h2>
<ul>
<li>Your shows, patches, custom fixtures, favorites, and settings.</li>
<li>Fixture files and the fixture list you download from GDTF Share.</li>
<li>Whether you've bought the unlock, so it keeps working with no signal.</li>
</ul>
<h2 id="delete">Deleting your data</h2>
<p>Everything the app keeps is on your device, so you can delete it yourself at any time:</p>
<ul>
<li><strong>Everything:</strong> uninstall the app, or clear its storage (Android: Settings &gt; Apps &gt; Photon Fixtures &gt; Storage &gt; Clear storage). This removes your shows, patches, custom fixtures, favorites, settings, downloaded fixture files, and the saved GDTF Share sign-in.</li>
<li><strong>GDTF Share sign-in only:</strong> sign out on the About screen. This deletes the saved password and the downloaded GDTF files.</li>
<li><strong>A single show:</strong> delete it from the show menu on the Patch screen.</li>
</ul>
<p>okamotodesigns holds no copy of any of it, so there is nothing to request from us. Your GDTF Share account itself is managed at gdtf-share.com, and purchase records are kept by Google Play or the Apple App Store. Questions: <a href="mailto:shadow@okamotodesigns.com">shadow@okamotodesigns.com</a>.</p>
<h2>GDTF Share sign-in (optional)</h2>
<p>If you sign in to GDTF Share, the app sends your username and password only to gdtf-share.com, over an encrypted connection, to get the fixture list and fixture files. Your password is stored encrypted on your device (the Android Keystore, or the iPhone Keychain) so the app can sign in again for you. It is never sent to okamotodesigns. Signing out deletes the saved password and the downloaded GDTF files. GDTF Share handles your account under its own privacy policy.</p>
<h2>Library sync (optional)</h2>
<p>The Sync button on the About screen downloads Open Fixture Library updates from GitHub. The request carries nothing about you beyond what any web request does, such as your IP address, which GitHub handles under its own privacy policy.</p>
<h2>Exports</h2>
<p>Export creates files on your device: a PDF and a CSV, an MVR file, or a show file. They only leave it when you choose where to send them. An MVR file includes the full GDTF fixture files, so the app may download those from GDTF Share when you export.</p>
<h2>Purchases</h2>
<p>The optional unlock is sold through Google Play or the Apple App Store, which handle payment. okamotodesigns never sees your card details. The app only learns whether you own the unlock. okamotodesigns may see the order records the stores provide to developers.</p>
<h2>What the app stores may collect</h2>
<p>Google Play and the Apple App Store handle downloads and may collect information under their own privacy policies. okamotodesigns may see the summary sales, install, and crash reports those stores provide to developers.</p>
<h2>Children</h2>
<p>The app isn't directed at children, and okamotodesigns collects no information from anyone, including children.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here with a new effective date.</p>
<h2>Contact</h2>
<p>okamotodesigns: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
"""
    os.makedirs(os.path.join(ROOT, "fixtures", "privacy"), exist_ok=True)
    open(os.path.join(ROOT, "fixtures", "privacy", "index.html"), "w", encoding="utf-8").write(
        page("Photon Fixtures Privacy Policy | okamotodesigns", "Privacy policy for the Photon Fixtures app.", fpp, 2, path="fixtures/privacy/"))

    # Scanner privacy policy (2026-12-10, Shadow's go; the app's About screen links here). Named Photon Scanner
    # by Shadow 2026-12-10. Facts checked against phone-scanner code: listens and sends sACN/Art-Net
    # on the local network only (multicast 239.255.x.x:5568, Art-Net 6454 incl. ArtPoll broadcast), GDTF Share
    # via Fixtures' GdtfShare.kt (AES-GCM in Android Keystore; signOut deletes password, list, files), bundled
    # OFL with no sync button, Play Billing unlock "tester_unlock", a random per-install sACN source ID kept in
    # prefs "tester", no analytics or ads.
    # 2026-12-12 (Shadow's go, iOS 1.0 live; Apple's privacy URL points here): covers iPhone too. iOS facts checked in
    # photon-scanner-ios: GDTF password in the Keychain (KeychainCredentialStore), signOut deletes it plus list and files
    # (photon-fixtures-ios GdtfShare.swift), source ID UUID in UserDefaults "tester.cid", StoreKit unlock cached in UserDefaults.
    spp = f"""
<div class="wrap prose">
<p><a href="../../">&larr; okamotodesigns</a></p>
<h1>Photon Scanner Privacy Policy</h1>
<p class="date">Effective December 31, 2026</p>
<p>Photon Scanner is an sACN and Art-Net scanner and tester for iPhone, iPad and Android from okamotodesigns.</p>
<h2>The short version</h2>
<p>okamotodesigns doesn't collect your data. The app has no ads, no analytics, and no okamotodesigns account. What it sees and keeps stays on your device.</p>
<h2>Your lighting network</h2>
<p>The scanner listens for sACN and Art-Net on the network your phone is connected to, and asks Art-Net devices on that network to identify themselves (an ArtPoll). The send test and fixture test send DMX on that same network, only while you have it armed and running. None of this traffic goes to okamotodesigns or anywhere outside your local network. When the app sends sACN it identifies itself with a random source ID made on your phone, and the name "okamotodesigns tester".</p>
<h2>Look back and saved recordings</h2>
<p>Look back keeps what the app hears on your lighting network in your device's memory, and closing the app clears it. If you save a recording, it stays on your device until you delete it or remove the app. A recording or report can include the names, IP addresses, universes and levels of lighting equipment on your network. It only leaves your device when you share it, and it goes where you send it. okamotodesigns never receives it.</p>
<h2>What stays on your device</h2>
<ul>
<li>The universes you add, and your send and fixture test settings.</li>
<li>Recordings you save in Look back.</li>
<li>The random sACN source ID described above.</li>
<li>Fixture files and the fixture list you download from GDTF Share.</li>
<li>Whether you've bought the unlock, so it keeps working with no signal.</li>
</ul>
<h2 id="delete">Deleting your data</h2>
<ul>
<li><strong>Everything on iPhone or iPad:</strong> delete the app.</li>
<li><strong>Everything on Android:</strong> uninstall the app, or clear its storage (Settings &gt; Apps &gt; Photon Scanner &gt; Storage &gt; Clear storage).</li>
<li><strong>GDTF Share sign-in only:</strong> sign out on the About screen. This deletes the saved password, the fixture list, and the downloaded GDTF files.</li>
</ul>
<p>okamotodesigns holds no copy of any of it, so there is nothing to request from us. Your GDTF Share account itself is managed at gdtf-share.com, and purchase records are kept by Google Play or the Apple App Store.</p>
<h2>GDTF Share sign-in (optional)</h2>
<p>If you sign in to GDTF Share, the app sends your username and password only to gdtf-share.com, over an encrypted connection, to get the fixture list and fixture files. Your password is stored encrypted on your device (in the iPhone Keychain or the Android Keystore) so the app can sign in again for you. It is never sent to okamotodesigns. GDTF Share handles your account under its own privacy policy.</p>
<h2>Open Fixture Library</h2>
<p>The Open Fixture Library ships inside the app and works offline. The app doesn't contact it.</p>
<h2>Purchases</h2>
<p>The optional unlock is sold through Google Play or the Apple App Store, which handle payment. okamotodesigns never sees your card details. The app only learns whether you own the unlock. okamotodesigns may see the order records those stores provide to developers.</p>
<h2>What the app stores may collect</h2>
<p>Google Play and the Apple App Store handle downloads and may collect information under their own privacy policies. okamotodesigns may see the summary sales, install, and crash reports those stores provide to developers.</p>
<h2>Children</h2>
<p>The app isn't directed at children, and okamotodesigns collects no information from anyone, including children.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here with a new effective date.</p>
<h2>Contact</h2>
<p>okamotodesigns: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
"""
    os.makedirs(os.path.join(ROOT, "scanner", "privacy"), exist_ok=True)
    open(os.path.join(ROOT, "scanner", "privacy", "index.html"), "w", encoding="utf-8").write(
        page("Photon Scanner Privacy Policy | okamotodesigns", "Privacy policy for the Photon Scanner app.", spp, 2, path="scanner/privacy/"))

    # Photon Scanner page, icon = phone-scanner/art/icon-c-512.png (2026-12-10, Shadow: "android in testing, iphone in the works... waiting on apple").
    # Facts from phone-scanner code: scanner free; Send test + single-fixture test = one-time unlock (tester_unlock);
    # Wi-Fi or an Ethernet adapter; armed sends with auto-stop. LIVE on both stores 2026-12-12 (Play 1.0 (4), iOS 1.0);
    # store badges replaced the "Android in testing, iPhone waiting on Apple" line the same day (Shadow's go).
    sc = f"""
<div class="wrap prose">
<p><a href="../">&larr; okamotodesigns</a></p>
<div class="app" style="border:0;padding:0;background:none"><img src="img/icon.png" alt=""><div><h1>Photon Scanner</h1><p class="date">An sACN and Art-Net scanner and tester from okamotodesigns</p></div></div>
{store_badges("../", SCANNER_APPSTORE, SCANNER_PLAY)}
<p>For iPhone, iPad and Android. Free to download, with a one-time unlock for the tester and for saving recordings.</p>
<p>The network check you want at the top of a call: who is actually sending on this network, on which universes, at what priority, and whether the data is clean, from the phone in your pocket.</p>
<h2>What it does</h2>
<ul>
<li>Finds every sACN and Art-Net source on the network: name, address, universes, sACN priority, packet rate, and dropped and duplicate packets.</li>
<li>Shows the live levels of any universe, all 512 channels.</li>
<li>Levels dim and say NOT LIVE when a source goes quiet.</li>
<li>Works on Wi-Fi or plugged into the lighting network with an Ethernet adapter.</li>
<li>Send test (unlock): put a single channel, a range, a chase, or a step-through walk onto any sACN or Art-Net universe, at the priority you choose, to check a node, a cable run, or a fixture without the desk.</li>
<li>Fixture test (unlock): pick one fixture from the built-in Open Fixture Library or GDTF Share, set its address, and drive it by name, with Home and Locate and a fader for every channel.</li>
<li>Built to be safe on a live rig: it tells you who else is on a universe and whether you would override them, sends only while armed, stops on its own after the time you set, and stops the moment you leave the app.</li>
</ul>
<h2>Look back: what just flashed?</h2>
<p>The rig flashes and everybody looks at you. While Photon Scanner is open it remembers what every source sent, so you can go back to that moment and see which source did it, on which channel, and when. Even if it only lasted a single frame.</p>
<p class="date">On Android now, coming to iPhone and iPad with 1.2.</p>
<div class="shots" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))"><img src="img/flash.jpg" alt="Find a flash: channels that popped and went right back, with the source and the time"><img src="img/levels.jpg" alt="All 512 levels at the moment of the flash, with channel 363 outlined at full"><img src="img/moves.jpg" alt="Every move channel 363 made, with the source and the time"></div>
<ul>
<li>Find a flash lists every channel that popped and went right back, across every universe at once.</li>
<li>Levels shows all 512 channels at that moment, opened right at the one that flashed. Drag the timeline to see what came before and after.</li>
<li>Know the channel? Type it in and see every move it made, and who moved it.</li>
<li>The trouble list flags two sources on one universe, a source that went silent, priority changes, dropped packets, and a universe that went to zero.</li>
<li>It only looks back. It never plays anything onto your network.</li>
<li>Save and share (unlock): keep a recording, or send it or a one-page PDF report to someone else. Anyone with Photon Scanner can open a recording for free.</li>
</ul>
<p><img src="img/report.png" alt="One-page PDF report: the flash on channel 363, and who was sending at that moment" style="border-radius:8px"></p>
<p class="date">It knows only what reached your phone while the app was open. Art-Net sent straight to a node won't show up, and how far back it goes depends on how busy the network is.</p>
<h2>Feedback</h2>
<p>If you run networks or program rigs and want something added, <a href="mailto:{EMAIL}?subject=Photon%20Scanner%20feedback">send me a note</a>.</p>
<h2>Credits</h2>
<p class="date"><img src="../fixtures/img/gdtf.svg" alt="GDTF logo" style="height:28px;width:28px;vertical-align:middle;margin-right:8px">Powered by GDTF. GDTF fixture files come from <a href="https://gdtf-share.com/">GDTF Share</a>, downloaded by each user with their own account.</p>
<p class="date">Built-in fixture library from the <a href="https://open-fixture-library.org/">Open Fixture Library</a>, used under the MIT License.</p>
<p class="date"><a href="privacy/">Privacy policy</a></p>
</div>
"""
    os.makedirs(os.path.join(ROOT, "scanner"), exist_ok=True)
    open(os.path.join(ROOT, "scanner", "index.html"), "w", encoding="utf-8").write(
        page("Photon Scanner | okamotodesigns", "An sACN and Art-Net scanner and tester for your phone.", sc, 1, path="scanner/"))

    # BeamCalc landing page.
    bc = f"""
<div class="wrap prose">
<p><a href="../">&larr; okamotodesigns</a></p>
<div class="app" style="border:0;padding:0;background:none"><img src="img/icon.png" alt=""><div><h1>Photon BeamCalc</h1><p class="date">A lighting beam calculator from okamotodesigns</p></div></div>
{store_badges("../", BEAMCALC_APPSTORE, BEAMCALC_PLAY)}
<p>Free for iPhone and Android.</p>
<p>Photon BeamCalc answers the questions you get on a site visit or in the middle of a focus call, without a laptop or a signal.</p>
<h2>What it does</h2>
<ul>
<li>Throw distance and the angle off straight down, from floor distance and trim height, to the floor or to a face.</li>
<li>Beam size from lens angle and throw, lens angle from throw and beam size, or the throw you need for a beam size.</li>
<li>Raked floor pools: the pool's length and width, and where its near and far edges land.</li>
<li>Feet and inches or meters. Works offline. No accounts, ads, or data collection.</li>
</ul>
<div class="shots"><img src="img/1-throw-feet.jpg" alt="Throw distance screen"><img src="img/2-pool-feet.jpg" alt="Raked floor pool screen"></div>
<p>Results assume a round beam on a level floor. Check them before you rely on them on a show. Photon BeamCalc calculates lighting beams, not structural beams, and it isn't for rigging or load calculations.</p>
<p class="date"><a href="privacy/">Privacy policy</a></p>
</div>
"""
    open(os.path.join(ROOT, "beamcalc", "index.html"), "w", encoding="utf-8").write(
        page("Photon BeamCalc | okamotodesigns", "Lighting beam calculator for throw, beam size, lens angle, and raked floor pools.", bc, 1, path="beamcalc/"))

    # Privacy policy: same text as photon-beamcalc/play/privacy-policy.html, restyled.
    pp = """
<div class="wrap prose">
<p><a href="../">&larr; Photon BeamCalc</a></p>
<h1>Photon BeamCalc Privacy Policy</h1>
<p class="date">Effective December 28, 2026</p>
<p>Photon BeamCalc is a lighting beam calculator from okamotodesigns, for Android and iPhone.</p>
<h2>What the app collects</h2>
<p>Nothing. The app has no accounts, ads, or analytics, and it doesn't use the internet. The numbers you enter stay on your device and are never sent to okamotodesigns or anyone else.</p>
<h2>What stays on your device</h2>
<p>The app remembers whether you chose feet or meters, and may keep the last numbers you entered so they're still there when you come back. Uninstalling the app removes all of it.</p>
<h2>What the app stores may collect</h2>
<p>Google Play and the Apple App Store handle downloads and may collect information under their own privacy policies. okamotodesigns may see the summary sales, install, and crash reports those stores provide to developers.</p>
<h2>Children</h2>
<p>The app isn't directed at children and collects no information from anyone, including children.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here with a new effective date.</p>
<h2>Contact</h2>
<p>okamotodesigns: okamotodesigns@gmail.com</p>
</div>
"""
    open(os.path.join(ROOT, "beamcalc", "privacy", "index.html"), "w", encoding="utf-8").write(
        page("Photon BeamCalc Privacy Policy | okamotodesigns", "Privacy policy for the Photon BeamCalc app.", pp, 2, path="beamcalc/privacy/"))

    # Hanafuda Sensei landing pages (2026-11-20; split 2026-11-21, Shadow's go).
    # Public page: hanafuda/, linked from the home page's Apps section and from the public beta flyer QR.
    #   Beta-tester wording, TestFlight "Public beta" group.
    # Family page: hanafuda/family-k7q2xm/, unlisted (nothing links to it, noindex), for the family QR card.
    #   TestFlight "Family" group (50 max). GitHub Pages can't password a page;
    #   unlisted is the most it can do, and nothing on it is secret.
    # Android on both pages (2026-11-22, Shadow's go): the public Play listing, an early access track with
    #   open invites, so one tap to install. The Google Group, closed test and internal test are no longer linked.
    # Printed QR codes point at both URLs, so neither may ever move. An empty link reads "coming soon".
    # STORE FLIP 2026-12-10 (Shadow's go, after iOS 1.4 was approved): both pages now link the App Store
    #   and Google Play production listings; TestFlight links kept below for reference only.
    HANAFUDA_APPSTORE = "https://apps.apple.com/us/app/hanafuda-sensei-koi-koi-more/id6837547738"  # verified 200 on 2026-12-10
    HANAFUDA_FAMILY_SLUG = "family-k7q2xm"
    HANAFUDA_TF_PUBLIC = "https://testflight.apple.com/join/hw1J8Vyx"  # TestFlight "Public beta" group
    HANAFUDA_TF_FAMILY = "https://testflight.apple.com/join/rVdumQnX"  # TestFlight "Family" group, 50 max
    HANAFUDA_PLAY = "https://play.google.com/store/apps/details?id=com.okamotodesigns.hanafuda"  # production since 2026-12-01

    def hanafuda_page(up, intro):
        return f"""
<div class="wrap prose">
<div class="app" style="border:0;padding:0;background:none"><img src="{up}img/icon.png" alt=""><div><h1>Hanafuda Sensei</h1><p class="date">Learn and play Koi-Koi, Sakura, Hachi-Hachi and Go-Stop, from okamotodesigns</p></div></div>
{store_badges(up + "../", HANAFUDA_APPSTORE, HANAFUDA_PLAY)}
<p><em>For my dad, Kazuto, and my uncle, Matsuo, who patiently taught me to play Sakura when I was a child.</em></p>
{intro}
<h2>What's in it</h2>
<ul>
<li>Four games: Koi-Koi; Sakura, for 2 to 7 players with partners at 4 or 6; Hachi-Hachi, with up to 6 at the table; and Go-Stop, for 2 to 6. All played against the computer.</li>
<li>Eight computer players, each with their own style. Every new game draws who sits down.</li>
<li>Keep score against each of the eight computer players, and earn 25 achievements. New on Android now. On iPhone it's coming in version 1.7, which Apple is checking.</li>
<li>12 online leaderboards: best game, best hand and win streak for each game. To join, open Stats, tap Leaderboards, then Connect. They're off unless you connect, and games on Easy don't count. Also on Android now, and coming to iPhone with 1.7.</li>
<li>Learn as you play: a coach that points out a better play, a tracker that shows which scoring hands you're working toward, and pictures of the cards that scored.</li>
<li>House Rules, so it plays the way your family plays.</li>
<li>Card sounds recorded from a real deck slapped on wood, with a switch to turn them off.</li>
<li>Two decks: the classic traditional art, and a free Simple deck with big, clear pictures.</li>
<li>Plays upright or sideways on iPhone, Android phones and Android tablets.</li>
<li>Stats, a card gallery by month, and full rules pages.</li>
</ul>
<p>Had the test version from TestFlight? Get the App Store version instead; test versions stop working when their test ends.</p>
<p>Something broken or confusing? <a href="mailto:{EMAIL}?subject=Hanafuda%20Sensei%20feedback">Tell me</a>.</p>
<p class="date">Card art: the traditional-color hanafuda designs by Louie Mantia and すけじょ, card back by Spenĉjo, from <a href="https://commons.wikimedia.org/wiki/Category:SVG_Hanafuda_with_traditional_colors_(black_border)">Wikimedia Commons</a>, under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. <a href="{up}cards/">Download the card files</a>. The Simple deck is our own artwork, © okamotodesigns.</p>
<p class="date"><a href="{up}privacy/">Privacy policy</a></p>
</div>
"""

    hf_public = hanafuda_page("",
        "<p><strong>Free on iPhone and Android.</strong> Hanafuda is the Japanese flower card game. Play Koi-Koi, its classic two-player game; Sakura, the Hawaii-style game where every card you capture counts; Hachi-Hachi, the classic Japanese game for three; or Go-Stop, Korea's favorite with the same cards. "
        "Hanafuda Sensei teaches you as you play, with a coach and pictured rules. It's free, with no ads and no account. "
        "</p>")
    os.makedirs(os.path.join(ROOT, "hanafuda"), exist_ok=True)
    open(os.path.join(ROOT, "hanafuda", "index.html"), "w", encoding="utf-8").write(
        page("Hanafuda Sensei | okamotodesigns", "Learn and play Koi-Koi, Sakura, Hachi-Hachi and Go-Stop with Japanese flower cards. A coach, no ads, free on iPhone and Android.", hf_public, 1, path="hanafuda/"))

    hf_family = hanafuda_page("../",
        "<p>For family. It's free on iPhone and Android, with no ads and no account.</p>")
    os.makedirs(os.path.join(ROOT, "hanafuda", HANAFUDA_FAMILY_SLUG), exist_ok=True)
    open(os.path.join(ROOT, "hanafuda", HANAFUDA_FAMILY_SLUG, "index.html"), "w", encoding="utf-8").write(
        page("Hanafuda Sensei | okamotodesigns", "Hanafuda Sensei for family.", hf_family, 2,
             path=f"hanafuda/{HANAFUDA_FAMILY_SLUG}/", noindex=True))

    # Hanafuda Sensei privacy policy (2026-11-20; 2026-11-22 adds Sakura, settings and stats; 2026-12-07 adds Hachi-Hachi and the 1.3 fortune number, a random Long stored under SaveStore key "omikuji", never sent). Facts checked against the app code: no network
    # code at all; it saves the running match (seed and moves) and a "welcome seen" flag on the device.
    # 2026-12-30 (Shadow): 1.7's leaderboards, off until Connect. Source wording: hanafuda-gostop/store/store-copy-1.7.md. True for 1.6 too.
    hpp = f"""
<div class="wrap prose">
<p><a href="../">&larr; Hanafuda Sensei</a></p>
<h1>Hanafuda Sensei Privacy Policy</h1>
<p class="date">Effective December 30, 2026</p>
<p>Hanafuda Sensei is a hanafuda game (Koi-Koi, Sakura, Hachi-Hachi and Go-Stop) from okamotodesigns, for Android and iPhone.</p>
<h2>The short version</h2>
<p>Unless you choose to connect the online leaderboards, the app sends nothing to anyone. There are no ads, no tracking, and no okamotodesigns account. Every game works offline.</p>
<h2>Online leaderboards and achievements (version 1.7 and later)</h2>
<p>These are off until you tap Connect on the Leaderboards page. If you never do, nothing in this section applies to you.</p>
<p>If you connect, the app uses Google Play Games on Android, or Game Center on iPhone and iPad. That service gets:</p>
<ul>
<li>your player account with that service, so it knows whose scores they are</li>
<li>your best game, best hand and win streak scores, for games that count toward the leaderboards</li>
<li>the achievements you've earned, including ones from before you connected</li>
</ul>
<p>Other players may see your player name and scores, depending on your settings with that service. Google and Apple also collect some information about how their own software runs, and handle all of this under their own privacy policies: <a href="https://policies.google.com/privacy">Google</a> and <a href="https://www.apple.com/legal/privacy/data/en/game-center/">Apple's Game Center</a>.</p>
<p>okamotodesigns runs no server and gets no copy of your games. We can see the leaderboards, as other players can, and the summary numbers Google and Apple provide to developers.</p>
<h2>Turning it off</h2>
<p>Tap Turn off on the Leaderboards page, and the app stops sending anything new. That doesn't remove what was already sent. On Android, you can delete it from your Google Play Games profile. On iPhone and iPad, it stays in Game Center, and Apple handles requests about it.</p>
<h2>What stays on your device</h2>
<p>Your games in progress; your House Rules and other settings; your stats, including your record against each member of the family; your best scores and achievements; whether you've seen the welcome screen; a random number the app uses to pick your daily fortune; and, if you connect, a note of which player account you used and what's been sent. okamotodesigns never receives any of it.</p>
<p>If you back up your device with Google or Apple, that backup may include your games, stats and settings. Your leaderboard connection is left out, so a new device starts with it off. Uninstalling the app removes what's on the device.</p>
<h2>Links</h2>
<p>The About screen links to the card art's source and license, our card file page, and this policy. Tapping one opens your browser, which handles that visit under its own privacy policy.</p>
<h2>What the app stores may collect</h2>
<p>Google Play, the Apple App Store, and TestFlight handle downloads and may collect information under their own privacy policies. okamotodesigns may see the summary install, crash, and tester reports those stores provide to developers.</p>
<h2>Children</h2>
<p>okamotodesigns doesn't collect information from anyone, including children. The leaderboards are off unless someone connects them, and they need a Google Play Games or Game Center account, which has its own age rules.</p>
<h2>Changes</h2>
<p>If this policy changes, the new version will be posted here with a new effective date.</p>
<h2>Contact</h2>
<p>okamotodesigns: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
"""
    os.makedirs(os.path.join(ROOT, "hanafuda", "privacy"), exist_ok=True)
    open(os.path.join(ROOT, "hanafuda", "privacy", "index.html"), "w", encoding="utf-8").write(
        page("Hanafuda Sensei Privacy Policy | okamotodesigns", "Privacy policy for the Hanafuda Sensei app.", hpp, 2, path="hanafuda/privacy/"))

    # Hanafuda Sensei card files (2026-11-21, Shadow's go). The classic deck is the Wikimedia Commons
    # "traditional colors (black border)" set, CC BY-SA 4.0. Our versions (the PNGs the app ships, in
    # hanafuda/cards/png/, copied from the app's composeResources) are published here under the same
    # license so the app-store copy is never the only one (the CC 4.0 no-DRM clause). The zip is
    # rebuilt from those PNGs on every build. Update the PNGs whenever the app's card art changes.
    import zipfile
    CARD_NAMES = ["Crane", "Pine poetry ribbon", "Pine", "Pine", "Bush warbler", "Plum poetry ribbon", "Plum", "Plum",
                  "Cherry blossom curtain", "Cherry poetry ribbon", "Cherry", "Cherry", "Cuckoo", "Wisteria red ribbon", "Wisteria", "Wisteria",
                  "Eight-plank bridge", "Iris red ribbon", "Iris", "Iris", "Butterflies", "Peony blue ribbon", "Peony", "Peony",
                  "Boar", "Bush clover red ribbon", "Bush clover", "Bush clover", "Full moon", "Geese", "Pampas grass", "Pampas grass",
                  "Sake cup", "Chrysanthemum blue ribbon", "Chrysanthemum", "Chrysanthemum", "Deer", "Maple blue ribbon", "Maple", "Maple",
                  "Rain man", "Swallow", "Willow red ribbon", "Lightning", "Phoenix", "Paulownia", "Paulownia", "Paulownia"]
    COMMONS = "https://commons.wikimedia.org/wiki/Category:SVG_Hanafuda_with_traditional_colors_(black_border)"
    LICENSE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"
    credits = ("Hanafuda Sensei card files, from okamotodesigns (https://okamotodesigns.com/hanafuda/cards/)\n\n"
               "Card designs by Louie Mantia and すけじょ; card back by Spenĉjo; from Wikimedia Commons:\n" + COMMONS + "\n\n"
               "License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)\n" + LICENSE_URL + "\n\n"
               "Changes by okamotodesigns: rendered from the original SVG files to PNG at 358 x 587 pixels.\n"
               "These files are licensed CC BY-SA 4.0 as well. File card_NN.png is card NN in month order\n"
               "(January to December, four cards each); card_back.png is the back.\n")
    cards_dir = os.path.join(ROOT, "hanafuda", "cards")
    zpath = os.path.join(cards_dir, "hanafuda-sensei-classic-cards.zip")
    # Fixed timestamps, so the zip is byte-identical between builds and only changes with the cards.
    def zadd(z, name, data):
        info = zipfile.ZipInfo(name, date_time=(2026, 11, 21, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
    with zipfile.ZipFile(zpath, "w") as z:
        for fname in [f"card_{n:02d}.png" for n in range(48)] + ["card_back.png"]:
            zadd(z, fname, open(os.path.join(cards_dir, "png", fname), "rb").read())
        zadd(z, "CREDITS-AND-LICENSE.txt", credits.encode("utf-8"))
    zsize = os.path.getsize(zpath) / 1e6
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    tiles = "".join(
        f'<h3 style="margin:18px 0 6px">{months[m]}</h3><div style="display:flex;flex-wrap:wrap;gap:8px">'
        + "".join(f'<a href="png/card_{n:02d}.png"><img src="png/card_{n:02d}.png" alt="{CARD_NAMES[n]}" title="{CARD_NAMES[n]}" width="72" height="118" loading="lazy" style="border-radius:4px"></a>'
                  for n in range(m * 4, m * 4 + 4)) + '</div>'
        for m in range(12))
    hc = f"""
<div class="wrap prose">
<p><a href="../">&larr; Hanafuda Sensei</a></p>
<h1>Hanafuda Sensei card files</h1>
<p>These are the classic card images used in Hanafuda Sensei: all 48 cards and the card back. They're free to use, share and adapt under the same license as the original designs.</p>
<p><a class="btn" href="hanafuda-sensei-classic-cards.zip">Download all 49 files (zip, {zsize:.1f} MB)</a></p>
<h2>Credits and license</h2>
<p>Card designs by Louie Mantia and すけじょ, card back by Spenĉjo, from <a href="{COMMONS}">Wikimedia Commons</a>, licensed <a href="{LICENSE_URL}">CC BY-SA 4.0</a>.</p>
<p>Changes by okamotodesigns: rendered from the original SVG files to PNG at 358 x 587 pixels. These versions are licensed <a href="{LICENSE_URL}">CC BY-SA 4.0</a> too. If you use them, credit the artists above and share your changes under the same license.</p>
<h2>The cards</h2>
{tiles}
<h3 style="margin:18px 0 6px">Card back</h3>
<p><a href="png/card_back.png"><img src="png/card_back.png" alt="Card back" width="72" height="118" style="border-radius:4px;border:1px solid #c9a24a"></a></p>
</div>
"""
    open(os.path.join(cards_dir, "index.html"), "w", encoding="utf-8").write(
        page("Hanafuda Sensei card files | okamotodesigns", "The classic hanafuda card images used in Hanafuda Sensei, free under CC BY-SA 4.0.", hc, 2, path="hanafuda/cards/"))

    nf = '<div class="wrap prose"><h1>Nothing focused here</h1><p>That page isn\'t in the plot. <a href="/">Back to okamotodesigns</a>.</p></div>'
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(page("Not found | okamotodesigns", "Page not found.", nf, 0, path="404.html").replace('href="assets/', 'href="/assets/').replace('href=""', 'href="/"'))
    open(os.path.join(ROOT, "CNAME"), "w").write("okamotodesigns.com\n")
    print("built", len(ORDER), "projects")


if __name__ == "__main__":
    build()
