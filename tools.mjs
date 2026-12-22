// Turns the Blender renders into the pictures the site uses: node tools.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'
const sharp = createRequire(process.env.ROOT + '/onfeet/package.json')('sharp'), o = 'blender/out/'
for (const f of ['strawberry', 'mango', 'coconut', 'berry', 'pistachio']) if (fs.existsSync(`${o}cut_${f}.png`)) await sharp(`${o}cut_${f}.png`).trim().resize({ height: 1100 }).webp({ quality: 88 }).toFile(`public/i/${f}.webp`)
for (const f of ['macro', 'ice', 'street', 'box', 'row']) if (fs.existsSync(`${o}${f}.png`)) await sharp(`${o}${f}.png`).webp({ quality: 84 }).toFile(`public/i/${f}.webp`)
