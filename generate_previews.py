"""
generate_previews.py — Vantage Acquisition preview page generator

Reads marketplace_leads_w0.csv + marketplace_leads_w1.csv,
generates one HTML preview page per unique trade+city combo,
saves them to preview/ folder ready to push to GitHub → Cloudflare Pages.

Usage:
    python generate_previews.py

Output:
    preview/roofing-houston.html
    preview/kitchen-remodeling-katy.html
    ... (one file per unique slug)

Preview URLs will be: preview.vantageacquisition.us/roofing-houston
"""

import csv
import re
import sys
from pathlib import Path

HERE   = Path(__file__).resolve().parent
ROOT   = Path(r"F:\!Coding\scraper\leads")
W0_CSV = ROOT / "marketplace_leads_w0.csv"
W1_CSV = ROOT / "marketplace_leads_w1.csv"
OUT    = HERE / "preview"

# ── Trade display names ────────────────────────────────────────────
TRADE_LABELS = {
    "roofing":             ("Roofing", "Roof Repair & Replacement"),
    "kitchen_remodeling":  ("Remodeling", "Kitchen & Bathroom Remodels"),
    "bathroom_remodel":    ("Remodeling", "Kitchen & Bathroom Remodels"),
    "general_contractor":  ("General Contracting", "Home Renovation & Construction"),
    "home_renovation":     ("Home Renovation", "Full Home Remodels & Renovations"),
    "flooring":            ("Flooring", "Hardwood, Tile & Luxury Vinyl"),
    "tile":                ("Tile & Stone", "Floor & Wall Tile Installation"),
    "hvac":                ("HVAC", "Heating, Cooling & Air Quality"),
    "painting":            ("Painting", "Interior & Exterior Painting"),
    "cabinet":             ("Cabinetry", "Custom & Refaced Cabinets"),
    "deck_contractor":     ("Deck Building", "Custom Decks & Outdoor Spaces"),
    "concrete_contractor": ("Concrete", "Driveways, Patios & Foundations"),
    "window_replacement":  ("Windows", "Window Replacement & Installation"),
    "siding_contractor":   ("Siding", "Exterior Siding & Cladding"),
    "masonry_contractor":  ("Masonry", "Brick, Stone & Block Work"),
    "pool_contractor":     ("Pool Construction", "Custom Pools & Spas"),
}

# ── Unsplash hero photos per trade ────────────────────────────────
# Format: ?w=1920&q=85 appended automatically
TRADE_PHOTOS = {
    "roofing":             "photo-1558618666-fcd25c85cd64",  # roof aerial
    "kitchen_remodeling":  "photo-1565193566173-7a0ee3dbe261", # modern home exterior
    "bathroom_remodel":    "photo-1565193566173-7a0ee3dbe261",
    "general_contractor":  "photo-1600596542815-ffad4c1539a9", # luxury home
    "home_renovation":     "photo-1600596542815-ffad4c1539a9",
    "flooring":            "photo-1600585154340-be6161a56a0c", # modern interior
    "tile":                "photo-1600585154340-be6161a56a0c",
    "hvac":                "photo-1565193566173-7a0ee3dbe261",
    "painting":            "photo-1600596542815-ffad4c1539a9",
    "cabinet":             "photo-1556909114-f6e7ad7d3136",   # kitchen
    "deck_contractor":     "photo-1600566752355-35792bedcfea", # backyard deck
    "concrete_contractor": "photo-1600596542815-ffad4c1539a9",
    "window_replacement":  "photo-1565193566173-7a0ee3dbe261",
    "siding_contractor":   "photo-1558618666-fcd25c85cd64",
    "masonry_contractor":  "photo-1558618666-fcd25c85cd64",
    "pool_contractor":     "photo-1575429198097-0414ec08e8cd",  # pool
}
DEFAULT_PHOTO = "photo-1565193566173-7a0ee3dbe261"


def extract_city(location: str) -> str:
    if not location:
        return "Houston"
    m = re.search(r'\bin\s+([A-Za-z\s]+?)(?:,|\s*TX\b|$)', location, re.I)
    if m:
        return m.group(1).strip()
    return location.split(",")[0].strip() or "Houston"


