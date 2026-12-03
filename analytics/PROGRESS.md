# Tracking project progress
- Client slug / profile: clients/digitaltalha/profile.md (skill folder)
- Target hostname / platform / repo + branch: digitaltalha.com · custom static (Python build) on Cloudflare Pages · talhaalamo89-maker/DigitalTalha_website, branch `tracking-setup` (local only, not pushed)
- Mode: full
- Current live commit / GTM version: main 99d3152 (deployed 2026-12-03) · GTM v9 "v9 - GA4 lead, CTA, form and contact-click events" (published 2026-12-03)
- Last updated: 2026-12-03
- Current stage: 7 — released; live checks passed; key event pending
- Approved scope: GA4 only (plan "Approve all", 2026-12-03). Release approved 2026-12-03 ("Yes, release").
- Next exact action: when `generate_lead` shows in GA4 Admin → Events (up to 24 h after the first real lead), star it as a key event and set counting to "Once per session".
- Blockers / owner action: key event waits on GA4 listing `generate_lead`
- Account access: built-in browser, Google account Talha Alam (authuser=1)
- Last health check / next health check: — / 1 week after release

| Workstream | Status | Evidence / output | Approval |
|---|---|---|---|
| 1 Audit | done | analytics/tracking-audit.md | 2026-12-03 |
| 2 Measurement plan | done | analytics/event-schema.json (validated) | 2026-12-03 "Approve all" |
| 3 Website / CMS | live | assets/site.js, scripts/check-interactions.mjs — main 99d3152 | 2026-12-03 |
| 4 GTM | live (v9) | see Changes | 2026-12-03 |
| 5 GA4 | done except key event | see Changes | 2026-12-03 |
| 6 Clarity | not in scope | | |
| 7 QA / release | released; live checks passed | analytics/testing-report.md | 2026-12-03 |
| 8 Reporting | not in scope | | |
| 9 Documentation / handover | in progress | this file | |
| Ads add-on (optional) | not in scope | triggers ready for later | |

## Decisions and approvals
| Date | Scope / decision | Approved by (source) |
|---|---|---|
| 2026-12-03 | Audit + plan; GA4 only; branch `tracking-setup`; no push/merge/publish without approval | Owner (chat) |
| 2026-12-03 | Measurement plan, GA4 + GTM setting changes, keep deleted unused trigger ("Approve all") | Owner (chat) |
| 2026-12-03 | Release: merge tracking-setup to main (fast-forward e76d8be→99d3152, pushed) and publish GTM v9 | Owner (chat, "Yes, release") |

## Changes, versions, rollback
**Website (live on main since 99d3152)**
- `assets/site.js`: dataLayer events generate_lead {form_type, service_name}, cta_click {cta_id, cta_location, service_name}, form_start {form_type}, form_error {form_type, error_category}. Rollback: revert the commit.

**GTM v9 (published 2026-12-03; 22 added, 2 modified, 1 deleted)**
- Deleted (pre-existing): trigger "click here button Trigger" (unused).
- Built-in variables: Click URL, Click Classes.
- Variables: DLV - form_type, DLV - service_name, DLV - cta_id, DLV - cta_location, DLV - error_category.
- Triggers: Trigger - CE - generate_lead / cta_click / cta_click - SEO consultation (cta_id = book_seo_consultation) / form_start / form_error; Trigger - Click - WhatsApp / Phone / Email (Just Links).
- Tags (GA4 Event, {{GA4 ID_2 Variable}}): GA4 - Event - generate_lead, cta_click, form_start, form_error, whatsapp_click, phone_click, email_click.
- Container settings: user-provided data → "Automatically detect user-provided data" unticked; automatic event detection → Form interactions off.
- Rollback: GTM → Versions → v8 → Publish.

**GA4 (live now)**
- Enhanced measurement: Form interactions off (stream 14931147445). Rollback: toggle on.
- Custom dimensions (event): Service name, CTA ID, CTA location, Form type, Contact method. Rollback: archive.
- Search Console link: https://digitaltalha.com/ (URL prefix) → stream digitaltalha.com. Rollback: delete link.
- Pending: key event generate_lead (once per session).

**Published GTM version**
- Name: `v9 - GA4 lead, CTA, form and contact-click events`
- Description: `GA4 event tags for generate_lead, cta_click, form_start, form_error, whatsapp/phone/email clicks from site dataLayer + Just Links triggers. Reusable CE triggers (incl. SEO consultation) for future Ads/Meta tags. Turned off auto user-provided data detection and Form interactions detection. Removed unused "click here button Trigger". Needs site.js from tracking-setup (53198c9) on main.`

## Tests and evidence
- analytics/testing-report.md (all 10 event tests pass on the draft; key event pending).
- Live 2026-12-03 (digitaltalha.com, GTM v9 + new site.js): `/seo/` cta_click header → book_consultation/header/seo and hero → book_seo_consultation/hero/seo sent to GA4; `/contact/` typing → one form_start (form_type=contact), no enhanced-measurement form events. Form not submitted (would send a real enquiry) — generate_lead on live will be confirmed by the first real lead.
- Note: site.js is cached up to 4 h (max-age=14400), so returning visitors may run the old code until then (old generate_lead params → empty form_type/service_name for that window).

## Next session handoff
- Resume at: star generate_lead as key event (once per session) when it appears in GA4 Admin → Events; then 1-week health check (lead counts vs. emails received, no duplicates).
