from pathlib import Path
from html import escape as esc
from urllib.parse import quote
from edits import ex
import json,re
base=Path(__file__).resolve().parent
def read(name):return (base/name).read_text(encoding="utf-8-sig")
projects=json.loads(read("chapters.json"))
projects[3]['checks'][0]="用 5.3.0 随包数据复算，有 31,106 条事件、3,605 个会话、1,213 个加购会话，其中 364 个之后购买，转化率约 30.01%。"
projects[0]['code']=projects[0]['code'].replace('d["upload_dt"] = pd.to_datetime(d["upload_dt"], errors="coerce")','d["upload_dt"] = pd.to_datetime(d["upload_dt"].astype("string"), errors="coerce")')
projects[4]['entrytip']="这是 marimo 笔记本。在线练习可从项目 README 的 Run in the online playground 打开，本地安装 tea-tasting 和 marimo 后，运行 marimo edit examples/user-guide.py。"
projects[8]['checks'][0]="干预前最后一期为 70，干预后第一期为 71。对照序列覆盖完整的 100 期，训练期间不使用干预后的目标值。"
refs=json.loads(read("refs.json"))
def icon(name):
    paths={"open":"M6 18 18 6M7 6h11v11","print":"M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM17 11.5h1","menu":"M4 5h16M4 12h16M4 19h16","close":"M5 5l14 14M19 5 5 19","search":"M21 21l-5-5M18 10.5A7.5 7.5 0 1 1 3 10.5a7.5 7.5 0 0 1 15 0Z","arrow":"M4 12h16M14 6l6 6-6 6","copy":"M9 9h12v12H9zM5 15H3V3h12v2","home":"M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v6H3zM14 15h7v6h-7z","check":"M4 12l5 5L20 6","file":"M5 3h9l5 5v13H5zM14 3v6h5M9 13h6M9 17h5","up":"M12 20V4m-6 6 6-6 6 6","warn":"M12 3 2 21h20zM12 10v4m0 3v.1","link":"M9 15l6-6M10 6l2-2a5 5 0 017 7l-2 2m-3 5-2 2a5 5 0 01-7-7l2-2","book":"M12 6Q7 3 2 5V20Q7 18 12 21Q17 18 22 20V5Q17 3 12 6V21"}
    return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[name]+'"/></svg>'
def fmt(s):return re.sub('~([^~]+)~',r'<code>\1</code>',esc(s))
def ext(url,label,cl=''):return f'<a href="{esc(url)}" class="{cl}" target="_blank" rel="noopener noreferrer">{esc(label)}{icon("open")}</a>'
def fileurl(num,src):
    assert (base/'ref'/str(num)/src).exists(),(num,src)
    rep,sha=refs[num-1]
    return f'https://github.com/{rep}/blob/{sha}/{quote(src)}'
def sub(tag,title,anchor):return f'<h3 id="{anchor}"><span>{tag}</span>{title}</h3>'
def demo(i):
    if i==1:
        return '''<div class="demo calc"><div class="tag">动手算一遍 · 模拟数据</div><h4>一周少了多少条投稿？</h4>
<p>上周有 100 位作者，每人发 4 条。调整本周的两个数字，观察人数和频次分别贡献了多少变化。</p>
<div class="equal"><label>本周作者数<input type="number" id="authors" value="90" min="1" max="100000" step="1"></label><i>×</i><label>人均投稿量<input type="number" id="freq" value="3.8" min="0" max="10000" step="0.1"></label><i>=</i><div>本周估算投稿量<b id="volume">342 条</b></div></div>
<output id="decomp" aria-live="polite">作者人数贡献 −40 条，投稿频次贡献 −18 条，合计 −58 条（−14.5%）。</output></div>'''
    if i==3:
        return '''<div class="demo"><div class="tag">数据核对 · 仓库 CSV</div><h4>销售额可以相加，去重订单数却不一定</h4><div class="metrics">
<div>全表订单<b>27,659</b></div><div>日期有效<b>27,657</b></div><div>日期缺失<b>15</b></div></div><p>两个分组的订单数加起来是 27,672，比整体多 13 笔。说明有 13 个订单同时拥有两类明细。按月汇报时，单列缺失金额，并记录订单数的去重层级。</p></div>'''
    if i==6:
        return '''<div class="demo"><div class="tag">分组对照 · 原数据复算</div><h4>同一万名用户，为什么会有三种答案？</h4>
<div class="bars"><div><span>按分配比较</span><i style="--w:16.966%"></i><b>2.3636</b></div><div><span>按送达比较</span><i style="--w:100%"></i><b>13.9314</b></div><div><span>工具变量估计</span><i style="--w:23.643%"></i><b>3.2938</b></div></div>
<p>单位为原始购买指标。决定是否继续这套推送政策，应看第一行。第二行混入了“谁更容易收到推送”的差异。第三行只适用于满足识别条件时的特定人群。</p></div>'''
    return ''
