/* Build a sideloadable Quest APK that serves the offline site on localhost. */
import {cpSync, existsSync, mkdirSync, rmSync, writeFileSync, copyFileSync, statSync} from 'node:fs'
import {dirname, join, resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {homedir} from 'node:os'

const root=resolve(fileURLToPath(new URL('..',import.meta.url)))
const android=join(root,'android')
const assets=join(android,'app','src','main','assets','www')
const site=join(root,'quest','site')
const outApk=join(root,'quest','ROMA-Quest2.apk')

function run(command, args, extra={}) {
  const result=spawnSync(command, args, {stdio:'inherit', shell:process.platform==='win32' && /\.(bat|cmd)$/i.test(command), ...extra})
  if(result.error) throw result.error
  if(result.status) throw new Error(command+' failed with '+result.status)
}

function firstExisting(paths) {
  return paths.find(path=>path && existsSync(path))
}

function javaHome() {
  const adoptium='C:/Program Files/Eclipse Adoptium'
  const installed=existsSync(adoptium)?spawnSync('powershell',['-NoProfile','-Command',`(Get-ChildItem '${adoptium}' -Directory | Select-Object -First 1).FullName`],{encoding:'utf8'}).stdout.trim():''
  return firstExisting([process.env.JAVA_HOME, installed, 'C:/Program Files/Eclipse Adoptium/jdk-17.0.21.10002-hotspot'])
}

function sdkHome() {
  return firstExisting([
    process.env.ANDROID_HOME,
    process.env.ANDROID_SDK_ROOT,
    join(homedir(),'AppData','Local','Android','Sdk')
  ])
}

function gradleBin() {
  return firstExisting([
    process.env.GRADLE,
    join(homedir(),'AppData','Local','Gradle','gradle-8.7','bin','gradle.bat')
  ])
}

function ensureSite() {
  run(process.execPath, [join(root,'tools','quest.mjs'), '--pack'], {cwd:root})
}

function writeIcons() {
  const script=`
Add-Type -AssemblyName System.Drawing
$sizes = @{ 'mipmap-mdpi'=48; 'mipmap-hdpi'=72; 'mipmap-xhdpi'=96; 'mipmap-xxhdpi'=144; 'mipmap-xxxhdpi'=192 }
foreach ($name in $sizes.Keys) {
  $size = $sizes[$name]
  $dir = Join-Path '${android.replace(/\\/g,'/')}/app/src/main/res' $name
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  $bmp = New-Object System.Drawing.Bitmap $size, $size
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = 'AntiAlias'
  $g.Clear([System.Drawing.Color]::FromArgb(255,25,28,27))
  $gold = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255,255,226,163))
  $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(255,255,226,163), [Math]::Max(2, $size/18))
  $g.DrawEllipse($pen, $size*0.12, $size*0.12, $size*0.76, $size*0.76)
  $font = New-Object System.Drawing.Font 'Georgia', ($size*0.42), ([System.Drawing.FontStyle]::Bold)
  $format = New-Object System.Drawing.StringFormat
  $format.Alignment = 'Center'
  $format.LineAlignment = 'Center'
  $g.DrawString('R', $font, $gold, (New-Object System.Drawing.RectangleF 0, ($size*0.04), $size, $size), $format)
  $bmp.Save((Join-Path $dir 'ic_launcher.png'), [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose(); $font.Dispose(); $pen.Dispose(); $gold.Dispose()
}
`
  run('powershell', ['-NoProfile','-Command', script])
}

function copySite() {
  rmSync(assets, {recursive:true, force:true})
  mkdirSync(assets, {recursive:true})
  cpSync(site, assets, {recursive:true})
}

const java=javaHome()
const sdk=sdkHome()
const gradle=gradleBin()
if(!java) throw new Error('JAVA_HOME is missing')
if(!sdk) throw new Error('Android SDK is missing')
if(!gradle) throw new Error('Gradle 8.7 is missing')

ensureSite()
writeIcons()
copySite()
writeFileSync(join(android,'local.properties'), 'sdk.dir='+sdk.replace(/\\/g,'\\\\')+'\n')

const env={
  ...process.env,
  JAVA_HOME: java,
  ANDROID_HOME: sdk,
  ANDROID_SDK_ROOT: sdk
}
run(gradle, ['--no-daemon','assembleDebug'], {cwd:android, env})

const built=join(android,'app','build','outputs','apk','debug','app-debug.apk')
if(!existsSync(built)) throw new Error('Gradle did not produce app-debug.apk')
mkdirSync(dirname(outApk), {recursive:true})
copyFileSync(built, outApk)
const mb=(statSync(outApk).size/1024/1024).toFixed(1)
writeFileSync(join(root,'quest','安装APK.txt'), `ROMA · Quest 2 APK

文件：quest/ROMA-Quest2.apk
大小：约 ${mb} MB

这是可直接装进头显的离线版本。安装后不必再开电脑上的网页服务。

安装前
1. 头显打开开发者模式
2. 用 USB 连接电脑，并在头显里允许 USB 调试
3. 电脑已能运行 adb devices，并看到设备

安装
  adb install -r quest/ROMA-Quest2.apk

也可以用 SideQuest 把这个 APK 拖进头显。

打开
1. 在头显应用库的“未知来源”里打开 ROMA
2. 应用会启动本地场景，并跳到 Quest 浏览器
3. 场景载入后点“进入 VR”

如果浏览器没有自动打开，回到 ROMA 面板，再点“在 Quest 浏览器中打开”。
WebXR 只能在 Quest 浏览器里运行，系统 WebView 不能进入 VR。
`)
console.log('Wrote', outApk, mb+' MB')
