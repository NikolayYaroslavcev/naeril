// Достаёт из кода игры все строки с кириллицей (без комментариев): node tools/i18n/extract.js <папка вывода>
// Пишет по файлу на исходник: { "строка": "" } – заготовка словаря; шаблоны с ${…} – отдельно, в templates.json.
const fs = require('fs'), path = require('path');
const SRC = path.join(__dirname, '../../match3'), OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const tpls = {};
for (const f of fs.readdirSync(SRC).filter((f) => /\.(js|html)$/.test(f) && f !== 'test.js')) {
  let src = fs.readFileSync(path.join(SRC, f), 'utf8');
  if (f.endsWith('.html')) src = src.replace(/<style>[\s\S]*?<\/style>/g, (m) => ' '.repeat(m.length));
  const plain = new Set(), tpl = new Set();
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (c === '/' && src[i + 1] === '/') { i = src.indexOf('\n', i); if (i < 0) break; continue; }
    if (c === '/' && src[i + 1] === '*') { i = src.indexOf('*/', i) + 1; continue; }
    if (c !== "'" && c !== '"' && c !== '`') continue;
    let j = i + 1, s = '';
    while (j < src.length && src[j] !== c) {
      if (src[j] === '\\') { s += src[j + 1] === 'n' ? '\n' : src[j + 1]; j += 2; continue; }
      if (c === '`' && src[j] === '$' && src[j + 1] === '{') { // ${…} с вложенными скобками и строками
        let depth = 0; s += '${';
        for (j += 2; j < src.length; j++) { if (src[j] === '{') depth++; if (src[j] === '}' && depth-- === 0) break; s += src[j]; }
        s += '}'; j++; continue;
      }
      s += src[j]; j++;
    }
    i = j;
    if (!/[а-яё]/i.test(s)) continue;
    (c === '`' && s.includes('${') ? tpl : plain).add(s);
  }
  // Внутри HTML-шаблонов текст между тегами – тоже строки для словаря.
  const parts = new Set();
  for (const s of [...plain, ...tpl]) for (const m of s.split(/<[^>]*>|\$\{[^}]*\}/)) { const t = m.trim(); if (/[а-яё]/i.test(t)) parts.add(t); }
  if (f.endsWith('.html')) for (const m of src.replace(/<script[\s\S]*?<\/script>/g, '').split(/<[^>]*>/)) { const t = m.trim(); if (/[а-яё]/i.test(t)) parts.add(t); }
  // Строки внутри ${…} шаблонов: 'Звук выкл.', 'Трудный уровень пройден' и т. п.
  for (const s of tpl) for (const m of s.matchAll(/'([^'\n]*[а-яё][^'\n]*)'|"([^"\n]*[а-яё][^"\n]*)"/gi)) for (const t of (m[1] ?? m[2]).split(/<[^>]*>/)) if (/[а-яё]/i.test(t)) parts.add(t.trim());
  const dict = {};
  for (const t of [...plain].filter((t) => !/[<${}]/.test(t)).concat([...parts])) dict[t.trim()] = '';
  fs.writeFileSync(path.join(OUT, f.replace(/\.\w+$/, '') + '.json'), JSON.stringify(dict, null, 1));
  if (tpl.size) tpls[f] = [...tpl];
  console.log(f, Object.keys(dict).length, 'строк,', tpl.size, 'шаблонов');
}
fs.writeFileSync(path.join(OUT, 'templates.json'), JSON.stringify(tpls, null, 1));
