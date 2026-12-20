# 古罗马广场

[从广场东望](http://127.0.0.1:5180/?site=forum&era=restored&view=inside) · [看圣道商铺](http://127.0.0.1:5180/?site=forum&era=restored&view=sacra) · [看遗迹](http://127.0.0.1:5180/?site=forum&era=ruins&view=rostra) · [拖动分隔线对照两版](http://127.0.0.1:5180/renders/compare.html?site=forum#inside)

## 布局与证据

场景取约公元 320 年。以古罗马广场中心为锚点，沿广场东南长轴设 U 轴，朝元老院设 V 轴，单位为米。平面参照 [OpenStreetMap 现址](https://www.openstreetmap.org/#map=18/41.89236/12.48515)的轮廓和方向，结合[罗马斗兽场考古公园的导览](https://colosseo.it/en/area/the-roman-forum/)安排建筑的相对关系。部分基址为契合街道和相邻建筑做了调整。局部地形以平整的核心广场接向抬升的圣道，标高仍有待实测。

| 区域 | 建模依据和取舍 |
| --- | --- |
| 南侧 | [Platner 与 Ashby 的尤利亚巴西利卡条目](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Basilica_Julia.html)给出约 101 × 49 米的平面。模型采用双层券廊、内部柱列、彩石地面、侧廊格顶。上层开窗、屋顶与地面拼色按类型推定。 |
| 北侧 | 依[埃米利亚巴西利卡的历史描述](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Basilica_Aemilia.html)沿街布置店铺与廊道。按现址转折设置元老院。后排廊屋用于表现向帝国广场过渡的街面，位置与形制有推测。 |
| 西端 | 档案馆和萨图尔努斯、维斯帕西安、协和神庙围合广场，塞维鲁凯旋门仍为独立地标。演讲台的船首装饰参考[考古公园路线说明](https://colosseo.it/en/itineraries/nel-mezzo-del-cammin/)。 |
| 中央 | 保留集会用地和横向通道，南侧排列七座纪念柱台。[四帝共治时期广场改造的讨论](https://read.upcolorado.com/read/political-landscapes-of-capital-cities/section/8c939528-c21c-4fcc-998b-cb7f96fc30bb)提供了纪念群配置的依据。东侧也设置五柱群是一种假说。人物、雕像身份、铭文节录和摊位布置均为示意。 |
| 东端及圣道 | 凯撒神庙、奥古斯都通道、双子神庙、朱图尔娜泉、维斯塔圆庙与庭院、安东尼努斯与法乌斯提娜神庙、罗穆卢斯神庙沿街展开。庭院西入口的小神龛和院内水池参照[维斯塔建筑群资料](https://colosseo.it/en/marvels/temple-of-vesta-and-vestal-house-atrium-vestae/)。 |

遗迹版保留双子神庙的三根立柱、萨图尔努斯神庙的八根立柱、维斯塔圆庙的局部环廊、福卡斯柱和后世教堂等。铺地破损、断柱高度、残墙位置和现代修补均有简化，周边不包含完整的当代城市。两版共享雕塑扫描件，来源见[项目署名](../public/credits.html)。人群为静态实例。建筑以外观和可见廊道为主，内殿、屋顶内部构造、现代步道和全建筑碰撞尚不完整。

## 拍摄与维护

1 对应鸟瞰，2 和 3 对应广场西望、东望。4 至 9 依次为演讲台、圣道商铺、尤利亚拱廊、元老院、双子神庙、维斯塔庭院，0 为圆庙，减号为圣道东段。相机菜单可以打开相同机位的两张 Cycles 原图。数字键返回预设，WASD 步行，Q 或 E 切为飞行。庭院从西侧台阶进入。两版预设位置与镜头匹配，少数阴影下的特写按现场亮度调整曝光。

- [平面参数](../data/forum.json)供 Blender 和浏览器共同读取。总角度用度，各神庙的 yaw 用弧度。建筑正面朝局部负 Y 轴。改动神庙位置、台基与台阶时优先更新这份文件。
- [建筑模块](../art/roman_forum/)内的 plan.py 管理地形与人群，kit.py 管理复用构件，buildings.py 生成巴西利卡和矩形神庙，precincts.py 组织周边街区，piazza.py 生成街道、广场和纪念群。建筑主体与共用柱头、廊间、雕塑分别导出，Three.js 合并同网格、同材质的实例。
- [步行高度](../src/forum.js)覆盖主要台基、圣道、拱廊、演讲台和庭院。柱间、墙体与水池尚可穿过。调整其他建筑或机位后应检查[回归测试](../tests/forum.test.mjs)和[机位清单](../data/sites.json)。
- 仅更新建筑可以执行 `npm run assets -- forum`。若还更改地形、考古边界或人群，用 `npm run assets -- all` 同步重建两个 Blender 工程与浏览器资产。开发服务运行期间，`npm run forum -- --publish` 会拍摄浏览器视图并更新缩略图。网页的高清对照使用独立的 Cycles 渲染。

在项目根目录用 PowerShell 重新生成全部对照图，随后运行测试与打包。

```powershell
$env:WIDTH='1920'
$env:SAMPLES='32'
$env:STREET_RADIUS='592'
$env:OUTPUT_DIR='renders/forum'
foreach ($era in 'restored','ruins') {
  & 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b "art/Roma-$era.blend" --python-exit-code 1 -P art/render.py -- View.forum Close.forum Inside.forum Rostra.forum Sacra.forum Julia.forum Senate.forum Castor.forum Vestals.forum Vesta.forum Via.forum
}
npm run test
npm run build
npm run smoke
```
