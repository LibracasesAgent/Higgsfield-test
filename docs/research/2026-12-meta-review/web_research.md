# Meta creative research brief: Libra Cases (Dec 2026)

Web sweep done 17 Dec 2026. Tags: **[V]** checked against a primary or credible source (Meta engineering/newsroom/earnings call, a government body, a named large dataset I read myself) · **[S]** backed by several secondary sources · **[I]** my inference for Libra Cases · **[U]** uncertain, single vendor or conflicting.
Caveat: most "benchmark" numbers come from vendors that sell tools. Read them as direction, not as targets. The Meta Ad Library itself was not reachable, and some pages (searchengineland, jonloomer, adnews.com.au) blocked fetching, so claims from those pages come from search snippets only.

---

## 1. Meta's delivery system now

**How the stack works**
- **Andromeda** is the *retrieval* stage. It narrows "tens of millions" of ad candidates down to "a few thousand" for ranking. Meta reported +6% recall and +8% ads quality on selected segments, and expects "the number of ad creatives ... to grow significantly" because of genAI. It also plans a loss function that yields "a more diverse set of ad candidates", and says "increased ad diversity can improve people's experience with ads". [V] https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval/
- **GEM** (Generative Ads Recommendation Model) is a large foundation model whose knowledge is distilled into the downstream ranking models. Meta reported +5% ad conversions on Instagram and +3% on Facebook Feed (Q2 2025). The Oct 2026 post describes a single central model with a new architecture (Kunlun). [V] https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation/ ; https://engineering.fb.com/2026/10/13/ml-applications/metas-generative-ads-model-gem-scaling-the-central-model-and-compute-engine-for-frontier-ads-ai
- **Lattice** merges many siloed ranking models into a few large multi-domain, multi-objective models. It reported +10% on revenue-driving metrics and +11.5% on user satisfaction (arXiv, Dec 2025). [V] https://arxiv.org/abs/2512.09200 ; https://ai.meta.com/blog/ai-ads-performance-efficiency-meta-lattice/
- **Q3 2026 earnings call (21 Oct 2026):**
  - GEM on more surfaces: +1.7% conversions for off-site conversion campaigns.
  - Andromeda scaling: +1.4% Facebook conversions.
  - Generative retrieval on Facebook Feed: ~+2% conversions in targeted segments.
  - Nearly 10M advertisers used Meta's genAI creative tools in Q3; adoption of video generation grew 25% QoQ.
  - **Partnership ads grew 97% YoY to a $15B+ run rate.**

  [V] https://stockanalysis.com/stocks/meta/transcripts/718643-q3-2026/

