import pymysql


class BilibiliPipeline:

    def open_spider(self, spider):
        self.conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password="123456",
            database="bilibili_analysis",
            charset="utf8mb4"
        )
        self.cursor = self.conn.cursor()

    def process_item(self, item, spider):
        sql = """
        INSERT INTO video(
            bvid,
            title,
            author,
            category,
            views,
            likes,
            comments,
            favorites,
            shares,
            duration,
            pubdate,
            cover
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE
            title=VALUES(title),
            author=VALUES(author),
            category=VALUES(category),
            views=VALUES(views),
            likes=VALUES(likes),
            comments=VALUES(comments),
            favorites=VALUES(favorites),
            shares=VALUES(shares),
            duration=VALUES(duration),
            pubdate=VALUES(pubdate),
            cover=VALUES(cover)
        """

        try:
            self.cursor.execute(
                sql,
                (
                    item["bvid"],
                    item["title"],
                    item["author"],
                    item["category"],
                    item["views"],
                    item["likes"],
                    item["comments"],
                    item["favorites"],
                    item["shares"],
                    item["duration"],
                    item["pubdate"],
                    item["cover"]
                )
            )
            self.conn.commit()

        except Exception as e:
            print("插入失败：", e)

        return item

    def close_spider(self, spider):
        self.cursor.close()
        self.conn.close()