# ROMA · 古罗马漫游维护指南

本文件适用于整个项目。默认用中文沟通，沿用现有英文代码标识符。先读 [README](README.md) 和本次修改涉及的专题文档。长期约定写在这里，具体尺寸、考证、渲染参数放在对应的 `docs/` 文件中。

## 维护目标

- 用 Blender 生成可编辑的三维城市，在 Three.js 中自由漫游、近距离拍摄。保持同一地点的 `restored`（约公元 320 年）和 `ruins`（现存形态）两套模型，可在原机位切换。根据各建筑实际留存情况处理缺失构件、后期改建与修补。
- 以行人视角和多机位拍摄下的照片级写实为目标。先核对比例、结构、开口、接地和空间关系，再处理表面细节。重复构件复用网格，在材质、磨损和布置上做可复现的变化。保留局部随机种子，避免一次小改打乱整城布局。
- 按地标和构件拆分模块。Blender 和网页共用的布局参数放进 `data/`，在地标模块实现具体行为，让 `art/build.py` 与 `src/main.js` 负责组装和调度。保持改动聚焦，保留用户已有的手工调整。
- 调整真实建筑时优先查文保机构、测绘平面、剖面和实景照片。区分有资料支持的现状、推定的复原和程序生成的背景。在 [考证笔记](docs/research.md) 或专题文档记录证据、取舍与误差。新增外部素材核实许可，记录来源、作者、许可及加工方式，更新 [网页署名](public/credits.html) 和相关素材清单。漫游时从本地加载资源。

## 从哪里改

| 任务 | 主要入口 |
| --- | --- |
| 地标与相机 | `data/sites.json`、`art/monuments.py` 的 `MODELS`、`art/build.py`。街巷使用独立的 `data/streets.json` |
| 共用构件与材质 | `art/geometry.py` 的 `Builder` 和 `STYLE`、`art/build.py` 的 `native_materials`、`art/finishes.py` 与 `src/finishes.js` |
| [斗兽场](docs/colosseum.md) | `art/coliseum/`、`src/flavian.js`。地标 ID 为 `colosseum`，在 `art/build.py` 注册 |
| [万神殿](docs/pantheon.md) | `art/rotunda/`、`src/rotunda.js`、`src/world.js`。圆厅中心为局部原点，正面朝 +Y |
| [古罗马广场](docs/forum.md) | `data/forum.json`、`art/roman_forum/`、`src/forum.js`。台基、台阶与步行面一起调整 |
| [卡拉卡拉浴场](docs/baths.md) | `data/thermae.json`、`art/thermae/`、`src/thermae.js`。以冷浴大厅为中心，同时检查地下层、访客、远景模型、水汽与声场 |
| 浴场人物 | `art/thermae/attendants.py` 管姿态与站位，`summer.py` 管服饰，`implements.py` 管器具。保留 `Attendant` 命名和同一人物各部件的实例变换，供 `src/attendants.js` 同步动作 |
| [街坊、民居与行人](docs/streets.md) | `data/city.json`、`art/precincts.py`、`tools/quarters.py`、`art/landscape.py`。住宅、开窗、瓦片、市集、行人分别见 `art/` 下的 `housing.py`、`windows.py`、`tiles.py`、`market.py`、`citizens.py` |
| 浏览器与 VR | `src/main.js` 负责界面、路由与机位，`src/navigation.js` 处理移动，`src/lens.js` 处理景深，`src/world.js` 管加载、材质、分级和地面高度。头显逻辑在 `src/quest.js`、`src/xr.js` |

## 数据与坐标约定

1. 地标采用 WGS84 经纬度，以斗兽场附近为原点。换算见 `art/build.py` 的 `origin()`。Blender 用米，X 向东、Y 向北、Z 向上。Three.js 用 `src/world.js` 的 `vector()` 转为 `(x, z, -y)`。地标 GLB 保存局部网格，加载时应用原点和朝向，避免重复变换。
2. `sites.json` 中的 `yaw` 从东向北逆时针为正，单位是度。广场内部神庙的 `yaw` 和住宅实例角度用弧度。相机六元组依次是位置 XYZ 和目标 XYZ，均相对地标原点且已按地理方向表达，无需再乘 `yaw`。
3. 保持地标 ID、机位键和深链 `?site=baths&era=restored&view=service` 兼容。地标按 `view`、`close`、`inside`、`shots` 插入顺序分配快捷键。增删机位时核对 `src/main.js`、截图脚本、[地标对照页](renders/compare.html)、[街巷对照页](renders/streets/compare.html) 和测试中的键位、数量与文件名。
4. 新增地标在目录和 `MODELS` 注册两种形态。默认使用 `Builder(ruin)`，专用构造类还需接入 `art/build.py`。地图默认将末两项 `villa`、`ostia` 视为郊外地点，新增城区地标放在它们之前。调整顺序时检查 `tools/smoke.mjs` 的索引。
5. GLB 以材质名关联贴图。新增 `STYLE` 键时填写贴图、线性颜色、平铺米数、粗糙度和金属度，检查两端材质处理。普通贴图配套 `.jpg` 和 `_n.jpg`，人物、斗兽场另有通道。改网格名或材质名时查找实例合批、着色器与测试中的引用。
6. 保留近远景切换、实例合批与街道分块释放。新增高面数构件时检查远景轮廓、切换跳变和 Quest 轻量模式。改地形或楼面时同步检查 `world.floor()`、专用高度函数和相机，尤其是浴场上下层。当前步行限高不提供完整墙体碰撞。