**Creative diversity and near-duplicates**
- Meta (Marketing blog, relayed 17 Dec 2025) says to supply many creative variations so delivery can match creative to each person. It advises "a broad portfolio of assets that take more creative liberty" across text, image and video rather than a fixed number of ads. [V, via a trade relay of Meta's own blog] https://socialmediatoday.com/news/meta-shares-tips-on-reels-hooks-creative-diversification-in-ads-and-threa/808182
- "Creative diversification" is one of Meta's **Performance 5** pillars. Meta claims diversified creative gives up to 32% better CPA and +9% incremental reach. [S, Meta claim relayed] https://newengen.com/insights/meta-creative-diversification/ ; https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach
- **Ads Manager signals for similarity:**
  - Meta documents a *creative similarity* insight in Ads Reporting: similar-looking creative "can lead to creative fatigue and increase your cost per result". [S]
  - A **Creative Diversity rating** (Low/Medium/High per ad set, labelled "estimated and in development") appeared in Ads Manager on 26 Aug 2026. Per Common Thread, it scores variation across content style, messaging theme, hook type, format, and spokesperson/visual identity. [S/U: vendor description, Meta wording quoted] https://commonthreadco.com/blogs/coachs-corner/metas-new-creative-diversity-score-is-live-in-ads-manager-what-ecommerce-brands-must-act-on-now ; https://commonthreadco.com/blogs/coachs-corner/meta-ads-changes-2026
- **Myths to drop:**
  - "Entity ID" is practitioner shorthand, not a Meta term. [S]
  - The "60% similarity = suppression" threshold has no Meta source. [U] https://powerads.group/hub/meta-andromeda-creative-similarity-diversification/ ; https://nikhil.pro/meta-ads-creative-similarity-explained/
- **The score appears to be driven by visuals.** Practitioners report that videos with different hooks and messages but a similar first frame or product shot can still score as similar. [U] (admetrics/LinkedIn reports) https://www.admetrics.io/post/meta-creative-fatigue-and-similarity-score-complete-guide
- **[I] For Libra:** H1-H4 versions of one body (same footage, same voice, same product shots) are most likely treated as *one* concept. They are hook iteration, not diversification. Diversity has to come from different bodies: different people/spokesperson, setting, format (static vs presenter vs ugc VO vs demo), message theme, and first frame.

**How many ads per ad set**
- Meta's old Help Center line was "6 or fewer creatives per ad set" with little benefit beyond 6. Jon Loomer tested 25 and 50 ads per ad set and saw no clear benefit. The API hard limit is 50 ads per ad set. [S] https://www.jonloomer.com/qvt/number-of-ads-per-ad-set/ ; https://www.rocketshiphq.com/how-many-creatives-per-meta-ad-set/
- Meta's newer direction is to decrease ads per ad set and keep diverse assets in each one; the count matters less than the number of distinct concepts. [S] https://segwise.ai/blog/meta-andromeda-update-creative-strategy-2026
- **[I]** A sensible unit is roughly 6-10 *distinct concepts* per ad set rather than 20-50 variants.

**Advantage+ Sales and automation**
- Advantage+ Shopping became **Advantage+ Sales** in 2025. The streamlined creation flow rolled out in Q2 2025, and legacy ASC/AAC creation ends with Marketing API v25 (Q1 2026). [V] https://developers.facebook.com/docs/marketing-api/advantage-campaigns ; https://developers.facebook.com/blog/post/2025/06/03/advantage-plus-campaign-experience-for-sales-and-app/ ; https://ppc.land/meta-deprecates-legacy-campaign-apis-for-advantage-structure/
- **Evidence on Advantage+ results is mixed:**
  - Meta-cited gains include 9% lower CPA and 22% higher ROAS. [S, Meta claims]
  - Wicked Reports (55,661 campaigns) found Advantage+ new-customer CAC jumped from $257 to $528 between Mar and May 2025, with manual campaigns cheaper. [U, single dataset] https://www.wickedreports.com/blog/meta-advantage-research-results
- **2026 changes that touch creative** [S/U, Common Thread change log]:
  - Text rewriting in uploaded images is on by default (up to 8 headline variants; restricted words can be set in Branding), since 27 Jul.
  - Ad-set placement exclusions were removed (21 Aug).
  - Image-to-video / video generation from statics became generally available (Oct).
  - Per-asset reporting arrived for Advantage+ Shopping, Flexible ads and Dynamic Creative (28 Oct).
  - Product browsing is auto-enabled (28 Oct).
  - AI landing pages are being tested on <5% of impressions.

  https://commonthreadco.com/blogs/coachs-corner/meta-ads-changes-2026 ; https://business.meta.com/news/advertising-week-new-york-2026/
- **[I]** Check that Advantage+ creative "enhancements" (text rewriting, image animation, generated backgrounds) are turned off or reviewed. Otherwise Meta may rewrite the % or headline and break the claims compliance the pipeline enforces.
- WSJ (June 2025) reported that Meta aims to let brands create and target ads fully with AI by end-2026 (product image + budget in, ad out). [S] https://www.campaignasia.com/article/meta-aims-to-fully-automate-ad-creation-with-ai-by-2026/502831

**Volume and fatigue**
- **Motion 2026 benchmarks** ($1.29B spend, 578,750 creatives, 6,015 accounts, Sep 2025 to Jan 2026): [V dataset, vendor]
  - A "winner" (spend ≥10x the account median and ≥$500) is about 5% of creatives.
  - Winners take 55% of spend, rising to 64% at Enterprise accounts.
  - Enterprise accounts launch 18.8 creatives a week.

  https://runneth.com/library/research/creative-benchmarks-2026/
- **Admetrics** (2.2M public Meta ads, 8,007 e-com brands): [U, vendor analysis]
  - The average brand launches 3.8 new creatives a week; the top quartile launches about 19 a week and hits winners 1.3x as often.
  - A typical ad fatigues in about 3 weeks.
  - 32% of brands had no winner in 10 weeks.

  https://www.admetrics.io/post/2-million-meta-ads-decoded
- Meta's own fatigue flags ("Creative limited", "Creative fatigue") are *cost-per-result based*, not frequency based. [S] https://www.jonloomer.com/creative-fatigue-meta-ads/
- **[I]** At A$137k a week (~A$7M a year), Libra is in the large/enterprise tier. About 15-25 genuinely new creatives a week is the norm for this tier, and only ~1 in 20 will become a spend winner. Batches of 12 statics + 5 bodies fit that cadence only if they are *conceptually* distinct.

## 2. Benchmarks (fashion / accessories on Meta)

| Metric | Value | Source |
|---|---|---|
| Hook rate (3-s plays ÷ impressions), Apparel & Accessories | **22.9%** avg H1 2026 (range 22.2-23.5% by month); cross-industry 25.4% | Billo, 88,329 sales-objective video ads, $122M spend [V dataset, vendor] https://billo.app/creative-insider/data-insights/hook-rate-benchmarks-h1-2026/ |
| Hook rate rules of thumb | <25% needs work, 30%+ strong, 35%+ very strong | [S] Motion / Billo blogs https://billo.app/blog/hook-rate/ |
| Hold rate (ThruPlay ÷ 3-s plays) | ~24% for <15 s ads, ~16% for 15-30 s; "target 20-25%". Meta does not report it natively | [U] https://benly.ai/learn/ad-creative/hold-rate-explained ; https://www.get-ryze.ai/blog/meta-video-ad-benchmarks-thruplay-hook-and-hold-rate-2026 |
| ROAS, Apparel & Accessories (Meta) | median **2.26** (Nov 2025 to Oct 2026); all-Meta 1.88 | Triple Whale [S] https://www.triplewhale.com/blog/facebook-ads-benchmarks |
| CPA, Apparel & Accessories | median **US$37.41**; Travel Accessories & Luggage **US$52.30** (the most expensive category) | Triple Whale [S] |
| CAC trend | Apparel & accessories CAC up 45% since 2023 | Triple Whale 2025 report [U] https://www.triplewhale.com/reports-guides/fashion-industry-benchmarks-2025 |
| CTR (traffic campaigns), apparel | 1.51% (2026), all industries 1.93%; 1.29% in 2025 | WordStream/LocaliQ [S] https://www.wordstream.com/blog/facebook-ads-benchmarks-2026 |
| Link CTR video vs image (74 DTC brands) | 1.98% vs 1.38%; image had a slightly *lower* median CPA; IQRs overlap | MHI [U] https://mhigrowthengine.com/blog/meta-ads-video-vs-image-benchmarks-2026/ |
| Video win rate, Bags & Luggage | **11.7%**, one of the highest categories (Consumer Electronics 4.5%) | Admetrics [U] |

**What this means for Libra [I]**
- At ~2.2 ROAS, Libra sits right at the apparel median. It is not underperforming the category; the upside is in creative hit rate.
- The rulebook's hook-rate target of 40-45% is roughly 2x the apparel average. That is top-decile territory, not "good". Keep it as a stretch goal, but judge a video as "fine" at ≥25-30% and "winner" on CPA/ROAS.

## 3. What formats are winning (fashion / bags)

**Video vs static**
- Brands *produce* mostly video (one sample was 78% video), but statics stay competitive on CPA. Recommended budget splits are about 60/40 video/static. [U/S] https://mhigrowthengine.com/blog/static-ads-vs-video-ads-dtc/ ; https://segwise.ai/blog/static-video-ratio-meta-ads
- Admetrics: 64% of brands see their videos beat their statics. Videos hit winner status 8.1% of the time vs 5.7% for images, yet the typical brand puts about 60% of its mix into statics. [U]
- **Statics led by a big headline claim (40% of statics) win only 0.7x as often.** Ads with concrete proof (price, review, before/after) win 1.2x; specific angles beat vague ones by about 3x. [U] https://www.admetrics.io/post/2-million-meta-ads-decoded
- **[I]** Keep the story-static anatomy, but lead with a concrete proof element (review, % or price, the feature shown working) rather than a bold slogan.

**Formats that win in fashion & apparel** (Motion 2026, ranked by hit rate) [V dataset, vendor; promotional-period data]
1. Post-it
2. Quiz
3. Stylized product shot
4. Meme
5. ASMR
6. Product shot
7. Social comment
8. Podcast
9. Product showcase
10. Unconventional text placement

- Ranked by spend use: podcast, unconventional text placement, billboard, text message, sign, celebrity, slideshow, post-it, offer-first banner, demo.
- Fashion's top-10 has almost no overlap with Health & Wellness, so copy formats from your own category.

https://runneth.com/library/research/creative-benchmarks-2026/visual-formats-by-vertical

**Hook tactics by hit rate** (all verticals, Sep 2025 to Jan 2026, so promo-biased) [V dataset, vendor]
- Top: newness, sale announcement, price anchor, urgency, announcement, offer only, FOMO, new product announcement, confession, exclusivity, curiosity.
- By spend use: giveaway, price anchor, announcement.

https://runneth.com/library/research/creative-benchmarks-2026/top-hook-tactics

**Length**
- Meta's guidance is that videos under 15 s tend to perform best in feed; test a short cut against a long one. [S]
- Admetrics found **videos over 60 s win at 1.4x their category average**, but only 7% of brand videos run past a minute and half are under 20 s. [U]
- Talking-head / problem-solution ads routinely run 30-60 s and convert because the story needs the room. [S] https://superscale.ai/learn/facebook-video-ads/
- **[I]** The 55-80 s ugc bodies are defensible (bags & luggage video wins often, and long videos win when they hold). But Libra is not testing the *other* end. Cutting a 15-25 s edit of each winning body would be a new format for diversity scoring and for Reels/Stories, as an addition rather than a replacement for the standard video (rule 6 still applies).

**Reels / 9:16**
- Meta (Dec 2025): "Great Reels nail the hook within the first few seconds." Its three hook types are value promise, statement of intent, and question/invitation. Music or voiceover in Reels gives up to 13% higher incremental conversions. [V via relay] https://socialmediatoday.com/news/meta-shares-tips-on-reels-hooks-creative-diversification-in-ads-and-threa/808182
- Meta-reported: showing the brand and main message within 5 s makes an ad 1.7x more likely to rank in the top 20% for purchase intent. [S] https://searchengineland.com/meta-ads-vertical-video-formats-452902
- Safe zone: keep the top 14%, bottom 35% and 6% on each side clear on a 1080x1920 canvas (Meta reportedly unified to a single 9:16 safe zone in Mar 2026, bottom 20-35%). [S] https://billo.app/blog/meta-ads-safe-zones

**Native vs polished**
- The consensus is that native-feeling, lo-fi creative wins on engagement and cost, but no clean head-to-head study exists. The often-cited old Shuttlerock stat (Stories) is that self-recorded beat studio-shot 84% of the time. [S/U] https://searchengineland.com/ugly-ads-outperforming-polished-creative-475007 ; https://knowlify.com/articles/lo-fi-vs-polished-ads-on-meta-which-performs-better
- Admetrics speaker multipliers: founder/staff on camera 1.5x, brand voiceover 1.3x, creator/customer 1.2x. Captions give 1.3x; behind-the-scenes 1.5x; offer + BTS together 2.1x. 8 in 10 Meta ads have no speech. [U]

**AI avatars / AI UGC**
- **Labels:**
  - Meta labels ads created or significantly edited with *its own* genAI tools.
  - When those tools add a **photorealistic AI human**, the "AI info" label sits next to "Sponsored" instead of behind the menu.
  - Meta also detects ads made with *third-party* AI through industry-standard signals (C2PA/IPTC metadata).

  [V] https://about.fb.com/news/2025/02/gen-ai-transparency-metas-ads-products/ ; https://www.meta.com/en-gb/help/artificial-intelligence/355108217670024/
- **[I]** Higgsfield/Kling output may carry C2PA metadata, so the presenter videos could get an "AI info" label next to Sponsored. Check one live ad's preview.
- **Terms:** Meta's updated terms make the advertiser solely responsible for AI-generated creative, even when Meta's tools made it. The effective date moved several times (30 Oct, then 20 Nov 2026). [U] https://commonthreadco.com/blogs/coachs-corner/meta-ads-changes-2026
- **Performance evidence:**
  - Taboola, with Columbia, Harvard, TUM and CMU researchers (500M+ impressions, matched "sibling" ads): AI ads got 0.76% CTR vs 0.65% for human ads raw, which is comparable after controls. AI ads that *didn't look like AI* performed best of all groups; ones that looked AI did worst. This is native-ad data, not Meta. [V] https://business.columbia.edu/faculty/press/ai-ads-match-human-creative-major-report-columbia-university-harvard-university
  - Some studies find that disclosing AI models lowers brand attitude and purchase intent (SMU study on AI models in ads aimed at women). Others find mixed or null effects. [U] https://www.smu.edu/news/research/ai-models-in-body-positivity-ads-and-disclosure ; https://journals.sagepub.com/doi/10.1177/21582440261417793
  - No independent Meta head-to-head of AI-avatar vs human UGC exists. Vendor claims run both ways; one $100K test had humans winning CTR (2.4% vs 1.9%) and AI winning ROAS (2.8 vs 2.3). [U] https://playcut.ai/blog/ai-ugc-vs-real-ugc/
- **Australian law:** ACL s29 covers false or misleading testimonials. The ACCC fined PhotobookShop (its first influencer-review penalty) for undisclosed paid reviews. [V] https://www.accc.gov.au/media-release/photobookshop-pays-penalties-for-influencer-reviews ; https://www.accc.gov.au/system/files/social-media-influencer-testimonials.pdf
- **[I]** The existing "host, never a customer, no 'I bought'" rule is exactly right legally. Keep the presenter to roughly half the projects and watch hook rate and CPA vs the ugc VO bodies. Treat "she reads as real" as the main quality gate, since the AI ads that look AI do worst.

**Creators / partnership ads**
- Partnership ads are at a $15B+ run rate (+97% YoY). Creator Marketing Hub rolled out globally with 10M+ creators discoverable. [V] earnings call above
- **[I]** Real creator whitelisting (partnership ads) is the format Meta is pushing hardest and the one Libra lacks entirely. A few real AU creators would add a spokesperson dimension that AI cannot fake.

**Catalog / carousel**
- Advantage+ creative for catalog now serves collection or carousel formats per person. Image-to-video for catalog products is in beta (Oct 2026). [V] https://developers.facebook.com/docs/marketing-api/advantage-creative-for-catalog/ ; https://business.meta.com/news/advertising-week-new-york-2026/
- Older evidence that catalog beats designed creative on ROAS is vendor-run (Marpipe 2023). [U]

## 4. Creative tactics with evidence

- **Offers in creative:** discount ads win 1.3x (Admetrics) [U]. Sale, price-anchor and offer hooks top Motion's hit-rate table in Sep-Jan [V dataset]. *Caveat:* that window is promotional, and discounting erodes margin.
- **Proof beats claims:** ads with concrete proof (price, review, before/after) win 1.2x, while big-headline statics win 0.7x [U]. Pacsafe's 20 most recent ads are mostly review statics with a quote and stars ("Packed for 2 weeks with this one bag. Zero stress or worry.", "I FINALLY FEEL SAFE TRAVELING"), feature call-out diagrams, an **Us vs Them** static ("OTHERS: easy to slice and open up"), grid swaps of four uses, and one ~44 s problem-agitation + demo video built on a scooter-snatch scenario. [V: Motion ad library summary] https://runneth.com/library/pacsafe
- **Style without fear:** Arden Cove (US anti-theft crossbody) positions on "you shouldn't have to sacrifice style for security" and a founder story (two sisters). It uses press awards (Cosmopolitan, Business Insider "best anti-theft crossbody") as proof. Coverage praises bags that don't "scream anti-theft". [S, brand pages] https://ardencove.com/pages/about-us-our-story ; https://thegadgetflow.com/blog/arden-coves-move-secure/
- **Sceptic risk:** travel press calls the anti-theft category "thick with marketing claims that do not hold up" and notes RFID skimming is rare. [S] https://www.travelerstoday.com/articles/60752/20260805/anti-theft-bags-europe-travel-which-features-actually-stop-pickpockets.htm
- **[I]** Lead with the *convenience* proof (where your phone or cards go, side-zip access, hands-free) and the moment, not RFID/fear. That is consistent with the rulebook's "no theft-proof" rule.
- **Meta policy on fear:** ads must not contain "shocking, sensational or excessively violent content", and clickbait or sensational language is prohibited. [V] https://transparency.meta.com/policies/ad-standards/objectionable-content/violent-graphic-content/ ; https://transparency.meta.com/policies/ad-standards/deceptive-content/unrealistic-outcomes
- **[I]** A snatch re-enactment like Pacsafe's is risky for review; a crowded-train "cards on your side" moment is safe.
- **Hooks:** Meta's three hook types plus "brand in first 5 s" (above). Admetrics found specific angles about 3x more likely to win than vague outcome angles. [S/U]

**Post-Black-Friday / Q5 (Libra's sale ended 30 Nov)**
- CPMs bottom around 26 Dec, and competition returns 2-3 weeks later. [S/U] https://commonthreadco.com/blogs/thread/q5-starts-in-7-days ; https://confect.io/blog/how-are-january-ads-performing
- January CPMs run about 17-35% below December, but cost per purchase falls less (one large-account sample: CPM -17% vs CPP -7%). [U] https://groas.com/post/47-fewer-new-meta-ads-isn-t-a-january-buy-signal-what-i-d
- **Australia:** the ARA/Roy Morgan forecast put Boxing Day 2025 at A$1.6B (+4.3%), with clothing, footwear and accessories at A$216M on the day and A$3.83B for 25-31 Dec. [V] https://www.roymorgan.com/findings/10076-ara-roy-morgan-media-release-boxing-day-peak-season-2025
- Q5 creative advice: rougher and more native than Q4; target gift-card holders (about half redeem by Valentine's); show "intentional selection" rather than clearance. [U] Common Thread above
- **Gifting timing** (2025 ad-library sample): gift guides from ~28 Nov, shipping-deadline ads from ~7 Dec (median run 6 days), gift-card ads from ~18 Dec, after-Christmas sale from 25 Dec. [U] https://admakeai.com/blog/christmas-facebook-ad-examples

**Calendar implications for Libra [I]**
- Week of 17-24 Dec: last-shipping-day + gift messaging. Only if the AU post cut-off and the offer are confirmed in the product data.
- 26 Dec to mid Jan: a Boxing Day / New Year sale theme (only with a client-confirmed offer), plus "treat yourself" and travel (AU summer holidays, European trips).
- Late Jan: back-to-work commute and everyday-carry angles.

## 5. Competitors / category examples

- **Pacsafe:** see §4. About 100 active ads at the snapshot, mostly statics with 1-8 variants each. Recurring formats are review quote + stars, feature call-outs with arrows, us-vs-them, airline-fit dimensions, and four-panel "grid swap" uses. [V] https://runneth.com/library/pacsafe
- **Travelon:** sells through QVC/HSN and retail. Its message is the "5-Point Anti-Theft System" (slash-resistant body and strap, locking zips, RFID). A Travelon exec called anti-theft "a very popular, strong growth category". [S] https://www.foxnews.com/travel/why-this-bag-is-selling-out-on-qvc
- **Arden Cove:** style-first anti-theft, founder story, press awards, 663 Loox reviews; reviewers cite YouTube discovery. [S]
- **Handbag DTC case studies:** STATE Bags (Primer) reported a 40% YoY CAC drop and +12% ROAS from a seasonal creative strategy and more testing. [U] https://goprimer.com/case-study/state-bags
- No reliable AU handbag DTC Meta case study was found. [U]

## 6. Testing methodology (2026 practice)

- **Common structure:** a permanent ABO testing campaign (one concept per ad set, ~3-6 ads, run ≥7 days) that graduates winners into the Advantage+ Sales scaling campaign. Don't flip an existing campaign's budget type, because that resets learning. [S] https://segwise.ai/blog/abo-cbo-meta-ads-budget-strategies ; https://topgrowthmarketing.com/meta-ads-creative-testing-framework/
- **Meta's native Creative Testing:** set up from an existing ad, it compares 2-5 variants (some accounts get up to 10) inside the live ad set without resetting learning, with a share of budget (often ~20%) held for the test. No significance statistic is shown. [S] https://www.jonloomer.com/meta-creative-testing/ ; https://www.jonloomer.com/qvt/meta-expanding-creative-testing-10-ads/
- **Reading a winner:**
  - Judge on cost per purchase or ROAS, not CTR or hook rate.
  - Practitioner sample thresholds run ~50 conversions per variant; one guide requires ≥100 events or a repeated result.
  - Meta's own fatigue flags compare cost per result with the account's history.

  [S] https://www.channable.com/blog/meta-creative-testing
- **Flexible ads** (the successor to Dynamic Creative, up to 10 assets) are for giving placements options, not for split testing. A common pattern is to test concepts as separate ads, then bundle proven winners into a flexible ad. Per-asset reporting arrived 28 Oct 2026. [S] https://www.jonloomer.com/flexible-ad-format/
- **Incremental attribution** is an optional ad-set setting. Meta claims +20% results; independent tests show fewer reported but higher-quality conversions. [S/U] https://www.seerinteractive.com/insights/we-tested-metas-new-incremental-attribution-setting-on-1m-in-ad-spend.-heres-how-it-works
- **Iterating on winners:** keep the winning concept, change one variable (hook, first frame, spokesperson, format, length). Each *iteration* stays in the same concept; *diversification* is a new concept on a different dimension. [S] https://newengen.com/insights/meta-creative-diversification/
- **[I] Suggested loop for Libra:**
  1. Each batch goes into an ABO test campaign (one ad set per project body with its 4 hooks; statics grouped 3-4 per ad set by story type) at about A$100-200 a day per ad set for 7 days.
  2. Graduate ads under target CPA with ≥30-50 purchases into Advantage+ Sales.
  3. The weekly review feeds winners back as "iterate" briefs (new hook/first frame or new length) and losers as rulebook bans.
  4. Monitor the Creative Diversity rating per ad set; Low means add a new format or spokesperson, not more hook variants.
