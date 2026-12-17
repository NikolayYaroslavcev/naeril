// Язык игры. Игра считает и пишет по-русски (русские слова – ещё и внутренние имена фишек и целей),
// а на экран попадает перевод: наблюдатель подменяет текст и подписи по словарю (en.js – EN, tr.js – TR) до отрисовки.
// Язык: ?lang=en или ?lang=tr в адресе, на Яндекс Играх – язык площадки (yandex.js зовёт setLang), в сборках для магазинов – язык браузера, иначе русский.
let LANG = 'ru';
const I18N_MISS = new Set(); // русский текст без перевода: печатают check/lines.py en и check/english.py
const I18N_ATTRS = ['alt', 'title', 'aria-label', 'placeholder'];
const CYR = /[а-яё]/i;

// Шаблоны: части в скобках тоже переводятся (имена, места, названия уровней). [образец, английский, турецкий]
// Турецкий: падеж к подставленному имени не угадать, поэтому фразы с подстановкой – через двоеточие.
const I18N_PATTERNS = [
  [/^(\d+) из (\d+)$/, (a, b) => `${a} of ${b}`, (a, b) => `${a} / ${b}`],
  [/^Искры: (\d+)$/, (n) => `Sparks: ${n}`, (n) => `Kıvılcım: ${n}`],
  [/^День (\d+)$/, (n) => `Day ${n}`, (n) => `Gün ${n}`],
  [/^Воспоминания: (\d+), новое$/, (n) => `Memories: ${n}, new`, (n) => `Anılar: ${n}, yeni`],
  [/^Воспоминания: (\d+)$/, (n) => `Memories: ${n}`, (n) => `Anılar: ${n}`],
  [/^(.+):$/, (a) => `${a}:`, (a) => `${a}:`], // «Наэриль:» перед подсказкой
  [/^Уровень (\d+)$/, (n) => `Level ${n}`, (n) => `Seviye ${n}`],
  [/^уровень (\d+)$/, (n) => `level ${n}`, (n) => `seviye ${n}`],
  [/^(.+), уровень (\d+)$/, (a, n) => `${a}, level ${n}`, (a, n) => `${a}, seviye ${n}`],
  [/^Уровень «(.+)»$/, (a) => `Level “${a}”`, (a) => `Seviye: “${a}”`],
  [/^(.+): забрать$/, (a) => `${a}: collect`, (a) => `${a}: al`],
  [/^Войти: (.+)$/, (a) => `Enter ${a}`, (a) => `Gir: ${a}`],
  [/^Войти в (.+)$/, (a) => `Enter ${a}`, (a) => `Gir: ${a}`],
  [/^Карта: (.+)$/, (a) => `Map: ${a}`, (a) => `Harita: ${a}`],
  [/^Письмо от (.+)\. В конверте подарок: (.+), он ждёт на уровне\.$/, (a, b) => `A letter from ${a}. Inside is a gift: ${b}. It waits on the next level.`,
    (a, b) => `Bir mektup geldi. Gönderen: ${a}. Zarfta bir hediye var: ${b}. Seviyede seni bekliyor.`],
  [/^Письмо от (.+)\.$/, (a) => `A letter from ${a}.`, (a) => `Bir mektup geldi. Gönderen: ${a}.`],
  [/^письмо: (.+)$/, (a) => `letter: ${a}`, (a) => `mektup: ${a}`],
  [/^Подарок из письма ждёт на уровне: (.+)\.$/, (a) => `The gift from the letter waits on the level: ${a}.`, (a) => `Mektuptaki hediye seviyede bekliyor: ${a}.`],
  [/^Находка ждёт на уровне: (.+)\.$/, (a) => `The find waits on the level: ${a}.`, (a) => `Buluntu seviyede bekliyor: ${a}.`],
  [/^Фыр! Мох принёс (.+)\. Находка ждёт на уровне\.$/, (a) => `Fyr! Moss brought ${a}. The find waits on the level.`,
    (a) => `Fyr! Moss bir şey getirdi: ${a}. Buluntu seviyede bekliyor.`],
  [/^Ещё (\d+): Ведан записывает дальше\.$/, (n) => `${n} more: Vedan keeps writing.`, (n) => `${n} tane daha: Vedan yazmaya devam ediyor.`],
  [/^Туман над картой тает\. Впереди (.+)\. Коснитесь его\.$/, (a) => `The mist over the map is melting. Ahead lies ${a}. Tap it.`,
    (a) => `Haritadaki sis eriyor. İleride: ${a}. Dokun.`],
  [/^Серия побед: (\d+)\.$/, (n) => `Win streak: ${n}.`, (n) => `Galibiyet serisi: ${n}.`],
  [/^Серия побед: (\d+)\. На поле (.+)\. Не проиграйте её\.$/, (n, a) => `Win streak: ${n}. On the board: ${a}. Don't lose it.`,
    (n, a) => `Galibiyet serisi: ${n}. Tahtada: ${a}. Seriyi kaybetme.`],
  [/^В «Книгу ничейных» вписано имя: (.+)\.$/, (a) => `A name is written into the Book of the Unclaimed: ${a}.`,
    (a) => `Sahipsizler Kitabı'na bir isim yazıldı: ${a}.`],
  [/^(.+)\. Я запомнил его цвет\.$/, (a) => `${a}. I remembered its color.`, (a) => `${a}. Rengini aklımda tuttum.`],
  [/^Салют! Ходов осталось: (\d+)$/, (n) => `Fireworks! Moves left: ${n}`, (n) => `Havai fişek! Kalan hamle: ${n}`],
  [/^(.+) ещё не готов\. Нужен полный круг у обоих\.$/, (a) => `${a} isn't ready yet. Both need a full ring.`,
    (a) => `${a} henüz hazır değil. İkisinin de halkası dolu olmalı.`],
  [/^(силы врага|[а-яё]+) (\d+)$/i, (a, n) => `${a} ${n}`, (a, n) => `${a} ${n}`],
  [/^(.+) ✦$/, (a) => `${a} ✦`, (a) => `${a} ✦`],
  [/^([^:]+): (.+)$/, (a, b) => `${a}: ${b}`, (a, b) => `${a}: ${b}`], // «Лес: Опушка», «Перевал: Подножие» – по частям
];
// Словарь текущего языка: EN (en.js) или TR (tr.js).
let DICT = {};

