# GC Domain Graveyard

[Search archived addresses](https://coolcode.ca/gc-domain-graveyard/) · [Take a guided visit](https://coolcode.ca/gc-domain-graveyard/then/)

<!-- coolcode:guide -->
Open Canada’s 1998 homepage, revisit Vancouver 2010 or follow Passport Canada through the years. Search by name or old address and choose dated copies to jump straight to a saved page. For other addresses, check either archive’s calendar for available dates.
<!-- /coolcode:guide -->

## Sources and coverage

The directory combines five Library and Archives Canada lists. They cover the [federal government](https://webarchiveweb.bac-lac.canada.ca/en/collection/1/), [commissions and inquiries](https://webarchiveweb.bac-lac.canada.ca/en/collection/39/), [Vancouver 2010](https://webarchiveweb.bac-lac.canada.ca/en/collection/47/), [COVID-19](https://webarchiveweb.bac-lac.canada.ca/en/collection/2/) and [Truth and Reconciliation](https://webarchiveweb.bac-lac.canada.ca/en/collection/3/). Some collections include independent organizations. Multiple paths can share a host, and the same address can belong to several collections. Export includes all matching addresses across pages.

An entry means the library listed the address. It can still be active. A calendar can be empty, blocked or temporarily unavailable. Even a dated copy may have missing images, redirects or links that open a different date. A capture date records when the archive saved a page.

The monthly collector also checks the [library homepage](https://webarchiveweb.bac-lac.canada.ca/) for selected historical copies. For these highlights, [Wayback CDX](https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server) supplies up to one HTTP 200 capture per year through the library copy date. Failed lookups retain the previous index and its date. Only selected original government addresses under gc.ca or canada.ca receive an HTTPS response check. It cannot establish ownership or explain why a site changed.

## Expand or customize

Add a library collection in `scripts/catalogue.py` after checking its list format. Run `python scripts/refresh.py` to update `web/data.json`. A missing or sharply smaller list stops publication for review. To add a guided visit, edit `web/picks.json`, use an exact catalogued address, verify dates against the library or [Wayback availability index](https://archive.org/help/wayback_api.php), and update the review date. Guided visits are reviewed separately from monthly checks.

## Test and publish

Run these commands from the repository root. Browser tests require Chromium.

```sh
node --test tests/*.test.mjs
python -m unittest discover -s tests
python scripts/build.py
python -m pip install -r tests/browser-requirements.txt
python -m playwright install chromium
python tests/browser_smoke.py
python -m http.server --directory dist 8000
```

Enable GitHub Actions as the Pages source. A push to main tests and publishes the checked-in edition. Monthly and manually dispatched runs refresh sources before testing and publishing. The build generates the searchable directory, a guided page usable without JavaScript and the sitemap.

<!-- schedule-reliability -->
## Schedule reliability

Public GitHub repositories can have scheduled workflows disabled after 60 days of inactivity. A separate weekly [schedule guard](.github/workflows/schedule-guard.yml) calls GitHub's enable-workflow API for an explicit list of refresh workflows and itself. It can restore workflows disabled for inactivity, preserves manually disabled workflows, and runs independently of collection failures.

This is an interim mitigation, not a scheduling guarantee: GitHub does not document active-workflow renewal as a permanent exemption, and scheduled runs can be delayed or dropped. A scheduler on our own Linux server is the planned independent trigger. The guard does not collect data, create dummy commits, or change source/check timestamps; successful collection and published data freshness still need monitoring.
<!-- /schedule-reliability -->
