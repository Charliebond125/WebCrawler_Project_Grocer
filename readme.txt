So far I have learned how to implement scrapy and playwright to gather quotes.

Specifically, learning about the different elements that scrapy requires and what the engine can do.
I can utilise scrolling elements, waiting, and exporting to json format.

!!!scrapy/playwright only operates through wsl in windows.!!!

Next stage is loading a dynamic, javascript heavy website - 

This will require a specific set of commands through scrapy/playwright
using a headless browser. I am using morrisons, as this seems to be a friendlier website

I will need to consider the following:

Infinite scrolling elements
Waiting for content to load
Ignoring images
Only pulling the required div class containers that have information needed
I will also need to consider stealth options when scraping

    - Rotating proxys under residential IP's
    - VPNs
    - Immitating real behaviour user
    - Saving cookies
    - Disable webdrivers
    - Use playwright stealth or headed browser with window minimised
    - Manually set web browser screen resolution


Okay, so far I have got it working without the additional stealth mode stuff.
I did have to implement batch processing as it only pulled the first 16 items intially.
This was problematic, but now it saves it after every 5 page scrolls and then clears the memory.


UPDATE: 02/02/26
So far, the scraper has been updated to include the logic of:

~ Use "parse_with_scroll" as the controller
# Manages scrolling, waiting and loading pages
~ Use a parser/extraction node "extract_products" which manages:
# specific selectors, cleans output and constructs json output.

The functionality of the scraper is build on reusibility later on.

UPDATE: 08/02/26

Functionality has been improved. The logic is now:

### 

Navigation
    - Start requests
    - Parse categories
Rendering
    - Playwright setup (as a shared helper)
Extraction
    - Parse products with scrolling
    - Extract products in categories


UPDATED README. 21/02/26

    #############################
    readme produced and summerised 
    from work done in development 
    and individual research
    #############################

# Morrisons Grocery Scraper — Research & Development Notes

A personal project to scrape and store product data from Morrisons' online grocery store, with the longer-term goal of building a cross-retailer price comparison tool.

---

## Project Status

**Current Stage:** Proof of concept — single retailer (Morrisons), API discovery complete, transitioning from Playwright scraper to direct API approach.

---

## Background

This project started as a Scrapy-Playwright spider that rendered the Morrisons website in a headless browser, scrolled through infinite-scroll category pages, and parsed product data from the HTML. While functional, this approach was slow due to browser overhead and scroll simulation.

Through network traffic analysis (browser DevTools → Network tab → Fetch/XHR filter), an internal API endpoint was discovered that powers the Morrisons website frontend. This changes the architecture significantly.

---

## API Discovery

### The Endpoint

```
GET https://groceries.morrisons.com/api/webproductpagews/v6/product-pages
```

**Key findings:**
- No authentication required — the endpoint is fully open
- No session cookies or API keys needed
- Returns structured JSON directly
- Confirmed working via a simple `curl` request with only a `User-Agent` header

### Query Parameters

| Parameter | Value | Notes |
|---|---|---|
| `maxPageSize` | `300` | Number of products per page, likely adjustable higher |
| `maxProductsToDecorate` | `30` | How many products receive full detail decoration per page |
| `tag` | `web`, `category-item` | Required tags |
| `includeAdditionalPageInfo` | `true` | Returns category tree and filters |
| `categoryId` | e.g. `176738` | Filter by retailer category ID |
| `pageToken` | token string | For pagination (see below) |

### Response Structure

The response contains three top-level keys:

**`productGroups`** — Products grouped by type (e.g. `on_offer`). Each group contains:
- `decoratedProducts` — fully detailed product objects (up to `maxProductsToDecorate` per page)
- `otherProductIds` — UUID array for remaining products (require a secondary PUT request to enrich)

**`metadata`** — Contains `nextPageToken` for pagination. When absent, all pages have been retrieved.

**`additionalPageInfo`** — Contains the full category tree with `retailerCategoryId`, `productCount`, subcategories, available filters, and sort options.

### Pagination

The API uses token-based pagination rather than page numbers:

```
Request 1:  ?maxPageSize=300&tag=category-item
Response:   { "metadata": { "nextPageToken": "b7e3e18c-..." } }

Request 2:  ?maxPageSize=300&tag=category-item&pageToken=b7e3e18c-...
Response:   { "metadata": { "nextPageToken": "next-token..." } }

# Continue until nextPageToken is absent
```

### Category Discovery

A single call to the endpoint (without a `categoryId`) returns all 22 top-level categories in `additionalPageInfo.categories`, including:

- `name` — Human readable category name
- `retailerCategoryId` — Numeric ID used in URL and API filtering
- `categoryId` — Internal UUID
- `productCount` — Total products in category
- `childCategories` — Subcategory tree

This means category IDs no longer need to be hardcoded — they can be discovered dynamically from a single bootstrapping request.

### Known Categories (as of February 2026)

