"""Teaching examples for the ten pinned versions. Each is independent of upstream code."""
ex=[
dict(index="每日记录怎样还原投稿？",dest="新建 supply_weekly.ipynb",file="Statistics_KuaiRec.ipynb",place="Load data → item_daily_features",start="从 Load data 中找到读取视频日表的那一行，只复制这段读取逻辑到新笔记本。分析时保留两份数据，一份按作品去重数投稿，另一份保留每日记录算播放。",before="同一视频在周一和周二各有一行，按行计数会变成两次投稿。",after="先验证每个视频只对应一个作者与上传日，再按上传周分组。以下模拟样本中，3 条日记录只代表 2 部作品，共获得 140 次播放。",code="""import pandas as pd
daily = pd.DataFrame({
    "video_id": [101, 101, 102], "author_id": [7, 7, 7],
    "upload_dt": ["2024-01-01", "2024-01-01", "2024-01-02"],
    "date": ["2024-01-01", "2024-01-02", "2024-01-02"],
    "play_cnt": [60, 30, 50]})
key = ["video_id", "author_id", "upload_dt"]
posts = daily[key].drop_duplicates()
assert posts.video_id.is_unique
print(len(posts), daily.play_cnt.sum())  # 2, 140""",
test="把第二行作者从 7 改成 8，断言应触发。先找出同一视频出现两个作者的原因，再继续算。"),
dict(index="缺少点踩数，点赞为何变成零？",dest="复制 scraper.py 为 scraper_local.py",file="scraper.py",place="get_videos() 的互动字段分支",lines=(77,98),start="只调整字段解析。原始快照另存，分析代码读本地 CSV。先在副本中用两条模拟响应测试，不用访问接口。",before="原代码同时要求 likeCount 和 dislikeCount 存在。若只有 42 个赞、没有点踩字段，输出会把点赞也记为 0。",after="两个字段分别解析。缺失记为空值，确实返回 0 时保留 0。把空值写成空单元格，避免用缺字段直接推断用户关闭了评分。",code="""def read_counts(stats):
    def number(key):
        v = stats.get(key)
        return int(v) if v not in (None, "") else None
    return number("likeCount"), number("dislikeCount")

assert read_counts({"likeCount": "42"}) == (42, None)
assert read_counts({"likeCount": "0"}) == (0, None)
# 在 get_videos 内用此函数读取当前视频的 statistics
# likes, dislikes = read_counts(statistics)""",
test="检查写出逻辑，推荐用 csv.writer 写入原始字段，避免先加引号再写两遍。旧 CSV 已丢失的计数不能从 0 逆推出真实值。"),
dict(index="客户报告为何随运行日期改变？",dest="新建 14_customer_snapshot.sql",file="03_scripts/12_report_customers.sql",place="base_query 和 recency",lines=(33,102),start="先将原文件从 WITH base_query 开始的只读查询复制出来，不复制 DROP VIEW 或 CREATE VIEW。原报告在年龄和最近消费间隔两处引用运行日，先统一为固定分析日。",before="同一份历史数据每月重跑，用户就会被动多出一个月的未消费时间。另一个问题是整型金额除以整型订单数可能丢掉小数。",after="先限定截止日，再做客户汇总。下面用天数表示最近消费间隔，用小数表示客单价。如果保留原报告的年龄分层，也要同步改成截止日年龄。",code="""DECLARE @as_of date = '20140128';
SELECT customer_key,
       COUNT(DISTINCT order_number) AS orders,
       DATEDIFF(day, MAX(order_date), @as_of) AS days_since,
       CAST(SUM(sales_amount) AS decimal(19, 2))
         / NULLIF(COUNT(DISTINCT order_number), 0) AS avg_order_value
FROM gold.fact_sales
WHERE order_date IS NOT NULL AND order_date <= @as_of
GROUP BY customer_key;""",
test="固定截止日后，两天运行结果应相同。订单 SO64338 有 5、30、35 三行，最后一行缺日期。全表合计 70，按有效日期统计只能得到 35。",link8=True),
dict(index="把支付报错和最终流失分开",dest="在 ecom_demo 副本新增一个单元格",file="notebooks/ecom_demo.ipynb",place="Story 3 · Root Cause Analysis: Payment Drop",start="先跑 Setup 取得 df。找到 pay_sessions 和 had_payment_issue，保留原图，在下方追加时序检查。以用户和会话的组合作为键，避免不同用户的会话号碰巧相同。",before="如果看见 payment_error 就把会话算成失败，将误判那些报错后继续购买的人。",after="对每个会话取首次报错和最后一次购买，要求购买时间严格晚于报错。只统计同一会话内的后续行为。",code="""keys = ["user_id", "session_id"]
def times(event):
    return df.loc[df.event.eq(event)].groupby(keys)["timestamp"]

err = times("payment_error").min()
paid = times("purchase").max().reindex(err.index)
recovered = paid.gt(err).fillna(False)
print(len(err), recovered.sum(), recovered.mean())""",
test="用 5.3.0 随包模拟表核对，应有 95 个报错会话，7 个之后完成购买，约占 7.37%。其余会话仅说明本次未再观察到购买，不代表用户永久流失。"),
dict(index="怎样把电商实验换成创作者激励？",dest="新建 creator_experiment.py",file="examples/user-guide.py",place="模拟输入、指标定义与分析",lines=(56,63),start="保留做统计的 Experiment 和 analyze，替换数据来源和业务指标。真实实验先按 creator_id 检查重复，确保每位作者只有一个 variant，并且每个人都观察满 7 天。",before="orders 是订单数，sessions 是会话数。只给字段改名不能证明模拟的订单变化代表创作者投稿变化。",after="每行代表一位作者，保留已确认零发片的作者。posts_7d 表示 7 日投稿量，qualified_7d 表示合格作品数。下面模拟两组各 500 人，故意不给激励增加任何效果。",code="""import tea_tasting as tt
import pandas as pd
import numpy as np
rng = np.random.default_rng(42)
data = pd.DataFrame({"variant": [0, 1] * 500,
                     "posts_7d": rng.poisson(2.5, size=1000)})
data["qualified_7d"] = rng.binomial(data["posts_7d"], 0.7)
creator_test = tt.Experiment(
    posts_per_creator=tt.Mean("posts_7d"),
    qualified_rate=tt.RatioOfMeans("qualified_7d", "posts_7d"),
    allocation=tt.SampleRatio(),
)
print(creator_test.analyze(data, control=0))""",
test="本例用 tea-tasting 2.0.0 复算，人均投稿约为 2.51 和 2.46，p 值约 0.604。若把零投稿作者过滤掉，两组均值会发生变化。可再试一次，观察这个筛选如何改变问题。",aux=("examples/user-guide.py",394,400,"分流比例检查示例")),
dict(index="未送达的用户应该放在哪一组？",dest="在第 9 章副本中增加回收检查",file="causal-inference-for-the-brave-and-true/09-Non-Compliance-and-LATE.ipynb",place="Effect on Engagement → first_stage 之前",start="在读入 app_engagement_push.csv 后新增单元格。保留分配和送达两列，先做交叉表，再看 first_stage、reduced_form 与 iv 对应的不同解释。",before="只保留实际收到消息的用户会丢掉对照组，也会排除已随机分配但未收到消息的用户。",after="以分配为行、送达为列，补齐 0 和 1 两列。保留实验组中未送达的人，用分配字段计算政策的整体平均影响。",code="""import pandas as pd
d = pd.read_csv("data/app_engagement_push.csv")
assert not d[["push_assigned", "push_delivered"]].isna().any().any()
m = pd.crosstab(d.push_assigned, d.push_delivered)
print(m.reindex(index=[0, 1], columns=[0, 1], fill_value=0))
print(d.groupby("push_assigned").in_app_purchase.mean())""",
test="实验组 4,943 人中有 3,547 人送达、1,396 人未送达。对照组 5,057 人均未送达。用行合计检查是否误删样本。"),
dict(index="完播率合计为什么不等于均值？",dest="复制 PBIX，在新页添加度量值",file="AdventureWorks Sales Sample/AdventureWorks Sales.pbix",place="Page 1 切片器与矩阵 → Page 3 日期口径",start="先用原报表理解联动，再在副本导入视频日表。为上传日和播放统计日分别建筛选器，确认一行对应一个视频在一天的表现，删除与新表无关的销售筛选。",before="假设两条作品分别有 10 和 90 次播放，完播 9 和 27 次。把单条完播率 90% 与 30% 取平均可得 60%，这给每条作品同样的权重。",after="若问题是所有播放中有多少完成观看，应算 36 ÷ 100 = 36%。将下方度量值与按播放加权的完播率并列，前提是仅使用有播放且计数完整的记录。",code="""每部作品平均完播率 =
AVERAGEX(
    VALUES('视频日表'[video_id]),
    CALCULATE(
        DIVIDE(
            SUM('视频日表'[complete_play_cnt]),
            SUM('视频日表'[play_cnt])
        )
    )
)""",
test="用上述两条模拟作品分别检验两种口径。只选第一条时两者均为 90%，选中两条时分别为 60% 和 36%。请让报表标题明确是按作品还是按播放计算。"),
dict(index="清洗规则能否解释报表差额？",dest="新建 04_tests/audit_sales.sql",file="03_scripts/silver/proc_load_silver.sql",place="销售日期和金额的 CASE 分支",lines=(130,158),start="先在新查询里只读对照原始值与候选修正值。SO64338 是日期异常，SO58335 是数量为 2、单价为 35、原始销售额却为 35 的例子。分别记录原因。",before="直接在 Silver 表改写值会丢失原因。金额不等于单价乘数量也可能来自合理折扣，处理前需要业务证据。",after="原示例把无效日期转为空，把部分异常金额按数量与单价绝对值重新计算。先查看下面两笔，再把规则写成单独的质量检查。",code="""SELECT sls_ord_num, sls_prd_key, sls_order_dt, sls_sales,
       sls_quantity, sls_price,
       TRY_CONVERT(date, CONVERT(varchar(12), sls_order_dt), 112)
           AS parsed_day,
       sls_quantity * ABS(sls_price) AS candidate_amount
FROM bronze.crm_sales_details
WHERE sls_ord_num IN ('SO64338', 'SO58335')
ORDER BY sls_ord_num, sls_prd_key;""",
test="按这份仓库源 CSV 和原 CASE 规则复算，有 19 行订单日期异常，23 行命中金额修正规则。金额合计从 29,355,502 变为 29,356,250，增加 748，与 03 的全表销售额一致。",aux=("03_scripts/gold/ddl_gold.sql",79,94,"追到最终销售视图")),
dict(index="如何检查模型是否把波动当成政策效果？",dest="新建 placebo.R",file="vignettes/CausalImpact.Rmd",place="示例数据与前后观察窗",lines=(81,129),start="先跑本章模拟代码，再只用前 70 期设置一个假上线日。原例把干预加在第 71 期，因此假实验不能包含第 71 期及以后。",before="只展示真实上线日的一张图，不能判断模型在没有干预时是否也会估出大幅变化。",after="在 51、56、61 三个时间点分别假设上线，统一观察 10 期。记录区间、点估计与真实模拟效果的相对大小。",code="""# 先运行下方基础练习，得到 x 和 y
for (day in c(51, 56, 61)) {
  idx <- 1:(day + 9)
  placebo <- CausalImpact(
    cbind(y[idx], x[idx]), c(1, day - 1), c(day, day + 9)
  )
  print(day)
  print(summary(placebo))
}""",
test="每次最后一期都不超过 70。多个窗口重复给出明显同向偏离时，应检查模型与对照。偶尔有一个区间不含零并不一定意味着模型失效。"),
dict(index="推荐评估怎样避免用未来预测过去？",dest="复制 sar_movielens.ipynb 为 sar_time_eval.ipynb",file="examples/00_quick_start/sar_movielens.ipynb",place="1.2 数据切分 → 2.3 指标评估",start="在 1.2 节替换随机拆分，用相同数据量和同一套模型参数重跑训练与评估。不要复用上次训练好的 model 或 top_k。",before="按用户随机分配评分时，某个用户较晚的行为可能出现在训练集，较早行为却作为测试目标。",after="按用户对评分时间排序，逐人检查训练集最后时间和测试集最早时间。若需要模拟全平台同一天上线，应额外使用统一日期切分，避免不同用户间的未来信息。",code="""from recommenders.datasets.python_splitters import python_chrono_split
train, test = python_chrono_split(
    data, ratio=0.75, filter_by="user", col_timestamp="timestamp")
last = train.groupby("userID")["timestamp"].max()
first = test.groupby("userID")["timestamp"].min()
shared = last.index.intersection(first.index)
assert len(shared) > 0
assert (last.loc[shared] <= first.loc[shared]).all()
print("两侧都有评分的用户", len(shared))""",
test="如果同一时刻有多条评分，应确定同时间戳的分配规则。记录参与评估的用户数及测试中从未在训练集出现的影片数，再解释指标变化。",aux=("recommenders/datasets/python_splitters.py",116,145,"时间切分函数"))]
