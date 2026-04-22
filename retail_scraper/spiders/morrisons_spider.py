import scrapy
from datetime import datetime, timezone
import json


class MorrisonsSpider(scrapy.Spider):
    name = "morrisons_spider"
    start_urls = ["https://groceries.morrisons.com/api/webproductpagews/v6/product-pages?includeAdditionalPageInfo=true&maxPageSize=300&maxProductsToDecorate=300&tag=web&tag=category-item"]

    IGNORE_CATEGORIES = {
        "Events, Inspiration & Ways To Save",
        "Offers",
        "Seasonal",
    }

    UNIT_MAP = {
        "fop.price.per.each": "each",
        "fop.price.per.litre": "litre",
        "fop.price.per.kg": "kg",
        "fop.price.per.100ml": "per 100ml",
        "fop.price.per.100g": "per 100g",
    }

    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 1,
        "DOWNLOAD_DELAY": 2,
        "LOG_LEVEL": "INFO",
        "DEFAULT_REQUEST_HEADERS": {
            "Accept": "application/json",
            "Accept-Language": "en-GB,en;q=0.9",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "ecom-request-source": "web",
            "Referer": "https://groceries.morrisons.com/categories",
        },
        "FEEDS": {
            "morrisons_output.jl": {
                "format": "jsonlines",
                "encoding": "utf8",
            }
        }
    }

    def __init__(self):
        super().__init__()
        self.seen_ids = set()
        self.categories = set()
        self.category_paths = set()

    def category_tree(self):
        tree = {}
        for path in self.category_paths:
            node = tree
            for category in path:
                node = node.setdefault(category, {})
        return tree

    def parse(self, response):
        data = response.json()

        first_group = data.get("productGroups", [{}])[0]
        first_product = first_group.get("decoratedProducts", [{}])[0]

        if first_product.get("price") is None:
            self.logger.warning("Price information is missing for the first product. Check if the API response structure has changed.")
            product_ids = [
                p.get("productId")
                for g in data.get("productGroups", [])
                for p in g.get("decoratedProducts", [])
            ]

            yield scrapy.Request(
                url="https://groceries.morrisons.com/api/webproductpagews/v6/products",
                method="PUT",
                body=json.dumps({"productIds": product_ids}),
                headers={"Content-Type": "application/json"},
                callback=self.parse_decorated_products,
            )
        else:
            yield from self.yield_products(data)

        # Pagination
        next_token = data.get("metadata", {}).get("nextPageToken")
        if next_token:
            self.logger.info(f"Next page token: {next_token}")
            next_url = (
                f"https://groceries.morrisons.com/api/webproductpagews/v6/product-pages"
                f"?includeAdditionalPageInfo=false&maxPageSize=300&maxProductsToDecorate=300"
                f"&pageToken={next_token}&tag=web&tag=category-item"
            )
            yield scrapy.Request(url=next_url, callback=self.parse)
        else:
            self.logger.info("No next page token found.")

    def parse_decorated_products(self, response):
        data = response.json()
        for product in data.get("products", []):
            item = self.build_item(product)
            if item:
                yield item

    def yield_products(self, data):
        for group in data.get("productGroups", []):
            for product in group.get("decoratedProducts", []):
                item = self.build_item(product)
                if item:
                    yield item

    def build_item(self, product):
        product_id = product.get("productId")

        # Handle deduplication
        if product_id in self.seen_ids:
            return None
        self.seen_ids.add(product_id)

        path = product.get("categoryPath", [])

        # Filter ignored categories
        path = [c for c in path if c not in self.IGNORE_CATEGORIES]

        # Store full filtered category paths
        self.category_paths.add(tuple(path))

        # Store unique categories for later analysis
        for c in path:
            self.categories.add(c)

        if not path:
            return None

        # Resolve unit size via UNIT_MAP, fall back to raw value if unmapped
        raw_unit = product.get("unitPrice", {}).get("unit")
        unit_size = self.UNIT_MAP.get(raw_unit, raw_unit)

        # Extract promotion data if present
        promotions = product.get("promotions", [])
        if promotions:
            promo = promotions[0]
            promo_data = {
                "description": promo.get("description"),
                "type": promo.get("type"),
                "promo_price": product.get("promoPrice", {}).get("amount"),
                "promo_unit_price": product.get("promoUnitPrice", {}).get("price", {}).get("amount"),
            }
        else:
            promo_data = None

        return {
            "product_id": product_id,
            "retailer_product_id": product.get("retailerProductId"),
            "type": product.get("type"),
            "name": product.get("name"),
            "brand": product.get("brand"),
            "pack_size": product.get("packSizeDescription"),
            "category_path": path,
            "promotion": promo_data,

            # Price history tracking fields
            "price_data": {
                "price": product.get("price", {}).get("amount"),
                "unit_price": product.get("unitPrice", {}).get("price", {}).get("amount"),
                "currency": product.get("price", {}).get("currency"),
                "unit_size": unit_size,
                "available": product.get("available"),
                "rating": product.get("ratingSummary", {}).get("overallRating"),
                "rating_count": product.get("ratingSummary", {}).get("count"),
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
        }

    def print_tree(self, node, level=0):
        for key, value in node.items():
            self.logger.info("  " * level + "-- " + key)
            self.print_tree(value, level + 1)

    def closed(self, reason):
        self.logger.info("Unique categories discovered:")
        tree = self.category_tree()
        self.print_tree(tree)

        for c in sorted(self.categories):
            self.logger.info(c)