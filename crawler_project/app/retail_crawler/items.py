import scrapy

class RetailCrawlerItem(scrapy.Item):
    product_name = scrapy.Field()
    price = scrapy.Field()
    url = scrapy.Field()