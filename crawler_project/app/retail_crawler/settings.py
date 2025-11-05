# Minimal setup core configuration for Scrapy project

BOT_NAME = 'retail_crawler' # identifies your bot/crawler to websites
SPIDER_MODULES = ["retail_crawler.spiders"] # where Scrapy will look for spiders
NEWSPIDER_MODULE = "retail_crawler.spiders" # defines where new spiders are created

ROBOTSTXT_OBEY = True # Respects website robots.txt rules

# By adhering to robots.txt, we ensure ethical web scraping practices

# MongoDB connection settings
MONGO_URI = "mongodb://mongo:27017" # Default MongoDB URI
MONGO_DATABASE = "retail_crawler" # Default database name

# Item pipelines configuration
ITEM_PIPELINES = {
    "retail_crawler.pipelines.MongoPipeline": 300, # Custom pipeline for processing scraped items
}