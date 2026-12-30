// Mehrere Standbilder in einem Browser: node werkbank.mjs <Bündel> <Komposition> <Ziel-Präfix> <Bild,Bild,…> [Maßstab]
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
const [, , serveUrl, id, ziel, bilder, scale = '1'] = process.argv, chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'].find((p) => fs.existsSync(p)) ?? null;
const o = {serveUrl, id, browserExecutable: chrome, chromeMode: 'chrome-for-testing', chromiumOptions: {gl: 'angle'}, timeoutInMilliseconds: 90000}, puppeteerInstance = await openBrowser('chrome', o), composition = await selectComposition({...o, puppeteerInstance});
for (const f of bilder.split(',')) await renderStill({...o, puppeteerInstance, composition, frame: +f, output: `${ziel}${f.padStart(4, '0')}.png`, scale: +scale});
await puppeteerInstance.close({silent: true});
