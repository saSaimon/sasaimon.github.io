# Search discoverability and identity

This personal site uses a single canonical GitHub Pages domain, search-friendly page titles and descriptions, HTML body content, crawlable links, sitemap, robots.txt, favicon, Open Graph and social card metadata, and a profile graph linking the same person to their public GitHub, LinkedIn, Google Scholar and ResearchGate profiles.

The public project pages are indexed in the sitemap. Duplicate, portable execution report pages are deliberately marked noindex/follow; they remain directly accessible from case studies. Role-specific pages use natural relevant names and evidence, not repetitive keyword lists.

Technical references:
- [Google SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- [Google Search technical requirements](https://developers.google.com/search/docs/essentials/technical)
- [ProfilePage structured data](https://developers.google.com/search/docs/appearance/structured-data/profile-page)
- [Sitemaps overview](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview)
- [Request crawling](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl)

Audit: `python3.15 scripts/audit_seo.py`. Result: [SEO audit JSON](seo-audit.json).

No ranking, index inclusion, Google Search Console verification, or hiring outcome is guaranteed. Search Console ownership and actual crawl/indexing data are separate from this static site audit. The sitemap makes public pages discoverable; the portfolio's quality and relevance, public backlinks and search engine crawl timing determine actual visibility.
