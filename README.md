# 星途 ET5 · 3D 互动展厅

Three.js 单页互动车展，参考 gamemcu 小米 SU7 那类「暗色影棚 + 可拖拽车模」的体验做的星途 ET5 版本。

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

## 外观定制

- 车标：隐藏原厂盾徽网格（材质 `BadgeA_Material`），引擎盖前缘贴银色 `EXEED` 字标，无底板
- 车尾：隐藏原厂 `ManufacturerPlate`（烘了 Cayenne 字样），换白底 `ET5` 牌照贴片
- 轮毂：原金色轮圈统一改为银灰金属

## 智驾参数来源

星途 ET5 210 激光雷达智尊版（官方配置表 / 汽车之家）：猎鹰 700 + 地平线征程 6P、560 TOPS，
1 颗车顶激光雷达、9 颗车外摄像头（前视双目）、3 颗毫米波雷达、12 颗超声波雷达，共 27 颗传感器。

## 车模与授权

车身使用开源车模 **Porsche Cayenne Turbo GT**（来自 `pedrosoandre/carros`，CC-BY 授权），
按包围盒等比归一化到车长 4.62 m，仅用于造型与体量参考，**非 ET5 官方 CAD 数据**。

星途 ET5 本身没有公开可下载的 GLB；Macan 在开源库里只有卡通涂装版本，故改用同门 Cayenne。

## 已知限制

- 车身为同级别 SUV 示意，不是 ET5 实车扫描
- 传感器点位用射线逐点打在车模网格上贴合曲面（车顶面 y≈1.50、风挡斜面、前后包围弧面），但因车型不同，仍属位置示意
- 单文件约 8.3 MB，软件渲染环境下约 1 fps
