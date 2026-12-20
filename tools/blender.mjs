import { spawnSync } from 'node:child_process'
import { existsSync } from 'node:fs'
const path = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
const exe = process.env.BLENDER || (existsSync(path) ? path : 'blender')
const result = spawnSync(exe, ['--background','--factory-startup','--python-exit-code','1','--python','art/build.py','--',...process.argv.slice(2)], {stdio:'inherit'})
if (result.error) throw result.error
process.exitCode = result.status ?? 1
