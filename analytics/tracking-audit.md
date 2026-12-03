# Tracking audit — digitaltalha.com

- Date: 2026-12-03
- Client profile: `clients/digitaltalha` (skill) · Mode: **Full** (custom code, code changes likely)
- Repo: talhaalamo89-maker/DigitalTalha_website, audited at `main` e76d8be
- Deploy: GitHub Actions → Cloudflare Pages. Push to `main` deploys production; `pages-cms` and `content/**` deploy preview; `tracking-setup` is not in the deploy list.

## What exists (verified)
| Item | Finding | Evidence |
|---|---|---|
| Tag install | GTM-NMMW3MLB only, injected by `scripts/build.py` `tracking()`; loads only on `digitaltalha.com` / `www.`; removed in `SITE_NOINDEX` builds | source + live HTML of all 14 sitemap pages |
| Hardcoded gtag / GA4 / other pixels | None in source or live HTML | grep + `scan_site.py` |
| Runtime hits (homepage) | 1× gtm.js, 1× GA4 page_view to G-18YDLS8R8X, no gtag.js, no duplicates | built-in browser, resource timing |
| Other analytics | Cloudflare Web Analytics beacon (added by Cloudflare, not GA4) | live runtime |
| Published GTM version | v8; Google tag for **G-18YDLS8R8X** | public gtm.js |
| Enhanced measurement (published config) | page views + history changes, scrolls, outbound clicks, site search, video, file downloads, **form interactions** — all on | gtm.js |
| User-provided data | **Automatic collection ON** (email, phone, address detection) | gtm.js `__ogt_1p_data_v2` |
| Google signals | off in all regions; email redaction on | gtm.js |
| Key events | purchase, qualify_lead, close_convert_lead (defaults). `generate_lead` **not** a key event | gtm.js conversion rules |
| dataLayer | `assets/site.js` pushes `generate_lead {form_id, service}` after backend `ok` | source, tests in `scripts/check-interactions.mjs` |
| Conversion routes | One form: `/contact/` `#enquiry` (POST /api/enquiry.php, JSON) | live HTML |
| WhatsApp / phone / email links | **None** on any page (contact form is the only public route since commit 76ef227) | live HTML of all sitemap pages |
| Main CTAs | "Book a free consultation" (header + hero/sections, all pages), "Book an SEO consultation" ×2 on `/seo/` (Siliguri SEO page), "Discuss your website" on hospital case study — all link to `/contact/` | live HTML |
| Consent | No banner, no Consent Mode defaults (gcd = not set) | runtime |

## What is broken
- `generate_lead` is pushed to the dataLayer but no GTM tag sends it to GA4 → **form leads are not tracked today**.
- `service` value is the raw label (`SEO`, `Google Ads`…) and param names don't match GA4 conventions (`service_name`, `form_type`).

## What is missing / risky
- No CTA click, contact-click or form diagnostics events.
- Enhanced measurement `form_submit` fires on submit attempts (even failed ones) → confusing next to `generate_lead`.
- Automatic user-provided data collection is on without an approved Enhanced Conversions plan (PII risk).
- No consent approach yet (needed before Meta Pixel / Google Ads remarketing).

## Account UI checks (built-in browser, signed in as Talha Alam, 2026-12-03)
| Item | Finding |
|---|---|
| GTM | Account "digitalTalha" → container "digitaltalha.com" GTM-NMMW3MLB (internal id 245591396), workspace 9. Live = v8 (13 Nov 2026). Other containers seen (not touched): gtmpractice, demo, shop. No hospital container in this login. |
| GTM unpublished change | 1 change: trigger **"click here button Trigger" deleted** (20 days ago). It was a link-click trigger used by no tag; deleting it only removes an unused listener. |
| GTM contents | Tag "GA4 - Google Tag - All Pages" (Google Analytics type, All Pages) → `{{GA4 ID_2 Variable}}` constant = **G-18YDLS8R8X**. Built-in vars: Click ID, Click Text, Event, Page Hostname, Page Path, Page URL, Referrer. |
| GA4 | Account "GTM practice account" (393432415) → property "Digitaltalha" (538692685) → web stream digitaltalha.com, ID 14931147445, G-18YDLS8R8X, data flowing (7 users / 18 views last 7 days) |
| Enhanced measurement | Page views, scrolls, outbound clicks + 4 more (matches gtm.js: site search, video, downloads, form interactions) |
| Events last 28 days | first_visit, session_start, user_engagement, page_view, scroll, form_start. No generate_lead / form_submit. |
| Key events | close_convert_lead, purchase, qualify_lead (defaults). generate_lead not marked. |
| Data retention | 14 months ✓ |
| Google signals | Off |
| User-provided data collection (property) | Off — but GTM Google tag still has automatic detection configured |
| Custom dimensions | None |
| Data filters | "Internal Traffic" exclude filter in **Testing** state (not active) |
| Search Console link | **None** |

Not checked: unwanted referrals, internal-traffic IP rules, consent settings page.