def make_slug(trade: str, city: str) -> str:
    parts = [trade.replace("_", "-"), city]
    slug = "-".join(p.lower().strip() for p in parts if p)
    slug = re.sub(r"[^a-z0-9\-]", "-", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug or "preview"


def build_html(trade: str, city: str) -> str:
    label, subtitle = TRADE_LABELS.get(trade, (trade.replace("_", " ").title(), "Local Service Professionals"))
    photo_id = TRADE_PHOTOS.get(trade, DEFAULT_PHOTO)
    photo_url = f"https://images.unsplash.com/{photo_id}?w=1920&q=85&fit=crop&auto=format"

    headline_map = {
        "roofing":             ("Your Roof.", "Protected."),
        "kitchen_remodeling":  ("Your Home.", "Reimagined."),
        "bathroom_remodel":    ("Your Home.", "Reimagined."),
        "general_contractor":  ("Built Right.", "The First Time."),
        "home_renovation":     ("New Home.", "Same Address."),
        "flooring":            ("New Floors.", "New Feeling."),
        "tile":                ("Every Surface.", "Perfected."),
        "hvac":                ("Stay Comfortable.", "Year Round."),
        "painting":            ("Fresh Coat.", "New Look."),
        "cabinet":             ("Custom Cabinets.", "Flawless Finish."),
        "deck_contractor":     ("Your Backyard.", "Elevated."),
        "concrete_contractor": ("Solid Work.", "Lasting Results."),
        "window_replacement":  ("New Windows.", "New View."),
        "siding_contractor":   ("New Exterior.", "Better Home."),
        "masonry_contractor":  ("Built to Last.", "Built Right."),
        "pool_contractor":     ("Your Pool.", "Your Way."),
    }
    h1a, h1b = headline_map.get(trade, ("Your Business.", "Elevated."))

    services_map = {
        "roofing":             [("Roof Replacement","Full tear-off and new roof installation with premium materials."),("Roof Repair","Leak detection, shingle repair, and storm damage fixes."),("Gutters & Flashing","Seamless gutters, downspouts, and flashing installation."),("Commercial Roofing","Flat and low-slope commercial roofing systems."),("Inspections","Free roof inspections for buyers, sellers, and insurance claims."),("Emergency Repairs","24/7 emergency tarping and repair after storm damage.")],
        "kitchen_remodeling":  [("Kitchen Remodels","Full kitchen gut-and-rebuild or layout refresh, start to finish."),("Bathroom Renovation","Tile, fixtures, vanities, and complete overhauls."),("Smooth-Finish Stucco","Flawless stucco on residential and commercial exteriors."),("Exterior Facades","Columns, archways, and full facade transformations."),("Commercial Work","Commercial-grade finishes for offices and retail spaces."),("Repair & Restoration","Crack repair and patching that blends with existing finishes.")],
        "general_contractor":  [("Full Renovations","Complete home gut-renovations from framing to finish."),("Additions","Room additions, garage conversions, and ADUs."),("Kitchen & Bath","High-end kitchen and bathroom remodels."),("Flooring","Hardwood, tile, and LVP installation."),("Exterior Work","Siding, windows, decks, and exterior upgrades."),("Project Management","We manage every sub from permit to punch-list.")],
        "flooring":            [("Hardwood Floors","Solid and engineered hardwood supply and installation."),("Luxury Vinyl Plank","Waterproof LVP in hundreds of styles and colors."),("Tile Installation","Floor and wall tile for kitchens, baths, and living areas."),("Carpet","Soft-surface carpet for bedrooms and stairs."),("Floor Removal","Demo and haul-away of existing flooring."),("Refinishing","Sand and refinish existing hardwood to like-new condition.")],
        "hvac":                [("AC Installation","New system installs for homes and commercial buildings."),("Heating Systems","Furnace, heat pump, and mini-split installation."),("AC Repair","Same-day diagnostic and repair for all HVAC brands."),("Maintenance Plans","Bi-annual tune-ups to keep your system at peak performance."),("Duct Work","New ductwork design, installation, and sealing."),("Indoor Air Quality","Air purifiers, UV lights, and filtration upgrades.")],
        "deck_contractor":     [("Custom Decks","Pressure-treated, composite, and hardwood deck builds."),("Pergolas & Covers","Freestanding and attached pergola and patio cover structures."),("Outdoor Kitchens","Built-in grills, countertops, and outdoor kitchen setups."),("Fencing","Wood, vinyl, and iron fencing and gates."),("Deck Repair","Board replacement, structural repair, and refinishing."),("Concrete Patios","Stamped, stained, and standard concrete patio pours.")],
    }
    default_services = [("Service 1","Premium quality work on every project, residential and commercial."),("Service 2","Serving the greater Houston area with trusted craftsmanship."),("Service 3","Free estimates on all jobs — no obligation, no pressure."),("Service 4","Licensed, insured, and backed by years of local experience."),("Service 5","On time, on budget, and built to last."),("Service 6","Call today — most projects start within the week.")]
    services = services_map.get(trade, default_services)

    svc_cards = ""
    for i, (name, desc) in enumerate(services, 1):
        svc_cards += f"""
      <div class="svc">
        <span class="svc__n">0{i}</span>
        <h3>{name}</h3>
        <p>{desc}</p>
      </div>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} in {city}, TX · Preview by Vantage Acquisition</title>
<meta name="theme-color" content="#0A0806">
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,75..125,400..800;1,75..125,400..800&family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{{
  --ink:#0A0806;--ink2:#110F0D;--ink3:#181410;
  --bone:#EDE8DF;--mist:#9A9188;--gold:#C9A84C;--gold2:#A88830;
  --line:rgba(237,232,223,.11);
  --sans:"Geist",system-ui,sans-serif;
  --mono:"Geist Mono",ui-monospace,monospace;
  --disp:"Archivo","Geist",system-ui,sans-serif;
  --pad:clamp(18px,4vw,64px);
  --out:cubic-bezier(.16,1,.3,1);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{-webkit-text-size-adjust:100%}}
body{{font-family:var(--sans);background:var(--ink);color:var(--bone);line-height:1.55;font-size:16px;-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit;text-decoration:none}}
img{{display:block;max-width:100%}}
button{{font:inherit;color:inherit;background:none;border:0;cursor:pointer}}
::selection{{background:var(--gold);color:var(--ink)}}
body::after{{content:"";position:fixed;inset:-50%;z-index:200;pointer-events:none;opacity:.055;mix-blend-mode:overlay;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)'/%3E%3C/svg%3E")}}
h1,h2,h3{{font-family:var(--disp);font-weight:700;font-stretch:112%;font-variation-settings:"wdth" 112;letter-spacing:-.03em}}
.wrap{{max-width:1440px;margin:0 auto;padding:0 var(--pad)}}
.eyebrow{{display:inline-flex;align-items:center;gap:10px;font-family:var(--mono);font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--mist)}}
.eyebrow::before{{content:"";width:7px;height:7px;border-radius:2px;background:var(--gold);flex:none}}

/* NAV */
.nav{{position:fixed;left:0;right:0;top:0;z-index:100;padding:20px var(--pad);display:flex;align-items:center;justify-content:space-between;transition:background .4s}}
.nav.scrolled{{background:rgba(10,8,6,.85);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}}
.brand{{font-family:var(--disp);font-weight:600;font-stretch:112%;font-variation-settings:"wdth" 112;font-size:15px}}
.btn{{display:inline-flex;align-items:center;gap:8px;padding:10px 20px;border-radius:6px;font-weight:500;font-size:14px;transition:opacity .2s,transform .15s}}
.btn:hover{{opacity:.88;transform:translateY(-1px)}}
.btn--fill{{background:var(--gold);color:var(--ink)}}
.btn--ghost{{border:1px solid var(--line);color:var(--bone)}}
.btn__chip{{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:4px;background:rgba(10,8,6,.22)}}
.btn__chip svg{{width:10px;height:10px}}

/* HERO */
.hero{{position:relative;height:100svh;min-height:640px;overflow:hidden;background:#0a0806}}
.hero__img{{position:absolute;inset:0}}
.hero__img img{{display:block;width:100%;height:100%;object-fit:cover;object-position:60% 50%;transform:scale(1.08);animation:heroIn 2.8s var(--out) .1s forwards}}
@keyframes heroIn{{to{{transform:scale(1)}}}}
.hero::after{{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(10,8,6,.62) 0%,rgba(10,8,6,0) 20%,rgba(10,8,6,0) 50%,rgba(10,8,6,.88) 100%)}}
.hero__in{{position:absolute;left:0;right:0;bottom:0;z-index:3;pointer-events:none;padding-bottom:clamp(32px,6vh,64px)}}
.hero__in .wrap{{display:grid;grid-template-columns:1fr auto;align-items:end;gap:40px}}
.hero__in a{{pointer-events:auto}}
.hero h1{{margin:16px 0 20px;font-size:clamp(2.8rem,6.5vw,5.8rem);line-height:.95}}
.hero h1 .accent{{color:var(--gold)}}
.hero .lede{{color:rgba(237,232,223,.75);max-width:28em;font-size:clamp(15px,1.4vw,17px)}}
.hero__btns{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}
.hero__side{{display:grid;gap:10px;justify-items:end}}
.chip{{display:inline-flex;align-items:center;gap:10px;padding:10px 16px;border-radius:999px;background:rgba(10,8,6,.48);border:1px solid rgba(237,232,223,.13);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);font-family:var(--mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--bone)}}
.chip svg{{width:14px;height:14px;color:var(--gold)}}
.chip b{{font-family:var(--disp);font-size:14px;font-weight:600;font-stretch:108%;letter-spacing:-.01em;text-transform:none}}
.cue{{position:absolute;z-index:3;left:50%;bottom:16px;transform:translateX(-50%);width:1px;height:46px;background:rgba(237,232,223,.14);overflow:hidden}}
.cue::after{{content:"";position:absolute;left:0;top:-40%;width:1px;height:40%;background:var(--gold);animation:cue 2.2s cubic-bezier(.76,0,.24,1) infinite}}
@keyframes cue{{to{{top:110%}}}}

/* SERVICES */
.svcs{{padding:clamp(60px,10vw,120px) 0}}
.svcs__grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin-top:48px;border-radius:4px;overflow:hidden}}
.svc{{background:var(--ink2);padding:clamp(22px,2.8vw,38px) clamp(18px,2.5vw,30px);transition:background .3s}}
.svc:hover{{background:var(--ink3)}}
.svc__n{{font-family:var(--mono);font-size:10px;letter-spacing:.18em;color:rgba(201,168,76,.4);margin-bottom:.9rem;display:block}}
.svc h3{{font-size:clamp(17px,1.5vw,21px);margin-bottom:.45rem}}
.svc p{{color:var(--mist);font-size:14px;line-height:1.6}}

/* CTA */
.cta-band{{position:relative;overflow:hidden;padding:clamp(60px,10vw,120px) 0;background:var(--ink3);border-top:1px solid var(--line)}}
.cta-band::before{{content:"";position:absolute;inset:0;background:radial-gradient(ellipse 60% 70% at 50% 50%,rgba(201,168,76,.06) 0%,transparent 65%);pointer-events:none}}
.cta-band .wrap{{position:relative;text-align:center;display:flex;flex-direction:column;align-items:center;gap:20px}}
.cta-badge{{display:inline-block;border:1px solid rgba(201,168,76,.3);padding:5px 14px;border-radius:3px;font-family:var(--mono);font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}}
.cta-band h2{{font-size:clamp(1.9rem,5vw,3.6rem);max-width:12em;line-height:1.02}}
.cta-band p{{color:var(--mist);max-width:46em;font-size:clamp(15px,1.3vw,17px);line-height:1.65}}
.cta-band .btn--fill{{padding:14px 32px;font-size:15px}}

/* FOOTER */
footer{{border-top:1px solid var(--line);padding:clamp(18px,3vw,28px) var(--pad);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}}
footer p{{font-size:12px;color:var(--mist)}}
footer a{{color:rgba(201,168,76,.55)}}

@media(max-width:820px){{.hero__in .wrap{{grid-template-columns:1fr}}.hero__side{{justify-items:start;grid-auto-flow:column;justify-content:start;overflow-x:auto;padding-bottom:4px}}.hero__side .chip{{white-space:nowrap}}.svcs__grid{{grid-template-columns:1fr 1fr}}}}
@media(max-width:560px){{.hero h1{{font-size:clamp(2.4rem,13vw,3.2rem)}}.svcs__grid{{grid-template-columns:1fr}}footer{{flex-direction:column;text-align:center}}}}
</style>
</head>
<body>

<header class="nav" id="nav">
  <div class="brand">Vantage Acquisition</div>
  <a href="#cta" class="btn btn--fill">Free Estimate
    <span class="btn__chip"><svg viewBox="0 0 16 16" fill="none"><path d="M3 13 13 3M5 3h8v8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
  </a>
</header>

<section class="hero">
  <div class="hero__img">
    <img src="{photo_url}" alt="{label} in {city}, TX" fetchpriority="high">
  </div>
  <div class="hero__in">
    <div class="wrap">
      <div>
        <span class="eyebrow">{city}, TX &nbsp;·&nbsp; {subtitle}</span>
        <h1>{h1a}<br><span class="accent">{h1b}</span></h1>
        <p class="lede">Premium {label.lower()} services built to last — serving {city} and surrounding areas.</p>
        <div class="hero__btns">
          <a href="#cta" class="btn btn--fill">Get a Free Estimate
            <span class="btn__chip"><svg viewBox="0 0 16 16" fill="none"><path d="M3 13 13 3M5 3h8v8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
          </a>
          <a href="tel:+18325550000" class="btn btn--ghost">Call Now</a>
        </div>
      </div>
      <div class="hero__side">
        <div class="chip"><svg viewBox="0 0 16 16" fill="none"><path d="M14 7.5A6.5 6.5 0 1 1 7.5 1" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M10 1l5 5-5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg><b>Licensed &amp; Insured</b></div>
        <div class="chip"><svg viewBox="0 0 16 16" fill="none"><path d="M8 2v12M2 8h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><b>Free Estimates</b></div>
        <div class="chip"><svg viewBox="0 0 16 16" fill="none"><circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5"/><path d="M8 5v3.5l2.5 1.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><b>Serving {city}, TX</b></div>
      </div>
    </div>
  </div>
  <div class="cue" aria-hidden="true"></div>
</section>

<section class="svcs">
  <div class="wrap">
    <span class="eyebrow">What We Do</span>
    <div class="svcs__grid">{svc_cards}
    </div>
  </div>
</section>

<section class="cta-band" id="cta">
  <div class="wrap">
    <span class="cta-badge">Free Preview · Built for Your Business</span>
    <h2>Ready to Bring In 3–5 More Clients a Month?</h2>
    <p>This is a free preview of your website, designed by Vantage Acquisition. We help {city} contractors grow through client acquisition systems, automated follow-up, and digital presence that converts.</p>
    <a href="https://vantageacquisition.us" class="btn btn--fill" target="_blank" rel="noopener">
      Book a Call with Vantage Acquisition
      <span class="btn__chip"><svg viewBox="0 0 16 16" fill="none"><path d="M3 13 13 3M5 3h8v8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
    </a>
  </div>
</section>

<footer>
  <p>Preview by <a href="https://vantageacquisition.us" target="_blank" rel="noopener">Vantage Acquisition</a> · {city}, TX</p>
  <p>Demo only — not a live website</p>
</footer>

<script>
var nav=document.getElementById('nav');
window.addEventListener('scroll',function(){{nav.classList.toggle('scrolled',window.scrollY>40)}},{{passive:true}});
</script>
</body>
</html>"""


def load_leads():
    rows = []
    for path in (W0_CSV, W1_CSV):
        if not path.exists():
            print(f"  [warn] not found: {path.name}")
            continue
        with open(path, encoding="utf-8") as f:
            rows.extend(csv.DictReader(f))
    return [r for r in rows if r.get("tier") == "A"]


def main():
    OUT.mkdir(exist_ok=True)

    leads = load_leads()
    if not leads:
        print("No Tier A leads found. Check CSV paths.")
        sys.exit(1)

    print(f"[gen] {len(leads)} Tier A leads loaded")

    seen = set()
    count = 0

    for row in leads:
        trade    = (row.get("trade") or "").strip()
        location = (row.get("location") or "").strip()
        city     = extract_city(location)
        slug     = make_slug(trade, city)

        if slug in seen or not trade or not city:
            continue
        seen.add(slug)

        html = build_html(trade, city)
        out_file = OUT / f"{slug}.html"
        out_file.write_text(html, encoding="utf-8")
        count += 1
        if count % 50 == 0:
            print(f"  {count} pages written...")

    print(f"\n[gen] DONE — {count} preview pages in {OUT}/")
    print(f"      Push to GitHub and they'll be live at:")
    print(f"      preview.vantageacquisition.us/<slug>")


if __name__ == "__main__":
    main()
