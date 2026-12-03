# Tracking project progress
- Client slug / profile: clients/digitaltalha/profile.md (skill folder)
- Target hostname / platform / repo + branch: digitaltalha.com · custom static (Python build) on Cloudflare Pages · talhaalamo89-maker/DigitalTalha_website, branch `tracking-setup` (local only, not pushed)
- Mode: full
- Current live commit / GTM version: main e76d8be · GTM v8 (published). Workspace 9 has the new setup, **not published**.
- Last updated: 2026-12-03
- Current stage: 7 — QA done on draft; waiting for owner approval to release
- Approved scope: GA4 only (plan "Approve all", 2026-12-03). No push/merge/publish without approval.
- Next exact action: owner approves → (1) push `tracking-setup` and merge to `main` (deploys site.js), (2) submit GTM workspace 9, (3) live test, (4) star `generate_lead` as key event (once per session) when it shows in GA4 Admin → Events.
- Blockers / owner action: release approval; key event needs `generate_lead` to appear in GA4 (up to 24 h)
- Account access: built-in browser, Google account Talha Alam (authuser=1)
- Last health check / next health check: — / 1 week after release

| Workstream | Status | Evidence / output | Approval |
|---|---|---|---|
| 1 Audit | done | analytics/tracking-audit.md | 2026-12-03 |
| 2 Measurement plan | done | analytics/event-schema.json (validated) | 2026-12-03 "Approve all" |
| 3 Website / CMS | done (branch only) | assets/site.js, scripts/check-interactions.mjs — commit 53198c9 | release pending |
| 4 GTM | done in workspace 9 (unpublished) | see Changes | publish pending |
| 5 GA4 | done except key event | see Changes | 2026-12-03 |
| 6 Clarity | not in scope | | |
| 7 QA / release | QA done on draft; release pending | analytics/testing-report.md | pending |
| 8 Reporting | not in scope | | |
| 9 Documentation / handover | in progress | this file | |
| Ads add-on (optional) | not in scope | triggers ready for later | |

## Decisions and approvals
| Date | Scope / decision | Approved by (source) |
|---|---|---|
| 2026-12-03 | Audit + plan; GA4 only; branch `tracking-setup`; no push/merge/publish without approval | Owner (chat) |
| 2026-12-03 | Measurement plan, GA4 + GTM setting changes, keep deleted unused trigger ("Approve all") | Owner (chat) |

## Changes, versions, rollback
**Website (branch `tracking-setup`, commit 53198c9, not deployed)**
- `assets/site.js`: dataLayer events generate_lead {form_type, service_name}, cta_click {cta_id, cta_location, service_name}, form_start {form_type}, form_error {form_type, error_category}. Rollback: revert the commit.

**GTM workspace 9 (unpublished, 25 changes)**
- Deleted (pre-existing): trigger "click here button Trigger" (unused).
- Built-in variables: Click URL, Click Classes.
- Variables: DLV - form_type, DLV - service_name, DLV - cta_id, DLV - cta_location, DLV - error_category.
- Triggers: Trigger - CE - generate_lead / cta_click / cta_click - SEO consultation (cta_id = book_seo_consultation) / form_start / form_error; Trigger - Click - WhatsApp / Phone / Email (Just Links).
- Tags (GA4 Event, {{GA4 ID_2 Variable}}): GA4 - Event - generate_lead, cta_click, form_start, form_error, whatsapp_click, phone_click, email_click.
- Container settings: user-provided data → "Automatically detect user-provided data" unticked; automatic event detection → Form interactions off.
- Rollback: after publishing, re-publish v8 from Versions.

**GA4 (live now)**
- Enhanced measurement: Form interactions off (stream 14931147445). Rollback: toggle on.
- Custom dimensions (event): Service name, CTA ID, CTA location, Form type, Contact method. Rollback: archive.
- Search Console link: https://digitaltalha.com/ (URL prefix) → stream digitaltalha.com. Rollback: delete link.
- Pending: key event generate_lead (once per session).

**Suggested GTM version**
- Name: `v9 - GA4 lead, CTA, form and contact-click events`
- Description: `GA4 event tags for generate_lead, cta_click, form_start, form_error, whatsapp/phone/email clicks from site dataLayer + Just Links triggers. Reusable CE triggers (incl. SEO consultation) for future Ads/Meta tags. Turned off auto user-provided data detection and Form interactions detection. Removed unused "click here button Trigger". Needs site.js from tracking-setup (53198c9) on main.`

## Tests and evidence
- analytics/testing-report.md (all 10 event tests pass on the draft; key event pending).

## Next session handoff
- Resume at: release approval. Order: merge site code first (generate_lead with new params), then publish GTM v9 (old site code still pushes generate_lead, but with old param names — harmless, params would be empty).
- After release: live test on /contact/ and /seo/, then star generate_lead in GA4 Admin → Events and set "Once per session".
