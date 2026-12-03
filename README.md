# 星途 ET5 · 3D 互动展厅

Three.js 单页互动车展，「暗色影棚 + 可拖拽车模」的体验做的星途 ET5 版本。

在线预览：[<https://yingpwu.github.io/exeed_et5/et5.html>](https://yingpwu.github.io/exeed_et5/et5.html)

## 目录结构

```
et5.html                 成品：单文件自包含（three.js、六个 addon、车模 GLB 全部内联），双击即可看
et5_dev.html             源文件：importmap 指向 ./assets，运行时读 ./model/cayenne.glb
pack2.py                 打包脚本：dev + GLB → 单文件 et5.html
assets/
  three.module.js        three r160
  addons/controls/OrbitControls.js
  addons/environments/RoomEnvironment.js
  addons/loaders/GLTFLoader.js
  addons/utils/BufferGeometryUtils.js
  addons/libs/meshopt_decoder.module.js
model/cayenne.glb        车模（5.12 MB，11.2 万三角面，meshopt 压缩，需解码器）
assets/pdfindex.js       手册全文索引（gzip+base64，0.93 MB，含两本手册 4148 页文本）
tools/pdf_index.py       重建索引：逐页抽文本 → 去重复字符 → gzip → base64
tools/peek.py            抽查索引用：打印样例页、统计关键词命中页数
PDF/                     原厂手册（直接入库，约 165 MB，单文件均 < 100 MB）
  星途ET5电路图手册-V02-20251231.pdf    电路图手册 V02（66.8 MB）
  星途ET5维修手册-V01-20260212.pdf      维修手册 V01（94.5 MB）
```

## 本地运行

源文件依赖 `fetch` 读 GLB，必须走 http，不能直接双击：

```bash
python -m http.server 8080
# 浏览器打开 http://localhost:8080/et5_dev.html
```

成品 `et5.html` 已内联全部资源，可直接双击打开。

## 构建

```bash
python pack2.py     # 生成 et5.html（把 6 个库内联、GLB 转 base64、相对 import 改成 blob URL）
```

## 交互功能

- 车漆 6 色切换，默认「月岩灰」
- 4 个预设视角：前脸 45° / 正侧 / 尾部 45° / 俯视，可拖拽缩放
- 4 处热点标注（前脸灯组、20 英寸轮毂、车顶视野、尾部灯带），背面自动隐藏
- 自动环绕、灯光点亮
- 雷达视野：压扁的体积光锥 + 三层地面覆盖扇 + 3/6/8.5 m 距离弧 + 左右摆动扫描扇
- 传感器布局：27 颗传感器的点位标记（青=激光雷达、紫=摄像头、橙=毫米波、绿=超声波）与标签引线
- 车顶粒子溶解：裁剪面上移到只切顶盖，约 2600 个蒙皮采样点粒子飘散，露出内饰
- 行车演示：速度线 + FOV 拉宽 + 镜头轻抖
- **原厂手册检索**：控制面板底部按钮（或 `Ctrl / ⌘ + K`）唤起，直接在 4148 页手册里搜关键词，命中页带高亮原文

## 手册全文检索（页内）

两本 PDF 不内联（合计 165 MB），但**文本**做成了 0.93 MB 的压缩索引，页面离线可用：

- 触发：右侧控制面板「交互 / CONTROL」底部按钮「原厂手册检索」，或 `Ctrl / ⌘ + K`；`Esc` 关闭
- 面板：左侧命中列表（手册名 + 页码 + 高亮摘要），右侧整页原文；回车立即搜索，输入框有 170 ms 防抖
- 检索规则：空格 / 逗号分隔多个关键词，按 AND 匹配；页首 44 字命中加权（标题、表头优先）；命中多的页排前，最多列 80 页
- 索引构建：`npm` 无关，纯 Python —— `python tools/pdf_index.py`
  - 维修手册用 `pypdf` 抽文本；电路图手册的子集字体 pypdf 还原成乱码，改用 `pdfplumber`（pdfminer）才拿到正确中文
  - 维修手册粗体标题被抽成双重字符（`目目录录`、`DDTTCC代代码码`），按行统计相邻同字符比例（>35%）后整行折叠
  - 4.65 MB 纯文本 → gzip 0.68 MB → base64 0.93 MB，写在 `assets/pdfindex.js`，`pack2.py` 打包时内联进 `et5.html`
- 运行时：`DecompressionStream('gzip')` 解压 → `JSON.parse` → 逐页 `indexOf`，全程前端完成，无后端、无网络请求
- 「在 PDF 中打开第 N 页」：链接指向同级的 `PDF/<文件名>#page=N`，**本地打开或 GitHub Pages 上都能跳到对应页**；面板打开时会先 `HEAD` 探测一次，拿不到真实 PDF（如豆包单页托管没有 PDF 目录）就自动隐藏该链接，只显示页内原文

## 外观定制

- 车标：隐藏原厂盾徽网格（材质 `BadgeA_Material`），引擎盖前缘贴银色 `EXEED` 字标，无底板
- 车尾：隐藏原厂 `ManufacturerPlate`（烘了 Cayenne 字样），换白底 `ET5` 牌照贴片
- 轮毂：原金色轮圈统一改为银灰金属

## 原厂手册（PDF）

`PDF/` 下是星途 ET5 官方售后手册，页面里的造型比例、传感器点位与智驾参数都拿这两本对照过：

- **星途ET5电路图手册 V02**（2025/12/31，66.8 MB，适配 ET5 全系）
  共 12 章：导言 / 如何使用本手册 / 故障排除 / 缩略语 / 术语和符号表 / 保险丝和继电器信息 / 电源分配中心 / 接地点 / 控制模块分布图及针脚定义 / 线束位置图 / 系统电路图 / 总体电路图。
  版本沿革：00 版 2025/09/30 初版 → 01 版 2025/12/06 区分智驾配置 → 02 版 2025/12/31 增补安全气囊针脚定义、更新部分线条颜色。
- **星途ET5维修手册 V01**（2026/02/12，94.5 MB，约 3800 页）
  共 13 章：概览与保养、SQRH4J15 发动机、动力系统（发电机 / 32.66 kWh 动力电池 / 后驱三合一 / 充放电）、热管理、传动、制动、悬架、转向、电气设备、辅助驾驶、内饰、外饰、车身尺寸。
  第 10 章「辅助驾驶系统」直接对应本页的传感器布局：地平线 J6P 域控、讯飞 MDC510、伯特利 EQ6L，以及毫米波雷达、多功能前摄像头、长距激光雷达的拆装与标定位置。

> 两个 PDF 合计约 165 MB，**直接入库而不走 LFS**：GitHub 单文件上限 100 MB，最大的维修手册 94.5 MB 仍在限内。这样 GitHub Pages 才能按 `application/pdf` 正常返回，网页里的「在 PDF 中打开第 N 页」才点得开（LFS 版本只会返回 133 字节指针，且仓库页显示 "Stored with Git LFS / Unable to render code block"）。代价是克隆体积偏大，只看网页可 `git clone --depth 1`。

## 智驾参数来源

星途 ET5 210 激光雷达智尊版（官方配置表 / 汽车之家）：猎鹰 700 + 地平线征程 6P、560 TOPS，
1 颗车顶激光雷达、9 颗车外摄像头（前视双目）、3 颗毫米波雷达、12 颗超声波雷达，共 27 颗传感器。

电路图手册的适配车型表显示智驾分两套硬件：舒适版走讯飞 MDC510（高速辅助驾驶），豪华版走地平线 J6P（城区辅助驾驶）。本页按后者（猎鹰 700 方案）呈现。

## 署名

页面右上角常驻 `power by yingpwu`。

## 车模与授权

车身使用开源车模 **Porsche Cayenne Turbo GT**（来自 `pedrosoandre/carros`，CC-BY 授权），
按包围盒等比归一化到车长 4.62 m，仅用于造型与体量参考，**非 ET5 官方 CAD 数据**。

星途 ET5 本身没有公开可下载的 GLB；Macan 在开源库里只有卡通涂装版本，故改用同门 Cayenne。

## 已知限制

- 车身为同级别 SUV 示意，不是 ET5 实车扫描
- 传感器点位用射线逐点打在车模网格上贴合曲面（车顶面 y≈1.50、风挡斜面、前后包围弧面），但因车型不同，仍属位置示意
- 单文件约 8.3 MB，软件渲染环境下约 1 fps
