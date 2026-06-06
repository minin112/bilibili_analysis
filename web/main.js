const BASE_URL = "http://127.0.0.1:5000";

function formatNum(num) {
    return Number(num || 0).toLocaleString();
}

function shortText(text, len = 8) {
    if (!text) return "";
    return text.length > len ? text.slice(0, len) + "..." : text;
}

axios.get(`${BASE_URL}/api/summary`).then(res => {
    document.getElementById("videoCount").innerText = formatNum(res.data.video_count);
    document.getElementById("totalViews").innerText = formatNum(res.data.total_views);
    document.getElementById("totalLikes").innerText = formatNum(res.data.total_likes);
    document.getElementById("totalComments").innerText = formatNum(res.data.total_comments);
    document.getElementById("totalFavorites").innerText = formatNum(res.data.total_favorites);
    document.getElementById("totalShares").innerText = formatNum(res.data.total_shares);
});

axios.get(`${BASE_URL}/api/author_top10`).then(res => {

    const chart = echarts.init(
        document.getElementById("authorChart")
    )

    chart.setOption({

        title: [
            {
                text: "UP主排行榜（按播放量）TOP10",
                left: "center",
                textStyle: {
                    color: "#fff"
                }
            },
            {
                text: "播放量（万）",
                right: 20,
                top: 15,
                textStyle: {
                    color: "#94a3b8",
                    fontSize: 12,
                    fontWeight: "normal"
                }
            }
        ],

        tooltip: {
            trigger: "axis"
        },

        grid: {
            left: 70,
            right: 15,
            top: 60,
            bottom: 30,
            containLabel: true
        },

        xAxis: {

            type: "value",

            name: "万",

            interval: 500,

            nameTextStyle: {
                color: "#fff"
            },

            axisLabel: {
                color: "#fff"
            },

            splitLine: {
                lineStyle: {
                    color: "#334155"
                }
            }
        },

        yAxis: {

            type: "category",

            data: res.data
                .map(item => item.author)
                .reverse(),

            axisLabel: {
                color: "#fff"
            }
        },

        series: [{
            type: "bar",

            data: res.data
                .map(item => item.views)
                .reverse(),

            barWidth: 18,
            label: {
                show: true,
                position: "right",
                color: "#fff",
                formatter: function (params) {
                    return params.value.toLocaleString();
                }
            }

        }]
    })
})

axios.get(`${BASE_URL}/api/top_views`).then(res => {
    const chart = echarts.init(document.getElementById("viewsChart"));

    const data = res.data.reverse();

    const yData = data.map((item, index) => {
        return `{img${index}|}  ${shortText(item.title, 8)}`;
    });

    const rich = {};

    data.forEach((item, index) => {
        rich[`img${index}`] = {
            width: 44,
            height: 26,
            align: "left",
            backgroundColor: {
    image: `${BASE_URL}/api/image?url=${encodeURIComponent(item.cover)}`
}
        };
    });

    chart.setOption({
        title: [
            {
                text: "播放量TOP10视频",
                left: "center",
                textStyle: {
                    color: "#fff",
                    fontSize: 16
                }
            },
            {
                text: "播放量（万）",
                right: 20,
                top: 15,
                textStyle: {
                    color: "#94a3b8",
                    fontSize: 12,
                    fontWeight: "normal"
                }
            }
        ],

        tooltip: {
            trigger: "axis"
        },

        grid: {
            left: 60,
            right: 50,
            top: 60,
            bottom: 35,
            containLabel: true
        },

        xAxis: {
            type: "value",
            min: 0,
            splitNumber: 5,
            axisLabel: {
                color: "#fff"
            },
            splitLine: {
                lineStyle: {
                    color: "#334155"
                }
            }
        },

        yAxis: {
            type: "category",
            data: yData,
            axisLabel: {
                color: "#fff",
                fontSize: 12,
                rich: rich
            }
        },

        series: [
            {
                type: "bar",
                data: data.map(item => item.views),
                barWidth: 18,
                itemStyle: {
                    color: "#818cf8"
                },
                label: {
                    show: true,
                    position: "right",
                    color: "#fff",
                    formatter: function (params) {
                        return params.value;
                    }
                }
            }
        ]
    });
});

axios.get(`${BASE_URL}/api/category`).then(res => {
    const chart = echarts.init(document.getElementById("categoryChart"));

    chart.setOption({
        title: {text: "热门视频分区分布", left: "center", textStyle: {color: "#fff"}},
        tooltip: {trigger: "item"},
        legend: {bottom: 8, textStyle: {color: "#fff"}},
        series: [{
            type: "pie",
            radius: ["38%", "62%"],
            center: ["50%", "48%"],
            data: res.data
        }]
    });
});

axios.get(`${BASE_URL}/api/wordcloud`).then(res => {
    const chart = echarts.init(document.getElementById("wordChart"));

    chart.setOption({
        title: {text: "热门关键词词云", left: "center", textStyle: {color: "#fff"}},
        tooltip: {},
        series: [{
            type: "wordCloud",
            shape: "circle",
            sizeRange: [14, 55],
            rotationRange: [-45, 45],
            gridSize: 8,
            data: res.data,
            width: '95%',
            height: '90%',

            left: 'center',
            top: 'center',
        }]
    });
});

axios.get(`${BASE_URL}/api/pubdate_trend`).then(res => {
    const chart = echarts.init(document.getElementById("pubdateChart"));

    chart.setOption({
        title: {text: "发布时间趋势", left: "center", textStyle: {color: "#fff"}},
        tooltip: {trigger: "axis"},
        grid: {left: 50, right: 30, top: 60, bottom: 45},
        xAxis: {
            type: "category",
            data: res.data.map(item => item.time),
            axisLabel: {color: "#fff", rotate: 30}
        },
        yAxis: {
            type: "value",
            axisLabel: {color: "#fff"},
            splitLine: {lineStyle: {color: "#334155"}}
        },
        series: [{
            type: "line",
            smooth: true,
            data: res.data.map(item => item.count),
            itemStyle: {color: "#22c55e"},
            lineStyle: {color: "#22c55e"},
            areaStyle: {}
        }]
    });
});

axios.get(`${BASE_URL}/api/duration`).then(res => {
    const chart = echarts.init(document.getElementById("durationChart"));

    chart.setOption({
        title: {text: "视频时长分布", left: "center", textStyle: {color: "#fff"}},
        tooltip: {trigger: "axis"},
        grid: {left: 45, right: 25, top: 60, bottom: 45},
        xAxis: {
            type: "category",
            data: res.data.map(item => item.name),
            axisLabel: {color: "#fff"}
        },
        yAxis: {
            type: "value",
            axisLabel: {color: "#fff"},
            splitLine: {lineStyle: {color: "#334155"}}
        },
        series: [{
            type: "bar",
            data: res.data.map(item => item.value),
            itemStyle: {color: "#f97316"}
        }]
    });
});