| Category | retailerCategoryId | productCount |
|---|---|---|
| New | 192077 | 478 |
| Fruit, Veg & Flowers | 176738 | 658 |
| Meat & Fish | 179549 | 856 |
| Fresh & Chilled Foods | 176739 | 3595 |
| Bakery & Cakes | 102210 | 983 |
| Frozen Food | 180331 | 1335 |
| Food Cupboard | 102705 | 4500 |
| Treats & Snacks | 193648 | 2332 |
| Dietary & Lifestyle Foods | 192319 | 1982 |
| World Foods | 182137 | 1571 |
| Drinks | 103644 | 1042 |
| Beer, Wines & Spirits | 103120 | 2022 |
| Toiletries & Beauty | 102838 | 2903 |
| Health, Wellbeing & Medicines | 103497 | 1409 |
| Baby & Toddler | 177598 | 1068 |
| Household | 102063 | 1295 |
| Pet Shop | 102207 | 984 |
| Home & Garden | 166274 | 1907 |
| Toys, Clothing & Entertainment | 166275 | 1479 |
| Kiosk | 193483 | 636 |
| Events, Inspiration & Ways To Save | 192189 | 4462 |

**Estimated total catalogue: ~38,000+ products**

### Secondary Enrichment Endpoint (PUT)

For products returned as UUIDs only in `otherProductIds`, full product data can be fetched via:

```
PUT https://groceries.morrisons.com/api/webproductpagews/v6/products
Body: ["uuid-1", "uuid-2", ...]
```

This returns the same product object structure as `decoratedProducts`. Setting `maxProductsToDecorate` high enough on the GET request may reduce or eliminate the need for this secondary call.

---

## Product Data Schema

Each decorated product contains:

```json
{
  "productId": "uuid",
  "retailerProductId": "numeric-id",
  "name": "Product Name",
  "brand": "Brand Name",
  "packSizeDescription": "200g",
  "price": { "amount": "2.50", "currency": "GBP" },
  "unitPrice": { "price": { "amount": "1.25" }, "unit": "fop.price.per.100gram" },
  "promoPrice": { "amount": "1.75", "currency": "GBP" },
  "promotions": [{ "description": "Now £1.75, Was £2.50", "type": "OFFER" }],
  "available": true,
  "categoryPath": ["Fresh & Chilled Foods", "Yogurts", "Gut Health"],
  "ratingSummary": { "overallRating": "4.6", "count": 43 },
  "alcohol": false,
  "isNew": false
}
```

This is richer than what the original Playwright scraper captured — notably adding `brand`, `packSizeDescription`, `categoryPath`, `available` status, structured promotion data including promotional price, and ratings.

---

## Current Scraped JSON Schema

The existing Playwright spider outputs the following normalised format:

```json
{
  "retailer": "Morrisons",
  "category": "192077",
  "category_name": "New",
  "product_id": "115602010",
  "title": "Product Name",
  "price": "£3.00",
  "price_per_unit": null,
  "offer": "When it's gone it's gone",
  "url": "https://groceries.morrisons.com/products/...",
  "scraped_at": "2026-02-09T22:09:43.101359"
}
```

The migration to the API approach will enrich this schema with additional fields from the API response.

---

## Architecture — Current vs Planned

### Current (Playwright)
```
Scrapy Spider
  → Playwright launches headless browser
  → Navigates to category page
  → Accepts cookies
  → Scrolls page to trigger lazy loading
  → Parses HTML for product cards
  → Extracts data via CSS selectors
  → Writes to morrisons.json
```

### Planned (Direct API)
```
Scrapy Spider (no Playwright)
  → Bootstrap GET request → extract all category IDs + product counts
  → For each category:
      → GET request with categoryId + maxPageSize
      → Parse decoratedProducts directly from JSON
      → Follow nextPageToken until exhausted
  → Writes to morrisons.json
```

The planned approach eliminates browser overhead entirely, making it significantly faster and more reliable.

---

## Roadmap

- [x] Working Playwright spider for category scraping
- [x] Discovered open internal API endpoint
- [x] Confirmed no auth required via curl
- [x] Identified pagination mechanism (token-based)
- [x] Identified category discovery mechanism
- [ ] Migrate spider to direct API approach
- [ ] Increase `maxProductsToDecorate` to reduce/eliminate PUT enrichment step
- [ ] Validate full catalogue coverage against known `productCount` values
- [ ] Set up GitHub Actions for scheduled runs
- [ ] Migrate JSON storage to PostgreSQL
- [ ] Add price change tracking (delta between scrape runs)
- [ ] Extend to additional retailers

---

## Tech Stack

- Python 3
- Scrapy
- Scrapy-Playwright (current, to be deprecated for Morrisons)
- JSON (current storage, PostgreSQL planned)

---

## Notes & Caveats

- This project is for personal/educational use only
- The API endpoint is undocumented and unofficial — it may change without notice
- Scraping at high volume or frequency may violate Morrisons' Terms of Service
- Rate limiting should be applied as a courtesy regardless of whether it is enforced

---

*Last updated: February 2026*
Next plan

crawler_test/
├── quotes_scraper/
│   ├── spiders/
│   │   ├── morrisons_spider.py
│   │   ├── tesco_spider.py
│   │   ├── sainsburys_spider.py
│   │   ├── asda_spider.py
│   │   └── waitrose_spider.py
│   ├── pipelines.py        # shared SQLite/PostgreSQL pipeline
│   ├── items.py            # shared item schema
│   └── settings.py         # shared settings

I've worked out how to use the api to crawl all 30k products from morrisons.
