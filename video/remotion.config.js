import {existsSync} from 'node:fs';
import {Config} from '@remotion/cli/config';
Config.setChromiumOpenGlRenderer('angle');
// Lange Windows-Pfade: vorhandenes Chrome statt eigener Kopie in node_modules benutzen
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
if (existsSync(chrome)) { Config.setBrowserExecutable(chrome); Config.setChromeMode('chrome-for-testing'); }
Config.setDelayRenderTimeoutInMilliseconds(90000);
