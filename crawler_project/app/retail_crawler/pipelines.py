import pymongo 

class MongoPipeline:
    def open_spider(self, spider):
        self.client = pymongo.MongoClient(spider.settings.get("MONGO_URI", "mongodb://mongodb:27017"))
        self.db = self.client[spider.settings.get("MONGO_DATABASE")]
        self.collection = self.db["products"]

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):
        self.collection.insert_one(dict(item))
        return item