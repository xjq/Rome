# 万神殿 · 从北门廊到圆厅

[帝国复原](http://127.0.0.1:5180/?site=pantheon&era=restored&view=inside) · [现存形态](http://127.0.0.1:5180/?site=pantheon&era=ruins&view=inside) · [11 组 Cycles 同机位对照](http://127.0.0.1:5180/renders/compare.html?site=pantheon#inside)

## 看哪些部位

从 2 号机位沿中轴向前，登阶、穿过花岗岩柱列、经过敞开的双扇铜门，正对圆厅后殿。切换形态时保留视点。使用 6 号机位向上看天窗与藻井，或在 7 号机位切换时间看日光落在哪里。

| 按键 | 镜头 | 对照细节 |
| --- | --- | --- |
| 1、2 | View、Close | 古代前庭、穹顶覆层、山花和东侧换柱 |
| 3、4、5 | Inside、Portico、Doors | 圆厅轴线、柱身收分、屋架、铜门与格栅 |
| 6、7、8 | Oculus、Marble、Chapel | 藻井退台、方圆拼花、主后殿和两侧小神龛 |
| 9、0 | Arches、Cornice | 外墙饰面和砖砌卸荷拱、科林斯柱头和铭文 |
| 减号 | Altar | [主像与祭坛](http://127.0.0.1:5180/renders/compare.html?site=pantheon#altar)的侧前方近景 |

## 依据和取舍

- **门廊**。依据[柱身扫描研究](https://www.mpiwg-berlin.mpg.de/project/pantheon)和[柱位图与比例分析](https://www.topoi.org/wp-content/uploads/2014/07/Decoding-the-Pantheon-Columns.pdf#page=2)，前排八柱，后两排各对齐第一、三、六、八柱。用约 11.85 米的独石柱身和微曲轮廓近似收分。参考[正面照片](https://commons.wikimedia.org/wiki/File:Pantheon_(Roma)_-_Front_(cropped)_Inscriptions.jpg)安排阿格里帕题铭。下方两行修缮铭文为节录，字形和安装痕迹作了简化。
- **圆厅**。参考[历史平面图](https://commons.wikimedia.org/wiki/File:Dehio_1_Pantheon_Floor_plan.jpg)与[意大利文化部的建筑说明](https://direzionemuseiroma.cultura.gov.it/pantheon/cenni-storici/)，围绕入口布置六座带列柱的大龛和轴线后殿，八座小神龛布置在其间墙垛上。现存版加入主祭坛、唱诗席与后期改造的上层墙面，并用一小段古式装饰表现不同年代的并置。各礼拜堂、墓葬、壁画与宗教陈设尚未逐件复刻。
- **穹顶**。按[建筑介绍](https://smarthistory.org/the-pantheon/)与[天窗尺寸资料](https://cosavisitarearoma.it/pantheon-in-rome/building-of-pantheon.html)建立内半径 21.65 米的球面，天窗净径取 8.92 米。参考[穹顶照片](https://commons.wikimedia.org/wiki/File:Pantheon_(Rome)_-_Dome_interior.jpg)和[藻井构造讨论](https://erenow.org/ancient/the-pantheon-from-antiquity-to-the-present/5.php)，五圈各 28 格，下四圈各退四层，顶圈三层。每圈使用同一份曲面网格，逐格旋转，天窗四周保留素面。退深与偏移按外观估算。
- **彩石与地坪**。[《The Pantheon: From Antiquity to the Present》](https://api.pageplace.de/preview/DT0400.9781316121054_A24851427/preview-9781316121054_A24851427.pdf#page=39)及[圆厅全景](https://commons.wikimedia.org/wiki/File:Einblick_Panorama_Pantheon_Rom.jpg)用来确定方格与边带约 10 比 3 的模数、交替的圆方纹样和色石组合。地面 22 处排水口仅表现孔口，位置推定，没有模拟坡度和地下管道。五套自制贴图模拟紫脉白石、黄石、绿石、斑岩和花岗岩，颜色未作原址采样。
- **时代差异**。参照[Platner 与 Ashby 的建筑条目](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Pantheon.html)和[外墙照片](https://commons.wikimedia.org/wiki/File:Pantheon_-_panoramio_(29).jpg)区分屋架、覆层、换柱、筒墙外饰与露明砖拱。约公元 320 年的前庭尺度、贴面范围、带饰花环和神像配置含推测。现存版沿用共用台基和入口踏步，周边未重建现代广场。雕塑使用[项目署名页](../public/credits.html)所列的 Three D Scans 作品作为造型替身。

## 近景雕刻与后殿

对照[前廊仰拍](https://commons.wikimedia.org/wiki/File:Rome_Pantheon_porch_column_capitals.jpg)与[廊内柱列](https://commons.wikimedia.org/wiki/File:RomaPantheonInternoPronao.jpg)，在 `carving.py` 里分开制作柱头钟体、四边内凹的顶板、交错的两层莨苕叶、角卷涡和中心花饰。檐口的托石、卵箭饰与底面花饰共用另一组实例。叶片曲率、残损和装饰间距依照片估计。浏览器在远处隐藏细雕，保留柱身、钟体和顶板。回到门廊附近自动恢复。

`sanctuary.py` 独立生成现存版的主祭坛。半穹顶的蓝金色八角格、十字和星纹参考[穹顶细节照片](https://commons.wikimedia.org/wiki/File:Above_main_altar,_Pantheon,_Rome,_Italy.jpg)。烛台、十字架和木席参考[烛台近景](https://commons.wikimedia.org/wiki/File:Main_altar_of_the_Pantheon_with_its_candlesticks,_Rome.jpg)与[主祭坛正面](https://commons.wikimedia.org/wiki/File:High_altar_Pantheon_Rome.jpg)。纹样布局、木席数量和台阶尺寸作了近似处理，圣像以小型浮雕标示位置。照片仅用于观察，没有贴在模型上。

## 修改与验证

`art/rotunda/kit.py` 统一半径、地坪标高和材质。建模坐标以圆厅中心为原点，正面朝局部 +Y，地坪高出场地 1.14 米。地理旋转和机位见 `data/sites.json`。修改半径或标高后需同步检查 `src/world.js` 和 `src/rotunda.js`。浏览器用太阳阴影、近似间接光和天窗高光。离线图由 Cycles 计算光线反弹，`art/render.py` 对不同镜头单独设定曝光。

`dome.py`、`drum.py`、`orders.py`、`portico.py`、`interior.py` 分别生成穹顶、外墙、柱式、门廊与内装。单点构建只更新 GLB 和公共清单。发布前如需更新 Blender 工程，先另存手工修改，再运行 `npm run assets -- all`。

```powershell
# 仅在修改了石材算法时运行，需要 NumPy 和 Pillow
python tools/pantheon_stone.py
npm run assets -- pantheon
npm test
# 在另一个终端保持 npm run dev 运行
npm run pantheon -- --publish
```

单元测试直接加载两份 GLB，检查柱列位置、藻井实例、入口和天窗的射线通路。浏览器脚本输出实时截图和缩略图。以下命令从完整工程重渲对照图，按需改动 Blender 路径。距离裁剪仅在此次渲染中生效。

```powershell
$env:WIDTH='1920'
$env:SAMPLES='48'
$env:STREET_RADIUS='675'
$env:OUTPUT_DIR='renders/pantheon'
$views='Inside','Marble','Oculus','Close','Chapel','Portico','Doors','Cornice','Arches','View','Altar' | ForEach-Object { "$_.pantheon" }
foreach ($era in 'restored','ruins') {
    & 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' -b "art/Roma-$era.blend" --python-exit-code 1 -P art/render.py -- @views
    if ($LASTEXITCODE -ne 0) { throw "Blender $era 渲染失败" }
}
npm run build
npm run smoke
```