def snippet(lang,caption,code):
    return f'<div class="snippet"><div class="bar"><b>{esc(lang)}</b><span>{esc(caption)}</span><button class="copy">{icon("copy")}<span>复制代码</span></button></div><pre tabindex="0"><code>{esc(code)}</code></pre></div>'
def trace(n):
    if n!=3:return ''
    rawurl=fileurl(8,'01_datasets/source_crm/sales_details.csv')
    daturl=fileurl(3,'01_datasets/csv-files/gold.fact_sales.csv')
    return f'''<div class="casecheck"><h4>跟一笔订单走完数据链路</h4><p>订单 <code>SO64338</code> 的 3 项商品分别为 5、30、35，原始销售额合计 70。切换统计条件，看金额为什么对不上。</p>
    <div class="orderctl"><label><input id="dated" type="checkbox"> 只计入日期有效的明细</label><output id="amt" aria-live="polite">3 行 · 销售额 70</output></div>
    <div class="minirow muted"><span>商品编码</span><span>原始日期</span><span>清洗后</span><span>金额</span></div>
    <div class="minirow"><span>TT-M928</span><span>20130816</span><span>2013-08-16</span><span>5</span></div>
    <div class="minirow"><span>TI-M602</span><span>20130816</span><span>2013-08-16</span><span>30</span></div>
    <div class="minirow" id="missing"><span>HL-U509-B</span><span>0</span><span>NULL</span><span>35</span></div>
    <p class="explain">第 08 章的 Silver 层将 0 转为空值。第 03 章的月报排除空日期明细，剩下的两行仍然属于同一笔订单。因此订单数没有变，金额却少了一半。</p>
    <div class="links">{ext(rawurl,'原始明细')}<a href="#p08-modify">查看日期清洗</a>{ext(daturl,'报表明细')}</div></div>'''
def diff(p):
    i=p["n"];d=ex[i-1]
    dest=fileurl(i,d["file"]);loc=d["place"]
    if "lines" in d:
        start,end=d["lines"]
        dest+=f'#L{start}-L{end}'
        loc+=f' · 第 {start}–{end} 行'
    extra=''
    if "aux" in d:
        f,a,b,label=d["aux"]
        extra=ext(fileurl(i,f)+f'#L{a}-L{b}',label)
    if i==8:extra+='<a href="#p03-modify">回看订单 SO64338</a>'
    return f'''<div class="modplan">
      <div class="tag">改造示范　/　{i:02d}</div><h4>{esc(d["index"])}</h4>
      <dl><dt>从哪里改</dt><dd>{ext(dest,d["file"].split('/')[-1])}<span class="locator">{esc(loc)}</span></dd>
      <dt>建议操作</dt><dd><b>{esc(d["dest"])}</b>。{esc(d["start"])}</dd>
      <dt>原有问题</dt><dd>{esc(d["before"])}</dd>
      <dt>改动逻辑</dt><dd>{esc(d["after"])}</dd></dl>
      {snippet(p["lang"],"改造练习",d["code"])}
      <p class="result"><b>怎么核对</b>　{esc(d["test"])}</p>
      {'<div class="links">'+extra+'</div>' if extra else ''}
      </div>{trace(i)}'''
