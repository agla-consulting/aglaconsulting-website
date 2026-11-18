#!/usr/bin/env python3
"""Generate the Agla Consulting service pages from one template.

Usage (from the repo root):
  python3 tools/build-service-pages.py            # writes the live pages (ai-lead-capture.html, ...)
  python3 tools/build-service-pages.py --preview  # writes *-preview.html drafts (git-ignored)

Edit page copy in PAGES below, then re-run. Each page's FAQ is written into both the visible
FAQ and the FAQPage structured data, so they always match (Google requires that).
"""
import html
import json
import sys

PREVIEW = "--preview" in sys.argv
SITE = "https://aglaconsulting.com"

ICONS = {
    "phone": "M3 5a2 2 0 012-2h3.28a1 1 0 01.95.68l1.5 4.5a1 1 0 01-.5 1.2l-2.26 1.13a11 11 0 005.52 5.52l1.13-2.26a1 1 0 011.2-.5l4.5 1.5a1 1 0 01.68.95V19a2 2 0 01-2 2h-1C9.72 21 3 14.28 3 6V5z",
    "check": "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z",
    "chat": "M8 10h8M8 14h5M21 12a9 9 0 01-13.5 7.8L3 21l1.2-4.5A9 9 0 1121 12z",
    "mail": "M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z",
    "clipboard": "M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4",
    "database": "M4 7v10c0 2 3.6 3 8 3s8-1 8-3V7M4 7c0 2 3.6 3 8 3s8-1 8-3M4 7c0-2 3.6-3 8-3s8 1 8 3M4 12c0 2 3.6 3 8 3s8-1 8-3",
    "calendar": "M8 7V3m8 4V3M4 11h16M5 5h14a1 1 0 011 1v14a1 1 0 01-1 1H5a1 1 0 01-1-1V6a1 1 0 011-1z",
    "calc": "M9 7h6M9 11h.01M12 11h.01M15 11h.01M9 15h.01M12 15h.01M15 15h.01M7 3h10a2 2 0 012 2v14a2 2 0 01-2 2H7a2 2 0 01-2-2V5a2 2 0 012-2z",
    "home": "M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6",
    "doc": "M9 12h6M9 16h6M7 3h7l5 5v11a2 2 0 01-2 2H7a2 2 0 01-2-2V5a2 2 0 012-2zM14 3v5h5",
    "repeat": "M4 4v6h6M20 20v-6h-6M5.6 15A8 8 0 0019 13M18.4 9A8 8 0 005 11",
    "pen": "M15.2 5.2l3.6 3.6M4 20l4.5-1 10.3-10.3a2.5 2.5 0 00-3.5-3.5L5 15.5 4 20z",
    "card": "M3 7a2 2 0 012-2h14a2 2 0 012 2v10a2 2 0 01-2 2H5a2 2 0 01-2-2V7zM3 10h18M7 15h4",
    "bell": "M15 17h5l-1.4-1.4A2 2 0 0118 14.2V11a6 6 0 10-12 0v3.2a2 2 0 01-.6 1.4L4 17h5m6 0a3 3 0 11-6 0",
    "layers": "M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5",
    "sync": "M4 12a8 8 0 0114-5.3L20 9M20 4v5h-5M20 12a8 8 0 01-14 5.3L4 15M4 20v-5h5",
    "chart": "M4 20V10M10 20V4M16 20v-7M22 20H2",
}

GOOD_FIT = ("Businesses that depend on inbound inquiries and quote requests, such as home services and trades, "
            "professional services, medical and dental offices and real estate.")

