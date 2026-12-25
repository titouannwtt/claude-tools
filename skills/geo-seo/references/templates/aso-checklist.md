# App Store & Google Play ASO Checklist (Template)

Fill one copy per supported language, checking every claim against the **shipped mobile code** (feature flags,
instrument/item counts, ad status, social model) before publishing.

## 1. Pre-flight verification against mobile code

- [ ] Ad status verified in code (if ads were removed, never mention ads in store copy)
- [ ] Every feature mentioned is live on mobile (no web-only features, no closed betas)
- [ ] Exact counts verified from code (instruments, sounds, languages, templates)
- [ ] Zero em-dashes (`U+2014`), zero forbidden superlatives (`#1`, `best app`, prices in title)
- [ ] Zero emojis in Apple App Store descriptions (rejected by App Store Connect API with HTTP 409)

## 2. Apple App Store fields (`en-US`, repeat per locale)

| Field | Limit | Rules | Draft | Chars |
|---|---:|---|---|---:|
| **App Name** | 30 | Brand + top 2-3 high-volume keywords | `[Brand]: [Kw1], [Kw2], [Kw3]` | / 30 |
| **Subtitle** | 30 | Next 3-4 keywords, **0 duplicates** with App Name | `[Kw4], [Kw5], [Kw6], [Kw7]` | / 30 |
| **Keywords** | 100 | Comma-separated, **no spaces after commas**, **0 duplicates** with Name or Subtitle | `kw8,kw9,kw10,kw11,...` | / 100 |
| **Promotional Text** | 170 | Updatable live without review; lead with core free value + differentiators | `...` | / 170 |
| **Description** | 4,000 | Conversion-focused (not indexed by Apple search); scannable sections; **no emojis** | `...` | / 4,000 |
| **What's New** | 4,000 | Real changes for the current version (never leave "First release...") | `...` | / 4,000 |

## 3. Google Play Store fields (`en-US`, repeat per locale)

| Field | Limit | Rules | Draft | Chars |
|---|---:|---|---|---:|
| **App Title** | 30 | Must be localized in EVERY locale (never inherit default language); no price/emoji/superlative | `[Brand]: [Kw1], [Kw2], [Kw3]` | / 30 |
| **Short Description** | 80 | Visible above the fold; pack 5-7 core intents naturally | `...` | / 80 |
| **Full Description** | 4,000 | Semantically indexed AND summarized by *Ask Play*; repeat top 5-7 keywords naturally 3-5x; clean bullet blocks | `...` | / 4,000 |
| **Tags (up to 5)** | - | Match top competitor category carousels | `[Tag1], [Tag2], [Tag3], [Tag4], [Tag5]` | - |

## 4. Visual conversion (first 3 screenshots = ~70% of installs)

1. **Screenshot 1 (Hero)**: primary value proposition + key differentiator (e.g. free, no ads, offline).
2. **Screenshot 2**: highest-volume secondary feature (e.g. AI splitter, tab extraction).
3. **Screenshot 3**: flagship specialist proof (accuracy, catalog size, or workflow speed).
4. Run a 14-day native Store Listing Experiment (Google Play) or Product Page Optimization test (App Store)
   when testing major title or icon changes.
