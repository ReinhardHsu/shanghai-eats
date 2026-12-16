# Shanghai Eats · 上海环球食单

简体中文和英文的上海美食地图、家庭路线和餐厅目录。支持人民币和美元、双语检索、按三人预算筛选、浏览器本地收藏和打卡。无需数据库或前端编译工具。

## 本地查看

使用 Python 3.10 或更新版本，在项目根目录运行以下命令。

```sh
python3 build.py
python3 verify.py
python3 -m http.server 8765 --directory site --bind 127.0.0.1
```

打开 [中文地图](http://127.0.0.1:8765/) 或 [English map](http://127.0.0.1:8765/en/)。直接打开本地 HTML 时，请让地图、十二餐、餐厅目录三个文件保持在同一目录。地图底图、外部照片和查路线需要联网。CSV 保留原始人民币数值。

## GitHub Pages

1. 审核外链照片的授权和来源，复核地址、闭店、价格和署名。将源代码包解压后放入仓库根目录，保留隐藏目录 `.github/workflows`。只提交需要公开的源文件。
2. 仓库 Settings → Pages → Build and deployment → Source 选择 GitHub Actions。
3. 准备公开时，在默认分支的 Actions → Publish Shanghai Eats → Run workflow 手动运行。提交代码不会自动部署。
4. 工作流读取 Pages 的正式网址，生成 canonical、hreflang、Open Graph 网址、robots.txt 和 sitemap.xml，通过检查后只上传 site 目录。部署成功后核对网站根目录以及 en/、guide/、places/ 等子路径，可在搜索引擎站长工具提交站点地图。

没有指定 SITE_URL 时，本地构建仅生成相对语言链接，省略正式域名、canonical 和站点地图。在本机模拟发布可将 SITE_URL 设置为实际 HTTPS 项目根地址，再依次运行 build.py 和 verify.py。GitHub 项目站点需包含仓库子路径。站点若与其他项目共用域名，爬虫读取域名根目录的 robots.txt，建议另外提交项目的 sitemap.xml。

## 数据和维护

- restaurants.json 与 english.txt 按编号对应，新增记录只能追加，避免已有用户收藏错位。中文每行依次为店名、地址、风味、经度、纬度、点单建议、小红书笔记 ID。英文每行四栏以竖线分隔，依次为店名、风味、地址、点单建议。门牌保留中文便于导航。部分英文名为拼音或描述。
- trips.json 与 trips-en.txt 维护推荐路线，价格.json 维护人民币原价和来源，照片.json 对应外链图和出处，art 下的插画为 AI 示意。修改餐厅数量时同步检查 build.py、verify.py、food_locale.py 和 publish.py 的计数、分类及插画映射。
- currency.js 按人民币原始金额换算，使用 [Frankfurter](https://frankfurter.dev/) 的公开 USD/CNY 参考价。切到美元后检查，成功时缓存 6 小时，失败保留已知汇率和日期。无价格的记录不做估价。区间按上限筛选。
- 数据整理自[木华的一期一会](https://xhslink.com/o/Ah32markbZT)的公开笔记及各店价格链接。未逐店核实实时状态。外部图片和内容归各自权利人，来源链接不代表转载授权。需要移除某张外部图片时，将照片.json 对应项改为 null。公开前也可用空对象替换照片.json，仅显示插画。
- 地图标记为手工街区估位。保留 [OpenStreetMap](https://www.openstreetmap.org/copyright) 署名。访问量增加时评估[底图服务政策](https://operations.osmfoundation.org/policies/tiles/)和稳定性。Leaflet 的许可见 LICENSE-Leaflet.txt。
- 货币、筛选偏好和收藏存在用户浏览器。访问底图、汇率和外链图片会请求相应第三方服务。正式发布前请结合实际部署检查隐私说明和第三方服务使用条件。

参考 [GitHub Pages 工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) 和 [Google 多语言页面说明](https://developers.google.com/search/docs/specialty/international/localized-versions)。

## 大陆、海外和离线使用

页面顶部的网络选项会保存在浏览器中。可用链接参数指定首次打开的模式，例如 `?net=cn&currency=CNY`。

| 模式 | 地图和图片 | 汇率 |
| --- | --- | --- |
| 自动 auto | 先画简图，尝试在线街道图，缺块或加载超过 6.5 秒回退。尝试加载实拍 | 可联网更新 |
| 大陆 cn | 默认简图，仅自动尝试指定国内来源的照片 | 使用缓存或内置参考值 |
| 海外 global | 尝试在线街道图和实拍，优先提供 Google Maps 入口 | 可联网更新 |
| 省流 lite | 只显示简图和本地示意图 | 使用缓存或内置参考值 |

简图覆盖上海中心城区部分主干道、河流和地铁站。餐厅标记为街区估位，出发前请复制中文地址核对门店。实拍、外部导航和实时信息需要网络。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 提供，2026-12-16 整理。仓库内 basemap.json 为简化后的数据，make_basemap.py 为转换脚本。

使用 HTTPS 或 localhost 首次成功加载并显示“已缓存”后，可在同一浏览器离线重开双语地图、路线和目录。浏览器可能清理缓存。出行前可解压上海家庭探店包.zip，保持三个 HTML 文件在同一目录，直接打开上海环球食单.html，选择省流即可避免自动请求外部资源。

首次访问仍取决于托管域名能否打开。可在另一个可达的 HTTPS 站点部署 site/ 的全部内容，保留目录结构。运行 python3 package_source.py 会额外生成 Shanghai-Eats-Static.zip。正式发布前请设置主站 SITE_URL 并重新构建，镜像使用相同的主站 canonical，避免重复索引。各站点的缓存和收藏独立。
