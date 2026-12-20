# 罗马街巷

[东街步行](http://127.0.0.1:5180/?site=streets&era=restored&view=east) · [街角市集](http://127.0.0.1:5180/?site=streets&era=restored&view=market) · [窄巷](http://127.0.0.1:5180/?site=streets&era=restored&view=lane) · [同机位对照](../renders/streets/compare.html)

## 街坊从哪里来

路网从项目的城墙、河道、干道和公共建筑范围开始，保留斗兽场前区等开敞空间。曲折街巷在小广场汇集、住宅沿街相接的空间关系参考[锡耶纳历史中心](https://whc.unesco.org/en/list/717)。罗马的地标和建筑年代仍按项目原有设定处理。

沿街商铺、上层外挑和内院分别参看古奥斯提亚的[公寓](https://www.ostia-antica.org/regio1/6/6-2.htm)、[庭院住宅](https://www.ostia-antica.org/regio1/9/9-3.htm)与[店铺资料](https://ostia-antica.org/dict/topics/reliefs/reliefs-intro.htm)。深色车道、抬高的步道和留出轮距的过街踏石借鉴[庞贝考古公园的街景资料](https://pompeiisites.org/wp-content/uploads/Pompei-ITA-LR-link.pdf#page=78)。以上是异地类型参照。街宽、住宅密度、路口摊位及残墙位置均属场景设计，无法据此判断公元 320 年的准确户数或房屋遗址。两种形态共用地块与路面。

| 统计范围 | 旧版 | 本版 |
| --- | ---: | ---: |
| 罗马主城区住宅实例 | 10,539 | 35,773 |
| 其中距斗兽场中心 400 米以内 | 272 | 1,065 |
| 住宅模板 | 4 | 20 |
| 含古奥斯提亚的全部住宅实例 | 10,802 | 36,036 |

计数采用复原实例中心的平面距离，主城区取半径 5 公里内。当前分出 4,688 个街坊和 2,206 处院树位置。住宅基底约占街坊面积的 59%，分母不含街坊外的道路、公共建筑和河道。古奥斯提亚沿用独立的外围布局，使用了新的住宅模板。

## 生成过程

1. `tools/quarters.py` 使用固定种子 101903，扣除水体、地标台地和主要道路，补充 16 条次级轴线和 7 个小广场。主路规划留宽 6.7 或 8.4 米，普通小巷约 3–5 米。沿地块长轴略斜分割，长边优先排列门面，窄角尝试较浅的店铺。余地保留为后院、采光缝和小树。
2. `data/quarters.json` 保存街坊外轮廓、步道宽度、房屋与树的位置。每条住宅记录按模板、东坐标、北坐标、朝向弧度、宽度比例、进深比例、高度比例排列。基础开间模型宽 12 米、深 14 米，门面朝局部负 Y。导出时根据门口的地形标高插入 Z 坐标。
3. `art/housing.py` 组合 1–5 层主体、部分加建屋、不同屋脊和内院、拱廊、柜台、门板、遮棚、花盆、阳台等。模板号 0–3 和 10–25 用于住宅，4–5 用于树，6–9 用于人物。每种住宅都有两种形态和两级细节。多次使用同一模板时仍可辨认出相同构件和贴图，普通住宅没有完整可进入的室内。
4. `art/streets.py` 沿地形三角形细分路缘，生成排水槽、倒角路缘石和约 20 厘米高的步道。中心区另有石块接缝和排水箅。路面石块主要由颜色与法线纹理表现。[街区使用的 Poly Haven 贴图](../public/maps/street-sources.json)均为 CC0。市集、水池、摊位与过街踏石在 `art/market.py` 中定义。
5. `src/world.js` 以 576 米为分块尺寸，靠近时加载步道，离开后释放。住宅以实例绘制，距加载中心 198 米内使用近景，约 2.1 公里外省略。Blender 的高细节范围按地标预设。浏览器步行时视点跟随地形，未实现建筑碰撞或台阶逐级抬脚。
6. `data/streets.json` 统一 Blender 和浏览器的九个机位。四组改造前后截图另有固定取景，用同一视角和坐标拍摄。对照页的“进入三维街巷”打开相近的漫游机位。

## 行人视角的近景

[7 · 陶壶与果摊](http://127.0.0.1:5180/?site=streets&era=restored&view=vendor) · [8 · 木窗与拱廊](http://127.0.0.1:5180/?site=streets&era=restored&view=windows) · [9 · 陶瓦与屋脊](http://127.0.0.1:5180/?site=streets&era=restored&view=tiles) · [精修前后](../renders/streets/compare.html#detail-vendor)

浏览器中的果摊预设启用 f/4 中央对焦。在街巷的相机面板里，拖动“景深”滑块可以关掉虚化，或调节 f/11 至 f/2 的光圈。`src/lens.js` 从当前画面中间三个深度样本取中位数，以 20.25 毫米画幅高度估算弥散圈。它仅改变焦外模糊程度，保持画面曝光。屏幕空间算法无法恢复遮挡物背后的内容，窗框、发丝边缘可能有轻微光晕。Blender 的果摊机位将对焦距离固定在 1.86 米，光圈为 f/6.3。

- `art/windows.py` 将每个上层开间拆成窗间墙、窗台下墙和窗楣上墙，做出 25.5–35.4 厘米的抹灰窗洞。窗后有约 1.38 米深的空间，帘布、窗格、窗板和摆件随开间变化。较远的房屋仅保留不同色调的窗面。窗后空间只供街面取景。
- `art/tiles.py` 在坡面上铺弧形盖瓦和分节的脊瓦。底瓦保留图像法线，单片破损与灰浆还未全部建模。`src/finishes.js` 按房屋坐标偏移颜色与法线的采样位置，叠加大尺度污渍和露砖。Blender 在 `art/finishes.py` 中用实例坐标与三维噪声实现类似效果。两种渲染器的直射光、透光和风化细节会有差异。
- `art/market.py` 的梨按每箱上下两层摆放。上层从底层的间隙里抽取位置，果皮、果梗和叶片的变化使用独立的随机种子。陶壶的壶口有内壁，双耳沿弯曲截面生成。路缘排水槽以当地的路面标高为基准，外沿向下收进路面。测试直接读取导出的中心地块 GLB 验证高差。
- 8 个居民变体由 4 个主编号与 4 个替代模型组成。浏览器在加载中心约 73 米以内显示高细节人物，354 米外省略。街面活动每移动约 34 米会更新周围实例。姿势是静态的，居民不能与镜头交互。市场摊主和顾客也走同一套实例分级，遗迹场景不显示人群。
- 人体模型以 [MakeHuman CC0 网格及形态参数](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md)和[官方系统素材](https://static.makehumancommunity.org/assets/assetpacks/)为基础。仅保留服装外露部分，按肩、肘和踝关节调整姿势，附上带原始 UV 的眼睛、眉毛和头发。`art/citizens.py` 生成衣领、短袖、腰带、披巾、皮凉鞋与细发丝。服饰、姿势及发型均为视觉推定，尚未进行动态布料或表情模拟。详见[素材来源](../public/maps/citizens/sources.json)。
- 只在更改身体、姿势或源素材时运行 `python tools/residents.py`，需要 NumPy、FFmpeg 和网络。正常构建直接读取 `data/residents/*.npz`、`index.json` 和 `public/maps/citizens/`。角色形状和材质通道有自动化测试。调整发丝、衣服与鞋履时只需修改 `art/citizens.py` 并重建模型。

## 重建与验收

已生成的地块、模型和纹理可直接使用。只有重新规划道路、公共建筑保护范围或住宅布局时才需要在项目目录重跑分地脚本。使用 Python 3.10 和下列依赖。

```powershell
python -m pip install --target .cache/urban-py shapely==2.1.2 numpy==2.2.6
python tools/quarters.py
npm run assets -- all
```

只更新浏览器的环境模型可用 `npm run assets -- context`。若本地缺少街道纹理，另运行 `python tools/street_maps.py` 从 Poly Haven 下载并校验。开发服务启动后，另开终端刷新预览和测试。

```powershell
npm run shots -- gallery
npm run colosseum -- --publish
npm run streets -- --publish
npm test
npm run build
npm run smoke
```

`npm run streets` 不带发布选项时，逐个验证 18 个机位与形态组合、步行、飞行、复位与切回地标。对照页的历史图像独立于预览重建。本轮刷新了斗兽场离线全景，其他斗兽场特写保留了早期渲染时的背景。最新街区请以浏览器和[九组街巷高清对照](../renders/streets/compare.html#cycles-east)为准。

在 PowerShell 中渲染街道。相机名也可用 Climb、Roofs、Terraces、Vendor、Windows 或 Tiles。将工程文件换成 Roma-ruins.blend 即可拍摄遗迹版。

```powershell
$env:WIDTH='1920'
$env:SAMPLES='40'
$env:STREET_RADIUS='1780'
$env:OUTPUT_DIR='renders/streets'
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b art/Roma-restored.blend --python-exit-code 1 -P art/render.py -- East.streets Market.streets Lane.streets
```

`STREET_RADIUS` 只影响本次渲染进程中的远处实例和道路，设为 0 保留全部。三个高机位和斗兽场全景由渲染脚本使用 Cycles 雾通道合成空气透视。
