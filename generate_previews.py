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
    default_services = [("Service 1","Premium quality work on every project, residential and commercial."),("Service 2","Serving the greater Houston area with trusted craftsmanship."),("Service 3","Free estimates on all jobs, no obligation, no pressure."),("Service 4","Licensed, insured, and backed by years of local experience."),("Service 5","On time, on budget, and built to last."),("Service 6","Call today, most projects start within the week.")]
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

/* VA BAR */
.va-bar{{position:fixed;top:0;left:0;right:0;z-index:110;background:rgba(10,8,6,.97);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid rgba(69,102,255,.18);padding:9px var(--pad);display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap}}
.va-logo{{height:18px;width:auto;display:block}}
.va-pill{{display:inline-flex;align-items:center;gap:7px;padding:6px 16px;border-radius:999px;border:1px solid rgba(69,102,255,.45);color:#4566FF;font-size:12px;font-weight:500;letter-spacing:.01em;transition:border-color .2s,background .2s;white-space:nowrap}}
.va-pill:hover{{border-color:rgba(69,102,255,.75);background:rgba(69,102,255,.08)}}
.va-pill svg{{width:10px;height:10px;flex:none}}

/* NAV */
.nav{{position:fixed;left:0;right:0;top:38px;z-index:100;padding:20px var(--pad);display:flex;align-items:center;justify-content:space-between;transition:background .4s}}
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

<div class="va-bar">
  <svg class="va-logo" xmlns="http://www.w3.org/2000/svg" viewBox="-1.2 -1.2 370.74 102.4" aria-label="Vantage Acquisition"><path fill="#4566FF" d="M0.37 18.94 7.29 6.33H21.1L48.27 55.86L75.43 6.33H89.24L96.16 18.94L55.17 93.67H41.36L0.37 18.94Z"/><path fill="#4566FF" d="M0 18.94 41.17 94 82.34 18.94 75.24 6 41.17 68.12 14.2 18.94H0Z"/><path fill="#2137B3" d="M96.53 18.94 55.36 94H41.17L82.34 18.94H96.53Z"/><path fill="#2137B3" d="M14.2 18.94 21.29 6 48.27 55.18 41.17 68.12 14.2 18.94Z"/><path fill="#B9C8FF" d="M0 18.94H14.2L21.29 6H7.1L0 18.94Z"/><path fill="#B9C8FF" d="M96.53 18.94H82.34L75.24 6H89.44L96.53 18.94Z"/><path fill="#FFFFFF" d="M132.33 56.5 115.53 10H125.16L137.87 46.15L150.54 10H160.17L143.3 56.5Z"/><path fill="#FFFFFF" d="M171.2 57.29Q165.73 57.29 162.34 54.76Q158.95 52.24 158.95 47.72Q158.95 43.14 161.82 40.6Q164.69 38.06 170.42 36.92L181.88 34.66Q181.88 31.09 180.26 29.29Q178.64 27.49 175.52 27.49Q172.61 27.49 170.96 28.83Q169.3 30.17 168.75 32.73L159.54 32.3Q160.56 26.64 164.7 23.66Q168.84 20.68 175.52 20.68Q183.19 20.68 187.08 24.42Q190.98 28.17 190.98 35.28V47.63Q190.98 49.07 191.47 49.57Q191.96 50.08 192.95 50.08H193.99V56.5Q193.57 56.63 192.62 56.73Q191.67 56.83 190.72 56.83Q188.59 56.83 186.84 56.12Q185.09 55.42 184.07 53.68Q183.06 51.95 183.06 48.84L183.84 49.43Q183.25 51.75 181.55 53.54Q179.85 55.32 177.21 56.3Q174.57 57.29 171.2 57.29ZM173.23 50.87Q175.85 50.87 177.78 49.84Q179.72 48.8 180.8 46.91Q181.88 45.01 181.88 42.42V40.59L173.36 42.35Q170.78 42.88 169.56 43.99Q168.35 45.1 168.35 46.87Q168.35 48.77 169.61 49.82Q170.87 50.87 173.23 50.87Z"/><path fill="#FFFFFF" d="M197.86 56.5V21.46H206.08L206.44 31.51L205.32 31.15Q205.85 27.36 207.47 25.06Q209.09 22.77 211.48 21.72Q213.87 20.68 216.72 20.68Q220.55 20.68 223.2 22.35Q225.86 24.02 227.25 27Q228.64 29.98 228.64 33.97V56.5H219.54V36.95Q219.54 34.07 219.01 32.07Q218.49 30.07 217.23 29.03Q215.97 27.98 213.81 27.98Q210.6 27.98 208.78 30.29Q206.96 32.6 206.96 36.95V56.5Z"/><path fill="#FFFFFF" d="M247.99 56.5Q242.68 56.5 240.19 54.04Q237.69 51.58 237.69 46.27V17.34L246.65 12.16V21.47H255.88V28.3H246.65V45.32Q246.65 47.81 247.71 48.74Q248.78 49.67 250.97 49.67H255.88V56.5H247.99ZM232.14 28.3V21.47H237.69V28.3H232.14Z"/><path fill="#FFFFFF" d="M270.62 57.29Q265.15 57.29 261.76 54.76Q258.37 52.24 258.37 47.72Q258.37 43.14 261.24 40.6Q264.1 38.06 269.83 36.92L281.3 34.66Q281.3 31.09 279.67 29.29Q278.05 27.49 274.94 27.49Q272.03 27.49 270.37 28.83Q268.72 30.17 268.16 32.73L258.96 32.3Q259.98 26.64 264.12 23.66Q268.26 20.68 274.94 20.68Q282.61 20.68 286.5 24.42Q290.4 28.17 290.4 35.28V47.63Q290.4 49.07 290.89 49.57Q291.38 50.08 292.36 50.08H293.41V56.5Q292.99 56.63 292.04 56.73Q291.09 56.83 290.14 56.83Q288.01 56.83 286.26 56.12Q284.5 55.42 283.49 53.68Q282.47 51.95 282.47 48.84L283.26 49.43Q282.67 51.75 280.97 53.54Q279.27 55.32 276.63 56.3Q273.99 57.29 270.62 57.29ZM272.65 50.87Q275.27 50.87 277.2 49.84Q279.13 48.8 280.22 46.91Q281.3 45.01 281.3 42.42V40.59L272.78 42.35Q270.19 42.88 268.98 43.99Q267.77 45.1 267.77 46.87Q267.77 48.77 269.03 49.82Q270.29 50.87 272.65 50.87Z"/><path fill="#FFFFFF" d="M312.47 67.11Q307.66 67.11 304.33 65.87Q301.01 64.62 299.01 62.38Q297.01 60.13 296.23 57.22L305.59 56.57Q306.18 58.4 307.72 59.45Q309.26 60.5 312.47 60.5Q316.17 60.5 318.15 58.79Q320.13 57.09 320.13 53.42V49.33Q318.89 51.82 316.14 53.32Q313.39 54.83 309.98 54.83Q305.66 54.83 302.3 52.7Q298.95 50.57 297.06 46.74Q295.18 42.91 295.18 37.8Q295.18 32.76 297.05 28.91Q298.91 25.06 302.24 22.87Q305.56 20.68 309.85 20.68Q313.68 20.68 316.38 22.38Q319.09 24.08 320.39 26.9V21.46H329.3V53.23Q329.3 57.81 327.19 60.9Q325.08 64 321.3 65.55Q317.51 67.11 312.47 67.11ZM312.37 47.92Q315.94 47.92 318.05 45.22Q320.17 42.52 320.2 37.74Q320.23 34.56 319.28 32.28Q318.33 30.01 316.56 28.78Q314.8 27.55 312.37 27.55Q308.67 27.55 306.63 30.32Q304.58 33.09 304.58 37.74Q304.58 42.42 306.69 45.17Q308.8 47.92 312.37 47.92Z"/><path fill="#FFFFFF" d="M351.57 57.29Q346.26 57.29 342.35 55.03Q338.44 52.77 336.29 48.64Q334.15 44.51 334.15 38.98Q334.15 33.45 336.29 29.35Q338.44 25.26 342.32 22.97Q346.2 20.68 351.44 20.68Q356.55 20.68 360.36 22.93Q364.18 25.19 366.26 29.42Q368.34 33.64 368.34 39.54V41.47H343.58Q343.81 45.86 345.97 48.04Q348.13 50.21 351.7 50.21Q354.35 50.21 356.12 49.05Q357.89 47.89 358.61 45.66L367.84 46.22Q366.44 51.39 362.1 54.34Q357.76 57.29 351.57 57.29ZM343.58 35.64H358.97Q358.74 31.58 356.69 29.6Q354.65 27.62 351.44 27.62Q348.23 27.62 346.13 29.7Q344.04 31.78 343.58 35.64Z"/><path fill="#B9C0CC" d="M116.13 92 121.54 77H124.63L130.03 92H127.42L126.1 88.24H120.06L118.74 92ZM120.81 86.06H125.36L123.09 79.42Z"/><path fill="#B9C0CC" d="M141.71 92.34Q139.68 92.34 138.13 91.4Q136.58 90.46 135.71 88.71Q134.83 86.96 134.83 84.52Q134.83 82.11 135.69 80.35Q136.55 78.58 138.1 77.62Q139.66 76.66 141.74 76.66Q144.56 76.66 146.13 78.07Q147.69 79.48 148.16 81.99L145.57 82.12Q145.29 80.6 144.34 79.74Q143.39 78.87 141.74 78.87Q140.41 78.87 139.44 79.56Q138.46 80.24 137.93 81.51Q137.39 82.78 137.39 84.52Q137.39 86.27 137.93 87.53Q138.48 88.79 139.45 89.46Q140.43 90.13 141.73 90.13Q143.48 90.13 144.45 89.18Q145.41 88.24 145.67 86.59L148.26 86.72Q147.97 88.44 147.14 89.7Q146.31 90.96 144.94 91.65Q143.58 92.34 141.71 92.34Z"/><path fill="#B9C0CC" d="M165.07 93.39 163.86 91.85Q163.37 92.07 162.69 92.2Q162 92.34 161.22 92.34Q159.04 92.34 157.47 91.31Q155.91 90.29 155.07 88.52Q154.23 86.74 154.23 84.52Q154.23 82.31 155.04 80.53Q155.85 78.76 157.42 77.71Q158.98 76.66 161.22 76.66Q163.49 76.66 165.06 77.71Q166.62 78.76 167.42 80.53Q168.23 82.31 168.23 84.52Q168.23 86.6 167.5 88.26Q166.78 89.93 165.42 90.98L167.34 93.39ZM161.22 90.13Q161.6 90.13 161.9 90.09Q162.2 90.04 162.44 89.94L160.31 87.29H162.59L163.96 89.1Q164.8 88.38 165.24 87.24Q165.67 86.09 165.67 84.52Q165.67 82.99 165.19 81.71Q164.71 80.43 163.72 79.65Q162.74 78.87 161.22 78.87Q159.7 78.87 158.73 79.65Q157.75 80.43 157.27 81.71Q156.79 82.99 156.79 84.52Q156.79 86.03 157.27 87.31Q157.75 88.59 158.74 89.36Q159.73 90.13 161.22 90.13Z"/><path fill="#B9C0CC" d="M180.73 92.34Q178.93 92.34 177.6 91.65Q176.26 90.96 175.55 89.69Q174.83 88.41 174.83 86.68V77H177.29V86.68Q177.29 88.33 178.19 89.23Q179.08 90.13 180.73 90.13Q182.37 90.13 183.26 89.23Q184.16 88.33 184.16 86.68V77H186.63V86.68Q186.63 88.41 185.91 89.69Q185.19 90.96 183.86 91.65Q182.54 92.34 180.73 92.34Z"/><path fill="#B9C0CC" d="M194.39 92V77H196.86V92Z"/><path fill="#B9C0CC" d="M209.81 92.34Q207.99 92.34 206.65 91.68Q205.31 91.03 204.55 89.86Q203.79 88.7 203.66 87.14L206.19 86.99Q206.32 88.01 206.78 88.72Q207.23 89.42 208 89.79Q208.76 90.15 209.86 90.15Q210.79 90.15 211.45 89.91Q212.11 89.68 212.45 89.21Q212.8 88.75 212.8 88.08Q212.8 87.46 212.51 86.99Q212.22 86.52 211.39 86.12Q210.57 85.73 208.96 85.34Q207.13 84.9 206.04 84.37Q204.95 83.83 204.46 83.03Q203.97 82.24 203.97 81.05Q203.97 79.74 204.6 78.76Q205.24 77.77 206.42 77.22Q207.61 76.66 209.25 76.66Q211 76.66 212.23 77.3Q213.46 77.94 214.17 79.05Q214.88 80.15 215.05 81.58L212.54 81.72Q212.43 80.87 212.02 80.22Q211.61 79.58 210.91 79.21Q210.21 78.85 209.21 78.85Q207.96 78.85 207.23 79.43Q206.5 80.01 206.5 80.95Q206.5 81.58 206.8 82Q207.11 82.42 207.87 82.73Q208.64 83.04 210.05 83.37Q212.02 83.81 213.18 84.46Q214.34 85.11 214.84 85.97Q215.33 86.83 215.33 87.94Q215.33 89.29 214.64 90.28Q213.95 91.27 212.71 91.81Q211.47 92.34 209.81 92.34Z"/><path fill="#B9C0CC" d="M222.66 92V77H225.13V92Z"/><path fill="#B9C0CC" d="M235.23 92V79.21H230.64V77H242.29V79.21H237.7V92Z"/><path fill="#B9C0CC" d="M248.01 92V77H250.48V92Z"/><path fill="#B9C0CC" d="M264.13 92.34Q261.93 92.34 260.35 91.39Q258.77 90.45 257.92 88.7Q257.07 86.94 257.07 84.52Q257.07 82.1 257.92 80.33Q258.77 78.57 260.35 77.62Q261.93 76.66 264.13 76.66Q266.35 76.66 267.93 77.62Q269.51 78.57 270.36 80.33Q271.2 82.1 271.2 84.52Q271.2 86.94 270.36 88.7Q269.51 90.45 267.93 91.39Q266.35 92.34 264.13 92.34ZM264.13 90.13Q265.55 90.13 266.56 89.47Q267.57 88.8 268.11 87.55Q268.65 86.29 268.65 84.52Q268.65 82.75 268.11 81.49Q267.57 80.22 266.56 79.54Q265.55 78.87 264.13 78.87Q262.72 78.87 261.72 79.54Q260.71 80.22 260.17 81.49Q259.63 82.75 259.63 84.52Q259.63 86.29 260.17 87.55Q260.71 88.8 261.72 89.47Q262.73 90.13 264.13 90.13Z"/><path fill="#B9C0CC" d="M278.33 92V77H281.35L288.09 88.86V77H290.56V92H287.44L280.79 80.44V92Z"/></svg>
  <a href="https://vantageacquisition.us" class="va-pill" target="_blank" rel="noopener">
    Learn more about Vantage Acquisition
    <svg viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M2 6h8M7 3l3 3-3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </a>
</div>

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
        <p class="lede">Premium {label.lower()} services built to last, serving {city} and surrounding areas.</p>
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
