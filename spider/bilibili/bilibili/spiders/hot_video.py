import scrapy
import json
from datetime import datetime

from bilibili.items import BilibiliItem


class HotVideoSpider(scrapy.Spider):
    name = "hot_video"

    start_urls = [
        "https://api.bilibili.com/x/web-interface/ranking/v2?rid=0&type=all"
    ]

    def parse(self, response):
        data = json.loads(response.text)

        videos = data["data"]["list"]

        for video in videos:
            item = BilibiliItem()

            item["bvid"] = video.get("bvid")
            item["title"] = video.get("title")

            pic = video.get("pic", "")
            item["cover"] = pic.replace("http://", "https://")

            item["author"] = video.get("owner", {}).get("name")
            item["category"] = video.get("tname")

            stat = video.get("stat", {})

            item["views"] = stat.get("view", 0)
            item["likes"] = stat.get("like", 0)
            item["comments"] = stat.get("reply", 0)
            item["favorites"] = stat.get("favorite", 0)
            item["shares"] = stat.get("share", 0)

            item["duration"] = video.get("duration", 0)

            pub_ts = video.get("pubdate")
            if pub_ts:
                item["pubdate"] = datetime.fromtimestamp(pub_ts)
            else:
                item["pubdate"] = None

            yield item