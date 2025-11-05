import scrapy # type: ignore
import pymongo # type: ignore 
import os

class TescoSpider(scrapy.Spider):
    name = "tesco_spider"
    start_urls = ["https://quotes.toscrape.com/"]

    # Function that extends a class while preserving parents initialization
    # This is necessary to set up the MongoDB connection
    # Makes the class flexible to accept additional arguments
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        mongo_uri = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
        self.client = pymongo.MongoClient(mongo_uri)
        self.db = self.client["retail_crawler"]
        self.collection = self.db["quotes"]

    # Some code found on github by user: changemu --> python + scrapy + mongodb example
    def parse(self, response):
        for quote in response.css("div.quote"): # Iterating over each quote block
            item = {
                "text": quote.css("span.text::text").get(), # Storing quote text
                "author": quote.css("small.author::text").get(), # Storing author name
                "tags": quote.css("div.tags a.tag::text").getall(), # Storing tags as a list
            }
            self.collection.insert_one(item)
            yield item # Yielding the item for Scrapy's internal processing

    def closed(self, reason):
        self.client.close() # Closing the MongoDB connection when spider is done
    