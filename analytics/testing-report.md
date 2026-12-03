# Tracking test report — digitaltalha.com

- Date: 2026-12-03
- Tested: GTM-NMMW3MLB **workspace 9 draft** (not published) + `assets/site.js` from branch `tracking-setup` (commit 53198c9)
- GA4: property Digitaltalha (538692685), stream 14931147445, G-18YDLS8R8X

## How it was tested
- GTM Preview / Tag Assistant could not connect: it opens the site in a popup, and the built-in browser blocks popups that are not started by a user click (tried twice, including after the owner clicked Retry).
- Instead: a local copy of the built site (`dist/` + new `site.js`) was served on `localhost:8765` with the **draft** container loaded through the GTM preview environment (`gtm_preview=env-6`). `/api/enquiry.php` was a local mock that could answer success, rejection or a non-JSON outage. No real enquiry was sent.
- Evidence = the GA4 requests (`/g/collect`) the draft container actually sent, decoded in the browser, plus GA4 Realtime.
- Test hits went to the live GA4 property (hostname `localhost`). They are not in debug mode, so they do not show in DebugView; they do show in Realtime. Test data: 1 generate_lead, 2 form_error, 1 form_start, about 5 cta_click, 3 contact clicks.

## Results
| Test | Action | GA4 hit sent (event + params) | Result |
|---|---|---|---|
| T-02 cta_click | `/seo/` hero "Discuss my SEO" | cta_click · cta_id=book_seo_consultation · cta_location=hero · service_name=seo | Pass |
| T-02 cta_click | `/seo/` header button | cta_click · cta_id=book_consultation · cta_location=header · service_name=seo | Pass |
| T-02 cta_click | hospital case study "Discuss your website" | dataLayer: cta_id=discuss_website · cta_location=content · service_name=general | Pass (dataLayer; same tag as above) |
| T-03 form_start | Type in name field, then more fields | form_start · form_type=contact — once only per page | Pass |
| T-04 form_error | Server rejects (ok:false) | form_error · form_type=contact · error_category=server | Pass |
| T-04 form_error | Server returns HTML outage page | form_error · form_type=contact · error_category=unavailable | Pass |
| T-01 generate_lead | Server accepts (ok:true), service SEO | generate_lead · form_type=contact · service_name=seo — once | Pass |
| T-05 whatsapp_click | Test link `https://wa.me/…` (local copy only) | whatsapp_click · contact_method=whatsapp | Pass |
| T-06 phone_click | Test link `tel:` | phone_click · contact_method=phone | Pass |
| T-07 email_click | Test link `mailto:` | email_click · contact_method=email | Pass |
| Enhanced measurement | Form start/submit on contact page | No `form_start`/`form_submit` from enhanced measurement (Form interactions off in draft) | Pass |
| No PII | All hits | Only fixed values; no name/email/phone/message in any hit | Pass |
| GA4 Realtime | After tests | cta_click, form_error, email_click, page_view… received | Pass |
| SEO consultation trigger | cta_id=book_seo_consultation | No tag uses it yet (reserved for Ads/Meta), so nothing to observe | Not testable yet |
| Unit tests | `node scripts/check-interactions.mjs` (earlier) | All pass | Pass |

## Not done / limits
- **Key event:** GA4 only lets you star an event after it appears in Admin → Events (can take up to 24 h). `generate_lead` was not listed yet. To do: star it, then set counting to "Once per session".
- **Live check (2026-12-03, after release):** cta_click (header + hero on `/seo/`) and form_start (`/contact/`, once, no enhanced-measurement form events) confirmed on digitaltalha.com with GTM v9. generate_lead was not submitted live (it would send a real enquiry); the first real lead will confirm it.
- DebugView not used (see above). Tag Assistant needs a user-opened popup or the Tag Assistant extension.
