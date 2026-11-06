# CheckDomainRating.com

**Author:** checkdomainrating
**Version:** 0.0.1
**Type:** tool
**Source:** https://github.com/Check-Domain-Rating/dify-plugin

## What it does

Your app or agent finds a website and has to decide: is it worth trusting, linking to or chasing? Guessing from the page alone is slow and often wrong.

This plugin looks up the CheckDomainRating.com rating for up to 100 domains in one call. The rating is an independent 0 to 100 logarithmic rating based on the number and authority of unique linking domains, computed from our own web-scale link index, refreshed monthly. A higher rating means more sites link to it.

## Tools

- **Check domain ratings**: give it domains or URLs (split by commas, spaces or new lines, at most 100). It sends back each one with its cleaned domain and rating, as text and as JSON.
- **List data downloads**: lists the monthly data files (Parquet) your key can download, each with a short-lived link. This one needs a data licence.

## Setup

1. Make a free API key at https://checkdomainrating.com/en/domain-rating-api. A free key gives you 25 calls a day (the count resets at midnight UTC), with up to 100 domains in each call.
2. In Dify, open **Plugins**, find **CheckDomainRating.com** and install it.
3. Open the plugin, choose **Authorize** and paste your API key. Checking the key does not use up any of your daily calls.
4. Add **Check domain ratings** to an agent, a workflow or a chatflow.

## Required APIs and credentials

- A CheckDomainRating.com API key (free). It is sent as `Authorization: Bearer <key>`.
- The plugin only connects to `https://checkdomainrating.com` over HTTPS. Your Dify server needs to be able to reach it.

## Example

Input:

```
example.com, https://www.bbc.co.uk/news, not a domain
```

Text result:

```
example.com: rating: 38
bbc.co.uk: rating: 56
not a domain: no rating
```

JSON result:

```json
{
  "generated_at": "2026-11-06T06:25:56Z",
  "month": "2025-12",
  "count": 3,
  "ratings": [
    {"input": "example.com", "domain": "example.com", "rating": 38},
    {"input": "https://www.bbc.co.uk/news", "domain": "bbc.co.uk", "rating": 56},
    {"input": "not a domain", "domain": null, "rating": null}
  ]
}
```

## Limits and errors

- 100 domains a call.
- A free key has 25 calls a day. When they are used up, the tool says so and says when the count resets.
- The monthly plan ($149) lifts the daily limit and includes the newest data file. The yearly data licence ($1,499) includes every monthly file. See https://checkdomainrating.com/data.

## Privacy

See [PRIVACY.md](PRIVACY.md).

## Support

Email hello@checkdomainrating.com.
