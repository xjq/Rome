# 罗马复原依据和误差记录

## 复原截面

街道与住宅的推定范围、古奥斯提亚和庞贝的类型参考、街区密度和版本对照见[罗马街巷](streets.md)。

选择公元 320 年前后，以兼容戴克里先与君士坦丁时期的大型工程。君士坦丁凯旋门于 315 年落成，参见[罗马斗兽场考古公园的说明](https://colosseo.it/en/area/arch-of-constantine-and-meta-sudans/)。地标旁的年代是该建筑的落成或主要建设时期。不同年代的维修、改建和毁损没有全部按年拆分。

古代街区的史料存在空缺。[斯坦福 Forma Urbis 项目](https://formaurbis.stanford.edu/)介绍了塞维鲁时期大理石城市图的残片情况，留存面积约占原图的一至一成半。当前项目没有把该图视为完整的可采样底图。地标、区内附属体量、普通住宅有三种不同的可靠程度。

- **有公开尺度和现址可比对的部分**包括斗兽场三层拱廊、万神殿圆厅与天窗、凯旋门通道数量、浴场主要轴线和位置。构件仍以几何近似表示。
- **按地块和类型推定的部分**包括古罗马广场两侧巴西利卡、几座神庙的柱列和屋顶、浴场外廊、帝国广场部分院落和陵墓上部。保留从不同高度观察的实体结构。
- **程序生成的背景**包括住宅、树木、人物、路网、城墙与水道示意段。它们用来呈现尺度和城市密度。示意雕像、铭文片段、装饰条纹不能作为考古图像或铭文转录使用。

## 定位与地形

以斗兽场附近 41.89021° N、12.49223° E 为局部原点。每经度按 82,990 米、每纬度按 111,080 米换算。其优点是坐标容易核查，在离城二十余公里的别墅和港口会积累投影误差。两处使用独立平坦基面，城区地形取自 [Mapzen Terrain Tiles](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)，由 tools/terrain.py 重采样成 32 米网格，再做平滑、台地整平、河床及地下层切口。当代地表与古代标高有差异，诸如广场、圣道和帕拉蒂尼山的高差有待专门测量。

[地标目录](../data/sites.json)使用地理锚点和独立朝向，主要通过现址轮廓长边、中心、文献和入口朝向核对。tools/survey.py 可以对本地 OSM XML 复查边界框。除独立地标外，一些建筑使用相对于广场或院落的局部偏移。道路和台伯河是手工折线，河岸与全城墙线没有进行逐段配准。

## 建筑依据

| 对象 | 本版的主要参数或做法 | 依据与仍待确认之处 |
| --- | --- | --- |
| 斗兽场 | 约 188 × 156 米的椭圆外轮廓，三层各 80 个开间，阁楼带窗和盾饰，76 × 44 米竞技面。遗迹保留北侧外环与砖砌修补段。两版共用地下平面，详见[斗兽场专章](colosseum.md) | [尺寸、柱式与看台](https://the-colosseum.net/wp/en/description/) 和 [南侧失落拱廊](https://colosseo.it/en/southern-ambulatories/)。等弧长分段近似古代复心曲线。座席、遮篷、地下通道和断口未逐构件校准 |
| 古罗马广场 | 南北两座巴西利卡、元老院、档案馆、演讲台、神庙群、圣道、维斯塔庭院 | [广场考证与构建](forum.md)记录各建筑的布局依据与假设。东侧五柱纪念群、附属商铺和人群为场景推演，神庙内部与现代周边尚未完整建模 |
| 马克森提乌斯巴西利卡 | 中厅三跨、两侧各三座筒拱，遗迹保留北部 | [芝加哥大学建筑条目](https://penelope.uchicago.edu/encyclopaedia_romana/romanforum/basilica.html)。主厅拱交线、墙洞及半圆后殿有简化 |
| 万神殿 | 圆厅内径约 43.3 米，天窗净口取 8.92 米。五圈各 28 个藻井。门廊 8＋4＋4 柱，七座大龛和八座小神龛 | [万神殿考证与构建](pantheon.md) 汇总了[柱身测绘研究](https://www.mpiwg-berlin.mpg.de/project/pantheon)和[意大利官方建筑说明](https://direzionemuseiroma.cultura.gov.it/pantheon/cenni-storici/)。古代外饰、雕像配置及现存教堂陈设含推定 |
| 卡拉卡拉浴场 | 50 × 22 米露天泳池、三跨冷浴大厅、双池温浴室、直径约 36 米的热浴厅及七个侧池，双翼分设更衣室、练身场，另有地下加热区 | [浴场的布局、证据和建模范围](baths.md)汇总了意大利文保部门的说明。壁面图案、地下炉廊与砖柱排列按典型做法复原，未模拟实际热流 |
| 君士坦丁、塞维鲁与提图斯凯旋门 | 前两座为三孔，提图斯为单孔。位置、门洞、独立柱、阁楼和圆形饰板分开生成 | [三座门的概述](https://www.turismoroma.it/en/node/31555) 与[塞维鲁凯旋门修缮说明](https://colosseo.it/en/event/the-arch-of-septimius-severus-tells-its-story-special-maintenance-and-repair-work-underway/)。尺寸随是否计入台阶和顶饰而异，浮雕、铜字、顶部雕群仅为示意 |
| 图拉真纪功柱 | 以近 40 米的总高布置基座、柱身、螺旋带和顶部立像，附带两座图书馆体量与乌尔比亚巴西利卡 | [罗马市资料](https://www.turismoroma.it/en/node/1021)。螺旋带没有重刻战争浮雕 |
| 圣天使堡 | 复原采用约 89 米的方座与直径约 65 米的鼓座，堡垒形态另加角堡、城垛和上部居所 | [陵墓沿革](https://www.turismoroma.it/en/node/1071) 和[复原方案研究](https://fortvna-research.org/texte/BWM_2014_Band6.pdf#page=73)。顶层封土与雕像根据推测建模，桥墩和后世防御系统仅有大体形状 |
| 哈德良别墅 | 保留蒂沃利位置，卡诺普斯水池朝向与弧形端部、塞拉皮斯宴厅、环形水上剧场和百柱长廊 | [卡诺普斯研究](https://villa-adriana.net/edifici-dettaglio.aspx?d=CANOPO+-+51&id=74&idCat=140&l=EN) 和[水上剧场维护资料](https://villae.cultura.gov.it/wp-content/uploads/2020/09/Villa-Adriana-manutenzione-straordinaria-vasche-bochure.pdf)。山谷、宫殿群、雕像和水系尚不完整 |
| 古奥斯提亚与因苏拉 | 剧场、行会广场、主街和卡庇托利神庙构成中心。商店、遮棚、阳台、木构件和住宅立面按类型生成 | [剧场发掘资料](https://ostia-antica.org/regio2/7/7-2.htm) 和[狄安娜之家](https://www.ostia-antica.org/regio1/3/3-3.htm)。复原住宅为模板，不逐栋对应遗址，岸线和街巷只作示意 |
| 大竞技场、剧场、水道、城墙 | 狭长车赛场有界脊和转弯标，马塞勒斯剧场设弧形拱廊。水渠展示砖拱、支墩和水槽，城墙按约 30 米塔距布置 | [大竞技场](https://www.turismoroma.it/en/places/circus-maximus)、[马塞勒斯剧场](https://turismoroma.it/en/node/1098)、[尼禄水道](https://www.turismoroma.it/en/places/nero-aqueduct)、[奥勒良城墙](https://www.turismoroma.it/en/places/aurelian-walls)。城门、完整水路、渠底坡度尚未逐段复原 |

## 遗迹平面资料

[筛选后的 GeoJSON](../public/survey.geojson) 保留各条记录的 OSM way 编号、经纬度折线与部分标签，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。© [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。它含罗马 1,155 条、古奥斯提亚 939 条、哈德良别墅 50 条记录。一个建筑可能由多条线组成，线条也可能只描述轮廓的一部分。图层生成时跳过斗兽场内部的重复线段和极短边，优先使用有标注的高度。其余线段按稳定的示意高度生成矮墙。已抑制靠近轮廓的一批程序化残墙，仍可能与独立建筑局部重叠。

本次按以下范围核对并抽取数据。重新筛选时将对应 OSM XML 置于 .cache 下，运行 `python tools/footprints.py`，之后 `npm run assets -- all --ruins`。常规场景重建只读已经提供的 GeoJSON，无需重新下载地图。

| XML 名称 | 西、南、东、北边界 |
| --- | --- |
| forum.xml | 12.485, 41.890, 12.494, 41.895 |
| west.xml | 12.480, 41.890, 12.486, 41.897 |
| circus.xml | 12.478, 41.881, 12.494, 41.890 |
| baths.xml | 12.488, 41.876, 12.499, 41.883 |
| villa.xml | 12.768, 41.934, 12.783, 41.948 |
| ostia.xml | 12.281, 41.750, 12.299, 41.759 |

## 材质和运行限制

[Poly Haven 资源清单](../public/maps/sources.json) 包含 CC0 材质与 HDR 天空。采用实拍表面作为相似材质替代，例如以浅色砂岩模拟石灰华，颜色和石缝没有逐构件校正。模型基于参数生成，没有使用激光扫描或摄影测量。浏览器采用实时阴影、环境光和屏幕空间遮蔽，Cycles 使用路径追踪，两者的曝光与光影会有差异。相机穿墙、半封闭建筑内侧、低细节树木和未经考证的屋面是近景的主要限制。
