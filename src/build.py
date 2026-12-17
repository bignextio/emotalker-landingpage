#!/usr/bin/env python3
"""Builds the static EmoTalker site: shared header/footer + landing page + legal pages from the verbatim policy text."""
import html, re, sys, pathlib

SRC = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1])

def svg(body, vb="0 0 24 24", extra='fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'):
    return f'<svg viewBox="{vb}" {extra} aria-hidden="true">{body}</svg>'

IC = {
  "phone": svg('<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>'),
  "video": svg('<path d="M23 7l-7 5 7 5V7z"/><rect x="1" y="5" width="15" height="14" rx="3"/>'),
  "coin": svg('<circle cx="12" cy="12" r="9"/><path d="M14.8 9a2.6 2.6 0 0 0-2.3-1.2h-1.2a2.1 2.1 0 0 0 0 4.2h1.4a2.1 2.1 0 0 1 0 4.2h-1.3A2.6 2.6 0 0 1 9.2 15M12 6.5v1.3m0 8.4v1.3"/>'),
  "lang": svg('<path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'),
  "shield": svg('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>'),
  "mic": svg('<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10v1a7 7 0 0 1-14 0v-1M12 18v4M8 22h8"/>'),
  "flag": svg('<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1zM4 22v-7"/>'),
  "trash": svg('<path d="M3 6h18M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2m3 0v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M10 11v6M14 11v6"/>'),
  "lock": svg('<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'),
  "check": svg('<circle cx="12" cy="12" r="10"/><path d="M8 12l3 3 5-6"/>'),
  "wallet": svg('<path d="M20 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-4a2 2 0 0 0 0 4h4v3a1 1 0 0 1-1 1H5a2 2 0 0 1-2-2V5"/>'),
  "receipt": svg('<path d="M4 2v20l3-2 3 2 2-2 2 2 3-2 3 2V2l-3 2-3-2-2 2-2-2-3 2z"/><path d="M8 9h8M8 13h5"/>'),
  "heart": svg('<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21.2l8.8-8.8a5.5 5.5 0 0 0 0-7.8z"/>'),
  "user": svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
  "menu": svg('<path d="M3 6h18M3 12h18M3 18h18"/>'),
  "play": svg('<path d="M4.2 2.3l11 11.7-11 9.7c-.4-.2-.7-.7-.7-1.3V3.6c0-.6.3-1.1.7-1.3z" fill="#22B8A7"/><path d="M15.2 14 4.2 2.3l13.2 7.5z" fill="#FFB020"/><path d="M15.2 14l-11 9.7 13.2-7.5z" fill="#FF4D6D"/><path d="M17.4 9.8l3.4 1.9c1 .6 1 1.9 0 2.5l-3.4 2L15.2 14z" fill="#FFF3E8"/>', extra=''),
  "apple": svg('<path fill="#fff" d="M17.6 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2.1-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.7-1-2.7-4.1zM15 4.9c.7-.9 1.2-2 1.1-3.2-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.1 1.1.1 2.3-.6 3-1.5z"/>', extra=''),
}

EMAIL = "info@bignext.io"
PLAY_URL = "https://play.google.com/store/apps/details?id=io.bignext.emotalker"
# Backend (Talkbee-backend) origin, without a path. The page calls {API_BASE}/api/v1/account-deletion/...
API_BASE = "https://api.emotalker.com"
PHONE = "+91 74066 66369"

def asset_v(name):
    """Short content hash so browsers and CDNs fetch fresh CSS/JS after every change."""
    import hashlib
    return hashlib.sha1((OUT / "assets" / name).read_bytes()).hexdigest()[:10]

def head(title, desc, search, extra=""):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{search}">
<meta name="description" content="{desc}">
<meta name="theme-color" content="#1F0E2B">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="EmoTalker – Someone to Talk to, Anytime">
<link rel="icon" type="image/svg+xml" href="assets/img/emotalker-mark.svg">
<link rel="icon" type="image/png" sizes="192x192" href="assets/img/icon-192.png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Manrope:wght@400;500;600;700;800&family=Noto+Sans+Malayalam:wght@600&family=Noto+Sans+Tamil:wght@600&family=Noto+Sans+Telugu:wght@600&family=Noto+Sans+Kannada:wght@600&family=Noto+Sans+Devanagari:wght@600&family=Noto+Sans+Bengali:wght@600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css?v={asset_v('site.css')}">
{extra}</head>
<body>
'''

def nav(home, current=None):
    p = "" if home else "index.html"
    links = [("How it works", "#how"), ("Features", "#features"), ("Languages", "#languages"), ("Safety", "#safety"), ("About Us", "about"), ("FAQ", "#faq")]
    li = "".join(f'<li><a href="{h if not h.startswith("#") else p + h}"{' aria-current="page"' if h == current else ""}>{t}</a></li>' for t, h in links)
    return f'''<header class="nav">
  <div class="wrap">
    <a class="logo" href="{p or '#top'}" aria-label="EmoTalker home"><img src="assets/img/emotalker-logo-horizontal-dark.svg" alt="EmoTalker" width="204" height="35"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav-links" aria-label="Menu">{IC["menu"]}</button>
    <ul class="nav-links" id="nav-links">{li}</ul>
    <a class="btn btn-primary" href="{p}#download">Get the app</a>
  </div>
