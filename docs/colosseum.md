# 弗拉维圆形剧场 · 模型说明

[自由漫游](http://127.0.0.1:5180/?site=colosseum&era=restored&view=close)　[遗迹内景](http://127.0.0.1:5180/?site=colosseum&era=ruins&view=inside)　[同机位高清对照](../renders/compare.html)

模型保留同一地理锚点、场地标高和 20° 长轴方向。两套几何均可自由取景。公元 80 年是落成年代，复原场景采用全城约公元 320 年的时间背景。遗迹场景选择性表现现存建筑和近现代修缮，省略周边现代街区。建筑细节尚未与实测点云或正射影像逐点配准。

## 从照片到构件

| 部位 | 依据 | 建模取舍 |
| --- | --- | --- |
| 外圈 | [Platner 与 Ashby 的建筑描述](https://the-colosseum.net/docs/Colosseo%28Platner%20%26%20Ashby%2C%201929%29.pdf#page=2) 与[结构及尺寸汇总](https://the-colosseum.net/wp/en/description/) | 按约 188 × 156 米控制主体外缘，檐口与台阶另计。0.6 米台基以上叠置三层拱廊和阁楼，檐顶约 48.4 米。用等弧长椭圆近似原有曲线，轴线位置固定。 |
| 拱券 | [LII 号入口实景](https://upload.wikimedia.org/wikipedia/commons/6/6b/Colosseum-Entrance_LII.jpg) 中可见券石扇形接缝、刻号、线脚与铁件拆取后的孔洞。[历史编号记录](https://readingroo.ms/6/8/6/6/68663/68663-h/68663-h.htm) 可查北侧序列 | 每层 80 跨，底层 4 个无编号轴向入口。净跨约 4.2 米，三层净高约 7.05、6.45、6.40 米。17 块券石为程序化分段。门号以立体字表示，孔洞位置、字形、颜色与缺损深度没有逐块复刻。 |
| 柱式和阁楼 | [建筑立面与上部遮阳设施](https://the-colosseum.net/wp/en/description/) | 由下至上为塔司干式、爱奥尼式和科林斯式附墙柱。柱鼓、凹槽线脚、涡卷、叶丛、齿饰分层生成。顶层采用交替窗洞与盾饰、240 根桅杆及局部张开的遮篷。索具、织物与盾饰花纹为示意。 |
| 外圈坍塌 | [公园南侧拱廊资料](https://colosseo.it/en/southern-ambulatories/) 与[砖砌支撑实景](https://www.romeartlover.it/Vasi33f4.jpg) | 去掉南侧两道外环，铺面标出支墩旧址，北侧保留外皮，东西端区分封拱、砖扶壁与阶梯补拱。在完整段与修补段之间按开间切换，边界仍待精测。 |
| 看台与内墙 | [看台分区](https://colosseo.it/en/marvels/the-cavea-of-the-colosseum-and-the-belvedere-terrace/)、[石栏板](https://colosseo.it/en/opere/barriers-and-balustrades/) 与[场内全景照片](https://upload.wikimedia.org/wikipedia/commons/9/98/Colosseum_interior_2012.jpg) | 按近场贵宾区、分层石座和上部木座组织视线，设 4 组共 48 排阶梯、进出口、放射墙、倾斜筒拱和环廊。排数、坡度、包厢和台阶配置为建模值。遗迹版保留一段浅色座席及露出的砖拱断面。局部通道未连成完整步行网络。 |
| 地下层 | [公园的地下设施与升降机资料](https://colosseo.it/en/opere/elevators-and-platforms-or-the-machinery-behind-the-show/) 区分早期和塞维鲁时期的机械系统 | 覆沙面约 76 × 44 米，至地下底面约 6 米。中央廊、两侧共 14 条直廊和曲廊组成简化平面。六条直廊按每条 10 组布置小型升降装置，包含木框、台面、绞盘和绳索。60 台设备延续至约 320 年是推断，未叠加早期的 28 台升降机。油灯、轨道与活门位置为推定。机械为静态模型。 |

## 雕塑和材质

[考古公园的雕像说明](https://colosseo.it/opere/le-statue-dell-anfiteatro/) 推测二、三层拱间共有 156 尊神、半神与英雄像。每层短轴两拱留空。现有资料无法确认每尊雕像的题材、具体姿势、材质及排列。复原场景借用以下雕塑的衣褶与人体比例，统一表现为浅色石材。遗迹场景没有这些雕像。

扫描来自 Oliver Laric 发起的 [Three D Scans](https://threedscans.com/info/)。[Digital Art Museum 的项目介绍](https://dam.org/museum/artists_ui/artists/laric-oliver/) 说明扫描可自由使用。原站没有列明统一的 CC0 授权文本，雕塑与 CC0 贴图分开署名。

- [阿雷佐的密涅瓦](https://threedscans.com/museo-archeologico-nazionale/athena/) 来自佛罗伦萨国家考古博物馆。调整扫描姿态，另补右臂、持杖和基座。
- [奥卢斯·梅特卢斯演说像](https://threedscans.com/museo-archeologico-nazionale/aule/) 来自同一馆藏。调整方向、尺寸和基座。
- [Harriet Hosmer 的《锁链中的芝诺比娅》](https://threedscans.com/saint-louis-art-museum/zenobia-in-chains/) 来自圣路易斯艺术博物馆，创作于约 1859 年。仅用作着衣人物的造型替身，不能据此推断古代题材。

材质采用 [ambientCG 的 Travertine014](https://ambientcg.com/view?id=Travertine014)、[Travertine001](https://ambientcg.com/view?id=Travertine001) 及 Poly Haven 的[碎石](https://polyhaven.com/a/rubble)、[红砖](https://polyhaven.com/a/medieval_red_brick)、[剥蚀表面](https://polyhaven.com/a/chipped_concrete)和[木板](https://polyhaven.com/a/oak_wood_planks)。均依 CC0 使用。这些是通用采样，没有从斗兽场原石上取得实测材质。照片用于形态比对。Cycles 使用基色、粗糙度、切线法线、洞石高度及遮蔽贴图，并按世界坐标叠加孔蚀。浏览器使用较轻的着色器模拟积污与地下照明，和离线光线追踪存在差异。

## 相机与复现

| 快捷键 | 参数 view | Blender 相机 |
| --- | --- | --- |
| 1 | view | View.colosseum |
| 2 | close | Close.colosseum |
| 3 | inside | Inside.colosseum |
| 4 | arcade | Arcade.colosseum |
| 5 | sculpture | Sculpture.colosseum |
| 6 | capital | Capital.colosseum |
| 7 | seats | Seats.colosseum |
| 8 | arena | Arena.colosseum |
| 9 | hypogeum | Hypogeum.colosseum |
| 0 | winch | Winch.colosseum |
| − | keystone | Keystone.colosseum |

在浏览器中切换时代会保留拍摄姿态和视角。按住空格轻移，H 隐藏界面，P 保存 PNG。相机菜单可导出长边 3840 像素图片。高清对照图在 Blender 中以 16∶9 渲染，同一位置在窄屏设备上会裁掉部分横向视野。渲染脚本为环廊和地下等低照度场景单独调整了曝光。

- [kit.py](../art/coliseum/kit.py) 负责分跨、石块、拱石、实例与表面投影。[facade.py](../art/coliseum/facade.py)、[orders.py](../art/coliseum/orders.py)、[cavea.py](../art/coliseum/cavea.py)、[hypogeum.py](../art/coliseum/hypogeum.py) 分管外皮、柱式和雕塑、看台、地下层。
- [镜头数据](../data/sites.json) 是浏览器与原生工程的共同来源。新增镜头时给 shots 增加 name、pose、fov，再更新对照页与测试。pose 的两个三维点是地理方向下相对场地原点的位置与目标。
- [浏览器绘制](../src/flavian.js) 以实例合批重复构件。雕像在近处使用约 4.8 万面扫描，约 44 米以外切换为约 6500 面的模型，带迟滞以减少跳变。
- 贴图和已减面的 npz 在项目内，可直接构建。仅在重新采样时才需联网运行 `python tools/flavian_assets.py` 和 `blender -b --factory-startup -P tools/flavian_casts.py --`。保留生成文件后再执行下列步骤。

```powershell
npm run assets
$env:WIDTH='2304'
$env:SAMPLES='48'
foreach ($era in ('restored','ruins')) {
  & 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b art/Roma-$era.blend --python-exit-code 1 -P art/render.py -- colosseum Close.colosseum Inside.colosseum Arcade.colosseum Sculpture.colosseum Capital.colosseum Seats.colosseum Arena.colosseum Hypogeum.colosseum Winch.colosseum Keystone.colosseum
}
npm run plates
npm test
npm run build
npm run smoke
```

单点调试用 `npm run assets -- colosseum`。在开发服务运行时执行 `npm run colosseum -- --publish`，遍历 22 个浏览器视角并更新两张地点缩略图。单点构建只会更新 GLB 和公共清单，保存原生项目需完整构建。
