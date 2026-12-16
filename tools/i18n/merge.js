// Собирает английский словарь match3/en.js из файлов en_*.json (ключ – русская строка, значение – перевод):
// node tools/i18n/merge.js <папка с en_*.json>. Уже готовый en.js – основа, новые переводы дописываются поверх.
// Дальше en.js правится руками; что не переведено, покажет PYTHONUTF8=1 python match3/check/lines.py en.
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, '../../match3/en.js');
const dir = process.argv[2];
const EN = {};
if (fs.existsSync(OUT)) Object.assign(EN, new Function(fs.readFileSync(OUT, 'utf8') + '; return EN;')());
const files = fs.readdirSync(dir).filter((f) => /^en_.+\.json$/.test(f)).sort((a, b) => (a === 'en_extra.json') - (b === 'en_extra.json'));
const bad = [];
for (const f of files) {
  const part = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const [ru, en] of Object.entries(part)) {
    if (/[${}<>`]|=>/.test(ru)) continue; // куски кода из шаблонов, на экран такие строки не попадают
    if (!en || /[а-яё]/i.test(en)) { bad.push(`${f}: ${ru} → ${en}`); continue; }
    EN[ru] = en;
  }
}
const body = Object.entries(EN).map(([k, v]) => `  ${JSON.stringify(k)}: ${JSON.stringify(v)},`).join('\n');
fs.writeFileSync(OUT, `// Английский словарь: русский текст на экране → перевод. Подставляет lang.js; собран tools/i18n/merge.js, дальше правится руками.\n// Имена и термины – tools/i18n/glossary.md.\nconst EN = {\n${body}\n};\n`);
console.log(`en.js: ${Object.keys(EN).length} строк; пропущено: ${bad.length}`);
bad.slice(0, 30).forEach((b) => console.log('  ', b));
