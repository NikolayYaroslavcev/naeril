// Копирует игру из match3/ в www/ для Capacitor: без тестов и проверок.
const fs = require('fs');
const path = require('path');
const src = path.join(__dirname, '..', 'match3');
const dst = path.join(__dirname, 'www');
fs.rmSync(dst, { recursive: true, force: true });
fs.cpSync(src, dst, { recursive: true, filter: (p) => !/[\\/](test\.js|check)$/.test(p) });
console.log('www готов');
