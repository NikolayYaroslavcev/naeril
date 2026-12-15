// Правила и сюжет. Без DOM: этот же файл проверяет test.js.
const COLS = 5;
const SIZE = 30;
const MAX_LEVEL = 5;

const CHAINS = {
  Д: { source: 'поленница', items: ['щепка', 'ветка', 'доска', 'балка', 'резная балка'] },
  Т: { source: 'корзина', items: ['нить', 'клубок', 'лоскут', 'полотно', 'вышитое полотно'] },
  С: { source: 'очаг', items: ['искра', 'уголёк', 'свеча', 'лампа', 'звёздная лампа'] },
};
const SOURCES = { 26: 'Д', 27: 'Т', 28: 'С' };
const FOG = [0, 1, 2, 3, 4, 6, 7, 8];
const PLACES = ['Мост', 'Таверна', 'Площадь'];

const say = (place, ...lines) => ({ type: 'say', place, lines: () => lines });
const sayIf = (place, lines) => ({ type: 'say', place, lines });
const task = (place, ...need) => ({ type: 'task', place, need });
const pick = (place, question, a, b) => ({ type: 'pick', place, question, options: [a, b] });

const STEPS = [
  say(0,
    ['Нора', 'Тихий Брод. Вот и пришли, Пряник.'],
    ['Пряник', 'Га.'],
    ['Старик Ян', 'Дальше дороги нет. Мост упал, а кто его строил, никто уже не помнит.'],
    ['Нора', 'Мой фонарь возвращает забытое. Но сначала надо починить то, что осталось.']),
  task(0, 'Д3'),
  say(0, ['Старик Ян', 'Доска легла как родная. Будто руки сами знают, куда её класть.']),
  task(0, 'Д4'),
  task(0, 'Т3'),
  say(0, ['Нора', 'Лоскут на перила. Кто-то повязывал такие, чтобы не скользили ладони.']),
  task(0, 'Д4', 'Т3'),
  say(0,
    ['Старик Ян', 'Стоит! Погодите… Йорен. Его звали Йорен. Он пел, когда работал.'],
    ['Нора', 'Фонарь удержит только одно. Имя или песню.']),
  pick(0, 'Что сохранить о строителе моста?',
    { title: 'Его имя', text: 'На перилах появится надпись. Песню забудут.' },
    { title: 'Его песню', text: 'Её будут напевать у воды. Имя забудут.' }),
  sayIf(0, (p) => [
    p[0] === 0
      ? ['Старик Ян', '«Йорен». Теперь каждый прочтёт. А что же он пел?..']
      : ['Старик Ян', 'М-м-м… Хорошая песня. Жаль, не помню, чья.'],
    ['Нора', 'Идём, Сухарик.'],
    ['Пряник', 'Га?'],
    ['Нора', 'Что ты так смотришь? Тебя же всегда так звали.']]),

  say(1,
    ['Марта', 'Таверна моей бабушки. Я помню запах хлеба, а лиц не помню.'],
    ['Нора', 'Очаг ещё тёплый. Он даст нам свет.']),
  task(1, 'Т4'),
  task(1, 'Д4', 'С3'),
  say(1, ['Марта', 'За этим столом сидели все. Двенадцать тарелок. Зачем мне помнить число?']),
  task(1, 'С4'),
  task(1, 'Т5'),
  say(1, ['Марта', 'Эту скатерть стелили один раз. В последний вечер.']),
  task(1, 'Д5', 'С4'),
  say(1,
    ['Марта', 'Они ужинали здесь перед уходом. Сначала кричали. Потом подняли кружки.'],
    ['Нора', 'Останется что-то одно.']),
  pick(1, 'Каким запомнят последний ужин?',
    { title: 'Ссору', text: 'Один стул останется стоять отдельно.' },
    { title: 'Тост', text: 'Все стулья снова сдвинут вместе.' }),
  sayIf(1, (p) => [
    p[1] === 0
      ? ['Марта', 'Значит, уходить хотели не все. Пусть стул стоит. Это честно.']
      : ['Марта', '«За тех, кто вернётся». Вот что они сказали.'],
    ['Нора', 'Мне пора домой. Это… вниз по реке? Или через холм?'],
    ['Пряник', 'Га.'],
    ['Нора', 'Неважно. Сначала закончим здесь.']]),

  say(2,
    ['Лина', 'Тут играть нельзя. Взрослые говорят, на площади грустно. А почему, не знают.'],
    ['Нора', 'Давай узнаем.']),
  task(2, 'С5'),
  say(2, ['Лина', 'Ой. Тут на камнях следы от повозок. Много-много.']),
  task(2, 'Т5', 'Д4'),
  task(2, 'Д5', 'С4'),
  say(2,
    ['Старик Ян', 'Была голодная зима. Половина ушла за помощью. Обещали вернуться к весне.'],
    ['Марта', 'И не вернулись. А нас попросили забыть. Чтобы не ждали.'],
    ['Нора', 'Кто попросил?'],
    ['Старик Ян', 'Человек с фонарём.']),
  task(2, 'Д5', 'Т5', 'С5'),
  say(2, ['Нора', 'Последнее. Выбирайте осторожно.']),
  pick(2, 'Что останется на площади?',
    { title: 'Правда', text: 'Памятный камень. Ждать больше не будут.' },
    { title: 'Надежда', text: 'Горящий фонарь. Его будут видеть с дороги.' }),
  sayIf(2, (p) => [
    p[2] === 0
      ? ['Лина', 'Теперь тут не грустно. Теперь тут тихо.']
      : ['Лина', 'Я буду следить, чтобы он не погас!'],
    ['Старик Ян', 'Спасибо вам. А вы ведь к нам зачем-то шли?'],
    ['Нора', 'Я… не помню.'],
    ['', 'Нора открывает сумку. На дне лежит письмо. Почерк её собственный.']]),
  { type: 'final', place: 2 },
];

