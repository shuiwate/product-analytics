# shop

## 产品数据分析

[下载互动手册](./outputs/产品数据分析_10个GitHub项目拆解与改造手册.html)后，用浏览器打开 HTML 文件即可阅读 10 个 GitHub 项目的拆解、改造练习和验收清单。

### 运行三个 Python 练习

在项目根目录执行 `python product_analytics_starter.py`，可依次查看美国 YouTube 热门视频的类别分布、SQL 订单统计和推送实验的结果。脚本只用 Python 标准库，默认从 GitHub 读取固定版本的公开 CSV。离线运行时，将三个原始文件放在脚本旁边。

### 重新生成手册

在项目根目录依次执行以下命令。第一步安装下载脚本的依赖，第二步按 `work/refs.json` 中的版本获取第三方参考文件，最后一步生成手册。

```sh
python -m pip install requests
python work/check.py
python work/build.py
```

如需检查手册交互功能，运行 `npm ci --prefix work/qa`，然后运行 `node work/qa/check.cjs`。第三方参考文件和本地依赖不随仓库分发。
