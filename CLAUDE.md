# Notes for Claude: clearberth.app website

## Station name fixes: re-apply after ANY rebuild of train / route / station pages

On 11 Nov 2026 the station name "Jammutavi" was changed by hand to "Jammu Tawi" (two words) in all 671 HTML pages, because people search "Jammu Tawi". The script that generates these pages was NOT changed.

Whenever the train, route or station pages are rebuilt or regenerated:
1. Make the generator output "Jammu Tawi" (display text only), or re-run the replacement on the output:
   `grep -rlZ "Jammutavi" . --exclude-dir=.git --include=*.html | xargs -0 sed -i 's/Jammutavi/Jammu Tawi/g'`
2. Do NOT change the URLs. They stay lowercase `jammutavi` (e.g. /route/jammutavi-to-new-delhi/) so no page gives a 404.
3. Check: `grep -ro "Jammutavi" . --exclude-dir=.git | wc -l` must be 0.

Same for "Sri Nagar": on 11 Nov 2026 it was changed by hand to "Srinagar" (one word) in all pages. Re-apply after any rebuild:
   `grep -rlZ "Sri Nagar" . --exclude-dir=.git --include=*.html | xargs -0 sed -i 's/Sri Nagar/Srinagar/g'`

## Trains added by hand: keep them after ANY rebuild

On 11 Nov 2026 three trains that start at Jammu Tawi were missing (their pages gave 404) and were added by hand, using ClearBerth's own timetable data (the web-check function, action "live"):
- 12588 Gorakhpur Amarnath Express (Jammu Tawi to Gorakhpur Jn)
- 19028 Bandra Terminus Vivek Express (Jammu Tawi to Bandra Terminus)
- 22706 Jammu Tawi - Tirupati Humsafar Express (Jammu Tawi to Tirupati)

Added: /train/<no>/ and /hi/train/<no>/ pages, rows on 61 station pages and 93 route pages along their routes, links on /train/, and sitemap entries.
If the pages are rebuilt, make sure the generator includes these three trains (add them to its train list), or they will disappear again and give 404s.

## Internal links: re-run after ANY rebuild of train / route / station / guide pages

On 13 Nov 2026 `tools/add_internal_links.py` added internal links so Google can find unindexed pages: guide links on train, Hindi train, route, station and hub pages and between guides; station links in every train timetable; links to routes that no train page linked to; English <-> Hindi links between the two versions of a train page. The page generators were NOT changed, so a rebuild removes these links. After any rebuild run:
   `python3 tools/add_internal_links.py --write`
It skips what is already there, so running it twice is safe.

## Train page banners: re-run after ANY rebuild of the train pages

On 13 Nov 2026 `tools/add_train_banners.py` put a banner image (made by the site owner, saved as /shots/train-banner-1.jpg to 6.jpg) under the first paragraph of every /train/<number>/ page, rotating 1,2,3,4,5,6,1,2... in train-number order. The same banners are on the Hindi /hi/train/<number>/ pages (same banner as the English page) and on the /train/ list page (banner 1). The generators were NOT changed, so a rebuild removes the banners. After any rebuild run:
   `python3 tools/add_train_banners.py --write`
It skips pages that already have one.

## Regional sections on station pages: re-run after ANY rebuild of the station pages

On 13 Nov 2026 `tools/add_region_sections.py` added a regional section (the owner's photo with a white box, an India map with the state highlighted, short text, in the style of Amtrak's regional pages) to 488 station pages in Rajasthan, Uttar Pradesh, Odisha, West Bengal, Chhattisgarh, Kerala, Maharashtra, Telangana, Tamil Nadu, Andhra Pradesh, Jammu & Kashmir, Karnataka, Madhya Pradesh, Punjab, Gujarat, Haryana, Bihar, Jharkhand, Himachal Pradesh, Arunachal Pradesh, Manipur, Nagaland, Uttarakhand and Assam, right under the breadcrumb at the top. Station-to-state list: `tools/_station_states.json`. Map: `/shots/india-map.svg`. Photos: `/shots/region-*.jpg`. The generators were NOT changed, so a rebuild removes them. After any rebuild run:
   `python3 tools/add_region_sections.py --write`
Safe to run twice (it replaces its own block). Station pages only, on the owner's instruction.

## Stations added by hand: Naharlagun (NHLN), Gumto (GMTO), Ramnagar (RMR) and Shokhuvi (SKHV)

