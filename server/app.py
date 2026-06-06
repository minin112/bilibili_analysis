from flask import Flask, jsonify
from flask_cors import CORS
import pymysql
import jieba
import requests
from flask import request, Response
from collections import Counter

app = Flask(__name__)
CORS(app)


def get_conn():
    return pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password="123456",
        database="bilibili_analysis",
        charset="utf8mb4"
    )


@app.route("/")
def home():
    return jsonify({"msg": "B站热门视频数据分析系统后端运行成功"})


@app.route("/api/summary")
def summary():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            IFNULL(SUM(views), 0),
            IFNULL(SUM(likes), 0),
            IFNULL(SUM(comments), 0),
            IFNULL(SUM(favorites), 0),
            IFNULL(SUM(shares), 0)
        FROM video
    """)

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return jsonify({
        "video_count": row[0],
        "total_views": int(row[1]),
        "total_likes": int(row[2]),
        "total_comments": int(row[3]),
        "total_favorites": int(row[4]),
        "total_shares": int(row[5])
    })


@app.route("/api/author_top10")
def author_top10():

    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            author,
            SUM(views) AS total_views
        FROM video
        WHERE author IS NOT NULL
        AND author <> ''
        GROUP BY author
        ORDER BY total_views DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify([
        {
            "author": row[0],
            "views": round(row[1] / 10000)
        }
        for row in rows
    ])

@app.route("/api/top_views")
def top_views():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title, views,cover
        FROM video
        ORDER BY views DESC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify([
        {"title": row[0], "views": int(row[1]/10000),"cover": row[2]}
        for row in rows
    ])

@app.route("/api/image")
def proxy_image():
    url = request.args.get("url")

    if not url:
        return "missing url", 400

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.bilibili.com/"
    }

    resp = requests.get(url, headers=headers, timeout=10)

    return Response(
        resp.content,
        content_type=resp.headers.get("Content-Type", "image/jpeg")
    )

@app.route("/api/category")
def category():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, COUNT(*)
        FROM video
        GROUP BY category
        ORDER BY COUNT(*) DESC
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    result = []
    other_count = 0

    for index, row in enumerate(rows):
        if index < 6:
            result.append({
                "name": row[0],
                "value": row[1]
            })
        else:
            other_count += row[1]

    if other_count > 0:
        result.append({
            "name": "其他",
            "value": other_count
        })

    return jsonify(result)


@app.route("/api/wordcloud")
def wordcloud():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("SELECT title FROM video")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    text = ""
    for row in rows:
        if row[0]:
            text += row[0] + " "

    words = jieba.lcut(text)

    stop_words = {
        "的", "了", "是", "我", "你", "他", "她", "它",
        "一个", "这个", "那个", "这些", "那些",
        "我们", "你们", "他们", "大家",
        "什么", "怎么", "为什么", "如何", "以为",
        "真的", "不是", "就是", "可以", "没有",
        "一下", "这么", "那么", "还是", "已经",
        "视频", "播放", "观看", "投稿", "内容",
        "今天", "明天", "昨天", "现在", "时候",
        "原来", "终于", "竟然", "直接", "不会",
        "不要", "不能", "只有", "还有", "其实",
        "自己", "别人", "感觉", "可能", "应该",
        "发现", "起来", "出来", "进去", "知道",
        "看到", "真的", "哈哈", "哈哈哈", "啊啊",
        "合集", "完整版", "全程", "高清", "官方","演示","如果","两个",
        "一定", "半个", "60", "一段", "三块", "不儿", "第一集"
    }

    words = [
        word for word in words
        if len(word) > 1 and word not in stop_words
    ]

    counter = Counter(words)

    return jsonify([
        {"name": word, "value": count}
        for word, count in counter.most_common(100)
    ])


@app.route("/api/pubdate_trend")
def pubdate_trend():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DATE_FORMAT(pubdate, '%H:%i'), COUNT(*)
        FROM video
        WHERE pubdate IS NOT NULL
        GROUP BY DATE_FORMAT(pubdate, '%H:%i')
        ORDER BY DATE_FORMAT(pubdate, '%H:%i')
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify([
        {
            "time": row[0],
            "count": row[1]
        }
        for row in rows
    ])


@app.route("/api/duration")
def duration():
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUM(CASE WHEN duration > 0 AND duration < 60 THEN 1 ELSE 0 END),
            SUM(CASE WHEN duration >= 60 AND duration < 180 THEN 1 ELSE 0 END),
            SUM(CASE WHEN duration >= 180 AND duration < 300 THEN 1 ELSE 0 END),
            SUM(CASE WHEN duration >= 300 AND duration < 600 THEN 1 ELSE 0 END),
            SUM(CASE WHEN duration >= 600 THEN 1 ELSE 0 END)
        FROM video
    """)

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    return jsonify([
        {"name": "0-1分钟", "value": int(row[0] or 0)},
        {"name": "1-3分钟", "value": int(row[1] or 0)},
        {"name": "3-5分钟", "value": int(row[2] or 0)},
        {"name": "5-10分钟", "value": int(row[3] or 0)},
        {"name": "10分钟以上", "value": int(row[4] or 0)}
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)