PAGES = [
    {
        "slug": "ai-lead-capture",
        "nav_name": "AI Lead Capture",
        "stage": "Stages 1&ndash;2 &middot; Capture &amp; Qualify",
        "title": "AI Lead Intake | Agla Consulting",
        "og_title": "AI Lead Intake | Agla Consulting",
        "description": "AI that takes in website form and email leads, standardizes the details, checks your service area and flags anything unclear for a person. St. Louis and nationwide.",
        "og_description": "AI that takes in website form and email leads, cleans up the details and flags anything unclear for a person to review.",
        "service_name": "AI Lead Intake",
        "service_type": "AI inbound lead intake and qualification",
        "service_desc": "AI that takes in website form and email leads, stores each one before acknowledging it, reads it into standard fields, checks the service area and flags anything unclear for a person to review.",
        "eyebrow": "Lead-to-Cash stages 1&ndash;2: Capture &amp; Qualify",
        "h1": "AI agents for your inbound leads <span>and prospects</span>",
        "lead": "Every website form and email inquiry is stored before it is acknowledged, read into standard fields and checked against your service area. Anything unclear goes to a person, and a person approves what reaches your customer.",
        "pain_title": "Leads don't wait",
        "pain_sub": "These are the places growing businesses lose leads.",
        "pain": [
            ("Slow first response", "A quote request sits until someone has time, and the prospect has already contacted two other companies."),
            ("After hours and weekends", "Inquiries that arrive at night or on Saturday wait until someone is back in the office."),
            ("Buried in the inbox", "Form emails, social media leads and chat messages pile up in shared inboxes, and some never get answered."),
            ("A messy CRM", "Duplicates, missing phone numbers and typos mean your team chases bad data and can't see which marketing works."),
        ],
        "cards_title": "What your AI agents handle",
        "cards_sub": "Set up around your services, your questions and your rules, not a generic script.",
        "cards": [
            ("mail", "Takes in your lead sources", "Website forms and email notifications arrive in one place with the source recorded, and each lead is stored before it is acknowledged."),
            ("layers", "Cleans up each lead", "Names, phone numbers and addresses are standardized, and likely duplicates are flagged, so your team works from clean records."),
            ("check", "Flags what is unclear", "Anything missing or uncertain is flagged for a person instead of guessed."),
            ("database", "Checks your service area", "The address is checked against the area you serve, so the lead is ready to quote or politely declined by your team."),
            ("chat", "A person approves", "Nothing reaches your customer until a named person on your team approves it."),
            ("calendar", "Routes the next step", "Each lead is routed to the right person with the details they need to pick it up."),
        ],
        "flow_sub": "From first inquiry to a clean, reviewable lead for your team.",
        "flow": [
            ("An inquiry arrives", "A website form or an email notification."),
            ("It is stored first", "The lead is saved before it is acknowledged, so none is lost."),
            ("Intake and clean-up", "The details are standardized and likely duplicates are flagged."),
            ("Quality check", "Anything unclear is flagged for your team."),
            ("The next step", "The lead is routed to a person, or a quote is started."),
        ],
        "control": [
            ("Your rules.", "You decide which questions are asked, which areas you serve and what the system should never promise."),
            ("A person whenever it's needed.", "Unclear or unusual requests go straight to your team."),
            ("A person approves.", "A named person approves what reaches your customer."),
            ("Everything is reviewable.", "Every lead and decision is recorded, so you can check quality over time."),
            ("Your data, your control.", "Your data stays in your own stores, and you can export or delete it."),
        ],
        "tools": ["Website forms", "Email notifications", "Your price list or rate card"],
        "start_sub": "We start with one lead source, such as the website quote form, and run it in shadow mode, where nothing goes to a customer, before anything goes live.",
        "faq": [
            ("Will AI talk to my customers?", "No. A named person on your team approves what reaches a customer. In shadow mode nothing leaves the platform."),
            ("What happens when the AI isn't sure?", "It flags the lead for your team and says what is missing. Nothing uncertain is guessed."),
            ("Do I need a new CRM or new forms?", "Usually not. We start from the website forms and email notifications you already use. Hand-off to a CRM has been tested against a test destination only."),
            ("What does it cost?", "Prices are set per engagement. The free consultation is the place to start."),
            ("How do we start?", "With a free consultation about where your leads slip, then one lead source in shadow mode so you can compare results with your own before anything goes live."),
        ],
        "cta_title": "Stop letting good leads go cold",
        "cta_text": "In a free, no-obligation consultation, we'll look at where your inquiries slip through the cracks and show you what to automate first.",
    },
    {
        "slug": "quote-automation",
        "nav_name": "Quote &amp; Proposal Automation",
        "stage": "Stages 3&ndash;4 &middot; Quote &amp; Close",
        "title": "Quote & Proposal Automation | Agla Consulting",
        "og_title": "Quote & Proposal Automation | Agla Consulting",
        "description": "Branded estimates built from your own price list and known measurements, reviewed and approved by a person, for businesses in St. Louis and nationwide.",
        "og_description": "Branded estimates built from your own price list, with a person approving every one before it reaches your customer.",
        "service_name": "Quote & Proposal Automation",
        "service_type": "Quote and proposal automation",
        "service_desc": "Branded estimates and proposals built from the client's own price list and known measurements, with a named person approving each one before it reaches a customer.",
        "eyebrow": "Lead-to-Cash stages 3&ndash;4: Quote &amp; Close",
        "h1": "Quote &amp; proposal automation <span>for businesses</span>",
        "lead": "Turn qualified leads into professional estimates built from your own price list and known measurements. A missing measurement means no price and a person is asked. A person approves every estimate before it reaches your customer.",
        "pain_title": "Where deals stall",
        "pain_sub": "The quote is often where a ready-to-buy customer cools off. These are the usual reasons.",
        "pain": [
            ("Quotes take days", "Someone has to look up the job, run the numbers and write it up between everything else."),
            ("Pricing depends on who wrote it", "Two people quote the same job differently, and minimums or add-ons get missed."),
            ("Nobody follows up", "Quotes go out and sit. Without a reminder, customers move on or forget."),
            ("Approved work waits", "A customer says yes, then the job stalls on a signature, a deposit or getting it scheduled."),
        ],
        "cards_title": "What gets automated",
        "cards_sub": "Built on the way you price and sell today, from your price sheets, minimums and packages.",
        "cards": [
            ("calc", "Quotes from your pricing rules", "Per-square-foot, per-item, packages, minimums and add-ons applied the same way every time, so every quote is consistent."),
            ("home", "Job details carried through", "Details collected at intake are carried into the estimate without retyping."),
            ("doc", "Professional, branded estimates", "A clean PDF estimate with your logo and wording, with revisions when the job changes."),
            ("repeat", "Follow-up drafts", "Follow-up messages are prepared for a person to review. Nothing is sent without approval."),
            ("pen", "A customer proposal page", "Customers read the estimate online and accept with a typed-name signature, decline or ask a question. Deposits are not live yet."),
            ("layers", "A record of every version", "Each version and approval is recorded in the platform, so nothing falls through the cracks."),
        ],
        "flow_sub": "From a qualified lead to an approved estimate, with a person in control of what reaches the customer.",
        "flow": [
            ("A qualified lead arrives", "With the details collected at intake."),
            ("An estimate is drafted", "Built from your price list and known measurements."),
            ("A person reviews it", "Review, correct and approve it. Nothing reaches the customer until then."),
            ("The customer responds", "They read the proposal and accept, decline or ask a question."),
            ("The record is kept", "Every version and approval is recorded."),
        ],
        "control": [
            ("You set the pricing rules.", "Your rates, minimums, discounts and limits. The system never invents a price."),
            ("A person approves every estimate.", "A named person on your team reviews and approves each one. New businesses start in shadow mode, where nothing goes to a customer."),
            ("Judgment calls go to a person.", "Jobs that need a site visit or a closer look are flagged for your team instead of guessed."),
            ("Every estimate is recorded.", "Each version and approval is recorded in the platform, so nothing falls through the cracks."),
            ("Your accounts, your data.", "Built on accounts in your name. You can export your data in open formats."),
        ],
        "tools": ["Price sheets &amp; spreadsheets", "Your rate card", "Website forms", "Email notifications"],
        "start_sub": "We start with one service line, using your existing price sheet, and compare computed estimates with the ones your team writes in shadow mode before anything goes live.",
        "faq": [
            ("Can it handle my pricing if it's complicated?", "If your team can price a job from a price sheet and a few details, it can usually be automated. Jobs that need a site visit or a judgment call are flagged for a person instead of guessed."),
            ("Will estimates go out without my approval?", "No. A named person approves every estimate. New businesses start in shadow mode, where estimates are computed and compared with your own, and nothing goes to a customer."),
            ("Do I need new quoting software?", "Usually not. We start from your price sheet or rate card. Hand-off to a CRM has been tested against a test destination only."),
            ("What does it cost?", "Prices are set per engagement. The free consultation is the place to start."),
            ("How do we start?", "With a free consultation about how you quote today, then one service line in shadow mode so you can compare computed estimates with yours."),
        ],
        "cta_title": "Get estimates out with a person in control",
        "cta_text": "In a free, no-obligation consultation, we'll look at how you quote today and show you what could be automated first.",
    },
    {
        "slug": "invoice-automation",
        "nav_name": "Invoicing &amp; Payment Collection",
        "stage": "Stage 5 &middot; Collect",
        "title": "Invoicing & Payment Collection | Agla Consulting",
        "og_title": "Invoicing & Payment Collection | Agla Consulting",
        "description": "Custom work for less chasing: invoices from completed jobs, payment links by email, reminders a person approves, and a clearer view of who owes what. St. Louis and nationwide.",
        "og_description": "Custom invoicing and payment-collection workflows with a person approving what goes out.",
        "service_name": "Invoicing & Payment Collection",
        "service_type": "Custom invoicing, billing and collections workflows",
        "service_desc": "Custom invoicing and collections workflows built to the client's billing terms: invoices from completed work, payment links by email, reminders prepared for a person to send, and a view of open balances.",
        "eyebrow": "Lead-to-Cash stage 5: Collect",
        "h1": "Invoicing &amp; payment collection <span>for businesses</span>",
        "lead": "Less chasing and a clearer picture of who owes what. We build invoicing and collection workflows around your billing terms, with a person approving what goes out. This is custom work.",
        "pain_title": "Where cash gets stuck",
        "pain_sub": "The work is done, but the money isn't in the bank yet. These are the usual delays.",
        "pain": [
            ("Invoices go out late", "Billing waits until someone has time at the end of the day or the end of the week."),
            ("Chasing payments", "Someone spends hours calling and emailing customers about open balances."),
            ("Double entry", "Payments get typed into the CRM and the accounting software by hand, and mistakes creep in."),
            ("No clear picture", "It's hard to see who owes what, and how long it's been outstanding."),
        ],
        "cards_title": "What gets automated",
        "cards_sub": "Set up around your billing terms, your payment options and the accounting software you already use.",
        "cards": [
            ("doc", "Invoices when the job is done", "Marking a job complete creates the invoice from the job details, with no retyping."),
            ("card", "Pay-by-link", "Customers get a secure payment link by email and pay through your processor's checkout."),
            ("bell", "Reminders", "Polite reminders before and after the due date, prepared for a person to review and send."),
            ("layers", "Deposits and progress billing", "Deposits, milestone payments and recurring service plans set up around your terms."),
            ("sync", "Accounting sync", "Payments are matched to invoices and recorded in your accounting software."),
            ("chart", "Receivables at a glance", "A simple summary of open invoices and how long they've been outstanding."),
        ],
        "flow_sub": "From finished work to a payment recorded, with a person approving what goes out.",
        "flow": [
            ("The job is marked complete", "In your CRM or field app, by your team."),
            ("The invoice is created", "From the job details, with your terms and branding."),
            ("It is emailed with a payment link once a person approves it", "Custom invoicing work, built around your billing terms."),
            ("Reminders on a schedule you approve", "Prepared for a person to review, then they stop once it's paid."),
            ("The payment is recorded", "Matched and recorded in your accounting software."),
        ],
        "control": [
            ("Your terms, your tone.", "You choose due dates, how many reminders are prepared and exactly what they say."),
            ("Exceptions go to a person.", "Disputes, payment plans and special cases are routed to your team."),
            ("A person approves what goes out.", "Review every invoice and reminder before it is sent."),
            ("Payment details stay with your processor.", "Customers pay through your processor's secure checkout. Card and bank details never pass through us."),
            ("Your accounts, your data.", "Built on accounts in your name. You can export your data in open formats."),
        ],
        "tools": ["Your CRM or field-service app", "Accounting software", "Payment processor", "Email"],
        "start_sub": "We start with invoicing and reminders for one service line, then add deposits, progress billing and accounting sync as needed.",
        "faq": [
            ("Will reminders annoy my customers?", "Reminders are friendly and spaced out. You choose how many are prepared and what they say, and a person approves them before they go out."),
            ("Do you handle or store customer payment details?", "No. Customers pay through your own payment processor's secure checkout. We connect the workflow, and card and bank details never pass through us."),
            ("Do I need new accounting or payment software?", "Usually not. We connect to the accounting software and payment processor you already use. If something is missing, we recommend an option that fits your size and budget."),
            ("What does it cost?", "Prices are set per engagement. The free consultation is the place to start."),
            ("How do we start?", "With a free consultation about how you bill and collect today, then one service line run side by side with your current process."),
        ],
        "cta_title": "Less chasing, a clearer picture of who owes what",
        "cta_text": "In a free, no-obligation consultation, we'll look at how you bill and collect today and show you what could be automated first.",
    },
]

