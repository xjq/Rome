import './style.css'
import * as T from 'three'
import {createIcons, VolumeX, Volume2, Store, Landmark, Columns3, Sun, Camera, CircleHelp, Maximize, Minimize, Mouse, Info, Map, ChevronLeft, ChevronRight, ChevronUp, ChevronDown, X, Check, Aperture, Download, EyeOff, Sunset, Sunrise, RotateCcw} from 'lucide'
import {json,World} from './world'
import {Navigation} from './navigation'
import {apertures,apertureLabel} from './lens'
import {XRVisit} from './xr'
import plan from '../data/city.json'
import streets from '../data/streets.json'
import {BathAudio} from './bathAudio'

const audio=new BathAudio()
function audioButton(){
  const b=$('#ambience')
  b.hidden=current().id!=='baths'||world.state==='ruins'
  if(b.hidden)audio.stop()
  b.setAttribute('aria-pressed',String(audio.enabled))
  b.innerHTML=icon(audio.enabled?'volume-2':'volume-x')
  icons()
}

const $=s=>document.querySelector(s)
const $$=s=>[...document.querySelectorAll(s)]
const icons=()=>createIcons({icons:{VolumeX,Volume2,Store,Landmark,Columns3,Sun,Camera,CircleHelp,Maximize,Minimize,Mouse,Info,Map,ChevronLeft,ChevronRight,ChevronUp,ChevronDown,X,Check,Aperture,Download,EyeOff,Sunset,Sunrise,RotateCcw}})
const icon=name=>'<i data-lucide="'+name+'"></i>'
let world,nav,xr,sites,index=0,view='view',dirty=true,loading=true,request=0
const redraw=()=>{dirty=true}
const walking=()=>index==='streets'
const current=()=>walking()?streets:sites[index]
const streetShots=Object.keys(streets.shots)
const refreshDistance=pos=>pos.y-world.floor(pos.x,pos.z)<14?34:126
let returnSite=0
const close=()=>{$('#panel').hidden=true;$('#panel').dataset.id=''}
function panel(id,title,content) {
  if($('#panel').dataset.id===id){close();return false}
  $('#panel').dataset.id=id
  $('#panel h2').textContent=title
  $('#body').innerHTML=content
  $('#panel').hidden=false
  icons()
  return true
}
function updateHUD(){
  const site=current()
  audioButton()
  const street=walking()
  $('h1').textContent=street?site.shots[view].name:site.name
  $('time').textContent=street&&world.state==='ruins'?'遗迹示意 · 推定街区':site.date
  $('#latin').textContent=site.latin
  $('#streets span').textContent=street?'地标':'街巷'
  $('#streets').title=street?'返回地标':'街巷漫游'
  $('#streets').setAttribute('aria-pressed',street)
  if($('#rail').dataset.street!==String(street))drawRail(street)
  for(const b of $$('[data-era]'))b.setAttribute('aria-pressed',b.dataset.era===world.state)
  for(const [i,b] of $$('#rail button').entries()){
    b.setAttribute('aria-current',street?streetShots[i]===view:index===i)
    const id=street?'street-'+streetShots[i]:sites[i].id
    b.style.backgroundImage='url(/preview/'+id+'-'+world.state+'.webp)'
  }
  $('#rail button[aria-current=true]').scrollIntoView({behavior:'smooth',block:'nearest',inline:'nearest'})
  const url=new URL(location.href)
  url.searchParams.set('site',site.id)
  url.searchParams.set('era',world.state)
  url.searchParams.set('view',view)
  history.replaceState(null,'',url)
}
async function go(i,era=world.state,angle='view',keepPose=false) {
  const token=++request
  loading=true
  close()
  const next=i==='streets'?i:(i+sites.length)%sites.length
  const site=next==='streets'?streets:sites[next]
  if(site===streets&&!streetShots.includes(angle))angle=streetShots[0]
  // Resolve the actual camera before fetching the surrounding blocks. A close-up can
  // be across a tile boundary from the landmark origin, even at the same site.
  const shot=keepPose?null:nav.compose(site,angle)
  const target=shot?.position??world.eye()
  $('#busy').classList.add('switching')
  const delay=setTimeout(()=>{$('#busy').hidden=false},190)
  try {
    if(world.pending||era!==world.state||target.distanceTo(world.center)>Math.min(site===streets?32:85,refreshDistance(target))){
      if(!await world.refresh(target,era))return
    }
    if(token!==request)return
    if(next==='streets'&&!walking())returnSite=index
    index=next
    view=angle
    world.lens.groupFocus=site.id==='baths'&&view==='service'&&era==='restored'
    if(!keepPose)nav.frame(shot)
    else world.shadows(world.eye())
    updateHUD()
    world.render()
    document.documentElement.dataset.ready=site.id+'-'+era
    document.documentElement.dataset.shot=view
    redraw()
  } catch(e) {fail(e);return}
  finally {
    clearTimeout(delay)
    if(token===request){loading=false;$('#busy').hidden=true}
  }
}
function frame(when) {
  const dt=Math.min(.08,(when-frame.last)*.001||0)
  frame.last=when
  if(!loading){
    if(world.presenting)xr.update(dt)
    else nav.update(dt)
    const ripple=world.bathing.animated&&when-(frame.ripple||0)>52
    if(ripple)frame.ripple=when
    if(dirty||world.presenting||ripple){
      const pos=world.eye()
      if(audio.enabled)audio.update(...world.bathing.axes.local(pos.x,pos.z,pos.y),world.state==='restored')
      if(pos.distanceTo(world.center)>refreshDistance(pos)&&!world.pending){
        world.refresh(pos.clone()).then(redraw).catch(fail)
      }
      if(pos.distanceTo(world.sun.target.position)>(nav.grounded?56:170))world.shadows(pos)
      $('#dial').style.transform='rotate('+world.camera.rotation.y+'rad)'
      world.render()
      dirty=false
    }
  }
}
function showMap() {
  const route=pts=>pts.map(p=>p[0]+','+-p[1]).join(' ')
  const layout='<div class="map"><svg viewBox="-2600 -2730 4700 5100"><polygon points="'+route(plan.walls)+'"/><polyline class="river" points="'+route(plan.river)+'"/>'+plan.roads.map(r=>'<polyline points="'+route(r)+'"/>').join('')+
    sites.slice(0,-2).map(({origin:[x,y],name},i)=>'<circle data-jump="'+i+'" class="'+(i===index?'active':'')+'" cx="'+x+'" cy="'+-y+'" r="65"><title>'+name+'</title></circle>').join('')+'</svg><small>北 ↑</small></div>'
  if(!panel('atlas','城市地图',layout+'<div class="maplist">'+sites.map((s,i)=>'<button data-jump="'+i+'" class="'+(i===index?'selected':'')+'">'+(i+1).toString().padStart(2,'0')+'　'+s.name+'</button>').join('')+'</div><p>郊外两处遗址可从列表直达。地图为古城示意，地标位置参考 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 贡献者</a>。</p>'))return
  $$('[data-jump]').forEach(b=>b.onclick=()=>go(+b.dataset.jump))
}
function hideHUD(on) {
  $('#hud').hidden=on
  $('#reveal').hidden=!on
  close()
}
function shoot(longEdge=0) {
  const a=document.createElement('a')
  a.download='Roma-'+current().id+'-'+world.state+'-'+Date.now()+'.png'
  a.href=world.photograph(longEdge)
  a.click()
}
const shotCodes=['Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Digit7','Digit8','Digit9','Digit0','Minus','Equal','BracketLeft']
function angles(){
  if(walking())return Object.fromEntries(streetShots.map(k=>[k,streets.shots[k].name]))
  const choices={view:'全景机位',close:'近景机位',inside:'特色机位'}
  if(current().id==='colosseum')Object.assign(choices,{close:'外墙与券石',inside:'竞技场内景'})
  if(current().id==='pantheon')Object.assign(choices,{view:'穹顶与前庭',close:'正立面与山花',inside:'圆厅全景'})
  if(current().id==='baths')Object.assign(choices,{view:'浴场全景',close:'露天泳池',inside:'冷浴大厅'})
  if(current().id==='forum')Object.assign(choices,{view:'广场鸟瞰',close:'广场西望',inside:'广场东望'})
  for(const [k,v] of Object.entries(current().shots??{}))choices[k]=v.name
  if(current().id==='colosseum'&&world?.state==='ruins')Object.assign(choices,{sculpture:'二层空拱',winch:'地下侧廊'})
  return choices
}
function cameraPanel(){
  const choices=angles()
  const slot='roma.camera.v1.'+current().id
  const saved=JSON.parse(localStorage.getItem(slot)||'null')
  const buttons=Object.entries(choices).map(([key,label],i)=>'<button aria-pressed="'+(key===view)+'" data-view="'+key+'"><kbd>'+('1234567890−=['[i]??'')+'</kbd>'+label+'</button>').join('')
  const f=world.lens.aperture
  const focus=view==='service'&&world.state==='restored'?'多人对焦':'中央对焦'
  const lens=walking()||current().id==='baths'?'<label for="aperture">景深 · '+focus+' <output id="fstop">'+apertureLabel(f)+'</output>'+
    '<input id="aperture" type="range" min="0" max="'+(apertures.length-1)+'" value="'+apertures.indexOf(f)+'" aria-valuetext="'+apertureLabel(f)+'"></label>':''
  const compare=walking()
    ? '<a class="compare" target="_blank" rel="noopener" href="/renders/streets/compare.html#'+(current().shots[view]?.ground?'east':'roofs')+'">同机位对照街区改造前后 ↗</a>'+
      '<a class="compare" target="_blank" rel="noopener" href="/renders/streets/compare.html#detail-'+(view==='vendor'||view==='market'?'vendor':current().shots[view]?.ground?'windows':'tiles')+'">对照街面精修前后 ↗</a>'+
      '<a class="compare" target="_blank" rel="noopener" href="/renders/streets/compare.html#cycles-'+view+'">复原与遗迹高清对照 ↗</a>'
    : current().id==='baths'?'<a class="compare" target="_blank" rel="noopener" href="/renders/compare.html?site=baths#'+view+'">浴场复原与遗迹高清对照 ↗</a>'
    : current().id==='forum'?'<a class="compare" target="_blank" rel="noopener" href="/renders/compare.html?site=forum#'+view+'">广场复原与遗迹高清对照 ↗</a>'
    : current().id==='pantheon'?'<a class="compare" target="_blank" rel="noopener" href="/renders/compare.html?site=pantheon#'+view+'">复原与现存高清对照 ↗</a>'
    : current().id==='colosseum'?'<a class="compare" target="_blank" rel="noopener" href="/renders/compare.html#'+view+'">对照两版高清渲染图 ↗</a>':''
  if(!panel('camera','机位与拍摄','<div class="shots">'+buttons+'</div>'+compare+
    '<label for="fov">视角 <output id="degrees">'+Math.round(world.camera.fov)+'°</output><input id="fov" type="range" min="20" max="90" value="'+world.camera.fov+'"></label>'+lens+
    '<button id="remember">'+icon('aperture')+(saved?'更新本地机位':'记住当前机位')+'</button>'+
    '<button id="recall" '+(saved?'':'hidden')+'>'+icon('rotate-ccw')+'回到本地机位</button>'+
    '<button id="clean">'+icon('eye-off')+'隐藏界面</button><button id="save">'+icon('download')+'保存照片</button><button id="large">'+icon('download')+'高清照片 · 长边 3840 px</button>'))return
  $$('[data-view]').forEach(b=>b.onclick=()=>go(index,world.state,b.dataset.view))
  $('#remember').onclick=()=>{
    const {fov}=world.camera
    const position=world.presenting?world.eye():world.camera.position
    const quaternion=world.presenting?world.camera.getWorldQuaternion(new T.Quaternion()):world.camera.quaternion
    localStorage.setItem(slot,JSON.stringify({pos:position.toArray(),rotation:quaternion.toArray(),fov,light:world.light,grounded:nav.grounded,aperture:world.lens.aperture}))
    close()
    cameraPanel()
    $('#remember').textContent='✓ 已保存到此浏览器'
  }
  $('#recall').onclick=()=>{
    const c=world.camera
    nav.grounded=(walking()||['baths','forum'].includes(current().id))&&!!saved.grounded
    if(world.presenting){
      const pos=new T.Vector3().fromArray(saved.pos)
      world.placeRig(pos,pos.clone().add(new T.Vector3(0,0,-1).applyQuaternion(new T.Quaternion().fromArray(saved.rotation))))
    } else {
      c.position.fromArray(saved.pos)
      c.quaternion.fromArray(saved.rotation)
      c.fov=saved.fov
      c.updateProjectionMatrix()
      world.shadows(c.position)
    }
    world.lens.aperture=saved.aperture
    world.setLight(saved.light)
    close()
    redraw()
  }
  $('#clean').onclick=()=>hideHUD(true)
  $('#save').onclick=()=>shoot()
  $('#large').onclick=()=>shoot(3840)
  if($('#aperture'))$('#aperture').oninput=e=>{
    world.lens.aperture=apertures[Number(e.target.value)]
    const label=apertureLabel(world.lens.aperture)
    $('#fstop').textContent=label
    e.target.setAttribute('aria-valuetext',label)
    redraw()
  }
  $('#fov').oninput=e=>{
    world.camera.fov=+e.target.value
    world.camera.updateProjectionMatrix()
    $('#degrees').textContent=e.target.value+'°'
    redraw()
  }
}
function drawRail(street) {
  const rail=$('#rail')
  rail.dataset.street=street
  rail.replaceChildren()
  const items=street?Object.values(streets.shots):sites
  items.forEach((s,i)=>{
    const b=document.createElement('button')
    b.innerHTML='<span>'+s.name+'</span>'
    b.title=s.name
    b.onclick=()=>street?go('streets',world.state,streetShots[i]):go(i)
    rail.append(b)
  })
}
function advance(step){
  if(!walking())return go(index+step)
  const n=streetShots.length
  return go('streets',world.state,streetShots[(streetShots.indexOf(view)+step+n)%n])
}
function setup() {
  const rail=$('#rail')
  rail.onwheel=e=>{rail.scrollLeft+=e.deltaY}
  $('#prev').onclick=()=>advance(-1)
  $('#next').onclick=()=>advance(1)
  $('#streets').onclick=()=>walking()?go(returnSite):go('streets')
  $('#atlas').onclick=showMap
  $('#reset').onclick=()=>go(index,world.state,walking()?view:'view')
  $('#close').onclick=close
  $('[data-era=restored]').onclick=()=>go(index,'restored',view,true)
  $('[data-era=ruins]').onclick=()=>go(index,'ruins',view,true)
  $('#about').onclick=()=>{
    const s=current()
    if(walking())return panel('about',s.name,'<em>'+s.latin+'</em><p>'+s.note+'</p><p>街面机位会跟随地势起伏，按 Q 或 E 切换到自由飞行。点指南针回到当前机位。</p>')
    panel('about',s.name,'<em>'+s.latin+'</em><p>'+s.note+'</p><p class="coord">'+s.lat.toFixed(5)+'° N　'+s.lon.toFixed(5)+'° E</p><p>约公元 320 年的推定复原。遗迹和街区均为简化模型，未按实景扫描。</p>')
  }
  $('#help').onclick=()=>panel('help','漫游指南',[
    ['鼠标左键拖动','环视'],['右键拖动','平移'],['滚轮 / 双指缩放','前进与后退'],['W A S D','自由移动'],['Q / E','下降与上升'],['Shift','加速'],['空格 + WASD','精细移动'],
    ...(walking()?[['1–4','沿街步行'],['5 / 6','屋顶与鸟瞰'],['7 / 8 / 9','果摊、木窗与陶瓦']]:current().id==='pantheon'?
      [['1 / 2 / 3','前庭、正面与圆厅'],['4 / 5 / 6','列柱、青铜门与天窗'],['7 / 8 / 9 / 0','地坪、后殿、鼓座与柱头'],['−','主像与祭坛特写']]:
      current().id==='baths'?[['1 / 2 / 3','全景、泳池与冷浴大厅'],['4 / 5 / 6','更衣室、练身场与温浴室'],
        ['7 / 8','热浴穹厅与发汗室'],['9 / 0','地下炉廊与架空地暖层'],['− / =','藏卷室与刮身器']]:
      current().id==='forum'?[['1 / 2 / 3','鸟瞰、西望与东望'],['4 / 5 / 6 / 7','演讲台、圣道、拱廊与元老院'],
        ['8 / 9 / 0 / −','双子神庙、庭院、维斯塔与圣道东段']]:
      [['1 / 2 / 3','切换机位'],['4–9 / 0 / −','斗兽场特写']]),
    ...(current().id==='baths'?[['M','复原版浴场环境声']]:[]),
    ['R','回到默认机位'],['H','隐藏或显示界面'],['P','保存无界面照片'],
    ['左摇杆','VR 行走'],['右摇杆左右','VR 瞬间转向'],['右扳机','VR 传送'],['右手柄 A / B','下一处 / 上一处'],['左手柄 X / Y','切换形态 / 街巷']
  ].map(([k,v])=>'<div class="key"><span>'+k+'</span>'+v+'</div>').join('')+'<p>触屏可用左侧摇杆移动、右侧按钮升降。自由飞行允许穿过墙体。Quest 2 请用本机 HTTPS 地址打开，再点“进入 VR”。</p><p>地标与轮廓来自 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap 贡献者</a>，地形来自 Mapzen，材质来自 Poly Haven 和 ambientCG。<a href="/credits.html" target="_blank" rel="noopener">数据和复原说明</a></p>')
  $('#sun').onclick=()=>{
    const names=['午后暖阳','晴朗正午','落日余晖']
    if(panel('sun','光照与时间',names.map((n,i)=>'<button data-light="'+i+'">'+icon(['sunrise','sun','sunset'][i])+n+(i===world.light?icon('check'):'')+'</button>').join('')))
      $$('[data-light]').forEach(b=>b.onclick=()=>{world.setLight(+b.dataset.light);redraw();close()})
  }
  $('#camera').onclick=cameraPanel
  $('#ambience').onclick=async()=>{
    await audio.toggle()
    audioButton()
    redraw()
  }
  $('#reveal').onclick=()=>hideHUD(false)
  $('#full').onclick=async()=>{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }
  document.onfullscreenchange=()=>{$('#full').innerHTML=icon(document.fullscreenElement?'minimize':'maximize');icons()}
  $('#world').addEventListener('pointerdown',close)
  window.addEventListener('keydown',e=>{
    if(e.repeat||loading||e.altKey||e.metaKey||e.ctrlKey||e.target.matches('input'))return
    const angle=e.code==='KeyR'?(walking()?view:'view'):Object.keys(angles())[shotCodes.indexOf(e.code)]
    if(angle)go(index,world.state,angle)
    if(e.code==='KeyP')shoot()
    if(e.code==='KeyM'&&!$('#ambience').hidden)$('#ambience').click()
    if(e.code==='KeyH')hideHUD(!$('#hud').hidden)
    if(e.code==='Escape')hideHUD(false)
  })
  window.addEventListener('resize',()=>{world.resize();redraw()})
  icons()
}
function fail(e) {
  console.error(e)
  document.documentElement.dataset.error=String(e)
  $('#busy').hidden=true
  panel('error','场景载入失败','<p>请检查 WebGL 2 硬件加速和本地资源。</p><button id="retry">'+icon('rotate-ccw')+'重新加载</button>')
  $('#retry').onclick=()=>location.reload()
}
async function boot() {
  sites=await json('/sites.json')
  const params=new URLSearchParams(location.search)
  index=params.get('site')==='streets'?'streets':Math.max(0,sites.findIndex(s=>s.id===params.get('site')))
  const era=params.get('era')==='ruins'?'ruins':'restored'
  const angle=Object.hasOwn(angles(),params.get('view'))?params.get('view'):'view'
  world=new World($('#world'),sites)
  nav=new Navigation(world,redraw)
  xr=new XRVisit(world,nav,{
    redraw,
    next:()=>advance(1),
    prev:()=>advance(-1),
    reset:()=>go(index,world.state,walking()?view:'view'),
    era:()=>go(index,world.state==='ruins'?'restored':'ruins',view,true),
    streets:()=>walking()?go(returnSite):go('streets')
  })
  const init=world.init()
  const first=world.model((walking()?'colosseum':current().id)+'-'+era)
  await Promise.all([init,first])
  setup()
  xr.bindButton($('#vr'))
  await go(index,era,angle)
  world.renderer.setAnimationLoop(frame)
}
boot().catch(fail)