On 13 Nov 2026 `tools/add_northeast_stations.py` created /station/nhln/ and /station/gmto/ (Arunachal Pradesh) , /station/rmr/ (Uttarakhand, Jim Corbett) and /station/skhv/ (Nagaland; the timetable data spells it Sukhovi, the page says Shokhuvi on the owner's instruction), built from the timetables on the /train/ pages, so the Arunachal regional section has pages. The owner also asked for Jiribam, Vangaichungpao, Khongsang, Ranigaidinliu, Thingou (Manipur) , Bhalukpong: no /train/ page lists them, so no page was made. build_station_pages.py only rewrites existing pages, so these two survive a rebuild; re-run `python3 tools/add_northeast_stations.py --write`, then add_region_sections.py and add_internal_links.py, if they are lost.

## Lock-screen alerts block on Train kahan hai and PNR status pages

On 17 Nov 2026 `tools/add_lock_promo.py` put a lock-screen alerts block (lock-card image, ₹29 line, buttons to /lock-screen-train-alerts/ and /#get-app) between the lead paragraph and the checker on /train-kahan-hai/, /pnr-status/ and /hi/pnr-status/ (these are the Google Ads landing pages). On 20 Nov 2026 the PNR pages' block was changed to the PNR lock-screen notification (/shots/lock-pnr-en.webp, ₹29 per PNR), linking to a new PNR section (`<!--pnrlock-->`, id="pnr", with the PNR check-timing table taken from check-alerts/index.ts) on /lock-screen-train-alerts/ and its Hindi version. If the PNR check cadence in check-alerts changes, update that table in tools/add_lock_promo.py. The PNR section also has the owner's real screenshots (PNR numbers blurred): /shots/pnr-iphone-confirmed.webp, /shots/pnr-app-check.webp (check-PNR screen, left) and /shots/pnr-app-result-rlwl8-zoom.webp (result screen, right, with RLWL - 8 ringed in red, an enlarged copy beside it and an arrow; made by drawing on IMG_1960; owner's current-app screenshots, 20 Nov 2026), and /shots/pnr-android.webp, an Android notification panel drawn in the style of the owner's Android photo using the real PNR Update text. If those pages are rebuilt, run:
   `python3 tools/add_lock_promo.py --write`
Safe to run twice (it replaces its own block).

## State templates on station and train pages: re-run after ANY rebuild

On 19 Nov 2026 `tools/add_state_templates.py` gave each of the 23 states its own accent colour, and added a highlighted note on station pages ("Got a photo of a famous landmark in your city, or of your station? Message us on X at @ClearBerthApp...") under the regional section. Train pages whose first station is in one of those states got "States on this route", "Tatkal for <no>" and the start state's regional section. Delhi, Mumbai, Kolkata and Chennai stations get a city banner instead (below). The generators were NOT changed, so after any rebuild run, in this order:
   `python3 tools/add_region_sections.py --write && python3 tools/add_state_templates.py --state ALL --write && python3 tools/add_metro_sections.py --write`
Safe to run twice (each replaces its own blocks).

## City banners for Delhi, Mumbai, Kolkata, Chennai (19 Nov 2026)

`tools/add_metro_sections.py` puts a coloured city banner (counts from our timetables) and cards for all of that city's stations on 26 station pages (the list of stations per city is in the script), replacing the state photo section there, and on the 510 train pages that start in those cities (with "States on this route" and "Tatkal"). It must run LAST, after add_region_sections.py and add_state_templates.py (command above), or those put the state blocks back.

## Guide photos (19 Nov 2026)

Each of the 8 guides has the owner's photo under the "Last checked" line (`<!--ghero-->` block, /shots/guide-<slug>.webp and -m.webp), also used as its og:image.

## 25 guides (19 Nov 2026)

`tools/build_guides_batch3.py` added 17 guides (25 in all), facts only from IRCTC, Indian Railways, Railway Board and PIB pages cited on each. It also adds them to /guides/ and the sitemap. The 8 older guides come from build_more_guides.py and earlier scripts; do not re-run build_more_guides.py, it would drop the guide photos on the cancel and VIKALP guides. After adding or removing a guide, refresh the guide link lists on every page:
   `python3 tools/add_internal_links.py --write --refresh-guides`
On 20 Nov 2026 the owner's photos were added to these 17 guides by `tools/add_guide_photos.py` (`<!--ghero-->` block, /shots/guide-<slug>.webp, also the og:image). build_guides_batch3.py writes the pages without photos, so after re-running it run:
   `python3 tools/add_guide_photos.py && python3 tools/add_internal_links.py --write --refresh-guides`

## Thumbnails on /guides/ (20 Nov 2026)

`tools/add_guide_thumbs.py` adds a small photo (/shots/guide-<slug>-t.webp, cropped from the guide photo) on the right of each card on /guides/. Re-run after adding a guide or changing a guide photo:
   `python3 tools/add_guide_thumbs.py`

## Google Ads website conversion on every page (21 Nov 2026)

`tools/add_ads_conversion.py` adds the Google Ads tag (AW-18479728139) after the GA4 config on every page, plus a click listener: a tap on any App Store / Google Play link sends the GA4 event `store_click` ({store: app_store | google_play}) and the Google Ads conversion "Website: App Store or Google Play tap" (send_to AW-18479728139/-2OGCNGux7wdEIuM6etE). The Search campaign is optimised on it. The generators were NOT changed, so after any rebuild run:
   `python3 tools/add_ads_conversion.py --write`
Safe to run twice (marker `/*adsconv*/`).

## Page-specific facts block on train, Hindi train, route and station pages (23 Nov 2026)

After AdSense rejected the site for low value content, `tools/add_unique_facts.py` added a `<!--uf-start-->`...`<!--uf-end-->` block of facts computed from ClearBerth's own timetable catalog to every /train/<no>/ and /hi/train/<no>/ page (stop-by-stop table with km, leg time, speed, halts, trains per stop, plus fastest/slowest leg, standing time, night stops, rank among trains on the same endpoints), every /route/ page (journey-time range, arrival spread, train types, stops most trains share, return trains, per-train speed table; it also fixes the wrong "X to Y at a glance" heading) and every /station/ page (arrivals by time of day, longest gap, typical halt, common next/previous stop, longest rides in and out). Needs the catalog (collect-trains export, 300 rows per page, saved as p0.json, p300.json ...). The generators were NOT changed, so after any rebuild run (after the other scripts):
   `python3 tools/add_unique_facts.py --catalog <dir> --write`
Safe to run twice (it replaces its own block).

## Extra facts in guides (27 Nov 2026)

`tools/add_guide_facts.py` adds sections found missing in a review against Indian Railways, IRCTC and PIB pages (cancel: waitlisted/RAC clerkage, GST, Vande Bharat Sleeper; dog: IRCTC pet booking; child: under 5 berth optional; RailMadad: 139 menu; concessions: general rules; luggage: brake van). The Divyangjan station-help section is in build_guides_batch3.py. After re-running a guide generator run:
   `python3 tools/add_guide_facts.py --write`
Safe to run twice (markers `<!--gf:id-->`).

## Short guide titles (27 Nov 2026)

`tools/shorten_guide_titles.py` sets the `<title>`, og:title and twitter:title of 28 guides to 60 characters or less (H1 and link lists keep the full title). The guide generators were NOT changed, so after re-running any guide generator run:
   `python3 tools/shorten_guide_titles.py --write`
Safe to run twice.

## Station / train finder in the home page footer (28 Nov 2026)

`tools/add_footer_finder.py --write` builds `/search-index.json` (every /train/<no>/ and /station/<code>/ page) and puts a search box ("Find your station or train", `<!--finder-start-->`) above "Track a popular train" in the footer of /index.html. Matches link to /station/<code>/ and /train/<no>/. Re-run it after any rebuild or when trains/stations are added (it refreshes the index and replaces its own block). Safe to run twice.

## Live search on the /train/ page (28 Nov 2026)

`tools/add_train_list_search.py --write` puts a "Search all trains" box (`<!--tsearch-start-->`) above the list of all trains on /train/index.html. It filters the list as the visitor types (number or name, any word order, no Enter). Re-run after any rebuild of /train/index.html; safe to run twice.

## FAQ markup on train, station and route pages (3 Dec 2026)

`tools/add_faq_schema.py --write` adds a visible "Questions about ..." section (`<!--faq-start-->`...`<!--faq-end-->`, right after the facts block) and FAQPage JSON-LD to every English /train/, /station/ and /route/ page (4,817 pages). Each answer is a paragraph already on the page (the `<!--uf-start-->` facts block), word for word, so the markup always matches visible text. Needs the facts block, so after any rebuild run it LAST, after add_unique_facts.py:
   `python3 tools/add_faq_schema.py --write`
Safe to run twice (replaces its own block).

## Home page text rewrite (6 Dec 2026)

After AdSense said "Low value content" again, /index.html was edited by hand (no generator): the repeated sample alert cards were reduced (the "Ticket confirmed, Coach S5, berth 34" card now appears once, in the hero), the "no banner ads" wording in the checker section was removed (ads are meant for the home page only), and three text sections were added before pricing: `#ticket-codes` (RAC, waitlist after chart, class and quota codes), `#booking-rules` (Tatkal times, 60-day window, monthly limits, refunds) and `#how-it-works` (PNR check timing, live alert cadence, stale-report rule, Book tab). The facts come from the guides and AGENTS.md. (Superseded on 17 Dec 2026: see "AdSense Auto ads on every page" below.) If the home page is rebuilt, keep these sections.

## Meta pixel on every page (16 Dec 2026)

`tools/add_meta_pixel.py` adds the Meta pixel 2617764882043785 before </head> on every page, plus a StoreClick event when someone taps an App Store or Google Play link. The generators were NOT changed, so after any rebuild run:
   `python3 tools/add_meta_pixel.py --write`
Safe to run twice (marker `<!--metapixel-->`).

## AdSense Auto ads on every page (17 Dec 2026)

AdSense was approved. On the owner's instruction ("if google wants to put ads on other pages then so be it") Auto ads were switched ON for clearberth.app in AdSense, which overrides the earlier "ads on the home page only" rule. `tools/add_adsense_auto.py` puts the AdSense script (ca-pub-8595461358711655, marker `<!--adsense-auto-->`) before </head> on every page, and makes the home page banners reuse it. The generators were NOT changed, so after any rebuild run:
   `python3 tools/add_adsense_auto.py --write`
Safe to run twice. The 3 manual banner units (slots 2889282866, 5978480631, 9718735893) stay on the home page. The rewarded gate still uses the test ad unit until the Ad Manager network (code 23412758096) is approved and a rewarded unit is made.

## How-to videos page and pop-up (26 Dec 2026)

/how-to-videos/ embeds the owner's YouTube how-to videos (Tatkal, Premium Tatkal, Ladies quota, Senior citizen lower berth). `tools/add_video_popup.py` puts a small card at the bottom of every page (`<!--vidpop-->`) pointing to that page, shown on arrival once per visit (not on /how-to-videos/ itself; Hindi text on lang="hi" pages). The generators were NOT changed, so after any rebuild run:
   `python3 tools/add_video_popup.py --write`
Safe to run twice. To add a video, add an iframe card to how-to-videos/index.html (and its ld+json entry).

## Lighthouse fixes (26 Dec 2026)

`tools/optimize_images.py --write` adds srcset (smaller copies shots/icon-96.png, google-play-badge-300.png, and on the home page book-320/560, pnr-320/560, lock-live-onboard-360/600, pnr-notif-220/360 .webp) and width/height on the store badges, on every page. Re-run after any rebuild (safe to run twice). On /index.html (by hand): darker text colours for contrast (#5C6382 for grey notes, #B33417 coral chip text, #CF3A18 coral buttons and active checker tab, #D10000 red icon, #CF3A18 coral icon), footer h5 -> h2 and finder h6 -> h3 (marked data-fh, same look), and the "Get the app" link moved out of the Journey stages tablist. The pop-up button is #CF3A18 too (tools/add_video_popup.py).

## Smaller stations list pages (26 Dec 2026)

About 2,093 stations appear in train timetables but have no /station/<code>/ page. On the owner's instruction they get ONE LINE each (not a page) on 4 A-Z list pages /stations/more-1/ .. /stations/more-4/, built by `tools/build_minor_stations.py --write` from the timetables and the "Km from start" column of the train pages' facts block: "<Station> (<CODE>) lies between <A> and <B>, about N km from <nearer one>", where A and B are the nearest stops on the same train that have their own station page. Anchors are the lowercase code (#nhgj). The home page finder (tools/add_footer_finder.py) now also indexes these stations: it shows "Where is <station>?" (link to its line) and up to 12 trains that stop there. After any rebuild of the train / station pages run, in this order:
   `python3 tools/build_minor_stations.py --write && python3 tools/add_footer_finder.py --write && python3 tools/optimize_images.py --write && python3 tools/add_video_popup.py --write`
(add_footer_finder.py now writes the finder headings as h2/h3 data-fh, matching the 26 Dec heading fix.) Each of the 4 pages has one of the owner's station photos at the top (shots/station-modern / classic / hilltown / tier3 .webp, with -640 copies), with a generic name written on the yellow station board; set in PHOTOS in build_minor_stations.py.

## Hindi website and language drop-down (27 Dec 2026)

The home page, About, Contact, Train kahan hai, /guides/ and all 33 guides have Hindi versions under /hi/ (written as everyday spoken Hindi in Devanagari, not word for word; numbers, fees, times and dates kept exactly as on the English page). They are built from the English pages by `tools/build_lang.py hi --write`, using the translations in `tools/i18n/hi/` (units.json: every text block, keyed by the English text with tags as ⟦n⟧ placeholders; attr_hi.json: alt/title/meta texts; js_hi.json: messages shown by the checker and finder scripts). A block with no translation stays in English and is listed when the script runs, so after editing an English page add the new text to units.json and re-run.
`tools/add_lang_switcher.py --write` puts a language drop-down ("🌐 भाषा / Language", marker `<!--langsw-->`, CSS `<!--langsw-css-->`) above the headline on the home page and above the breadcrumb on other pages (moved out of the header on 27 Dec 2026 because the AdSense top anchor ad covered it) on every page that exists in more than one language (English + /hi/ pages, including the 2,023 /hi/train/ pages) and writes the hreflang alternates. It lists only languages the page exists in; when a new language folder (bn, as, te, ta, ml, gu, mr, kn, pa) is added it shows up by itself.
Other tools run over every page, including /hi/ and /mr/, and some put English text back, so after ANY English page change or tool run, run LAST the command in "Marathi website" below.
The 38 /hi/ pages are in sitemap.xml.

## Marathi website (27 Dec 2026)

The same 38 pages also exist in Marathi under /mr/ (everyday spoken Marathi in Devanagari; numbers, fees, times and dates exactly as on the English page), built by `tools/build_lang.py mr --write` from `tools/i18n/mr/` (units.json, attr_mr.json, js_mr.json). There are no /mr/train/ pages, so the Marathi finder links to the English /train/ pages. The drop-down shows each language as "native name (English name)", e.g. "मराठी (Marathi)". The 38 /mr/ pages are in sitemap.xml. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Bengali website (28 Dec 2026)

The same 38 pages also exist in Bengali under /bn/ (everyday spoken Bengali; numbers, fees, times and dates exactly as on the English page), built by `tools/build_lang.py bn --write` from `tools/i18n/bn/` (units.json, attr_bn.json, js_bn.json). Like Marathi, there are no /bn/train/ pages. The 38 /bn/ pages are in sitemap.xml. The ₹29 ad-gate pop-up (index.html, train-kahan-hai, pnr-status) and the how-to video pop-up have Bengali text too. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Telugu website (28 Dec 2026)

The same 38 pages also exist in Telugu under /te/, built by `tools/build_lang.py te --write` from `tools/i18n/te/` (units.json, attr_te.json, js_te.json), like Bengali. No /te/train/ pages. In sitemap.xml. Ad-gate and video pop-up have Telugu text. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/build_lang.py te --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Gujarati website (29 Dec 2026)

The same 38 pages also exist in Gujarati under /gu/, built by `tools/build_lang.py gu --write` from `tools/i18n/gu/` (units.json, attr_gu.json, js_gu.json), like Telugu. No /gu/train/ pages. In sitemap.xml. Ad-gate and video pop-up have Gujarati text. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/build_lang.py te --write && python3 tools/build_lang.py gu --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Kannada website (29 Dec 2026)

The same 38 pages also exist in Kannada under /kn/, built by `tools/build_lang.py kn --write` from `tools/i18n/kn/` (units.json, attr_kn.json, js_kn.json), like Gujarati. No /kn/train/ pages. In sitemap.xml. Ad-gate and video pop-up have Kannada text. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/build_lang.py te --write && python3 tools/build_lang.py gu --write && python3 tools/build_lang.py kn --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Malayalam website (30 Dec 2026)

The same 38 pages also exist in Malayalam under /ml/, built by `tools/build_lang.py ml --write` from `tools/i18n/ml/` (units.json, attr_ml.json, js_ml.json), like Kannada. No /ml/train/ pages. In sitemap.xml. Ad-gate and video pop-up have Malayalam text. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/build_lang.py te --write && python3 tools/build_lang.py gu --write && python3 tools/build_lang.py kn --write && python3 tools/build_lang.py ml --write && python3 tools/add_video_popup.py --write && python3 tools/add_lang_switcher.py --write`

## Punjabi website (30 Dec 2026)

The same 38 pages also exist in Punjabi (Gurmukhi script) under /pa/, built by `tools/build_lang.py pa --write` from `tools/i18n/pa/` (units.json, attr_pa.json, js_pa.json), like Malayalam. No /pa/train/ pages. In sitemap.xml. Ad-gate and video pop-up have Punjabi text. Punjabi text uses the typographic apostrophe (’, as in ’ਤੇ), never the ASCII ', so it is safe inside the pages' single-quoted JS strings. After ANY English page change or tool run, run LAST, in this order:
   `python3 tools/build_lang.py hi --write && python3 tools/build_lang.py mr --write && python3 tools/build_lang.py bn --write && python3 tools/build_lang.py te --write && python3 tools/build_lang.py gu --write && python3 tools/build_lang.py kn --write && python3 tools/build_lang.py ml --write && python3 tools/build_lang.py pa --write && python3 tools/add_video_popup.py --write && python3 tools/add_video_link.py --write && python3 tools/add_find_trains.py --write && python3 tools/add_pitch_line.py --write && python3 tools/add_lang_switcher.py --write`

## Alert-language note on Hindi and Marathi pages (27 Dec 2026)

On the owner's choice, Hindi and Marathi pages say next to the alert / widget examples (class="alertlang") that journey alerts (boarding, arrival, platform change) come in the chosen language, while the lock-screen widget and the PNR Update push are still English. build_lang.py adds it (add_alert_lang_notes: home page hero, paths, features, f2, f3 sections; Train kahan hai under the lock card). The hand-made /hi/pnr-status/ and /hi/lock-screen-train-alerts/ have it by hand; if add_lock_promo.py rewrites those blocks, put it back. If the app's widget or PNR Update push become Hindi/Marathi, change ALERT_NOTE.

## Route pages restored from the 404 report (28 Dec 2026)

Search Console's 404 list (271 route URLs) had 5 routes that no longer existed (bardhaman-to-kamakhya, dibrugarh-to-new-delhi, guwahati-to-barsoi-jn, kiul-jn-to-aligarh-jn, mumbai-csmt-to-madgaon-jn); the other 266 already return 200. The 5 were rebuilt from the current train pages (built like the other restored routes: noindex,follow, in the sitemap), then add_unique_facts.py --only route, add_faq_schema.py and add_internal_links.py were run. guwahati-to-kanpur-central and new-delhi-to-narmadapuram, which had a wrong "no direct train" placeholder (24 Dec), now list their real trains. Cause of that mistake: tools/refresh_route_pages.py read station names with the station links added on 13 Nov, so it found no trains; it now strips the links. Note: add_faq_schema.py adds one blank line to every page each run; revert files whose only change is blank lines before committing.

## "Videos" link in the top bar of every page (31 Dec 2026)

On the owner's instruction, `tools/add_video_link.py` puts a link to /how-to-videos/ (marker `<!--vidlink-->`, class "vidlink") in the top bar of every page, just before "Get the app", so visitors who closed the how-to pop-up can still find the videos. Text follows the page language (Videos, वीडियो, व्हिडिओ, ভিডিও, వీడియోలు, વીડિયો, ವೀಡಿಯೊ, വീഡിയോ, ਵੀਡੀਓ). On screens up to 560px wide, and in the full menu bar (home pages) except English pages wider than 1060px, it shows as a round coral play button (same colour as the pop-up button); the CSS also tightens the bar slightly there so everything fits on one line. Not added on /how-to-videos/ itself. build_lang.py puts the English word back on /xx/ pages, so it must run AFTER build_lang.py (it is in the language chain above). After any rebuild run:
   `python3 tools/add_video_link.py --write`
Safe to run twice (replaces its own block).

## "Find trains" band under the top bar, one website search per visitor (31 Dec 2026)

On the owner's instruction (the space under the top bar was left blank by empty Google ad spaces), `tools/add_find_trains.py` puts an amtrak.com-style booking band (`<!--findtrains-->`: dark tab strip "Find trains / PNR status / Where is my train", grey panel, From ⇄ To box, date box (shows DD/MM/YYYY; the browser date box is invisible on top and opens the calendar), India-green #138808 FIND TRAINS button, quota box) right under the top bar of every page except the 9 home pages, in the page's language. Station suggestions come from /search-index.json (loaded on focus) and show as our own list of up to 8 matches after 2 letters (1 Jan 2027: the browser datalist with all 3,452 stations froze iPhone Safari on tap). The button opens the same-language home page with ?from=&to=&date=&quota=#check; the home pages get `<!--findtrains-home-->`, which fills the Seats checker, opens the Seats tab and runs the search. Every page also gets Google's documented CSS hiding ad spaces left unfilled (`<style id="ad-unfilled-css">`). Must run AFTER build_lang.py (it is in the language chain above). Safe to run twice.
Cost rule (owner): a website train search costs at most ONE RailRadar call (Rs 0.03): web-check sends noPunct + noPlan, and seats-proxy then skips the class planner, punctuality and general-coach lookups (cache only). Website seat checks are app-only (web-check PER_IP_DAILY.seats = 0). On the home page checker (index.html, function run) a visitor gets one train search per 24 h (localStorage cbSearchAt); after that, another search or a class tap shows "Please download the app and check in the app." (owner's wording, also used for the website's daily-limit message on all checkers; in a traffic-light green box, .ck-msg.go #00A651, white text) with the app store badges, without calling the server. After the search (and on every visit within 24 h) the Find trains button and the class buttons are washed out and disabled (.btn.used / .ck-classes button.used; lockSeats() in index.html), and the band's FIND TRAINS button is washed out too, with the green message next to the quota box.

The checkers' own date box (#ckDate on the 9 home pages, Train kahan hai pages and PNR status pages) also shows DD/MM/YYYY: add_find_trains.py adds `<!--indate-->` (invisible browser date box on top, our text below).

## Railway rules page (1 Jan 2027)

/railway-rules/ (English only), built by `tools/build_rules_page.py` from the 60-day guide page as a template: 8 rule cards (booking timings, chart time, cancellation charges 72/24/8 hours, class-wise flat charges, RAC/waitlist refund, Tatkal, Vande Bharat Sleeper + Amrit Bharat II, train cancelled/late/TDR), each with its own anchor id, official sources under each card (PIB 24 Mar 2026, New India Samachar Apr 2026, IRCTC refund rules 2015, IRCTC T&C and Tatkal FAQ, PIB Oct 2024 ARP, Gazette 16 Jan 2026), an on-page search box (?q= works too) and FAQPage JSON-LD whose answers are visible sentences. On the owner's instruction only rules found on official pages are shown; a viral "Ticket Rules 2027" post with the old 48/12/4-hour windows and an 8-hour chart is corrected in a note. In sitemap.xml. After editing the rules in the script, re-run it, then `python3 tools/add_video_link.py --write && python3 tools/add_find_trains.py --write`.
On the owner's instruction the 9 home pages have a "Rules" tab (class ruleslink, page language: Rules, नियम, নিয়ম, నియమాలు, નિયમો, ನಿಯಮಗಳು, നിയമങ്ങൾ, ਨਿਯਮ) right before the red play button, linking to /railway-rules/. It is added by tools/add_video_link.py inside its <!--vidlink--> block (home pages only), so it comes back whenever that tool runs. On narrow phones the word "ClearBerth" next to the logo is hidden (per-language widths in RCSS) so the bar fits on one line; tested 310-1690px in all 9 languages.

## New Year pop-up, 1-3 January 2027

On the owner's instruction `tools/add_newyear_popup.py` puts a centred New Year card (`<!--nypop-->`, image /shots/newyear-2027-720.webp / -420.webp, Indian-Western fusion, made in vidIQ and approved by the owner; greeting text in the page's language) on every page, once per visit. Its script shows it only from 1 Jan 2027 00:00 to 3 Jan 2027 23:59 India time, and hides the how-to video pop-up while it is open. After 3 Jan it no longer appears by itself; to remove the code run `python3 tools/add_newyear_popup.py --remove --write`.

## One check per tab, then "use the app" (1 Jan 2027)

On the owner's instruction the checkers on the home pages (all 9 languages), /train-kahan-hai/ (all languages), /pnr-status/ and /hi/pnr-status/ allow ONE check per tab per visitor per 24 h (localStorage cbSearchAt for Seats, cbPnrAt for PNR, cbLiveAt for Track a train; `var LOCK` in each page's script). After a successful check that tab's button is washed out and a green line shows under it: "Check seat availability in the app." / "Check your PNR status in the app." / "Track your train live in the app." (translations in tools/i18n/<lang>/js_<lang>.json; Hindi written directly in hi/pnr-status, which is hand-made), plus the app store badges. Edited by hand in index.html, pnr-status/index.html, train-kahan-hai/index.html and hi/pnr-status/index.html; the /xx/ pages come from build_lang.py.

## Checker at the top of the home pages (2 Jan 2027)

On the owner's instruction ("bring our core offering instantly in view so there is no need to scroll") the PNR / Track a train / Seats checker (`<section class="check check-top" id="check">`) was moved in /index.html to right after the `nav-shell` div, before the hero (badge and arrow hint hidden, smaller heading; `.check-top+.hero` cancels the hero's -76px margin so the hero does not cover the checker). Keep it OUTSIDE `.nav-shell` (that div is sticky with pointer-events:none: inside it the checker cannot be tapped). The /xx/ home pages come from build_lang.py.
On 2 Jan 2027 (owner: "no ads in the top pane whatsoever"; an ad covered results) Anchor ads and Vignette ads were switched OFF in AdSense (Ads > clearberth.app edit > Overlay formats; only Side rail left). Do NOT add `data-overlays="bottom"` to the AdSense script: per Google it turns anchor ads back on even when they are off in settings (it was added and removed the same day). In-page Auto ads near the top can only be stopped with AdSense > Ads > (site) Edit > Excluded areas.

## One green search box everywhere (2 Jan 2027)

On the owner's instruction ("make it the green style everywhere, we remove the old style; Find trains first, then PNR status, then Where is my train") tools/add_find_trains.py now does two things:
- Pages WITH their own checker (9 home pages, all /xx/train-kahan-hai/, /pnr-status/, /hi/pnr-status/): no band. The checker section is moved right after the nav-shell div (class check-top) and restyled like the band (`<style id="ck-green">`: dark tab strip, grey panel, white square boxes, green #138808 buttons; tab order via CSS order: Find trains, PNR status, Where is my train). Tab labels are "Find trains" / "PNR status" / "Where is my train" (units.json "Where is my train" added for the 8 languages). Home pages open on Find trains; Train kahan hai on Where is my train; PNR status on PNR status. From/To get station-name suggestions from /search-index.json (picking fills the code). `<!--findtrains-home-->` script runs a check sent from another page: ?from=&to=&date=&quota= (Find trains), ?pnr= (PNR), ?train=&start= (Where is my train).
- Every other page: the green band, whose 3 tabs now switch panels in place (no more links): Find trains (unchanged), PNR status (10-digit PNR + CHECK PNR), Where is my train (train + start day + TRACK TRAIN). Each sends the visitor to the same-language home page with the parameters above; the 24 h one-check lock (cbSearchAt / cbPnrAt / cbLiveAt) washes out the band's buttons too.
Note: add_find_trains.py and add_lang_switcher.py swap the order of two hidden style tags in <head> when run one after the other; harmless.

## The statement line at the very top of every page (2 Jan 2027)

On the owner's instruction ("the first thing people see is this statement") `tools/add_pitch_line.py` puts a navy strip right after <body> on every page except the 9 home pages, where the statement replaced "Your train journey, made clear." as the h1 (owner, 2 Jan 2027; translations in units.json) (`<!--cbpitch-->`, ₹29 in yellow), in the page's language: "Waitlist to CNF Alert & Train Location Alert Only ₹29" (owner's wording, replaced "Peace of mind for ₹29 a journey..." the same day) (Hindi, Marathi, Bengali, Telugu, Gujarati, Kannada, Malayalam, Punjabi texts in the script). The same line is at the top of the app (pitchLine in COPY, app/(tabs)/index.tsx). It is in the language chain (run after build_lang.py). Safe to run twice.

## ₹29 pop-up from the statement (2 Jan 2027)

On the owner's instruction, tapping the statement (the h1 on the 9 home pages, the navy strip on every other page) opens a colour pop-up (`<!--cbpop-->`, added by tools/add_pitch_line.py before </body>): "PNR in waitlist or RAC?" with a copy of the app's coral "Get PNR Status Alerts (₹29)" button, and "How far is your train? How late is it?" with the blue "Get Live Journey Alerts (₹29)" button, plus store badges. The buttons open the App Store on iPhone/iPad/Mac, Google Play otherwise. Live alert text says every 15 minutes, and every 5 minutes in the last hour (matches check-alerts). Same texts as the app's pop-up (pitchPop* in app/(tabs)/index.tsx); 9 languages in POP/BTN in the tool. Safe to run twice.

## Ads only at the bottom (2 Jan 2027)

Owner: "ads block important stuff... keep the top part clean, ads come only in the bottom". Auto ads (which Google places anywhere, including the top) were switched OFF for clearberth.app in AdSense. Instead `tools/add_bottom_ads.py` puts THREE manual display units in the bottom part of every page that has no ad boxes of its own (owner: "3 ad boxes in the bottom part of each page"): one just above <footer> (slot 9718735893, label "Advertisement" in the page's language, marker `<!--cbadbottom-->`), and two placed by its script before h2/h3 headings in the lower half (first below 50% of the page height with slot 2889282866, second below 75% with slot 5978480631, at least 500px apart; if no heading fits, right above the footer box); the 9 home pages keep their 3 boxes (slots a/b/c), which are below the checker and hero. Do NOT switch Auto ads back on and do not move or hide Auto-placed ads with code (against AdSense rules). After any rebuild run:
   `python3 tools/add_bottom_ads.py --write`
Safe to run twice. The "AdSense Auto ads on every page (17 Dec 2026)" note above is superseded: the AdSense script stays on every page (needed by these units), but Auto ads are off.