## 构建与资产保护

在项目根目录使用 PowerShell。已验证的环境为 Node.js 24、Blender 5.3、Chrome 和 WebGL 2。首次安装 JS 依赖用 `npm.cmd ci`。路径不同时设置 `$env:BLENDER` 和 `$env:CHROME` 指向可执行文件。Python 3.10 用于独立预处理，依赖 `bpy` 的生成器由 Blender 运行。

- 优先修改生成器和输入数据。`public/sites.json`、`public/materials.json`、`public/models/`、`art/Roma-*.blend` 都会重写。`dist/`、`quest/site/` 是打包输出。长期逻辑放进 `art/`、`src/` 或 `tools/`，避免依赖 `.cache/` 中的临时脚本。
- 完整构建会覆盖同名 Blender 文件且关闭自动备份，`.gitignore` 也忽略了这些工程。覆盖前保护已有手工修改，必要时另存副本。移动工程保留与 `public/maps/` 的相对位置。不要把整个 `public/` 或 `renders/` 当缓存清理，其中有贴图、署名、对照页和历史基准图。
- 各资产构建共写公共清单，串行执行并检查退出码。按改动范围选择命令，下表中的 `baths` 可替换为实际地标 ID。

| 改动范围 | 命令与结果 |
| --- | --- |
| 仅浏览器逻辑或样式 | `npm.cmd run dev -- --strictPort`，默认 [本地预览](http://127.0.0.1:5180/)。已有本项目服务时复用 |
| 单地标两种形态 | `npm.cmd run assets -- baths` 更新该地标 GLB 和公共清单，浴场同时导出远景。仅复原版用 `npm.cmd run assets -- baths --restored` |
| 地形、路面、住宅、普通访客 | `npm.cmd run assets -- context` 更新环境模型、实例和高度等。同步改了地标可用 `npm.cmd run assets -- baths context` |
| 同步原生工程与网页 | `npm.cmd run assets -- all` 构建两套完整场景。仅更新一套用 `npm.cmd run assets -- all --restored` 或 `npm.cmd run assets -- all --ruins` |

只有无参数或含 `all` 的资产构建才会保存 `.blend`。单点或 `context` 构建后，原生相机与离线渲染仍可能是旧版。修改共享实例的数量或顺序时也重建遗迹环境，因为 `excluded.json` 按 `instances.json` 的下标排除住宅。

预处理按需执行。道路、街坊或建筑保护范围变化时，先核对 `art/precincts.py` 的 `terraces`，按[街巷文档](docs/streets.md)运行 `python tools/quarters.py` 生成 `data/quarters.json`，再构建环境。已有的 `data/residents/*.npz`、雕塑和贴图可复用。只有修改人体模板时才需重新烘焙对应网格，普通居民用 `python tools/residents.py`，浴场专用补充网格用 `python tools/residents.py --baths`。

## 验证与交付

1. 先生成本次改动涉及的资产。用 `node --test tests/baths.test.mjs` 等做局部检查，`npm.cmd test` 跑全套。测试直接读取磁盘上的 GLB、清单、贴图和缩略图。遇到旧资产先查生成步骤，新增地标先补齐两种形态的缩略图。修改结构时补充对应断言，保留射线路径、接地、实例与时代差异检查。
2. 有画面变化时，保持开发服务运行，在另一终端执行 `npm.cmd run baths`，按需将 `baths` 换为 `forum`、`pantheon`、`colosseum` 或 `streets`。其余地标可用 `npm.cmd run shots -- castle` 这类命令。使用其他端口时将 `$env:ROME_URL` 设为不带结尾斜杠的服务地址。换过 GLB 后刷新页面，查看近景、侧后方、远景和时代切换，检查遮挡、穿插、悬空、重复纹理、控制台错误和资源加载失败。
3. 更新正式网页预览时追加 `-- --publish`，例如 `npm.cmd run baths -- --publish`。全地标缩略图用 `npm.cmd run shots -- gallery`。这些命令写本地文件。高清对照图另用最新的 `.blend` 与 `art/render.py` 渲染，按专题文档指定 `OUTPUT_DIR`、机位名和分辨率。斗兽场用 2304 × 1296 并运行 `npm.cmd run plates`，其他专题用 1920 × 1080。保留街巷改造前的历史图。
4. 运行时或交付资产变更后先 `npm.cmd run build`，成功后再 `npm.cmd run smoke`。后者自行启动 Vite 预览并用 Chrome 检查 `dist/`。新类型的对照图需核对 `tools/bundle.mjs` 的复制筛选。纯文档修改核对链接、路径和脚本名即可。
5. 涉及头显时按 [Quest 说明](README.md#quest-2) 验证。`npm.cmd run quest:pack` 重建离线站点并排除 `renders/`，`npm.cmd run quest` 另外启动局域网 HTTPS 服务，`npm.cmd run apk` 构建调试 APK。区分桌面、移动模拟和真机结果。
6. 交付时说明改动范围、实际验证和未覆盖项。视觉改动附可直达的本地链接或运行截图，注明网页、原生工程与离线对照图哪些已同步。入口、构建规则或维护约定变化时同步更新本文和相关文档。
