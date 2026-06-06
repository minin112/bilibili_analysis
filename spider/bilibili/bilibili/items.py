import scrapy


class BilibiliItem(scrapy.Item):
    bvid = scrapy.Field()
    title = scrapy.Field()
    author = scrapy.Field()
    category = scrapy.Field()

    views = scrapy.Field()
    likes = scrapy.Field()
    comments = scrapy.Field()
    favorites = scrapy.Field()
    shares = scrapy.Field()

    duration = scrapy.Field()
    pubdate = scrapy.Field()
    cover = scrapy.Field()