</header>
'''

def stores():
    return f'''<div class="stores">
  <a class="store" href="{PLAY_URL}" data-store="play" target="_blank" rel="noopener noreferrer" aria-label="Get it on Google Play">{IC["play"]}<span><small>GET IT ON</small><b>Google Play</b></span></a>
  <a class="store" href="#download" data-store="ios" aria-label="Download on the App Store (coming soon)">{IC["apple"]}<span><small>Download on the</small><b>App Store</b></span></a>
</div>'''

def footer(home):
    p = "" if home else "index.html"
    return f'''<footer class="foot">
  <div class="wrap foot-grid">
    <div>
      <img class="fl" src="assets/img/emotalker-logo-horizontal-dark.svg" alt="EmoTalker" width="210" height="36">
      <p><strong style="color:var(--cream)">Someone to talk to, anytime.</strong> Audio and video calls with friendly hosts who speak your language.</p>
      <p class="by">By <img src="assets/img/bignext-logo-light.png" alt="BigNext Technologies" width="98" height="26"></p>
    </div>
    <nav aria-label="Explore">
      <h4>Explore</h4>
      <ul>
        <li><a href="{p}#how">How it works</a></li>
        <li><a href="{p}#features">Features</a></li>
        <li><a href="{p}#wallet">Coins and wallet</a></li>
        <li><a href="{p}#safety">Safety and privacy</a></li>
        <li><a href="about">About Us</a></li>
        <li><a href="{p}#faq">FAQ</a></li>
      </ul>
    </nav>
    <nav aria-label="Legal">
      <h4>Legal</h4>
      <ul>
        <li><a href="privacy-policy.html">Privacy Policy</a></li>
        <li><a href="terms.html">Terms and Conditions</a></li>
        <li><a href="refund.html">Refund Policy</a></li>
        <li><a href="community-guidelines.html">Community Guidelines</a></li>
        <li><a href="child-safety.html">Child Safety Standards</a></li>
        <li><a href="delete-account.html">Delete your account</a></li>
      </ul>
    </nav>
    <div>
      <h4>Contact</h4>
      <ul class="ct">
        <li>Email<br><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>Phone<br><a href="tel:+917406666369">{PHONE}</a></li>
      </ul>
      <address style="margin-top:14px">BigNext Technologies,<br>Krishna Amma Raju Layout Doraisani-Palya,<br>5, Rose Garden Rd, Krishnaraju Layout,<br>JP Nagar 7th Phase, J. P. Nagar,<br>Bengaluru, Karnataka 560076.</address>
    </div>
  </div>
  <div class="foot-bot">
    <span>© 2026 EmoTalker. All rights reserved.</span>
    <span>❤ Made with Love in Bengaluru, India 🇮🇳✨</span>
  </div>
</footer>
<script src="assets/site.js?v={asset_v('site.js')}"></script>
</body>
</html>
'''

# ---------- landing page ----------
HOSTS = [
  ("Anjali", "Malayalam · English", "A", "linear-gradient(135deg,#FFB020,#FF4D6D)", "live", True),
  ("Kavya", "Tamil · Telugu", "K", "linear-gradient(135deg,#9B7BFF,#E23C8E)", "live", True),
  ("Meera", "Kannada · Hindi", "M", "linear-gradient(135deg,#22B8A7,#9B7BFF)", "busy", False),
]

def host_card(n, langs, ini, bg, state, online):
    tag = '<span class="tg live">Online</span>' if online else '<span class="tg busy">In a call</span>'
    acts = (f'<span class="cb a">{IC["phone"]}Audio</span><span class="cb v">{IC["video"]}Video</span>' if online
            else f'<span class="cb off">{IC["phone"]}Audio</span><span class="cb off">{IC["video"]}Video</span>')
    return f'''<div class="hc"><div class="hr"><div class="av{'' if online else ' busy'}" style="background:{bg}">{ini}<b></b></div>
<div><div class="nm">{n}</div><div class="meta">{langs}</div><div class="tags">{tag}<span class="tg">Verified</span></div></div></div>
<div class="acts">{acts}</div></div>'''

LANGS = [("മലയാളം","Malayalam","Noto Sans Malayalam"),("தமிழ்","Tamil","Noto Sans Tamil"),("తెలుగు","Telugu","Noto Sans Telugu"),
         ("ಕನ್ನಡ","Kannada","Noto Sans Kannada"),("हिन्दी","Hindi","Noto Sans Devanagari"),("বাংলা","Bengali","Noto Sans Bengali"),
         ("मराठी","Marathi","Noto Sans Devanagari"),("English","English","Baloo 2")]

FAQ = [
  ("What is EmoTalker?",
   "EmoTalker is an app for real-time audio and video calls with hosts who speak Indian languages. You top up your wallet with coins and use them for calls. EmoTalker is by BigNext Technologies, Bengaluru."),
  ("How are calls charged?",
   "Calls are paid with coins from your EmoTalker wallet. The coin charges and usage rates for audio and video calls are shown in the app, and coin deductions depend on the service you use. Your wallet keeps a full history of credits and deductions."),
  ("How do I buy coins?",
   "Pick a coin package in the app and pay with a supported payment method through our payment gateway partner. Package prices are shown before you pay, and coins are credited to your wallet once the payment is confirmed."),
  ("Can I get a refund?",
   'If money left your account but coins were not credited, if you were charged twice, or if a payment was processed incorrectly or without your permission, email us and we will look into it. Coins that are already credited or used are generally non-refundable. We aim to review refund requests within 5–7 business days. Read the full <a href="refund.html">Refund Policy</a>.'),
  ("Are my calls recorded?",
   'No. Audio and video streams are processed only to connect the call, and we do not intentionally record private conversations. Call details such as duration and timestamps are kept for billing, safety and dispute resolution. Users must never record or share another person\'s conversation without consent. See our <a href="privacy-policy.html">Privacy Policy</a>.'),
  ("How do I delete my account or get a copy of my data?",
   f'Email <a href="mailto:{EMAIL}">{EMAIL}</a> from your registered email address, or include your account details, and tell us what you need. Some financial and security records may be kept for legally required periods.'),
  ("How do I report someone or raise a complaint?",
   f'Use the reporting options in the app, or write to us at <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also call us on {PHONE}.'),
]

def index():
    hosts = "".join(host_card(*h) for h in HOSTS)
    langs = "".join(f'<div class="lang"><b lang="{"en" if n=="English" else ""}" style="font-family:\'{f}\',\'Baloo 2\',sans-serif">{s}</b><span>{n}</span></div>' for s, n, f in LANGS)
    faq = "".join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><div class="ans"><p>{a}</p></div></details>' for i, (q, a) in enumerate(FAQ))
    body = f'''<main id="main">