def render(p):
    n=p['n'];num='%02d'%n;id='p'+num
    repo,sha=refs[n-1]; gh='https://github.com/'+repo
    entry=p['entry']; t=p['title'].split("｜"); nextid='p%02d'%(n+1) if n<10 else 'end'
    mods=''
    for src,label,detail in p["mods"]:
        if src.startswith('@'): link='<span class="modulelocal">'+esc(src[1:])+'</span>'
        else: link=ext(fileurl(n,src),src,'modlink')
        mods+=f'<tr><th scope="row">{esc(label)}{link}</th><td>{fmt(detail)}</td></tr>'
    run=''.join('<li>'+fmt(v)+'</li>' for v in p["run"])
    changes=''.join(f'<div><span>{label}</span><p>{fmt(detail)}</p></div>' for label,detail in p['change'])
    checks=''.join(f'<label><input type="checkbox" id="c{num}-{j}"><span>{fmt(line)}</span></label>' for j,line in enumerate(p['checks']))
    flow=''.join(f'<li>{esc(v)}</li>' for v in p['route'])
    warning=f'''<div class="warning">{icon("warn")}<div><b>{"运行前先看" if n in [3,8] else "容易踩坑的地方"}</b><p>{fmt(p["risk"])}</p></div></div>'''
    return f'''<article class="chapter" id="{id}" data-nav="{num}">
    <div class="page">
    <div class="brow"><span class="no">{num}</span><span>{p["kind"]}</span><span class="lev">{p["diff"]}</span><span class="env">{p["env"]}</span>
    <button class="one" data-only="{id}">{icon("print")}打印本章</button></div>
    <h2><span>{t[0]}</span><em> / </em>{t[1]}</h2>
    <div class="repo">{ext(gh,repo)}<span>{p["license"]}</span>{ext(gh+'/tree/'+sha,'版本 '+sha[:7])}</div>
    <p class="problem">{esc(p["problem"])}</p>
    <p>{fmt(p["desc"])}</p>
    <div class="start"><div class="tag">{icon('file')}核心入口</div><div>{ext(fileurl(n,entry),entry,'entry')}<p>{fmt(p['entrytip'])}</p></div></div>
    <div class="priority"><b>优先改这里</b>{fmt(p["focus"])}</div>
    <div class="jump"><a href="#{id}-modules">模块分工</a><a href="#{id}-run">复现步骤</a><a href="#{id}-modify">直接看改造</a><a href="#{id}-check">验收清单</a></div>
    {warning if n in (3,8) else ''}
    <ol class="flow">{flow}</ol>
    {sub("01","模块分工",id+"-modules")}
    <table><thead><tr><th>模块与源码位置</th><th>读到这里要弄懂什么</th></tr></thead><tbody>{mods}</tbody></table>
    <div class="source">{icon('link')}{ext(p["refurl"],p["ref"])}</div>
    </div>
    <div class="page practical">
    <div class="printtitle">{num}　{p['short']}　/　实践与验收</div>
    {sub("02","按这个顺序复现",id+"-run")}
    <ol class="steps">{run}</ol>
    {warning if n not in (3,8) else ''}
    <h4 class="basecap">基础练习</h4>
    <div class="codeintro">{fmt(p["codecap"])}</div>
    <div class="snippet"><div class="bar"><b>{esc(p['lang'])}</b><span>练习片段</span><button class="copy">{icon('copy')}<span>复制代码</span></button></div><pre tabindex="0"><code>{esc(p["code"])}</code></pre></div>
    {demo(n)}
    </div><div class="page retrofit">
    <div class="printtitle">{num}　{p['short']}　/　改造与验收</div>
    {sub("03","改造重点",id+"-modify")}
    <div class="changes">{changes}</div>
    {diff(p)}
    {sub("04","怎样算做完",id+"-check")}
    <div class="checks">{checks}</div>
    <div class="delivery"><b>作品集交付</b>{fmt(p['deliver'])}</div>
    <div class="next"><a href="#map">{icon('up')} 改造速查</a><a href="#{nextid}">{"下一章　"+projects[n]["short"] if n<10 else "组合成作品集"}{icon("arrow")}</a></div>
    </div></article>'''
nav=''.join(f'''<a class="navitem" href="#p{i:02}" data-key="{i:02}"><span>{i:02}</span>{p["short"]}<small></small></a>''' for i,p in enumerate(projects,1))
chapters=''.join(render(p) for p in projects)
paths=[('内容与创作者','从榜单认识题材，再用上传日志分析作者与作品，最后做一张周报。',[2,1,7,10]),('SQL 与产品分析','先核对订单口径，再从交易结果追到行为日志，最后搭建可复用的数据表。',[3,4,8]),('实验与策略评估','先设计随机实验，再处理未送达的问题。没有随机实验时，单独验证反事实假设。',[5,6,9])]
routes=''
for i,(topic,info,seq) in enumerate(paths):
    links='<i>→</i>'.join(f'<a href="#p{j:02}"><span>{j:02}</span>{projects[j-1]["short"]}</a>' for j in seq)
    routes+=f'<section class="route" id="route{i}"><h4>{topic}</h4><p>{info}</p><div>{links}</div></section>'
chart=''.join(f'<a href="#p{p["n"]:02}-modify"><em>{p["n"]:02}</em><span>{esc(p["short"])}<b>{esc(e["index"])}</b></span>{icon("arrow")}</a>' for p,e in zip(projects,ex))
html=read("layout.html").replace("{{CSS}}",read("main.css")+read('upgrade.css')).replace("{{JS}}",read("main.js")+read("upgrade.js")).replace("{{NAV}}",nav).replace("{{CHAPTERS}}",chapters).replace("{{ROUTES}}",routes).replace("{{CHART}}",chart)
html=re.sub(r'\{\{icon:(\w+)\}\}',lambda m:icon(m[1]),html)
assert "{{" not in html
dest=base.parent/'outputs'/'产品数据分析_10个GitHub项目拆解与改造手册.html'
dest.write_text(html,encoding='utf-8')
print(dest,dest.stat().st_size)
