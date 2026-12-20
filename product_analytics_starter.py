"""产品分析实习练习 | 美国热门视频、订单统计和推送实验

运行方式：使用 Python 3.9 或更新版本，在终端运行 python product_analytics_starter.py
只用标准库。默认从 GitHub 的固定版本读取三个公开 CSV，在内存中分析。
离线使用时，把文件原名不变地放在脚本同一目录。三个练习也可以单独运行。

这是独立编写的入门练习，选取原仓库的数据与部分业务问题。未复制仓库代码。
"""

import csv
import gzip
import io
import math
import sqlite3
import statistics
from collections import Counter
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen


BASE = "https://raw.githubusercontent.com/"
VIDEO = ("mitchelljy/Trending-YouTube-Scraper/269a76231aa5f155b68bcc41b6289cac8ed95078/"
         "output/18.01.11_US_videos.csv")
SALES = ("DataWithBaraa/sql-data-analytics-project/ecac141a15fca6bcb03784c26579a5489eae733d/"
         "01_datasets/csv-files/gold.fact_sales.csv")
PUSH = ("matheusfacure/python-causality-handbook/4df1445987d3b6f9824d508863a1a2f0a503e888/"
        "causal-inference-for-the-brave-and-true/data/app_engagement_push.csv")


def rows(source):
    """优先读同名本地文件，只获取 CSV，不执行外部代码。"""
    path = Path(__file__).resolve().parent / source.split("/")[-1]
    if path.is_file():
        content = path.read_bytes()
    else:
        request = Request(BASE + source, headers={"Accept-Encoding": "gzip"})
        for attempt in range(3):
            try:
                with urlopen(request, timeout=30) as response:
                    content = response.read()
                    if response.headers.get("Content-Encoding") == "gzip":
                        content = gzip.decompress(content)
                break
            except (HTTPException, OSError, EOFError):
                if attempt == 2:
                    raise
    return csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""))


def video_mix(data):
    """视频榜单的品类构成。延伸题：按总播放量排序，第一名会改变吗？"""
    videos = list(data)
    ids = {v["video_id"] for v in videos}
    channels = {v["channelId"] for v in videos}
    categories = Counter(v["categoryId"] for v in videos)
    assert len(ids) == len(videos) == 200 and len(categories) == 14
    print(f"{len(ids)} 条独立视频，{len(channels)} 个频道，{len(categories)} 个类别")
    for category, count in categories.most_common(3):
        print(f"类别 {category}  |  {count} 条  |  占榜单 {count / len(videos):.1%}")
    print("样本仅覆盖美国一天的热门榜。想研究创作者留存，还需要连续多期的投稿记录。")


def orders(data):
    """用 SQLite 复核销售明细。延伸题：按月统计去重订单量和客单价。"""
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE sales (order_no TEXT, customer TEXT, day TEXT, amount INTEGER)")
        db.executemany(
            "INSERT INTO sales VALUES (?, ?, ?, ?)",
            ((r["order_number"], r["customer_key"], r["order_date"], int(r["sales_amount"]))
             for r in data),
        )
        # 每行代表一条商品明细。一笔订单可以购买多种商品。
        result = db.execute("""
            SELECT COUNT(*) AS lines,
                   COUNT(DISTINCT order_no) AS orders,
                   COUNT(DISTINCT customer) AS buyers,
                   SUM(amount) AS revenue
            FROM sales
        """).fetchone()
        lines, count, buyers, total = result
        assert result == (60398, 27659, 18484, 29356250)
        print(f"销售明细 {lines:,} 行，去重订单 {count:,} 笔，购买客户 {buyers:,} 人")
        print(f"销售额 {total:,}，客单价 {total / count:,.2f}，每笔订单平均 {lines / count:.2f} 行")
    finally:
        db.close()


def push_experiment(data):
    """复现手册第9章中的随机分组效应。延伸题：按实际送达分组会有什么偏差？"""
    groups = {0: [], 1: []}
    delivered = Counter()
    for r in data:
        group = int(r["push_assigned"])
        groups[group].append(float(r["in_app_purchase"]))
        delivered[group] += int(r["push_delivered"])
    for group, values in groups.items():
        print(f"分组 {group}  |  {len(values):,} 人  |  送达率 {delivered[group]/len(values):.2%}"
              f"  |  应用内购买指标均值 {statistics.mean(values):.3f}")
    # 保留分到推送组但没有收到推送的用户，估计分配到推送策略的平均影响。
    effect = statistics.mean(groups[1]) - statistics.mean(groups[0])
    se = math.sqrt(sum(statistics.variance(g) / len(g) for g in groups.values()))
    assert sum(map(len, groups.values())) == 10000 and abs(effect - 2.3636) < 0.001
    print(f"按随机分组计算的均值差（ITT）为 {effect:.4f} 个原始单位")
    print(f"独立样本、大样本近似下的 95% 置信区间为 [{effect-1.96*se:.3f}, {effect+1.96*se:.3f}]")
    print("分组依据是随机分配。实际送达可能受设备等因素影响，直接比较会引入选择偏差。")


if __name__ == "__main__":
    tasks = [("01  美国 YouTube 热门视频", VIDEO, video_mix),
             ("02  SQL 订单统计", SALES, orders),
             ("03  推送实验与数据回收", PUSH, push_experiment)]
    failures = []
    for title, source, analyze in tasks:
        print("\n" + title)
        try:
            analyze(rows(source))
        except (HTTPException, OSError, EOFError, AssertionError, ValueError, KeyError, csv.Error) as exc:
            failures.append(title)
            print("请检查网络或本地文件是否与固定版本一致。", repr(exc))
            print("原始数据下载地址", BASE + source)
    if failures:
        raise SystemExit("待核对的练习：" + "、".join(failures))