<section class="band hero" id="top">
  <div class="wrap">
    <div>
      <span class="pill"><span class="dot"></span>Hosts online now, in your language</span>
      <h1>Someone to talk to, <span class="grad-text any">anytime.</span></h1>
      <p class="when"><span>Someone's here</span><span class="rot" aria-hidden="true"><span>at 2 AM.</span><span>on your lunch break.</span><span>after a long day.</span><span>on a quiet Sunday.</span></span><span class="sr">at 2 AM, on your lunch break, after a long day, on a quiet Sunday.</span></p>
      <p class="lede">EmoTalker connects you to friendly hosts over audio and video calls, in Malayalam, Tamil, Telugu, Hindi and more. Add coins, pick someone who is online, and start talking.</p>
      {stores()}
      <p class="soon">Out now on Google Play. The iOS app is launching soon.</p>
      <ul class="hero-points">
        <li>{IC["check"]}Pay only with coins you add</li>
        <li>{IC["check"]}Calls are never recorded</li>
        <li>{IC["check"]}Support from Bengaluru</li>
      </ul>
    </div>
    <div class="stage" aria-label="Preview of the EmoTalker app home screen">
      <div class="orbit" aria-hidden="true"><span class="sun"></span><span class="moon"></span><i></i><i></i><i></i></div>
      <div class="halo"></div>
      <div class="phone"><div class="screen">
        <div class="sb"><span>9:41</span><i></i><span>5G</span></div>
        <div class="app-top"><img src="assets/img/emotalker-logo-horizontal-dark.svg" alt="" width="128" height="22"><span class="coins"><span class="coin"></span>250<span class="plus">+</span></span></div>
        <div class="app-h">Who do you want<br>to talk to today?</div>
        <div class="chips"><span class="chip on">All</span><span class="chip">Malayalam</span><span class="chip">Tamil</span><span class="chip">Hindi</span></div>
        <div class="sh">Available now<small><span class="dot"></span>Online</small></div>
        {hosts}
      </div></div>
      <div class="float f1"><span class="ic i-lag">{IC["lang"]}</span><span>മലയാളം<small>Your language</small></span></div>
      <div class="float f2"><span class="ic i-gold">{IC["coin"]}</span><span>Coins<small>Pay per minute</small></span></div>
      <div class="float f3 livecall"><span class="lav">A<b></b></span><span>Talking to Anjali<small><span class="wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span><span class="timer">04:12</span></small></span></div>
      <p class="mock-note">App preview. Names are illustrative.</p>
    </div>
  </div>
</section>

<section class="band features" id="features">
  <div class="wrap">
    <div class="sec-head">
      <h2>A warm voice, whenever you need one</h2>
      <p class="lede">Everything in EmoTalker is built around one thing: a real conversation with someone who understands you.</p>
    </div>
    <div class="grid4">
      <article class="card"><div class="ico i-lag">{IC["phone"]}</div><h3>Audio calls</h3><p>Just talk. Clear, real-time voice calls when you want to be heard without being seen.</p></article>
      <article class="card"><div class="ico i-rose">{IC["video"]}</div><h3>Video calls</h3><p>See a friendly face. Switch to video for a conversation that feels like sitting together.</p></article>
      <article class="card"><div class="ico i-gold">{IC["coin"]}</div><h3>Simple coins</h3><p>Top up your wallet with a coin package and pay for calls by the minute. No subscriptions.</p></article>
      <article class="card"><div class="ico i-lilac">{IC["lang"]}</div><h3>Your language</h3><p>Find hosts who speak Malayalam, Tamil, Telugu, Kannada, Hindi and other Indian languages.</p></article>
    </div>
  </div>
</section>

<section class="band" id="how">
  <div class="wrap">
    <div class="sec-head">
      <h2>Start talking in three steps</h2>
      <p class="lede">From download to your first call in a couple of minutes.</p>
    </div>
    <ol class="steps">
      <li class="step"><span class="n">1</span><h3>Create your account</h3><p>Download EmoTalker, sign up and set up your profile and language preferences.</p></li>
      <li class="step"><span class="n">2</span><h3>Add coins to your wallet</h3><p>Choose a coin package. Prices are shown before you pay, and coins land in your wallet once payment is confirmed.</p></li>
      <li class="step"><span class="n">3</span><h3>Call a host who's online</h3><p>Browse hosts who are available right now, check their languages, and tap audio or video to connect.</p></li>
    </ol>
  </div>
</section>

