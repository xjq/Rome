# 卡拉卡拉浴场

[冷浴大厅](http://127.0.0.1:5180/?site=baths&era=restored&view=inside) · [侍浴与香油](http://127.0.0.1:5180/?site=baths&era=restored&view=service) · [热浴穹厅](http://127.0.0.1:5180/?site=baths&era=restored&view=hot) · [地下作业廊](http://127.0.0.1:5180/?site=baths&era=restored&view=furnace) · [13 组同机位对照](http://127.0.0.1:5180/renders/compare.html?site=baths#inside)

## 漫游建议

从东北面露天泳池进入，先到更衣室和练身场，再沿中轴经温浴室到西南面的圆形热浴厅。返回时沿中轴偏离中央喷泉约三米走，可从冷浴大厅一直望到泳池。可用相机菜单直接进入地下。地暖层机位接近地面，按空格慢移，Q 和 E 调节视线高度。

| 键位 | 机位 | 可观察的细节 |
| --- | --- | --- |
| 1、2、3 | 总览、露天泳池、冷浴大厅 | 两翼、双层雕像壁龛、巨柱、三跨交叉拱顶 |
| 4、5 | 更衣室、练身场 | 壁格、衣物、器皿、球与石制手持负重、柱廊 |
| 6、7、8 | 温浴室、热浴穹厅、发汗室 | 侧池、彩石、玻璃高窗、石盆与环形座席 |
| 9、0 | 炉廊、架空地暖层 | 炉口、锅炉、储柴、管道、砖柱、墙边陶质烟道 |
| −、= | 藏卷室、刮身器 | 阅读桌、卷轴、油罐与弯曲金属刮槽 |
| `[` | 侍浴与香油 | 冷浴大厅西侧双人近景。相机菜单中可调节景深 |
| M | 复原版环境声 | 首次需用户主动开启。位置改变时混合水声、模拟人群、回声与炉火。进入遗迹或离开浴场时关闭 |

## 侍浴员

复原版共十位成年女性侍浴员，分布在冷浴大厅、温浴室、热浴厅、发汗室、两翼更衣室和露天池畔。四套人物分别捧着织边浴巾、香油瓶与花瓣碟、双耳铜盆、梳子和发簪。人物、服饰和服务安排为艺术推演。普通浏览器里从正面走近时，会有轻微转头、点头和递送动作。使用系统减少动态效果设置、Quest 轻量模式或 Blender 静帧时保留托物姿态。角色不离开岗位，物品不能拾取。

[夏装](../art/thermae/summer.py)采用无袖膝上短裙。递浴巾和备梳具的侍浴员穿双肩带款，端香油和铜盆的穿左右相反的单肩款。可在 `CUTS` 中调整裙摆高度、斜度、肩扣位置和肩带宽度。[双人全身预览](../renders/baths/summer-restored.jpg)

[人物和站位](../art/thermae/attendants.py)复用本地 CC0 人体片段，手腕高度和前伸距离控制双臂和[手持器具](../art/thermae/implements.py)。肩臂和膝部网格已随项目保存在 `data/residents/baths-*.npz` 中，仅在更新人体模板时需要运行 `python tools/residents.py --baths` 重新生成。更换或增加岗位时同步复查地面和身后空间。每个角色使用链接副本，网页端[侍浴动作](../src/attendants.js)按站位矩阵给各部件分配同一动作。近景含人物，远景代理和现存遗迹不含侍浴员。

## 依据与边界

- [罗马特别文物监管局](https://soprintendenzaspecialeroma.it/luoghi/terme-di-caracalla/)与[罗马市导览](https://www.turismoroma.it/it/luoghi/terme-di-caracalla)说明主楼朝向、中心轴与两翼功能。依据 [OpenStreetMap 现址轮廓](https://www.openstreetmap.org/#map=18/41.87910/12.49255)调整位置，保留既有地标锚点，在本地坐标系以冷浴室为中心。轴线和周边道路尚未逐段实测校准。
- [Serlorenzi 等的文保报告](https://colosseo.it/sito/wp-content/uploads/2026/01/20_Mirella_Serlorenzi-1.pdf)给出露天池约 50 × 22 米、热浴室直径约 36 米及七座热水池、两座温水池等资料。冷浴厅取 [58 × 24 米、拱顶高约 32.9 米](https://en.wikipedia.org/wiki/Baths_of_Caracalla#Dimensions)。热浴厅七个侧池之外的中央池参考 [Smarthistory 的平面解读](https://smarthistory.org/baths-of-caracalla/)。装饰分色、窗格、屋顶细部、壁龛位置、家具和发汗室环形坐凳为推演。
- [官方地下设施资料](https://soprintendenzaspecialeroma.it/wp-content/uploads/2025/10/Ca_St-Caracalla-allo-SpecchioDef.pdf#page=9)介绍了约两公里的地下通道、可行车的大型廊道和供水供热设施。工程选取一段约 80 米的作业廊，展示锅炉、储柴、架空地板和陶管的空间关系。支撑排列、炉位、照明与烟道接法为示意，未做真实热流或水力仿真。地上和地下采用独立相机入口，未还原完整的地下网及出入口。
- 场景采用约公元 320 年的城市背景。衣着完整的静态访客为尺度参照。雕像借用了已有扫描件，未把它们认定为该位置出土的原作。地坪和穹顶的海豚、波纹、花结是原创程序纹样。遗迹简化了残墙轮廓、修补痕迹与现代设施。行走支持基本分层限高，仍可穿墙，未做游泳、人物对话和完整碰撞。

## 工程维护

[平面数据](../data/thermae.json)以米为单位。地标偏航角来自 [sites.json](../data/sites.json)，相机存储的是相对地标原点、已经转入东和北方向的位置。调整布局时同步复查地面和地下机位。[Blender 模块](../art/thermae/)按大厅、加热区、地下结构、附属设施拆分。kit.py 复用石作和雕塑，plan.py 负责地形切口与访客。两套 .blend 采用完整建筑。网页以 480 米为切换参考距离，远景省略人眼难辨的构件和地下网络。动态水面反射、薄雾和位置声场在浏览器实现。Quest 省略平面反射与薄雾，降低双眼渲染开销。

以下命令在项目根目录运行。首次或纹样变化时才需重做马赛克。单体构建更新近远两级模型，更新全城工程、地形、访客或相机则执行完整构建。网页拍摄需先启动开发服务。

```powershell
node tools/tesserae.mjs
npm run assets -- baths
npm run assets -- all
npm run baths -- --publish
$env:WIDTH='1920'
$env:OUTPUT_DIR='renders/baths'
$env:STREET_RADIUS='385'
foreach ($era in 'restored','ruins') {
  $env:SAMPLES = if ($era -eq 'restored') {'18'} else {'15'}
  & 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b "art/Roma-$era.blend" --python-exit-code 1 -P art/render.py -- Inside.baths Hot.baths Warm.baths Lockers.baths Steam.baths Oil.baths Service.baths Library.baths Furnace.baths Hypocaust.baths Close.baths Gym.baths View.baths
}
npm test
npm run build
npm run smoke
```