function newState() {
  const cells = Array(SIZE).fill(null);
  return { v: 1, step: 0, line: 0, picks: [], cells, fog: [...FOG], taps: 0, merges: 0, active: 0, last: 0, log: [] };
}

const step = (s) => STEPS[s.step];
const isOpen = (s, i) => SOURCES[i] !== 'С' || step(s).place >= 1;
const isFree = (s, i) => !s.cells[i] && !SOURCES[i] && !s.fog.includes(i);
const level = (item) => Number(item[1]);

function distance(a, b) {
  const dx = (a % COLS) - (b % COLS);
  const dy = Math.floor(a / COLS) - Math.floor(b / COLS);
  return dx * dx + dy * dy;
}

// Возвращает номер клетки с новым предметом, 'locked' или 'full'.
function tapSource(s, i) {
  if (!isOpen(s, i)) return 'locked';
  const free = [...Array(SIZE).keys()].filter((c) => isFree(s, c));
  if (!free.length) return 'full';
  const to = free.reduce((best, c) => (distance(c, i) < distance(best, i) ? c : best));
  s.cells[to] = SOURCES[i] + 1;
  s.taps++;
  return to;
}

// Возвращает 'merge', 'move' или null, если предмет вернулся на место.
function drop(s, from, to) {
  const item = s.cells[from];
  if (!item || from === to) return null;
  if (isFree(s, to)) {
    s.cells[to] = item;
    s.cells[from] = null;
    return 'move';
  }
  if (s.cells[to] !== item || level(item) === MAX_LEVEL) return null;
  s.cells[to] = item[0] + (level(item) + 1);
  s.cells[from] = null;
  s.fog = s.fog.filter((f) => distance(f, to) !== 1);
  s.merges++;
  return 'merge';
}

function release(s, from) {
  s.cells[from] = null;
}

const canDeliver = (s) => step(s).type === 'task' && step(s).need.every((n) => s.cells.includes(n));

function deliver(s) {
  if (!canDeliver(s)) return false;
  for (const n of step(s).need) s.cells[s.cells.indexOf(n)] = null;
  advance(s);
  return true;
}

function advance(s) {
  s.step++;
  s.line = 0;
}

function choose(s, option) {
  s.picks[step(s).place] = option;
  advance(s);
}

// Сколько заданий текущего места уже выполнено и сколько их всего.
function progress(s) {
  const place = step(s).place;
  const inPlace = (x) => x.type === 'task' && x.place === place;
  return { done: STEPS.slice(0, s.step).filter(inPlace).length, total: STEPS.filter(inPlace).length };
}

if (typeof module !== 'undefined') {
  module.exports = { SIZE, SOURCES, STEPS, newState, step, isFree, tapSource, drop, release, canDeliver, deliver, advance, choose, progress };
}