<section class="band langs" id="languages">
  <div class="wrap">
    <div class="sec-head">
      <h2>Talk in the language you dream in</h2>
      <p class="lede">Some feelings only make sense in your mother tongue. Filter hosts by language and find someone who speaks yours.</p>
    </div>
    <div class="lang-grid">{langs}</div>
    <p class="fine">Languages on offer depend on which hosts are online.</p>
  </div>
</section>

<section class="band" id="wallet">
  <div class="wrap split">
    <div>
      <h2>Coins that keep things clear</h2>
      <p class="lede" style="margin-top:14px">Your wallet shows every coin in and every coin out, so you always know where you stand.</p>
      <ul class="ticks">
        <li>{IC["coin"]}<span><b>See the price first.</b> Coin packages and call rates are shown in the app before you buy or call.</span></li>
        <li>{IC["receipt"]}<span><b>Full history.</b> Every purchase, call deduction and adjustment is listed with its reference.</span></li>
        <li>{IC["lock"]}<span><b>Secure payments.</b> Payments run through trusted payment gateway partners. We don't store your full card details.</span></li>
        <li>{IC["wallet"]}<span><b>Fair refunds.</b> Failed, duplicate or unauthorised payments are investigated. See the <a href="refund.html" style="color:#FFD27A">Refund Policy</a>.</span></li>
      </ul>
    </div>
    <div class="wallet" aria-label="Example wallet screen">
      <div class="bal"><small>Wallet balance</small><div class="big"><span class="coin"></span>250 coins</div></div>
      <ul class="tx">
        <li><span class="ti i-gold">{IC["coin"]}</span><div><b>Coin package added</b><span>Today, 8:12 PM</span></div><em class="plus-amt">+300</em></li>
        <li><span class="ti i-rose">{IC["video"]}</span><div><b>Video call with Kavya</b><span>Today, 8:40 PM</span></div><em class="minus-amt">−30</em></li>
        <li><span class="ti i-lag">{IC["phone"]}</span><div><b>Audio call with Anjali</b><span>Today, 9:05 PM</span></div><em class="minus-amt">−20</em></li>
      </ul>
      <p class="fine" style="margin-top:10px">Example only. Real packages and rates are shown in the app.</p>
    </div>
  </div>
</section>

<section class="band safety" id="safety">
  <div class="wrap">
    <div class="sec-head">
      <h2>Private, respectful, safe</h2>
      <p class="lede">Good conversations need trust. These are the promises behind every call.</p>
    </div>
    <div class="grid3">
      <article class="card"><div class="ico i-lag">{IC["mic"]}</div><h3>No call recording</h3><p>Audio and video are processed only to connect your call. We do not intentionally record or publish private calls.</p></article>
      <article class="card"><div class="ico i-lilac">{IC["shield"]}</div><h3>You control permissions</h3><p>Camera and microphone access is asked for only when a call needs it, and you can change it any time in your device settings.</p></article>
      <article class="card"><div class="ico i-rose">{IC["heart"]}</div><h3>Respect comes first</h3><p>Harassment, abuse, impersonation and recording others without consent are not allowed and can lead to account suspension.</p></article>
      <article class="card"><div class="ico i-gold">{IC["flag"]}</div><h3>Report and grievance</h3><p>Report a user from the app or email our support team. Every report is reviewed.</p></article>
      <article class="card"><div class="ico i-lag">{IC["lock"]}</div><h3>We never sell your data</h3><p>Your personal information is not sold or rented to anyone. It is shared only with the providers that run the service.</p></article>
      <article class="card"><div class="ico i-lilac">{IC["trash"]}</div><h3>Your data, your choice</h3><p>Ask for a copy of your data, correct it, or delete your account by emailing our support team.</p></article>
    </div>
  </div>
</section>

<section class="band" id="faq">
  <div class="wrap">
    <div class="sec-head" style="margin-inline:auto;text-align:center">
      <h2>Questions, answered</h2>
    </div>
    <div class="faq">{faq}</div>
  </div>
</section>

<section class="band" id="download" style="padding-top:0">
  <div class="wrap">
    <div class="cta">
      <div style="position:relative;z-index:1">
        <h2>Someone's ready to listen.</h2>
        <p>Get EmoTalker on your phone and start your first conversation today.</p>
      </div>
      <div style="position:relative;z-index:1">{stores()}<p class="soon">Out now on Google Play. Coming soon to the App Store.</p></div>
    </div>
  </div>
