// Кладёт веб-сборку (python tools/web/build.py -> dist/web) в desktop/app/ и иконку рядом.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const root = path.join(__dirname, '..');
execFileSync('python', [path.join(root, 'tools', 'web', 'build.py')], { stdio: 'inherit', env: { ...process.env, PYTHONUTF8: '1' } });
const dst = path.join(__dirname, 'app');
fs.rmSync(dst, { recursive: true, force: true });
fs.cpSync(path.join(root, 'dist', 'web'), dst, { recursive: true });
fs.copyFileSync(path.join(root, 'art', 'store', 'icon_512.png'), path.join(__dirname, 'icon.png'));
console.log('desktop/app готов');