function tr(text) {
  const key = text.trim();
  if (LANG === 'ru' || !CYR.test(key)) return text;
  const out = trKey(key);
  if (out === undefined) { I18N_MISS.add(key); return text; }
  return text.replace(key, out);
}
function trKey(key) {
  if (DICT[key] !== undefined) return DICT[key];
  // Письмо под пальцем (реплики ink:) показывается без кавычек «…», а в словаре – с ними.
  for (const q of [`«${key}»`, `«${key}».`]) if (DICT[q] !== undefined) return DICT[q].replace(/^[“"«]\s*|\s*[”"»]\.?$/g, '');
  for (const [re, en, tr] of I18N_PATTERNS) {
    const f = LANG === 'tr' ? tr : en;
    const m = key.match(re);
    if (m) {
      const parts = m.slice(1).map((p) => (p && CYR.test(p) ? trKey(p) : p));
      if (!parts.includes(undefined)) return f(...parts);
    }
  }
  // Абзац из нескольких предложений (итог уровня и т. п.): самыми длинными кусками, которые есть в словаре, иначе по одному.
  const bits = key.split(/(?<=[.!?…])\s+/);
  if (bits.length < 2) return undefined;
  const done = [];
  for (let i = 0; i < bits.length; ) {
    let j = bits.length;
    while (j > i + 1 && DICT[bits.slice(i, j).join(' ')] === undefined) j--;
    const t = j > i + 1 ? DICT[bits.slice(i, j).join(' ')] : trKey(bits[i]);
    if (t === undefined) return undefined;
    done.push(t); i = j;
  }
  return done.join(' ');
}

function trNode(node) {
  if (node.nodeType === 3) {
    if (CYR.test(node.data) && node.parentNode?.nodeName !== 'TEXTAREA') { const t = tr(node.data); if (t !== node.data) node.data = t; }
    return;
  }
  if (node.nodeType !== 1 || node.nodeName === 'SCRIPT' || node.nodeName === 'STYLE') return;
  for (const a of I18N_ATTRS) { const v = node.getAttribute(a); if (v && CYR.test(v)) { const t = tr(v); if (t !== v) node.setAttribute(a, t); } }
  for (const child of node.childNodes) trNode(child);
}

const i18nWatch = new MutationObserver((list) => {
  for (const m of list) {
    if (m.type === 'characterData') trNode(m.target);
    else if (m.type === 'attributes') trNode(m.target);
    else m.addedNodes.forEach(trNode);
  }
});

// Язык выбирается один раз при запуске: переведённый текст обратно на русский не возвращается.
function setLang(lang) {
  const dict = { en: typeof EN === 'undefined' ? null : EN, tr: typeof TR === 'undefined' ? null : TR }[lang];
  if (LANG !== 'ru' || !dict) return;
  LANG = lang;
  DICT = dict;
  document.documentElement.lang = lang;
  document.title = DICT['Наэриль: тысяча лет пути'] || document.title;
  trNode(document.body);
  i18nWatch.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: I18N_ATTRS });
}
// Язык Яндекса: русский для ru/be/kk/uk/uz, турецкий для tr, иначе английский (так советует Яндекс для языков без перевода).
const yaLang = (code) => (['ru', 'be', 'kk', 'uk', 'uz'].includes(code) ? 'ru' : code === 'tr' ? 'tr' : 'en');

// В сборках для магазинов (window.STORE) без ?lang – язык браузера или телефона.
const askLang = new URLSearchParams(location.search).get('lang') || (window.STORE && !window.YA ? yaLang((window.STORE_LANG ?? navigator.language ?? 'ru').slice(0, 2)) : null); // STORE_LANG – язык площадки (crazygames.js)
if (askLang) addEventListener('DOMContentLoaded', () => setLang(askLang));