</section>
</main>
'''
    return (head("EmoTalker – Someone to Talk to, Anytime",
                 "Audio and video calls with friendly hosts in Malayalam, Tamil, Telugu, Hindi and more. Add coins, pick a host who's online, and start talking.",
                 "Marketing website for EmoTalker, an Indian audio and video calling app where people pay with coins to talk with hosts in their own language. Dark plum design with a rose and marigold heart gradient, a phone mockup of available hosts, features, steps, languages, wallet, safety and FAQ, plus links to privacy, terms and refund policies.")
            + nav(True) + body + footer(True))

# ---------- about page ----------
SITE = "https://emotalker.com"
LINKEDIN = svg('<path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>', extra='')

# Founders and leadership, as Sarath gave them (2026-12-17). Order matters: founders first, then technology leadership.
# (name, role, schema jobTitle, LinkedIn or None, initials, avatar gradient, short description)
LEADERS = [
  ("Muhammed Hashim TS", "Co-Founder", "Co-Founder", "https://www.linkedin.com/in/hashim-wapwin/", "MH",
   "linear-gradient(135deg,#FFB020,#FF4D6D)",
   "Co-founded EmoTalker in Bengaluru to give everyone a warm, judgment-free voice to talk to in their own mother tongue."),
  ("Fathima Eramthuruthy Sulaiman Kutty", "Co-Founder", "Co-Founder", None, "FK",
   "linear-gradient(135deg,#E23C8E,#9B7BFF)",
   "Co-founded EmoTalker with the belief that nobody should feel alone, and that a real conversation can change someone's day."),
  ("Abison John", "Chief Technology Officer (CTO)", "Chief Technology Officer (CTO)", "https://www.linkedin.com/in/abisonjohn/", "AJ",
   "linear-gradient(135deg,#9B7BFF,#FF4D6D)",
   "Leads technology at EmoTalker, engineering the app, the coin wallet and the systems that keep every call safe and unrecorded."),
  ("Sarath Chandran", "VP of Engineering", "VP of Engineering", "https://www.linkedin.com/in/sarath-chandran-india/", "SC",
   "linear-gradient(135deg,#22B8A7,#9B7BFF)",
   "Leads engineering at EmoTalker, building the real-time audio and video calling platform and keeping it private and reliable."),
]
LANG_NAMES = ["Malayalam", "Tamil", "Telugu", "Kannada", "Hindi", "Bengali", "Marathi", "English"]

def about_jsonld():
    import json
    org_id, app_id, parent_id = f"{SITE}/#organization", f"{SITE}/#app", "https://bignext.io/#organization"
    def person(n, job, li):
        d = {"@type": "Person", "name": n, "jobTitle": job, "worksFor": {"@id": org_id}}
        if li: d["sameAs"] = [li]
        return d
    address = {"@type": "PostalAddress",
               "streetAddress": "Krishna Amma Raju Layout Doraisani-Palya, 5, Rose Garden Rd, Krishnaraju Layout, JP Nagar 7th Phase",
               "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "postalCode": "560076", "addressCountry": "IN"}
    graph = [
      {"@type": "Organization", "@id": org_id, "name": "EmoTalker", "url": f"{SITE}/",
       "logo": f"{SITE}/assets/img/icon-192.png", "slogan": "Someone to talk to, anytime.",
       "description": "EmoTalker connects people to friendly, verified hosts over real-time audio and video calls in their mother tongue, with zero call recording and complete privacy.",
       "foundingLocation": {"@type": "Place", "name": "Bengaluru, Karnataka, India"},
       "founder": [person(n, job, li) for n, r, job, li, *_ in LEADERS if job == "Co-Founder"],
       "employee": [person(n, job, li) for n, r, job, li, *_ in LEADERS if job != "Co-Founder"],
       "parentOrganization": {"@id": parent_id},
       "address": address, "email": EMAIL, "telephone": "+91-74066-66369",
       "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": EMAIL,
                        "telephone": "+91-74066-66369", "areaServed": "IN", "availableLanguage": LANG_NAMES}},
      {"@type": "Organization", "@id": parent_id, "name": "BigNext Technologies", "url": "https://bignext.io/",
       "address": address, "email": EMAIL, "subOrganization": {"@id": org_id}},
      {"@type": "SoftwareApplication", "@id": app_id, "name": "EmoTalker", "url": f"{SITE}/",
       "applicationCategory": "CommunicationApplication", "operatingSystem": "Android, iOS",
       "installUrl": PLAY_URL, "downloadUrl": PLAY_URL, "sameAs": [PLAY_URL],
       "description": "Real-time audio and video calls with friendly, verified hosts in Malayalam, Tamil, Telugu, Kannada, Hindi, Bengali, Marathi and English. Pay with coins, no subscriptions, calls are never recorded.",
       "inLanguage": ["ml", "ta", "te", "kn", "hi", "bn", "mr", "en"],
       "publisher": {"@id": org_id}, "author": {"@id": org_id},
       "creator": [{"@id": org_id}]},
      {"@type": "AboutPage", "@id": f"{SITE}/about#webpage", "url": f"{SITE}/about",
       "name": "About EmoTalker: Founders and Leadership",
       "description": "EmoTalker was founded in Bengaluru by Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty. Its technology is led by CTO Abison John and VP of Engineering Sarath Chandran.",
       "inLanguage": "en-IN", "isPartOf": {"@type": "WebSite", "@id": f"{SITE}/#website", "name": "EmoTalker", "url": f"{SITE}/", "publisher": {"@id": org_id}},
       "about": {"@id": org_id}, "mainEntity": {"@id": org_id},
       "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
         {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
         {"@type": "ListItem", "position": 2, "name": "About Us", "item": f"{SITE}/about"}]}},
    ]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{data}\n</script>\n'

def leader_card(n, role, job, li, ini, bg, desc):
    # Avatar: initials on a brand gradient. To use a real headshot, put the photo in assets/img/team/
    # and replace the <div class="lead-av"> with <img class="lead-av" src="assets/img/team/..." alt="{n}">.
    link = (f'<a class="lead-li" href="{li}" target="_blank" rel="noopener noreferrer" aria-label="{n} on LinkedIn">{LINKEDIN}LinkedIn</a>'
            if li else "")
    return f'''<article class="card lead" itemscope itemtype="https://schema.org/Person">
  <div class="lead-av" style="background:{bg}" aria-hidden="true">{ini}</div>
  <div class="lead-body">
    <h3 itemprop="name">{n}</h3>
    <p class="lead-role" itemprop="jobTitle">{role}, EmoTalker</p>
    <p>{desc}</p>
    {link}
  </div>