RIBBON = ('  <div style="position:fixed;bottom:16px;left:16px;z-index:999;background:#f59e0b;color:#111827;'
          'font:700 13px/1 system-ui;padding:10px 14px;border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,.3)">'
          'DRAFT PREVIEW: not live</div>\n')


def page_file(slug):
    return f"{slug}-preview.html" if PREVIEW else f"{slug}.html"


def icon(name):
    return (f'<svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="{ICONS[name]}"/></svg>')


def text(s):
    """Plain text for JSON-LD and meta (unescape entities, strip span tags)."""
    return html.unescape(s.replace("<span>", "").replace("</span>", ""))


def render(p):
    home_url = "index-preview.html" if PREVIEW else "/"
    contact_url = "index-preview.html#contact" if PREVIEW else "/#contact"
    process_url = "index-preview.html#process" if PREVIEW else "/#process"
    l2c_url = "index-preview.html#l2c" if PREVIEW else "/#l2c"

    url = f"{SITE}/{p['slug']}.html"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "@id": f"{url}#service",
                "name": p["service_name"],
                "serviceType": p["service_type"],
                "description": p["service_desc"],
                "url": url,
                "provider": {"@id": f"{SITE}/#business"},
                "areaServed": [
                    {"@type": "AdministrativeArea", "name": "St. Louis, MO"},
                    {"@type": "Country", "name": "United States"},
                ],
                "audience": {"@type": "BusinessAudience", "audienceType": "Businesses"},
                "priceRange": "$$",
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": p["service_name"], "item": url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in p["faq"]
                ],
            },
        ],
    }
    ld_json = json.dumps(ld, indent=2, ensure_ascii=False).replace("</", "<\\/")
    pain = "\n".join(f"          <div><h3>{t}</h3><p>{d}</p></div>" for t, d in p["pain"])
    cards = "\n".join(
        f'          <article class="card">\n            <div class="ico" aria-hidden="true">{icon(i)}</div>\n'
        f"            <h3>{t}</h3>\n            <p>{d}</p>\n          </article>"
        for i, t, d in p["cards"]
    )
    flow = "\n".join(
        f'          <li><p class="n">Step {n}</p><h3>{t}</h3><p>{d}</p></li>'
        for n, (t, d) in enumerate(p["flow"], 1)
    )
    control = "\n".join(f"            <li><strong>{t}</strong> {d}</li>" for t, d in p["control"])
    tools = "".join(f"<li>{t}</li>" for t in p["tools"])
    faq = "\n".join(
        f"          <details>\n            <summary>{html.escape(q, quote=False)}</summary>\n"
        f"            <p>{html.escape(a, quote=False)}</p>\n          </details>"
        for q, a in p["faq"]
    )
    related = []
    for o in PAGES:
        if o["slug"] == p["slug"]:
            related.append(f'          <a class="cur" aria-current="page" href="{page_file(o["slug"])}"><p class="rs">{o["stage"]}</p>'
                           f'<strong>{o["nav_name"]}</strong>You are here</a>')
        else:
            related.append(f'          <a href="{page_file(o["slug"])}"><p class="rs">{o["stage"]}</p>'
                           f'<strong>{o["nav_name"]}</strong>Learn more &rarr;</a>')
    related = "\n".join(related)
    svc_footer = " &middot; ".join(f'<a href="{page_file(o["slug"])}">{o["nav_name"]}</a>' for o in PAGES)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <!-- Google tag (gtag.js) → Google Analytics 4 -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-FC32SBT1V7"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-FC32SBT1V7');
  </script>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- Generated by tools/build-service-pages.py: edit the copy there, not here. -->
  <title>{html.escape(p['title'])}</title>
  <meta name="description" content="{html.escape(p['description'])}">
  <meta name="robots" content="{'noindex, nofollow' if PREVIEW else 'index, follow, max-image-preview:large'}">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="favicon.ico?v=3" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png?v=3">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v=2">
  <meta name="theme-color" content="#0f172a">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(p['og_title'])}">
  <meta property="og:description" content="{html.escape(p['og_description'])}">
  <meta property="og:image" content="{SITE}/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="legal.css">
  <link rel="stylesheet" href="service.css">
  <script type="application/ld+json">
{ld_json}
  </script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <nav aria-label="Main Navigation">
    <div class="nav-container">
      <a href="{home_url}" class="brand" aria-label="Agla Consulting home">
        <picture><source srcset="agla-footprint-logo-nav.webp" type="image/webp"><img src="agla-footprint-logo-nav.png" alt="Agla Consulting, LLC" width="155" height="52"></picture>
      </a>
      <a href="{contact_url}" class="btn-nav">Book a Free Consultation</a>
    </div>
  </nav>

  <main id="main" class="svc">
    <section class="svc-hero">
      <div class="wrap">
        <p class="crumb"><a href="{home_url}">Home</a> / {p['service_name'].replace('&', '&amp;')}</p>
        <p class="eyebrow">{p['eyebrow']}</p>
        <h1>{p['h1']}</h1>
        <p class="lead">{p['lead']}</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="{contact_url}">Book a Free Consultation</a>
          <a class="btn btn-ghost" href="#how">See how it works</a>
        </div>
      </div>
    </section>

    <section class="band" aria-labelledby="pain-title">
      <div class="wrap">
        <h2 id="pain-title">{p['pain_title']}</h2>
        <p class="sub">{p['pain_sub']}</p>
        <div class="pain">
{pain}
        </div>
      </div>
    </section>

    <section class="band gray" aria-labelledby="what-title">
      <div class="wrap">
        <h2 id="what-title">{p['cards_title']}</h2>
        <p class="sub">{p['cards_sub']}</p>
        <div class="cards">
{cards}
        </div>
      </div>
    </section>

    <section class="band" id="how" aria-labelledby="how-title">
      <div class="wrap">
        <h2 id="how-title">How it works</h2>
        <p class="sub">{p['flow_sub']}</p>
        <ol class="flow">
{flow}
        </ol>
      </div>
    </section>

    <section class="band gray" aria-labelledby="control-title">
      <div class="wrap two">
        <div>
          <h2 id="control-title">You stay in control</h2>
          <ul class="checks">
{control}
          </ul>
        </div>
        <div>
          <h2>Works with what you already use</h2>
          <ul class="tools" aria-label="Tools it connects to">
            {tools}
          </ul>
          <h3 style="color:#0f172a;margin-bottom:8px;">A good fit for</h3>
          <p class="who">{GOOD_FIT}</p>
        </div>
      </div>
    </section>

    <section class="band" aria-labelledby="start-title">
      <div class="wrap">
        <h2 id="start-title">Getting started</h2>
        <p class="sub">{p['start_sub']} <a href="{process_url}">See how engagements work</a>.</p>
        <div class="faq">
{faq}
        </div>
      </div>
    </section>

    <section class="band gray" aria-labelledby="related-title">
      <div class="wrap">
        <h2 id="related-title">Automate the whole Lead-to-Cash lifecycle</h2>
        <p class="sub">Each service works on its own, and they're designed to hand off to each other. <a href="{l2c_url}">See the full lifecycle</a>.</p>
        <div class="related">
{related}
        </div>
      </div>
    </section>

    <section class="svc-cta" aria-labelledby="cta-title">
      <div class="wrap">
        <h2 id="cta-title">{p['cta_title']}</h2>
        <p>{p['cta_text']}</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="{contact_url}">Book a Free Consultation</a>
        </div>
        <p style="margin-top:20px;">Or call <a class="text-link" href="tel:+16363294961">(636) 329-4961</a></p>
      </div>
    </section>
  </main>

  <footer>
    <p><a href="{home_url}">Home</a> &middot; <a href="{l2c_url}">Lead-to-Cash</a> &middot; <a href="{process_url}">How It Works</a> &middot; <a href="{contact_url}">Contact</a></p>
    <p>{svc_footer} &middot; <a href="slow-lead-follow-up-costs-jobs.html">Article: Slow Lead Follow-Up</a> &middot; <a href="how-often-to-follow-up-on-a-quote.html">Article: Quote Follow-Up</a> &middot; <a href="how-to-measure-speed-to-lead.html">Article: Measure Speed to Lead</a></p>
    <p><a href="privacy.html">Privacy Policy</a> &middot; <a href="terms.html">Terms of Use</a> &middot; <a href="accessibility.html">Accessibility</a></p>
    <p>&copy; 2026 Agla Consulting LLC &middot; St. Louis-based &middot; Remote nationwide</p>
  </footer>

  <script src="track.js" defer></script>
{RIBBON if PREVIEW else ''}</body>
</html>
"""


if __name__ == "__main__":
    for p in PAGES:
        out = page_file(p["slug"])
        with open(out, "w") as f:
            f.write(render(p))
        print("wrote", out)
