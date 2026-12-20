# ROMA · 古罗马漫游

以约公元 320 年为时间参照的 Blender 和 Three.js 三维城市项目。14 个可直达地点各有复原与遗迹网格，斗兽场、古罗马广场和万神殿各有 11 组机位，卡拉卡拉浴场有 13 组，其余各 3 组。当前版本适合比较形制、城市空间与构图，全城仍缺测绘级构件、原址材质采样和逐块考证的完整古代街网。

[卡拉卡拉浴场](http://127.0.0.1:5180/?site=baths&era=restored&view=inside) · [侍浴与香油](http://127.0.0.1:5180/?site=baths&era=restored&view=service) · [热浴穹厅](http://127.0.0.1:5180/?site=baths&era=restored&view=hot) · [地下炉廊](http://127.0.0.1:5180/?site=baths&era=restored&view=furnace) · [13 组 Cycles 高清对照](renders/compare.html?site=baths#inside) · [浴场考证与构建](docs/baths.md)

[广场东望](http://127.0.0.1:5180/?site=forum&era=restored&view=inside) · [圣道商铺](http://127.0.0.1:5180/?site=forum&era=restored&view=sacra) · [维斯塔庭院](http://127.0.0.1:5180/?site=forum&era=restored&view=vestals) · [11 组 Cycles 高清对照](renders/compare.html?site=forum#inside) · [广场考证与构建](docs/forum.md)

[万神殿圆厅](http://127.0.0.1:5180/?site=pantheon&era=restored&view=inside) · [现存门廊](http://127.0.0.1:5180/?site=pantheon&era=ruins&view=portico) · [11 组 Cycles 高清对照](renders/compare.html?site=pantheon#inside) · [万神殿考证与构建](docs/pantheon.md)

[斗兽场近景漫游](http://127.0.0.1:5180/?site=colosseum&era=restored&view=close) · [11 组 Cycles 高清对照](renders/compare.html) · [斗兽场考证与构建](docs/colosseum.md)

[进入东街](http://127.0.0.1:5180/?site=streets&era=restored&view=east) · [街坊鸟瞰](http://127.0.0.1:5180/?site=streets&era=restored&view=roofs) · [街区改造前后](renders/streets/compare.html) · [街区生成和依据](docs/streets.md)

[陶壶与果摊](http://127.0.0.1:5180/?site=streets&era=restored&view=vendor) · [木窗与拱廊](http://127.0.0.1:5180/?site=streets&era=restored&view=windows) · [陶瓦与屋脊](http://127.0.0.1:5180/?site=streets&era=restored&view=tiles) · [近景精修前后](renders/streets/compare.html#detail-vendor)

## 浏览器

本机已有 Node 24、Blender 5.3.1 和生成资产。进入项目目录运行 `npm run dev`，访问 [本地场景](http://127.0.0.1:5180/)。首次在另一台电脑运行时先执行 `npm ci`。站点从本地加载，运行阶段无需访问在线地图或贴图服务。使用支持 WebGL 2 的浏览器并打开硬件加速。

- 鼠标左键环视，右键平移，滚轮沿视线移动。WASD 飞行，E 上升，Q 下降，Shift 加速。触屏支持摇杆、滑动、升降和双指缩放。
- 顶部“街巷”进入斗兽场东侧。1–4 依次切到东街、市集、窄巷和上坡路，WASD 跟随地势。Q、E 或右键平移转为飞行，R 回到当前机位。5 和 6 切到屋顶和鸟瞰，7、8、9 切到果摊、木窗和陶瓦。顶部“地标”返回原地点。
- 街巷相机的“景深 · 中央对焦”左端关闭虚化，右端为 f/2。将画面中央对准要拍的物体，向右调节滑块使焦外更柔和。果摊预设为 f/4，其他预设默认关闭。保存的机位会保留这个设置。
- 1、2、3 切换机位。斗兽场可用 4–9、0、减号切换特写，按住空格精细移动，R 复位，H 隐藏界面，P 保存无界面 PNG。右上相机菜单可调视角、为每个地点记住一个本地机位，或导出长边 3840 像素的 PNG。
- 万神殿按 1–3 切到全景、正面和圆厅。4–9、0 依次看柱廊、铜门、天窗、地坪、侧龛、筒墙卸荷拱和山花铭文。减号键切到主像和祭坛特写。相机菜单可打开当前机位的高清对照。
- 浴场按 1–3 切到全景、泳池、冷浴大厅，4–8 依次为更衣室、练身场、温浴室、热浴穹厅和发汗室。9 和 0 进入地下炉廊、架空地暖层。减号、等号打开藏卷室和刮身器特写。按 `[` 近看侍浴员递上的香油和浴巾，按 M 开关复原版环境声。
- 古罗马广场按 1–3 切到鸟瞰、西望与东望。4–9、0、减号依次前往演讲台、圣道商铺、尤利亚拱廊、元老院、双子神庙、维斯塔庭院、圆庙、圣道东段。除鸟瞰外均以步行模式开始，Q、E 切回飞行。
- 在顶部切换两种形态时保留相机。地点链接支持 `?site=pantheon&era=restored&view=inside`。保存的自选机位留在当前浏览器的 localStorage 中。
- 地图与缩略图可以直达卫星遗址。三处建模区之间保留地理距离，中间没有连续建模。相机按地表限高，允许穿墙，尚未建立建筑碰撞或步行寻路。
- `npm run build` 输出到 dist。以 HTTP 服务在根路径托管整个目录，勿双击 HTML 文件运行。

## Quest 2

`npm run quest` 会构建网页、生成局域网 HTTPS 证书，并把 Quest 用的站点写到 `quest/site`。头显与电脑连同一 Wi-Fi 后，用 Quest 浏览器打开启动日志里的 `https://电脑局域网地址:5188/?quest=1`，接受证书提示，场景载入后点“进入 VR”。只打包不启动服务时用 `npm run quest:pack`。

Quest 2 会自动启用较低开销的画质：贴图最长边 1024、关闭屏幕空间环境光遮蔽、缩短阴影和街区加载距离。左摇杆行走，右摇杆左右瞬间转向，右扳机传送，握持键加摇杆飞行。右手柄 A / B 切换地点，左手柄 X 切换复原与遗迹，Y 进出街巷。WebXR 需要 HTTPS，不能用普通 `http://192.168...` 地址进入 VR。

要直接装进头显时运行 `npm run apk`，生成 `quest/ROMA-Quest2.apk`。头显打开开发者模式后执行 `adb install -r quest/ROMA-Quest2.apk`，或用 SideQuest 安装。打开 ROMA 后，应用会在头显本地启动场景，并跳到 Quest 浏览器；载入完成后点“进入 VR”。安装说明也写在 `quest/安装APK.txt`。

## Blender

打开 [复原场景](art/Roma-restored.blend) 或 [遗迹场景](art/Roma-ruins.blend)。Cameras 集合包含 85 台相机，浴场的 13 台相机以 `.baths` 结尾，广场和万神殿的各 11 台相机分别以 `.forum` 和 `.pantheon` 结尾，9 台街景相机以 `.streets` 结尾，另有 `View.地标ID`、`Close.地标ID` 和 `Inside.地标ID` 等。建筑按地标和材质拆分。场景通过相对路径引用 public/maps，复制时请保留目录关系。一个 Blender 单位对应一米。按数字小键盘 0 可切换当前相机视图，Shift + Alt + Z 打开或关闭叠加层。

在 PowerShell 中可按需重建。若 Blender 安装在其他位置，设置 `$env:BLENDER` 指向 blender 可执行文件。

```powershell
npm run assets
npm run assets -- pantheon
npm run assets -- context
npm run assets -- all --ruins
npm run test
npm run build
npm run smoke
```

完整构建会重写对应 .blend 和 GLB。单点、context 构建只更新浏览器资产和公共清单，不重写整座城市的 .blend。人工编辑前另存副本，长期更改优先提交生成器和基础数据。Chrome 测试支持用 `CHROME` 设置程序路径。缩略图要在开发服务运行时另执行 `npm run shots -- gallery`，覆盖 28 张真实场景截图。改端口时可通过 `ROME_URL` 配置。

使用 Cycles 离线渲染现有任意地标。输出写入 renders，默认优先使用可用的 GPU。

```powershell
$env:WIDTH='2304'
$env:SAMPLES='64'
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b art/Roma-restored.blend --python-exit-code 1 -P art/render.py -- colosseum
```

## 工程结构

| 文件 | 职责 |
| --- | --- |
| data/sites.json | 唯一的地标目录，含经纬度、平台高程、朝向、相机与说明 |
| data/city.json 和 data/terrain.json | 手工规划的水系、道路、城墙及采样地形 |
| art/geometry.py | 统一坐标变换、面、拱、柱、环带、屋面、材质和 UV |
| art/coliseum/、src/flavian.js | 斗兽场专用构件、扫描雕像、材质和距离分级 |
| art/thermae/、data/thermae.json、src/thermae.js、src/attendants.js、src/vapour.js、src/bathAudio.js | 浴场建筑、侍浴人物、地下供暖、泳池反射、水汽与环境声 |
| art/roman_forum/、data/forum.json、src/forum.js | 古罗马广场建筑布局、铺石、雕像、街道、人群和步行高度 |
| art/rotunda/、src/rotunda.js、tools/pantheon_stone.py | 万神殿穹顶、筒墙、柱式、门廊、内装、天光与石材 |
| art/amphitheatre.py、temples.py、forum.py、monuments.py | 按建筑类型生成网格，Builder.ruin 控制形态 |
| tools/quarters.py、art/precincts.py、data/quarters.json | 公共建筑用地、分街坊、沿街地块与院树 |
| art/housing.py、streets.py、market.py、data/streets.json | 住宅与商铺、石板路和路缘、市集、九个街景机位 |
| art/windows.py、tiles.py、finishes.py、src/finishes.js | 墙体开口、帘布、弧瓦、实例贴图和风化 |
| art/citizens.py、tools/residents.py、data/residents/ | 行人姿势、网格和服饰 |
| art/blocks.py、landscape.py、archaeology.py | 实例模板、城市布置、地形和地图遗迹轮廓 |
| art/build.py | 写出 GLB、实例表、材质、相机和两个 Blender 工程 |
| src/world.js | glTF 缓存、距离分级、实例绘制、阴影、环境光与屏幕空间环境遮蔽 |
| src/xr.js、src/quest.js、tools/quest.mjs、tools/apk.mjs、android/ | Quest 2 的 WebXR 会话、手柄移动、HTTPS 打包和可安装 APK |
| src/navigation.js 和 src/main.js | 飞行输入、镜头、地点与交互界面 |
| src/lens.js | 根据画面深度模拟近景对焦和光圈 |
| tools/、tests/ | 数据预处理、原生构建、浏览器预览与回归测试 |

## 扩展

1. 在 data/sites.json 增加稳定的 id 和建筑资料。经纬度使用 WGS84，局部原点是斗兽场。Blender 为东 X、北 Y、高 Z。水平旋转 yaw 以东轴为基准，逆时针为正，单位度。机位为六个数字，先写相对原点的相机 XYZ，再写目标 XYZ，采用地理方向，独立于模型 yaw。
2. 在 art 目录实现新构造函数，注册到 monuments.MODELS。局部建筑正面默认朝负 Y。为两种形态分别指定存留和缺失构件。大型地块还要在 art/precincts.py 的 terraces 留出地基并按[街区说明](docs/streets.md)重新划分地块。
3. 运行单点构建并检查两套机位，随后完整构建、更新缩略图、运行测试。公共目录保留有独立的 GLB 和可复核的地图数据。预览页面与原生场景共同使用同一套贴图，浏览器按材质名称关联纹理以免重复嵌入每个文件。
4. 新资料、精度和推测范围记入 [考证笔记](docs/research.md)。[数据署名与说明](public/credits.html) 也随网页分发。

浏览器资产体积较大，主要开销为局部高细节网格、居民和建筑材质、4K HDR 天空。当前配置在本机 Chrome 和 Radeon RX 7900 XTX 上验证过，手机尺寸使用 Chrome 触屏模拟，未做低端手机性能验收。
