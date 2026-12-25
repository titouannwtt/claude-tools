# 10. Field playbook: ranking on search engines, AI agents and app stores (worked Jam Jam cases)

This reference turns field lessons from late 2026 into a **generic, reusable decision playbook** for making any
web or cross-platform product surface in Google, Bing, AI assistants (ChatGPT, Perplexity, Claude, Gemini)
and mobile app stores (Apple App Store, Google Play). Every generic rule is paired with the exact choice made
on **Jam Jam (`jam-jam.org`)** and *why*.

---

## 1. Generic decision matrix ("For need X -> do Y -> why -> Jam Jam example")

| Need | Generic method | Why it works | Concrete Jam Jam example |
|---|---|---|---|
| **Show up in ChatGPT Search on competitive "free tool" queries** | Frame showcase pages around what is immediately free with **no sign-up**; remove numeric caps and "free account required" caveats from marketing prose while keeping technical quotas in the backend. | Generative engines penalize "free but limited" tools and summarize caveats prominently, pushing frictionless tools to the top of the shortlist. | On `/mastering/`, adding "free account required" and daily caps coincided with a drop from 158 to 52 ChatGPT visits/day. Cleaning 13 tools + 6 blog posts + `llms.txt` removed all "limited" caveats in the OpenAI benchmark (0/4) and sparked a +66% rebound on `/mastering/` by Dec 25. |
| **Protect server compute while staying attractive in GEO** | Split the product story cleanly: **100% local in-browser tools** (zero server cost, pushed in GEO/SEO copy) vs **heavy server API endpoints** (strict quotas/Premium gating, documented transparently on `/developers/` and OpenAPI). | Users and AI agents get frictionless local web tools, while automated API abuse cannot overload paid GPU/CPU workers. | Jam Jam points interactive visitors to local WebAudio/WebAssembly mastering, LUFS metering, chord detection and tuning, while `/developers/`, `/app/developers/docs` and `jam-convert-mcp` keep `stems:write` and `mastering:write` strictly Premium-gated and quota-capped. |
| **Win technical and indie-tool queries in ChatGPT** | Maintain clean public **GitHub repositories** (main product overview, runnable API examples, MCP server) with rich READMEs, comparison tables, 15-20 targeted topics, and mutual links with `/developers/` and `/app/developers/docs`. | Empirical benchmark showed strong GitHub citation bias in ChatGPT Search for developer, audio and utility queries; GitHub also feeds `sameAs` entity graphs. | In Jam Jam's Dec 2026 OpenAI benchmark, 100% of cited competitors on stem-splitter and LANDR-alternative queries were GitHub repos, and Jam Jam already ranked #1 on audio-to-tab via its public `jam-jam` GitHub repo. Updating 5 public repos and linking them from `/developers/` and `/app/developers/docs` closed the loop. |
| **Capture high-intent comparison queries ("Query Fan-Out")** | Publish dedicated, honest comparison pages (`/competitor-alternative/` and comparative guides) with factual tables, verified dates, clear trade-offs and an interactive demo right in the hero. | Google AI Overviews and ChatGPT Search break broad prompts into comparative sub-queries ("best free alternative to X"). AI-referred visitors convert 4x to 24x better than generic organic clicks. | Jam Jam shipped `/landr-alternative/` (10 languages, with an interactive local mastering dropzone) and 4 comparative guides (`free-stem-splitter-alternatives`, `free-vocal-remover-alternatives`, `chordify-alternatives-free`, `free-audio-lyrics-transcription-alternatives`). `PerplexityBot` crawled all of them within 24 hours. |
| **Break the on-site GEO ceiling (brand mentions & `InLinks`)** | Invest in **off-site third-party consensus**: keep AlternativeTo and SaaSHub listings accurate, attach "Alternative to" links on direct competitor pages, claim Trustpilot, publish short YouTube demos (indexed via transcripts), and contribute transparently on Reddit (`Disclosure: I build X`). | Ahrefs/Semrush studies show off-site brand mentions correlate far more strongly with AI visibility (`r ~ 0.66-0.74`) than backlinks (`r ~ 0.22`). Roughly two-thirds of top ChatGPT citations come from third-party domains. | Bing Webmaster API revealed Jam Jam had 1,415 indexed pages and 0 server errors, yet only 85 `InLinks`. Updating AlternativeTo (with 6 competitor links: LANDR, Moises, LALAL.AI, Chordify, Songsterr, BandLab) and SaaSHub directly targeted that bottleneck. |
| **Unify a Web + Android + iOS product without diluting tool pages** | Use a single cross-platform `SoftwareApplication` / `WebApplication` / `MobileApplication` `@id` on the homepage (`sameAs` linking stores + GitHub + directories), but keep each specialist tool page's `WebPage.about` pointing to its own `WebApplication` node (`isPartOf: #software`). Keep `/about/` indexable; isolate personal legal addresses on `/legal-notice/` (`noindex`). | Multi-type JSON-LD is valid for Google/Bing, but linking every specialist page directly to a generic 19-tool entity + de-indexing `/about/` weakens per-tool relevance and E-E-A-T in ChatGPT. | After Dec 17 (`#software` unification + `/about/` `noindex`), Google and Bing stayed flat/up while ChatGPT dropped on specialist pages (`/transcription/`, `/detection/`, `/mp3-to-chords/`). Fix batched for post-freeze: per-tool `WebPage.about` + re-indexed `/about/` without private address. |
| **Improve Google & Bing CTR without hurting rankings** | Export GSC pages with high impressions and low CTR (positions 5-20), start every `<title>` with a clean capital letter, put the user's exact query first, keep titles concise (<= 60 Latin chars) and factual. | Even when bots ignore casing, humans skip lowercase, long or ambiguous titles in SERPs. | Jam Jam ran two GSC CTR waves (6 instrument tuners + 16 high-impression/low-CTR pages across 10 languages) fixing casing and clarity while preserving core ranking keywords. |
| **Avoid self-inflicted index volatility (churn)** | Stop daily tweaks to `llms.txt` and HTML templates. Ship consolidated, meaningful batches and **freeze SEO/GEO edits for 14 days** while measuring. | Logs and 300k-domain studies confirm `llms.txt` has near-zero impact on citations (`OAI-SearchBot` = 0 hits on Jam Jam's `/llms.txt` in 14 days), whereas frequent cosmetic HTML/date churn destabilizes indexing and hides real causality. | After 56 showcase commits in 10 days, Jam Jam froze on-site SEO/GEO edits for 14 days (Dec 24 to Jan 7) with automated J+4 and J+14 checkpoints. |
| **Diagnose traffic drops accurately instead of guessing** | Cross-check 4 independent sources together: **Google Search Console**, **Bing Webmaster Tools API**, **AI bot server logs**, and **same-hour UTC attribution** (`00:00 -> HH:MM UTC`) + an automated **OpenAI Search API benchmark**. | Isolates immediately whether a drop is Google, Bing, ChatGPT-only, bot blocking, a holiday effect, or a specific commit. | Same-hour forensics on Jam Jam proved Dec 17-18 was 100% ChatGPT-specific (starting `2026-12-17 20:00 UTC`), cleared Google and Bing (Bing hit a record 71 clicks on Dec 20), and exposed the real causes. |

---

## 2. Mobile App Store Visibility (ASO: Apple App Store & Google Play Store)

Search visibility does not stop at the web. For a cross-platform product, **App Store and Google Play listings**
both drive direct mobile installs and reinforce entity consistency for AI assistants.

### 2.1 Platform differences (never paste the same strategy blindly)

| Dimension | Apple App Store (iOS) | Google Play Store (Android) |
|---|---|---|
| **Indexed text fields** | `App Name` (30 chars, highest weight) > `Subtitle` (30 chars) > `Keywords` (100 chars, comma-separated, NO spaces after commas). **Full Description is NOT indexed** for App Store organic search (conversion only). | `App Title` (30 chars) > `Short Description` (80 chars) > `Full Description` (4,000 chars, semantically indexed AND summarized by *Ask Play*). |
| **Keyword duplication** | **Zero duplicates** between Name, Subtitle and Keywords (Apple combines words across all three fields automatically; repeating wastes slots). | Natural repetition (3-5x) of top 5-7 intents across Title, Short Description and Full Description helps semantic indexing. Never keyword-stuff. |
| **Formatting & policy traps** | **No emojis in descriptions** (App Store Connect API rejects them with HTTP 409 `INVALID_CHARACTERS`). No prices, rankings or superlatives ("#1", "best"). | No prices, superlatives or emojis in the Title (*Metadata Policy*). Clean bullet sections in the Full Description help both humans and *Ask Play*. |
| **Live updates without a new binary** | Only `Promotional Text` (170 chars) can be updated live on a `READY_FOR_SALE` version. Name/Subtitle (`appInfoLocalizations`) and Description/Keywords/What's New (`appStoreVersionLocalizations`) require a `PREPARE_FOR_SUBMISSION` draft. | All listing fields (Title, Short Description, Full Description) across all locales can be updated live via Google Play Developer API (`edits.listings.update` + `commit`) independently of an AAB release. |
| **Localization trap** | Each locale gets its own Name, Subtitle, Keywords (100 chars), Promo and Description. Cross-locale indexing applies in some territories (e.g. `en-GB` in France, `es-MX` in the US). | Every localized listing MUST explicitly set its own localized Title; otherwise Google Play inherits the default language title (e.g. French titles showing in German/Japanese stores). |

### 2.2 Worked Jam Jam ASO overhaul (December 2026)

1. **Audit against real mobile code first** (never trust old store copy):
   - Found 5 conversion-killing bugs in live store listings: still claimed "discreet ads" two months after mobile
     ads were completely removed (`MOBILE_ADS_ENABLED = false`), promoted a retired beta feature ("Composer"),
     listed outdated counts ("17/19 free sounds" instead of all 142 free; "21 instruments" instead of 31),
     still used "Friends" on iOS after moving to an asymmetric follow model, and omitted 5 high-volume shipped
     mobile tools (6-Stem Splitter & Vocal Remover, Audio-to-Tab, offline Key & BPM, on-device Mastering, AI
     Music Detection).
   - Titles under-used their 30-character budget (e.g. `Jam Jam : accords IA` = 20/30 in French, missing
     "Guitare", "Accordeur" and "Stems").
2. **Optimized fields shipped across 10 languages** (examples):
   - **Apple App Store EN**: Name `Jam Jam: Chords, Tuner, Stems` (29/30), Subtitle `AI Guitar Tabs, Vocals, Piano`
     (29/30), Keywords `songbook,lyrics,karaoke,remover,splitter,ukulele,metronome,bpm,key,capo,midi,backing,track,mastering`
     (100/100, **0 duplicates**), Promo (154/170, highlights 142 free sounds + zero ads + offline).
   - **Apple App Store FR**: Name `Jam Jam : Accords, Accordeur` (28/30), Subtitle `Guitare, Stems IA, Tabs, Piano`
     (30/30), Keywords `paroles,carnet,karaoke,voix,separer,ukulélé,métronome,bpm,tonalité,capo,midi,playback,mastering,bass`
     (100/100, **0 duplicates**).
   - **Google Play EN**: Title `Jam Jam: Chords, Tuner, Stems` (29/30), Short Description `AI guitar chords, 6-stem
     splitter, vocal remover, 31-instrument tuner & karaoke` (79/80).
   - **Google Play FR**: Title `Jam Jam : Accords, Accordeur` (28/30), Short Description `Accords IA guitare,
     séparation voix et stems, accordeur 31 instruments, karaoké` (79/80).
3. **Mechanized verification & deployment**:
   - `build.py` + `build.py --self-test` verified all 10 App Store locales (0 violations: limits, zero duplicates,
     zero forbidden terms, zero em-dashes, zero emojis).
   - `play-publish.py --listings-apply --dry-run` validated all 20 regional Google Play JSON files (10 core
     languages covering EN/FR/ES/DE/IT/PT/NL/PL/JA/KO variants), pushed live in one atomic commit, and
     verified 0 diff against the live store.
   - Live `promotionalText` was patched immediately on all 10 App Store locales (`HTTP 200`), while full
     descriptions, keywords, `whatsNew`, names and subtitles were committed ready for the next iOS draft.

---

## 3. Practical rollout sequence for any project

1. **Foundation (Week 1)**: crawlable HTML (SSR/SSG), clean `robots.txt` for AI crawlers, accurate `lastmod`
   sitemaps, trailing-slash discipline, verified product facts, clean `<title>` capitalization, no limit/quota
   friction on free showcase tools, GSC + Bing Webmaster API + AI bot logging connected.
2. **High-intent content (Weeks 2-3)**: top-loaded 40-60 word BLUF answer blocks ("Ski Ramp"), code-generated
   reference tables, 2 to 5 honest comparative *Query Fan-Out* pages (`/competitor-alternative/`), and
   10-language ASO listings synced to real mobile code.
3. **Off-site authority (Weeks 2-4, ongoing)**: public GitHub repos (product + API examples + MCP) linked
   from `/developers/`, accurate AlternativeTo + SaaSHub + Trustpilot listings with competitor "Alternative to"
   links, then short YouTube demo videos (transcripts indexed by Google & LLMs), industry directories (e.g.
   KVR Audio), Product Hunt, transparent Reddit answers and Wikidata once independent references exist.
4. **Freeze & measure**: freeze on-site SEO/GEO edits for 14 days after major batches; track weekly via
   same-hour attribution, Bing API (`InLinks`, `InIndex`), GSC CTR and a repeatable OpenAI Search benchmark
   (J0 -> J+4 -> J+14 -> monthly).