</article>'''

def about():
    founders = "".join(leader_card(*l) for l in LEADERS if l[1] == "Co-Founder")
    ctos = "".join(leader_card(*l) for l in LEADERS if l[1] != "Co-Founder")
    langs = ", ".join(LANG_NAMES[:-1]) + " and " + LANG_NAMES[-1]
    body = f'''<main id="main">

<!-- ===== Hero ===== -->
<section class="legal-hero about-hero">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / About Us</p>
    <span class="pill"><span class="dot"></span>Made with love in Bengaluru</span>
    <h1>Everyone deserves someone who listens, <span class="grad-text">in the language they dream in.</span></h1>
    <p class="lede">EmoTalker was founded in Bengaluru by <strong>Muhammed Hashim TS</strong> and <strong>Fathima Eramthuruthy Sulaiman Kutty</strong>. Together with CTO <strong>Abison John</strong> and VP of Engineering <strong>Sarath Chandran</strong>, they built a safe, private place for real human conversations.</p>
  </div>
</section>

<!-- ===== Our story & mission ===== -->
<section class="band" id="story">
  <div class="wrap split about-story">
    <div>
      <h2>Our story</h2>
      <p class="lede">Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty founded EmoTalker in Bengaluru with a simple belief: everyone deserves a warm, judgment-free voice to talk to, especially in their own mother tongue.</p>
      <p>Modern life often leaves people feeling isolated, even while they are constantly connected online. Sometimes you just want to talk. At 2 AM when you can't sleep, after a long day at work, or on a quiet Sunday far from home. And some feelings only make sense in the language you grew up with.</p>
      <p>So they teamed up with CTO Abison John and VP of Engineering Sarath Chandran to build EmoTalker: a safe, private space for real human conversations, without subscriptions, algorithms or call recordings.</p>
    </div>
    <div class="card mission">
      <div class="ico i-rose">{IC["heart"]}</div>
      <h3>Our mission</h3>
      <p>To connect people to friendly, verified hosts over real-time audio and video calls in their mother tongue ({langs}), with zero call recording and complete privacy.</p>
      <ul class="ticks">
        <li>{IC["mic"]}<span><b>Calls are never recorded.</b> Audio and video are processed only to connect your call.</span></li>
        <li>{IC["user"]}<span><b>Real people.</b> Friendly, verified hosts, not bots or feeds.</span></li>
        <li>{IC["coin"]}<span><b>No subscriptions.</b> Add coins and pay only for the calls you make.</span></li>
      </ul>
    </div>
  </div>
</section>

<!-- ===== Founders & leadership ===== -->
<section class="band safety" id="leadership">
  <div class="wrap">
    <div class="sec-head">
      <h2>Founders &amp; Leadership</h2>
      <p class="lede">EmoTalker is founded by Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty, and its technology is led by Chief Technology Officer Abison John and VP of Engineering Sarath Chandran.</p>
    </div>
    <h3 class="tier">Founders</h3>
    <div class="leaders">{founders}</div>
    <h3 class="tier">Technology leadership</h3>
    <div class="leaders">{ctos}</div>
  </div>
</section>

<!-- ===== Values / trust pillars ===== -->
<section class="band" id="values">
  <div class="wrap">
    <div class="sec-head">
      <h2>What we stand for</h2>
      <p class="lede">Three promises guide every decision we make about EmoTalker.</p>
    </div>
    <div class="grid3">
      <article class="card"><div class="ico i-lag">{IC["shield"]}</div><h3>Safety first</h3><p>Calls are never recorded, hosts are verified, and harassment or abuse is not allowed. Every report from the app or by email is reviewed.</p></article>
      <article class="card"><div class="ico i-lilac">{IC["lang"]}</div><h3>Native language support</h3><p>Talk in Malayalam, Tamil, Telugu, Kannada, Hindi, Bengali, Marathi or English. Filter hosts by language and find someone who speaks yours.</p></article>
      <article class="card"><div class="ico i-gold">{IC["coin"]}</div><h3>Transparent coin pricing</h3><p>Coin packages and call rates are shown before you pay or call. No subscriptions, and your wallet lists every coin in and out.</p></article>
    </div>
  </div>
</section>

<!-- ===== Company details ===== -->
<section class="band" id="company" style="padding-top:0">
  <div class="wrap">
    <div class="card company">
      <div>
        <h2>The company behind EmoTalker</h2>
        <p>EmoTalker is a product of <strong>BigNext Technologies</strong>, Bengaluru, India. It was founded by Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty, with Abison John as Chief Technology Officer and Sarath Chandran as VP of Engineering.</p>
      </div>
      <dl>
        <div><dt>Product</dt><dd>EmoTalker</dd></div>
        <div><dt>Parent company</dt><dd>BigNext Technologies</dd></div>
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt>Phone</dt><dd><a href="tel:+917406666369">{PHONE}</a></dd></div>
        <div class="wide"><dt>Address</dt><dd><address>BigNext Technologies, Krishna Amma Raju Layout Doraisani-Palya, 5, Rose Garden Rd, Krishnaraju Layout, JP Nagar 7th Phase, Bengaluru, Karnataka 560076.</address></dd></div>
      </dl>
    </div>
  </div>
</section>

<!-- ===== Download CTA ===== -->
<section class="band" id="download" style="padding-top:0">
  <div class="wrap">
    <div class="cta">
      <div style="position:relative;z-index:1">
        <h2>Someone's ready to listen.</h2>
        <p>Get EmoTalker on your phone and start your first conversation today.</p>
      </div>
      <div style="position:relative;z-index:1">{stores()}<p class="soon">Out now on Google Play. Coming soon to the App Store.</p></div>
    </div>
  </div>
