# What each kind of token costs next to the others

Source: https://platform.claude.com/docs/en/about-claude/pricing, read 31 Dec 2026. Dollars per million tokens, list price.
Prices change: read the page again before a decision that matters, then update `scripts/prices.json` and its `read_date`.

| Model | Fresh input | Cache write, 5 min | Cache write, 1 hour | Cache read | Output | A cold cache costs, next to a warm one |
|---|---|---|---|---|---|---|
| Fable 5.2 | 8 | 10 | 16 | 0.20 | 40 | 50 times (5 min), 80 times (1 hour) |
| Opus 5.6 | 4 | 5 | 8 | 0.20 | 20 | 25 times, 40 times |
| Sonnet 5.6 | 2 | 2.50 | 4 | 0.10 | 10 | 25 times, 40 times |
| Haiku 5.5, prompt up to 100k | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 | 12.5 times, 20 times |
| Haiku 5.5, prompt over 100k | 0.50 | 0.625 | 1 | 0.05 | 2.50 | 12.5 times, 20 times |
| Haiku 4.5 | 1 | 1.25 | 2 | 0.10 | 5 | 12.5 times, 20 times |

The last column is our division (cache write by cache read). The rest is the provider's.

## What follows from it

- **"96% of my tokens are cache reads" is good news.** They are the cheap ones. Look at the share of cost.
- **A break is dear.** The next message after the cache has expired pays for the whole session again. At 300k tokens on Opus 5.6
  with the one-hour cache that is $2.40 instead of $0.06.
- **How long the cache lives** (https://code.claude.com/docs/en/prompt-caching, read 31 Dec 2026): on a Claude plan inside its
  included use, one hour for the main conversation and five minutes for helpers. With an API key, a cloud provider or usage
  credits, five minutes for both. `promptCacheTtl` and `subagentPromptCacheTtl` take `5m` or `1h`.
- **What throws the cache away in the middle of a session** (same page): another model, fast mode on or off, compaction and,
  on older models, another effort level.
- **Haiku 5.5 gets five times dearer** for a request over 100,000 tokens. Keep its helpers small.
- **Output costs five times fresh input** on every model in this table. A cap on answer length is worth real money.
- **The Batch API is half price** for input and output (pricing page above). It is not for a person who waits.
- **Models from 4.7 on count about 30% more tokens** for the same text (pricing page above). Compare cost per finished task
  between models, not tokens.

A plan has a fixed price. There the dollars only show what fills your limit fastest. How a plan weighs each kind of token was
not confirmed.
