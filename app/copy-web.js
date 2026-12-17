// Копирует игру из match3/ в www/ для Capacitor: без тестов и проверок.
const fs = require('fs');
const path = require('path');
const src = path.join(__dirname, '..', 'match3');
const dst = path.join(__dirname, 'www');
fs.rmSync(dst, { recursive: true, force: true });
fs.cpSync(src, dst, { recursive: true, filter: (p) => !/[\\/](test\.js|check)$/.test(p) });
// Сборка для магазинов: язык телефона, без кнопки «Отчёт» (window.STORE в lang.js и index.html).
const page = path.join(dst, 'index.html');
const html = fs.readFileSync(page, 'utf8');
if (!html.includes('<script src="en.js"></script>')) throw new Error('в index.html нет en.js');
fs.writeFileSync(page, html.replace('<script src="en.js"></script>', '<script>window.STORE = true</script>\n<script src="en.js"></script>'));
console.log('www готов');