</section>
</main>
'''
    title = "About EmoTalker | Founders & Leadership"
    desc = ("EmoTalker was founded in Bengaluru by Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty, "
            "with Abison John as CTO and Sarath Chandran as VP of Engineering. A product of BigNext Technologies.")
    extra = (f'<link rel="canonical" href="{SITE}/about">\n<meta property="og:url" content="{SITE}/about">\n'
             + about_jsonld())
    return (head(title, desc,
                 "About Us page for EmoTalker: the founding story, mission, the founders Muhammed Hashim TS and Fathima Eramthuruthy Sulaiman Kutty CTO Abison John and VP of Engineering Sarath Chandran in a card grid, values, and company details for BigNext Technologies in Bengaluru.",
                 extra)
            + nav(False, "about") + body + footer(False))

def sitemap():
    pages = ["", "about", "privacy-policy.html", "terms.html", "refund.html",
             "community-guidelines.html", "child-safety.html", "delete-account.html"]
    urls = "".join(f"  <url><loc>{SITE}/{u}</loc></url>\n" for u in pages)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")

# ---------- legal pages ----------
def esc(s): return html.escape(s, quote=False)

def linkify(s):
    s = esc(s)
    def url(m):
        u = m.group(0); trail = ""
        if u.endswith("."): u, trail = u[:-1], "."
        path = u.replace("https://emotalker.com", "").lstrip("/") or "index.html"
        return f'<a href="{path}">{u}</a>{trail}'
    s = re.sub(r"https://emotalker\.com[^\s)]*", url, s)
    s = s.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    s = s.replace(PHONE, f'<a href="tel:+917406666369">{PHONE}</a>')
    return s

def delete_form():
    """Two-step email + one-time-code form; assets/delete-account.js talks to the backend."""
    return f'''<div class="del" id="delete-form" data-api="{API_BASE}">
  <form class="del-step" data-step="email" novalidate>
    <label for="del-email">The Google (Gmail) address you sign in with</label>
    <input id="del-email" name="email" type="email" autocomplete="email" inputmode="email" required maxlength="254" placeholder="you@gmail.com">
    <button class="btn btn-primary" type="submit">Send code</button>
  </form>
  <form class="del-step" data-step="otp" hidden novalidate>
    <p class="del-note">If an EmoTalker account uses <b data-email></b>, we've sent a 6-digit code to it. The code expires in 10 minutes. Check your spam folder too.</p>
    <label for="del-otp">6-digit code</label>
    <input id="del-otp" name="otp" type="text" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{{6}}" maxlength="6" required placeholder="000000">
    <label class="del-check"><input type="checkbox" name="ack" required> I understand my account will be deleted after 30 days unless I sign in again, and unused coins can't be refunded.</label>
    <button class="btn btn-danger" type="submit">Delete my account</button>
    <p class="del-links"><button type="button" class="link" data-resend>Resend code</button> · <button type="button" class="link" data-restart>Use a different email</button></p>
  </form>
  <div class="del-step del-done" data-step="done" hidden tabindex="-1">
    <h3>Your account has been closed</h3>
    <p>You've been signed out everywhere and your profile is hidden. Your account will be deleted on <b data-when>in 30 days</b>. Changed your mind? Sign in to the EmoTalker app with the same Google account before then. We've sent you a confirmation email.</p>
  </div>
  <div class="del-step del-fallback" data-step="fallback" hidden tabindex="-1">
    <h3>Email us to delete your account</h3>
    <p>Our online deletion form isn't available right now. Send us an email from the Google (Gmail) address you use to sign in to EmoTalker, and we'll delete your account within 30 days.</p>
    <a class="btn btn-primary" data-mailto href="mailto:{EMAIL}?subject=Delete%20my%20EmoTalker%20account">Email {EMAIL}</a>
    <p class="del-links">Subject: "Delete my EmoTalker account". Sending it from that Gmail address is how we know the request is yours.</p>
  </div>
  <p class="del-msg" role="status" aria-live="polite"></p>
