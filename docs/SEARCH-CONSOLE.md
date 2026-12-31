# Search Console handoff for the personal portfolio

**Current state:** the public GitHub Pages site returns HTTPS 200, has canonical URLs, an XML sitemap and crawler directives, verified internal/public GitHub proof links and measured Lighthouse technical SEO results. Google Search Console ownership has not been verified and the sitemap has not been submitted there. A public site/name search returned no results at the time of review; this is not authoritative indexing evidence.

## Owner-authenticated next step

1. Open [Google Search Console](https://search.google.com/search-console/) signed into the Google account you want to own this property.
2. Add a **URL-prefix property**: `https://sasaimon.github.io/`. The site is on GitHub Pages, so URL-prefix HTML file verification is appropriate, not a domain DNS record that the site owner doesn't control.
3. Choose HTML file upload in the verification dialogue. Download the exact file Google supplies. The portfolio maintainer can commit that unmodified file to the repository root, verify that it returns HTTP 200 on the same live domain, then you can click Verify. Do not share your Google password or 2FA code.
4. Once owner verification is actually successful, open Sitemaps and enter `sitemap.xml` (full URL `https://sasaimon.github.io/sitemap.xml`). Check the submission and indexing report; use URL Inspection for the homepage and other important canonical URLs where appropriate.
5. Retain the verification file on subsequent site builds. Do not repeatedly request indexing for unchanged URLs. Track Search Console impressions/clicks over time and evaluate quality/relevance using actual search data.

This step does not guarantee crawl, indexing, any search ranking, traffic, or employment. Site lab audit SEO scores reflect technical checks, not search placement or field performance.

Official guidance: [add a property](https://support.google.com/webmasters/answer/34592), [verify ownership](https://support.google.com/webmasters/answer/9008080), [sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview), [request a crawl](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl).