</div>
<noscript><p>Or email <a href="mailto:{EMAIL}?subject=Delete%20my%20EmoTalker%20account">{EMAIL}</a> from the Google (Gmail) address you sign in with, with the subject "Delete my EmoTalker account".</p></noscript>
<script src="assets/delete-account.js?v={asset_v('delete-account.js')}" defer></script>'''

KV = re.compile(r"^(Company|Brand|Grievance Officer|Email|Refund Support Email|Website|Phone|Business Address):")
def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def legal(txt, fname, page_title, short, desc, search):
    lines = [l.rstrip() for l in (SRC / txt).read_text(encoding="utf-8").splitlines() if l.strip()]
    h1 = lines[0]; eff = lines[1]; upd = lines[2]
    body = lines[3:]
    sections, cur, expect = [], None, 1
    for l in body:
        m = re.match(r"^(\d+)\. (.+)$", l)
        if m and int(m.group(1)) == expect:
            cur = {"n": expect, "title": m.group(2), "lines": []}
            sections.append(cur); expect += 1
        elif cur is not None:
            cur["lines"].append(l)
    out, toc = [], []
    copy = ""
    for s in sections:
        sid = f"s{s['n']}-{slug(s['title'])}"
        toc.append(f'<li><a href="#{sid}">{s["n"]}. {esc(s["title"])}</a></li>')
        parts, i, L = [], 0, s["lines"]
        while i < len(L):
            l = L[i]
            if l == "[[DELETE_FORM]]":
                parts.append(delete_form()); i += 1; continue
            if l.startswith("©"):
                copy = l; i += 1; continue
            if re.match(r"^\d+\.\d+ ", l):
                parts.append(f"<h3>{esc(l)}</h3>"); i += 1; continue
            if l.startswith("* "):
                items = []
                while i < len(L) and L[i].startswith("* "):
                    items.append(f"<li>{linkify(L[i][2:])}</li>"); i += 1
                parts.append("<ul>" + "".join(items) + "</ul>"); continue
            if re.match(r"^\d+\. ", l):
                items = []
                while i < len(L) and re.match(r"^\d+\. ", L[i]):
                    items.append(f"<li>{linkify(re.sub(r'^\d+\. ', '', L[i]))}</li>"); i += 1
                parts.append("<ol>" + "".join(items) + "</ol>"); continue
            if KV.match(l):
                rows, addr = [], []
                while i < len(L) and KV.match(L[i]):
                    if L[i].startswith("Business Address:"):
                        i += 1
                        while i < len(L):
                            addr.append(esc(L[i])); i += 1
                            if addr[-1].endswith("560076."): break
                        continue
                    k, v = L[i].split(":", 1)
                    rows.append(f"<p><strong>{esc(k)}:</strong> {linkify(v.strip())}</p>"); i += 1
                a = f'<p><strong>Business Address:</strong></p><address>{"<br>".join(addr)}</address>' if addr else ""
                parts.append(f'<div class="box">{"".join(rows)}{a}</div>'); continue
            parts.append(f"<p>{linkify(l)}</p>"); i += 1
        out.append(f'<section id="{sid}"><h2>{s["n"]}. {esc(s["title"])}</h2>{"".join(parts)}</section>')
    tabs = "".join(f'<a href="{f}"{" aria-current=\"page\"" if f==fname else ""}>{t}</a>'
                   for f, t in [("privacy-policy.html", "Privacy Policy"), ("terms.html", "Terms and Conditions"), ("refund.html", "Refund Policy")])
    tocl = "".join(toc)
    page = f'''<main id="main">
<div class="legal-hero"><div class="wrap">
  <p class="crumb"><a href="index.html">Home</a> / {short}</p>
  <h1 style="font-size:clamp(36px,5vw,58px)">{esc(h1)}</h1>
  <div class="dates"><span>{esc(eff)}</span><span>{esc(upd)}</span></div>
  <nav class="legal-tabs" aria-label="Policies">{tabs}</nav>
</div></div>
<div class="legal-wrap">
  <aside class="toc" aria-label="On this page"><b>On this page</b><ol>{tocl}</ol></aside>
  <article class="doc">
    <details class="mobile-toc"><summary>On this page</summary><ol>{tocl}</ol></details>
    {"".join(out)}
    <p class="copy">{esc(copy)}</p>
  </article>
</div>
</main>
'''
    (OUT / fname).write_text(head(f"{page_title} | EmoTalker", desc, search) + nav(False) + page + footer(False), encoding="utf-8")
    return sum(len(s["lines"]) for s in sections) + len(sections) + 3

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "index.html").write_text(index(), encoding="utf-8")
(OUT / "about.html").write_text(about(), encoding="utf-8")
sitemap()
n1 = legal("privacy.txt", "privacy-policy.html", "Privacy Policy", "Privacy Policy",
      "How EmoTalker collects, uses, stores and protects your personal information.",
      "The EmoTalker privacy policy, explaining what personal, call, payment and device information the calling app collects and how it is used, shared, kept and protected. A long legal document with a contents list, set on a dark plum page.")
n2 = legal("terms.txt", "terms.html", "Terms and Conditions", "Terms and Conditions",
      "The terms that govern your use of the EmoTalker website and mobile apps, including coins, wallet, conduct and accounts.",
      "The EmoTalker terms and conditions covering eligibility, use of the audio and video calling service, prohibited activities, coins and wallet, account suspension, liability and governing law. A long legal document with a contents list.")
n3 = legal("refund.txt", "refund.html", "Refund Policy", "Refund Policy",
      "When and how you can request a refund for EmoTalker coin packages and other payments.",
      "The EmoTalker refund policy for coin packages and payments: which cases qualify for a refund, what is non-refundable, how to request one and how long it takes. A legal document with a contents list.")
n4 = legal("community-guidelines.txt", "community-guidelines.html", "Community Guidelines", "Community Guidelines",
      "The rules for respectful, safe conversations on EmoTalker, and how to report or block someone.",
      "EmoTalker community guidelines for users and hosts: adults only, respect, no sexual content or dating, keep contact details and payments inside the app, privacy, safety, report and block. A policy page with a contents list.")
n5 = legal("child-safety.txt", "child-safety.html", "Child Safety Standards", "Child Safety Standards",
      "EmoTalker's standards against child sexual abuse and exploitation, and how to report a concern.",
      "EmoTalker child safety standards: adults-only app, zero tolerance for child sexual abuse and exploitation, how to report in the app or by email, how reports are handled and the child safety contact. A policy page.")
n6 = legal("delete-account.txt", "delete-account.html", "Delete Your Account", "Delete your account",
      "How to delete your EmoTalker account and data, in the app or by email, and what we keep.",
      "How to delete an EmoTalker account: steps in the app, how to ask by email without the app, what data is deleted, what is kept and for how long, and the contact address. A help page.")
print("lines rendered", n1, n2, n3, n4, n5, n6)
