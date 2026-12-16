// Правила «три в ряд». Без DOM: этот же файл проверяет test.js.
const COLS = 7;
const ROWS = 8;
const SIZE = COLS * ROWS;
const COLORS = ['ягода', 'лист', 'капля', 'огонёк', 'гриб'];

// Фишка: { id, kind }, где kind – цвет из COLORS, помеха из BLOCKERS или бонус из BONUSES.
// Бонусы: 4 в ряд – ракета (стрела), угол или крест – бомба (сфера), квадрат 2×2 – светлячок (снимает соседей и летит к цели),
// 5 в ряд – кристалл (убирает все фишки одного цвета). Обмен двух бонусов – комбинация, см. combo().
// Помехи не двигаются игроком и снимаются рядом вплотную или взрывом. Голем просыпается от первого удара (голем1) и уходит от второго.
// Бродяга после каждого хода переходит на соседнюю клетку. Находка – вещь в капле, снимается одним ударом, как терновник.
// Колокол, как голем, снимается двумя ударами; пока его не успокоили (колокол1), он раз в RING ходов звенит и перемешивает свой столбец.
// Корень (глава 4) снимается одним ударом, но раз в GROW ходов один из корней прорастает на соседнюю фишку.
// Кувшинка (глава 4) от первого удара сплывает на соседнюю фишку и раскрывается (кувшинка1), второй удар её снимает.
// Враг (уровень-бой, level.enemy = { hp, every }): ряд вплотную снимает 1 силу, стрела и сфера – 2; цель «враг» – сумма сил.
// Раз в every ходов враг делает свой приём (act, по умолчанию щит – терновник на соседнюю фишку); счётчик хода – то же поле ring,
// что у колокола. Приём виден заранее (значок у счётчика), поэтому ему можно помешать: потратить бонус до кражи, сбить врага раньше.
// Терновый якорь (a на карте) снимается двумя ударами; пока на поле есть хоть один, удары по врагам не снимают сил (вожаки).
// Тело (T на карте – большой враг 2×2, левый верхний угол): три клетки-тела, удар по ним бьёт хозяина, уходят вместе с ним.
const BLOCKERS = ['терновник', 'голем', 'голем1', 'бродяга', 'находка', 'колокол', 'колокол1', 'враг', 'корень', 'кувшинка', 'кувшинка1', 'якорь', 'якорь1', 'тело'];
// Мешок (v на карте, с главы 4): чужое горе из мешков носильщиков. Не цвет и не помеха: двигается обменом, если сложится ряд,
// падает вместе с полем, взрывы его не трогают. Дошёл до нижнего ряда – лёг на землю, цель «мешок».
const ON_MAP = { v: 'мешок', x: 'терновник', g: 'голем', w: 'бродяга', d: 'находка', b: 'колокол', e: 'враг', r: 'корень', l: 'кувшинка', a: 'якорь' };
const TWO_HITS = { голем: 'голем1', колокол: 'колокол1', якорь: 'якорь1' }; // первый удар меняет вид, цель двигает второй
const RING = 4;
const GROW = 3;
const goalOf = (k) => ({ голем1: 'голем', колокол1: 'колокол', кувшинка1: 'кувшинка', якорь1: 'якорь' })[k] || k; // какую цель двигает помеха
let nextId = 1;
const piece = (kind) => (kind === 'колокол' ? { id: nextId++, kind, ring: RING } : { id: nextId++, kind });
const foe = ({ hp, every, act, answer }) => ({ id: nextId++, kind: 'враг', hp, max: hp, every, ring: every, act, answer });
// Приёмы врагов: щит – терновник рядом; два щита – два терновника рядом; кража – бонус с поля становится простой фишкой;
// пепел – два терновника в разных местах поля; дубина – перемешивает цветные фишки своего ряда;
// стрела – две фишки прибиты (pin: их нельзя двигать 2 хода); паутина – две фишки в паутине (web: не двигаются и не складываются
// в ряд, паутину снимает ряд рядом, взрыв или фонарь Дарена); вороны – как кража.
// act – строка или список по стадиям: стадия выбирается по оставшейся силе (Скарн: шипы → кража → пепел).
const ACTS = ['щит', 'два щита', 'кража', 'пепел', 'дубина', 'стрела', 'паутина', 'вороны'];
const held = (p) => !!p && !!(p.web || p.pin); // в паутине или прибита стрелой: двигать нельзя
const foeAct = (e) => { const a = [].concat(e.act || 'щит'); return a[Math.min(a.length - 1, Math.floor((1 - e.hp / (e.max || e.hp)) * a.length))]; };
const isColor = (p) => !!p && COLORS.includes(p.kind);
const BONUSES = ['ракета-', 'ракета|', 'бомба', 'светлячок', 'кристалл'];
const isSpecial = (p) => !!p && BONUSES.includes(p.kind);
const isBlocker = (p) => !!p && BLOCKERS.includes(p.kind);
const col = (i) => i % COLS;
const row = (i) => Math.floor(i / COLS);
const near = (a, b) => Math.abs(col(a) - col(b)) + Math.abs(row(a) - row(b)) === 1;
const ALL = [...Array(SIZE).keys()];

function createGame(level, rng = Math.random) {
  const map = (level.map || []).join('');
  const g = {
    cells: ALL.map((i) => (map[i] === 'e' ? foe(level.enemy) : map[i] === 'T' ? { ...foe(level.enemy), big: true }
      : [i - 1, i - COLS, i - COLS - 1].some((j) => map[j] === 'T' && body(j).includes(i)) ? piece('тело') : ON_MAP[map[i]] ? piece(ON_MAP[map[i]]) : null)),
    fog: ALL.filter((i) => map[i] === 'f'),
    memo: frames(map),
    goals: { ...level.goals },
    moves: level.moves,
    colors: COLORS.slice(0, level.colors),
    got: {},
    rng,
    generous: !!level.generous,
  };
  const empty = ALL.filter((i) => !g.cells[i]);
  do {
    for (const i of empty) g.cells[i] = piece(randomColor(g));
  } while (findGroups(g.cells).length || !findMove(g) || (level.generous && !giftMove(g)));
  return g;
}
// generous (первый уровень игры): на поле есть ход, который сразу складывает волшебство – первый ход как маленький праздник.
const giftMove = (g) => allMoves(g).find(([a, b]) => a !== b && findGroups(swapped(g.cells, a, b)).some((x) => x.longest >= 4 || x.square || x.dir === '+'));

// Рамки воспоминаний (залы замка, docs/глава5.md): связные клетки «o» на карте – одна рамка.
// Рамку освобождает ряд или бонус внутри: за один взрыв в ней снято не меньше трёх клеток. Цель «рамка».
function frames(map) {
  const left = new Set(ALL.filter((i) => map[i] === 'o'));
  const out = [];
  for (const start of left) {
    const part = [start];
    left.delete(start);
    for (let k = 0; k < part.length; k++) for (const j of around(part[k])) if (left.delete(j)) part.push(j);
    out.push(part.sort((a, b) => a - b));
  }
  return out;
}

const body = (h) => [h + 1, h + COLS, h + COLS + 1]; // клетки тела большого врага с углом h
const host = (g, i) => [i - 1, i - COLS, i - COLS - 1].find((h) => h >= 0 && g.cells[h]?.big && body(h).includes(i));

const randomColor = (g) => g.colors[Math.floor(g.rng() * g.colors.length)];

// Ряды от трёх; пересекающиеся ряды одного цвета – одна группа. Фишка в паутине в ряд не складывается.
const free = (p) => isColor(p) && !p.web;
function findGroups(cells) {
  const runs = [];
  const scan = (line, dir) => {
    let start = 0;
    for (let k = 1; k <= line.length; k++) {
      const a = cells[line[start]];
      const b = cells[line[k]];
      if (k < line.length && free(a) && free(b) && b.kind === a.kind) continue;
      if (free(a) && k - start >= 3) runs.push({ cells: line.slice(start, k), dir, longest: k - start, kind: a.kind });
      start = k;
    }
  };
  for (let r = 0; r < ROWS; r++) scan(ALL.filter((i) => row(i) === r), '-');
  for (let c = 0; c < COLS; c++) scan(ALL.filter((i) => col(i) === c), '|');
  for (const i of ALL) { // квадрат 2×2 одного цвета
    if (col(i) === COLS - 1 || row(i) === ROWS - 1) continue;
    const sq = [i, i + 1, i + COLS, i + COLS + 1];
    if (free(cells[i]) && sq.every((j) => free(cells[j]) && cells[j].kind === cells[i].kind)) runs.push({ cells: sq, dir: 's', longest: 2, kind: cells[i].kind });
  }

  const groups = [];
  for (let run of runs) {
    for (let i = groups.length - 1; i >= 0; i--) {
      const other = groups[i];
      if (other.kind !== run.kind || !other.cells.some((c) => run.cells.includes(c))) continue;
      groups.splice(i, 1);
      run = {
        cells: [...new Set([...run.cells, ...other.cells])],
        dir: run.dir === other.dir ? run.dir : run.dir === 's' ? other.dir : other.dir === 's' ? run.dir : '+',
        square: !!(run.square || other.square || run.dir === 's' || other.dir === 's'),
        longest: Math.max(run.longest, other.longest),
        kind: run.kind,
      };
    }
    groups.push(run);
  }
  return groups;
}

const square = (i, r) => ALL.filter((j) => Math.abs(col(j) - col(i)) <= r && Math.abs(row(j) - row(i)) <= r);
const lines = (i, r) => ALL.filter((j) => Math.abs(col(j) - col(i)) <= r || Math.abs(row(j) - row(i)) <= r);
const around = (i) => ALL.filter((j) => near(i, j));

// Самый частый цвет на поле: его убирает кристалл, нажатый сам по себе.
function topColor(g) {
  const n = (c) => g.cells.filter((p) => p && p.kind === c).length;
  return g.colors.reduce((a, c) => (n(c) > n(a) ? c : a), g.colors[0]);
}

// Куда летит светлячок: к помехе или туману, которые ещё нужны для цели; иначе к любой помехе; иначе к случайной фишке.
function target(g, from) {
  const far = ALL.filter((j) => j !== from && !near(j, from) && g.cells[j]);
  const pick = (list) => list[Math.floor(g.rng() * list.length)];
  const wanted = far.filter((j) => (isBlocker(g.cells[j]) && g.goals[goalOf(g.cells[j].kind)] > 0) || (g.goals['туман'] > 0 && g.fog.includes(j)) || (g.goals['рамка'] > 0 && g.memo?.some((m) => m.includes(j))));
  if (wanted.length) return pick(wanted);
  const blockers = far.filter((j) => isBlocker(g.cells[j]));
  return pick(blockers.length ? blockers : far);
}

function blast(p, i, g) {
  if (!isSpecial(p)) return [];
  if (p.kind === 'ракета-') return ALL.filter((j) => row(j) === row(i));
  if (p.kind === 'ракета|') return ALL.filter((j) => col(j) === col(i));
  if (p.kind === 'светлячок') return [...around(i), target(g, i)];
  if (p.kind === 'кристалл') { const c = topColor(g); return ALL.filter((j) => g.cells[j] && g.cells[j].kind === c); }
  return square(i, 2);
}

// Два бонуса обменяли друг с другом: срабатывают вместе, сильнее, чем по одному. Центр – клетка b.
function combo(g, a, b) {
  const p = g.cells[a];
  const q = g.cells[b];
  const one = (k) => p.kind === k || q.kind === k;
  const both = (k) => p.kind === k && q.kind === k;
  if (both('кристалл')) return ALL;
  if (one('кристалл')) { // все фишки самого частого цвета становятся вторым бонусом и срабатывают
    const other = p.kind === 'кристалл' ? q : p;
    const color = topColor(g);
    const turned = ALL.filter((j) => g.cells[j] && g.cells[j].kind === color);
    turned.forEach((j) => { g.cells[j] = piece(other.kind.startsWith('ракета') ? (g.rng() < 0.5 ? 'ракета-' : 'ракета|') : other.kind); });
    return [a, b, ...turned];
  }
  if (both('светлячок')) return [a, b, ...around(b), target(g, b), target(g, b), target(g, b)];
  if (one('светлячок')) { // светлячок уносит второй бонус к цели
    const other = p.kind === 'светлячок' ? q : p;
    const t = target(g, b);
    return [a, b, ...around(b), t, ...blast(other, t, g)];
  }
  if (both('бомба')) return square(b, 3);
  if (one('бомба')) return lines(b, 1); // ракета и бомба: три ряда и три столбца
  return lines(b, 0); // две ракеты: крест
}

function reward(group) {
  if (group.longest >= 5) return 'кристалл';
  if (group.dir === '+') return 'бомба';
  if (group.longest === 4) return group.dir === '-' ? 'ракета|' : 'ракета-';
  if (group.square) return 'светлячок';
  return null;
}

function count(g, key) {
  g.got[key] = (g.got[key] || 0) + 1;
  if (g.goals[key]) g.goals[key]--;
}

const frame = (g, type) => ({ type, cells: [...g.cells], fog: [...g.fog], memo: g.memo || [], goals: { ...g.goals }, moves: g.moves });

// Взрывает seeds и все ряды, роняет фишки и повторяет, пока есть что убирать.
function resolve(g, seeds, focus, spent = new Set()) {
  const frames = [];
  for (;;) {
    const groups = findGroups(g.cells);
    const matched = groups.flatMap((x) => x.cells);
    const hit = new Set([...seeds, ...matched]);
    if (!hit.size) return frames;
    const blasted = new Set();
    for (const i of hit) if (!spent.has(i)) blast(g.cells[i], i, g).forEach((j) => { hit.add(j); blasted.add(j); });
    for (const i of matched) ALL.filter((j) => near(i, j) && (isBlocker(g.cells[j]) || g.cells[j].web)).forEach((j) => hit.add(j));
    for (const i of [...hit]) { // удар по телу большого врага – удар по нему самому, один на всё тело
      if (g.cells[i].kind !== 'тело') continue;
      hit.delete(i);
      const h = host(g, i);
      if (h === undefined) continue;
      hit.add(h);
      if (blasted.has(i)) blasted.add(h);
    }
    const guarded = g.cells.some((p) => p && goalOf(p.kind) === 'якорь'); // якоря держат щит над врагами до начала взрыва
    const gone = new Set();

    for (const i of hit) {
      if (!g.cells[i] || g.cells[i].kind === 'мешок') continue; // тело ушло вместе с врагом; мешок взрыв пропускает
      if (g.cells[i].web) { const { web, ...rest } = g.cells[i]; g.cells[i] = rest; continue; } // паутина рвётся, фишка остаётся
      if (g.cells[i].kind === 'враг') {
        if (guarded) continue;
        const hp = Math.max(g.cells[i].hp - (blasted.has(i) ? 2 : 1), 0);
        for (let k = hp; k < g.cells[i].hp; k++) count(g, 'враг');
        if (!hp && g.cells[i].big) body(i).forEach((j) => { g.cells[j] = null; });
        g.cells[i] = hp ? { ...g.cells[i], hp } : null; // новый объект: копии поля делят фишки
        continue;
      }
      if (g.cells[i].kind === 'кувшинка') { // сплывает на соседнюю фишку, которую сейчас не снимают
        const j = ALL.find((k) => near(i, k) && !hit.has(k) && isColor(g.cells[k]));
        g.cells[j ?? i] = piece('кувшинка1');
        if (j !== undefined) g.cells[i] = null;
        continue;
      }
      const woke = TWO_HITS[g.cells[i].kind];
      if (woke) {
        g.cells[i] = piece(woke);
        continue;
      }
      const kind = g.cells[i].kind;
      count(g, goalOf(kind));
      g.cells[i] = null;
      gone.add(i);
      if (g.fog.includes(i)) {
        g.fog = g.fog.filter((f) => f !== i);
        count(g, 'туман');
      }
    }
    if (g.memo?.length) {
      const free = g.memo.filter((m) => m.filter((i) => gone.has(i)).length >= 3);
      g.memo = g.memo.filter((m) => !free.includes(m));
      free.forEach(() => count(g, 'рамка'));
    }
    for (const x of groups) {
      const kind = reward(x);
      if (!kind) continue;
      const at = focus.find((i) => x.cells.includes(i)) ?? x.cells[Math.floor(x.cells.length / 2)];
      g.cells[at] = piece(kind);
      if (kind.startsWith('ракета')) count(g, 'ракета');
    }
    frames.push(frame(g, 'clear'));
    fall(g);
    frames.push(frame(g, 'fall'));
    for (let down = landed(g); down.length; down = landed(g)) { // мешки на нижнем ряду ложатся на землю, сверху падают новые фишки
      down.forEach((i) => { count(g, 'мешок'); g.cells[i] = null; });
      frames.push(frame(g, 'clear'));
      fall(g);
      frames.push(frame(g, 'fall'));
    }
    seeds = [];
    focus = [];
    spent = new Set();
  }
}

function fall(g) {
  for (let c = 0; c < COLS; c++) {
    const column = ALL.filter((i) => col(i) === c);
    const kept = column.map((i) => g.cells[i]).filter(Boolean);
    while (kept.length < ROWS) kept.unshift(piece(randomColor(g)));
    column.forEach((i, r) => { g.cells[i] = kept[r]; });
  }
}
const landed = (g) => ALL.filter((i) => row(i) === ROWS - 1 && g.cells[i].kind === 'мешок');

function swapped(cells, a, b) {
  const copy = [...cells];
  [copy[a], copy[b]] = [copy[b], copy[a]];
  return copy;
}

function canSwap(g, a, b) {
  if (!near(a, b) || isBlocker(g.cells[a]) || isBlocker(g.cells[b]) || held(g.cells[a]) || held(g.cells[b])) return false;
  return isSpecial(g.cells[a]) || isSpecial(g.cells[b]) || findGroups(swapped(g.cells, a, b)).length > 0;
}

function allMoves(g) {
  const moves = ALL.filter((i) => isSpecial(g.cells[i])).map((i) => [i, i]);
  for (const a of ALL) {
    if (col(a) < COLS - 1 && canSwap(g, a, a + 1)) moves.push([a, a + 1]);
    if (row(a) < ROWS - 1 && canSwap(g, a, a + COLS)) moves.push([a, a + COLS]);
  }
  return moves;
}
const findMove = (g) => allMoves(g)[0];

// Лучший ход – тот, что сильнее всего приближает цели (подсказка Ведана и бот «внимательный игрок» в test.js). rng – разброс при равенстве.
// fresh – генератор цветов для копий поля; постоянное число зациклило бы падение одноцветных рядов.
function best(g, rng = () => 0, fresh = () => { let n = 48271; return () => (n = (n * 16807) % 2147483647) / 2147483647; }) {
  const left = (goals) => Object.values(goals).reduce((x, y) => x + y, 0);
  const deep = (cells) => cells.reduce((n, p, i) => n + (p?.kind === 'мешок' ? row(i) : 0), 0); // мешок ближе к земле – полшага к цели
  let top = null;
  for (const [a, b] of allMoves(g)) {
    const copy = { ...g, cells: [...g.cells], fog: [...g.fog], goals: { ...g.goals }, got: {}, rng: fresh() };
    const frames = play(copy, a, b), after = frames.find((f) => f.type === 'clear'), fell = frames.find((f) => f.type === 'fall') || after;
    const score = left(g.goals) - left(after.goals) + (deep(fell.cells) - deep(g.cells)) * 1.5 + rng() * 0.5;
    if (!top || score > top.score) top = { a, b, score };
  }
  return top && [top.a, top.b];
}

// Спутники с тропы 3 (docs/команда.md): кольцо заряжается от 12 фишек своего цвета, способность не тратит ход.
const TEAM = [{ who: 'Ведан', color: 'лист' }, { who: 'Шанти', color: 'капля' }, { who: 'Горн', color: 'ягода' }, { who: 'Дарен', color: 'огонёк' }];
const CHARGE = 12;
const mate = (who) => TEAM.find((t) => t.who === who);
// Ответ Скарна (docs/глава5.md, «Механики замка»): враг с answer запоминает, чью способность применили,
// и следующим ходом оплетает две фишки цвета этого спутника. Заряжать выгоднее всех по очереди, а не одного.
const answer = (g, who) => { if (g.cells.some((p) => p && p.answer)) (g.grudge = g.grudge || []).push(who); };
const charge = (g, who) => Math.max(0, Math.min(1, ((g.got[mate(who).color] || 0) - ((g.used || {})[who] || 0)) / CHARGE));

// Ведан – только подсказка (ход ищет best), Шанти ставит сферу или две стрелы по очереди,
// Горн снимает слой с помехи или тумана в клетке i, Дарен рассеивает три клетки тумана у низа поля (нет тумана – три терновника).
// Спутника можно перетащить на клетку i: Шанти кладёт находку туда, Дарен светит вокруг неё, а не у низа.
// Возвращает кадры или null, если способность сейчас не сработает (заряд при этом не тратится).
function useSkill(g, who, i) {
  if (charge(g, who) < 1) return null;
  const spend = () => { (g.used = g.used || {})[who] = g.got[mate(who).color] || 0; answer(g, who); };
  const settle = (frames) => { // как в play: если ходов не осталось, поле перемешивается
    if (status(g) === 'play' && !findMove(g)) { shuffle(g); frames.push(frame(g, 'shuffle')); }
    return frames;
  };
  if (who === 'Ведан') return spend(), [];
  if (who === 'Шанти') {
    spend();
    const kinds = (g.finds = (g.finds || 0) + 1) % 2 ? ['бомба'] : ['ракета-', 'ракета|'];
    if (i !== undefined && isColor(g.cells[i]) && !g.fog.includes(i)) g.cells[i] = piece(kinds.shift());
    placeNear(g, kinds); // рядом с уже стоящей находкой
    return [frame(g, 'clear')];
  }
  if (who === 'Горн') {
    if (i === undefined || !(isBlocker(g.cells[i]) || g.fog.includes(i))) return null;
    if (g.cells[i].kind === 'враг' && g.cells.some((p) => p && goalOf(p.kind) === 'якорь')) return null; // щит якорей: удар не пройдёт, заряд цел
    spend();
    return settle(resolve(g, [i], []));
  }
  const fog = [...g.fog].sort(i === undefined ? (a, b) => b - a : (a, b) => dist(a, i) - dist(b, i)).slice(0, 3);
  if (fog.length) {
    spend();
    g.fog = g.fog.filter((f) => !fog.includes(f));
    fog.forEach(() => count(g, 'туман'));
    return [frame(g, 'clear')];
  }
  const webs = ALL.filter((j) => g.cells[j].web).sort(i === undefined ? (a, b) => b - a : (a, b) => dist(a, i) - dist(b, i)).slice(0, 3);
  if (webs.length) { // фонарь сжигает паутину
    spend();
    webs.forEach((j) => { const { web, ...rest } = g.cells[j]; g.cells[j] = rest; });
    return settle([frame(g, 'clear')]);
  }
  const thorns = ALL.filter((j) => g.cells[j].kind === 'терновник').sort(i === undefined ? (a, b) => b - a : (a, b) => dist(a, i) - dist(b, i)).slice(0, 3);
  if (!thorns.length) return null;
  spend();
  return settle(resolve(g, thorns, []));
}
const dist = (a, b) => Math.abs(col(a) - col(b)) + Math.abs(row(a) - row(b));

// Общий приём двух готовых спутников (одного перетаскивают на другого). Тратит оба заряда, ход не тратит.
// Ключ – имена по алфавиту, fx – своя вспышка (лист 150, img/fx_pair_*.webp). null – приёму сейчас не на что сработать, заряды целы.
const PAIRS = {
  'Ведан+Горн': { name: 'Точный удар', fx: 'aim', who: 'Ведан', text: 'Я записал слабые места. Бей сюда, сюда и сюда.' },
  'Ведан+Дарен': { name: 'Карта и фонарь', fx: 'map', who: 'Дарен', text: 'По карте туман тут. Свечу!' },
  'Ведан+Шанти': { name: 'Запись и капля', fx: 'star', who: 'Шанти', text: 'Мы нашли звезду. Ведан говорит, она в книге была.' },
  'Горн+Дарен': { name: 'Искры из горна', fx: 'forge', who: 'Горн', text: 'Металл и огонь. Держитесь.' },
  'Горн+Шанти': { name: 'Капля с молотом', fx: 'drop', who: 'Шанти', text: 'Мы плоские! Зато искры.' },
  'Дарен+Шанти': { name: 'Светлячки', fx: 'fireflies', who: 'Дарен', text: 'Шанти, подсвети. Вот они, родные.' },
};
const pairKey = (a, b) => [a, b].sort().join('+');
function pair(g, a, b) {
  const key = pairKey(a, b);
  if (a === b || !PAIRS[key] || charge(g, a) < 1 || charge(g, b) < 1) return null;
  const blockers = () => ALL.filter((j) => isBlocker(g.cells[j]) && g.cells[j].kind !== 'враг');
  const low = (list) => list.sort((x, y) => y - x); // сначала нижние: внизу поле застревает
  let frames;
  if (key === 'Ведан+Горн' || key === 'Горн+Дарен') { // слой с помех (и тумана): 4 самых нужных или 6 нижних
    const goal = (j) => (g.goals[goalOf(g.cells[j].kind)] ? 0 : 1);
    const hit = key === 'Ведан+Горн' ? low(blockers()).sort((x, y) => goal(x) - goal(y)).slice(0, 4) : low(blockers()).slice(0, 6);
    const fog = key === 'Горн+Дарен' ? low([...g.fog]).slice(0, 6 - hit.length) : [];
    if (!hit.length && !fog.length) return null;
    g.fog = g.fog.filter((f) => !fog.includes(f));
    fog.forEach(() => count(g, 'туман'));
    frames = hit.length ? resolve(g, hit, []) : [frame(g, 'clear')];
  } else if (key === 'Ведан+Дарен') { // весь туман до восьми клеток, без тумана – терновник
    const fog = low([...g.fog]).slice(0, 8);
    const thorns = fog.length ? [] : low(ALL.filter((j) => g.cells[j].kind === 'терновник')).slice(0, 5);
    if (!fog.length && !thorns.length) return null;
    g.fog = g.fog.filter((f) => !fog.includes(f));
    fog.forEach(() => count(g, 'туман'));
    frames = thorns.length ? resolve(g, thorns, []) : [frame(g, 'clear')];
  } else {
    placeNear(g, { 'Ведан+Шанти': ['кристалл'], 'Горн+Шанти': ['бомба', 'ракета-', 'ракета|'], 'Дарен+Шанти': ['светлячок', 'светлячок'] }[key]);
    frames = [frame(g, 'clear')];
  }
  for (const who of [a, b]) { (g.used = g.used || {})[who] = g.got[mate(who).color] || 0; answer(g, who); }
  if (status(g) === 'play' && !findMove(g)) { shuffle(g); frames.push(frame(g, 'shuffle')); }
  return frames;
}

// Ход: обмен соседних клеток или нажатие на ракету/бомбу (a === b).
// Возвращает кадры для анимации или null, если ход невозможен.
function play(g, a, b) {
  if (status(g) !== 'play') return null;
  if (a === b ? !isSpecial(g.cells[a]) : !canSwap(g, a, b)) return null;
  g.moves--;
  g.cells = swapped(g.cells, a, b);
  const frames = [frame(g, 'swap')];
  const [p, q] = [g.cells[a], g.cells[b]];
  if (a !== b && isSpecial(p) && isSpecial(q)) {
    frames.push({ ...frame(g, 'combo'), at: b, kinds: [p.kind, q.kind] });
    frames.push(...resolve(g, combo(g, a, b), [b, a], new Set([a, b])));
  } else if (a !== b && (p.kind === 'кристалл' || q.kind === 'кристалл')) { // кристалл убирает цвет фишки, с которой его обменяли
    const [star, other] = p.kind === 'кристалл' ? [a, b] : [b, a];
    const color = g.cells[other].kind;
    frames.push(...resolve(g, [star, ...ALL.filter((j) => g.cells[j].kind === color)], [b, a], new Set([star])));
  } else frames.push(...resolve(g, [...new Set([a, b])].filter((i) => isSpecial(g.cells[i])), [b, a]));
  g.cells = g.cells.map((p) => (!p?.pin ? p : p.pin > 1 ? { ...p, pin: p.pin - 1 } : (({ pin, ...rest }) => rest)(p))); // стрела держит 2 хода
  if (status(g) === 'play' && wander(g)) frames.push(frame(g, 'wander'));
  const grew = status(g) === 'play' ? grow(g) : [];
  if (grew.length) frames.push({ ...frame(g, 'grow'), struck: grew });
  const rang = status(g) === 'play' ? ring(g) : [];
  if (rang.length) frames.push({ ...frame(g, 'ring'), rang });
  const struck = status(g) === 'play' ? attack(g) : [];
  if (struck.length) frames.push({ ...frame(g, 'attack'), struck });
  if (status(g) === 'play' && !findMove(g)) {
    shuffle(g);
    frames.push(frame(g, 'shuffle'));
  }
  return frames;
}

// Каждый бродяга меняется местами с соседней фишкой, если от этого не сложится готовый ряд.
function wander(g) {
  let moved = false;
  for (const i of ALL.filter((k) => g.cells[k].kind === 'бродяга')) {
    const around = ALL.filter((j) => near(i, j) && isColor(g.cells[j])).sort(() => g.rng() - 0.5);
    const j = around.find((k) => !findGroups(swapped(g.cells, i, k)).length);
    if (j === undefined) continue;
    g.cells = swapped(g.cells, i, j);
    moved = true;
  }
  return moved;
}

// Корни: раз в GROW ходов случайный корень прорастает на соседнюю цветную фишку. Возвращает пары [откуда, куда].
function grow(g) {
  const roots = ALL.filter((k) => g.cells[k].kind === 'корень');
  if (!roots.length) return [];
  g.sprout = (g.sprout ?? GROW) - 1;
  if (g.sprout > 0) return [];
  g.sprout = GROW;
  const pairs = roots.flatMap((i) => ALL.filter((j) => near(i, j) && isColor(g.cells[j])).map((j) => [i, j]));
  if (!pairs.length) return [];
  const [i, j] = pairs[Math.floor(g.rng() * pairs.length)];
  g.cells[j] = piece('корень');
  return [[i, j]];
}

// Колокола считают ходы; тот, у кого счёт дошёл до нуля, перемешивает цветные фишки своего столбца без готовых рядов.
function ring(g) {
  const rang = [];
  for (const i of ALL.filter((k) => g.cells[k].kind === 'колокол')) {
    const left = g.cells[i].ring - 1; // новый объект: копии поля (бот, кадры) делят фишки
    g.cells[i] = { ...g.cells[i], ring: left || RING };
    if (left > 0) continue;
    stir(g, ALL.filter((k) => col(k) === col(i) && isColor(g.cells[k])));
    rang.push(i);
  }
  return rang;
}

// Перемешивает фишки на этих клетках так, чтобы не сложилось готовых рядов (иначе оставляет как было).
function stir(g, places) {
  const before = places.map((k) => g.cells[k]);
  for (let attempt = 0; attempt < 30; attempt++) {
    const pool = [...before];
    for (let k = pool.length - 1; k > 0; k--) {
      const n = Math.floor(g.rng() * (k + 1));
      [pool[k], pool[n]] = [pool[n], pool[k]];
    }
    places.forEach((k, n) => { g.cells[k] = pool[n]; });
    if (!findGroups(g.cells).length) return;
    places.forEach((k, n) => { g.cells[k] = before[n]; });
  }
}

// Враги считают ходы; у кого счёт дошёл до нуля, тот делает свой приём (foeAct).
// Возвращает тройки [где враг, куда пришёлся приём, какой приём].
function attack(g) {
  const struck = [];
  const pick = (list) => list.splice(Math.floor(g.rng() * list.length), 1)[0];
  const thorn = (i, j, act, who) => { g.cells[j] = piece('терновник'); struck.push([i, j, act, who]); };
  const grudge = g.grudge || [];
  delete g.grudge;
  for (const i of ALL.filter((k) => g.cells[k].answer)) {
    for (const who of grudge) {
      const own = ALL.filter((j) => g.cells[j].kind === mate(who).color);
      for (let n = 0; n < 2 && own.length; n++) thorn(i, pick(own), 'ответ', who);
    }
  }
  for (const i of ALL.filter((k) => g.cells[k].kind === 'враг')) {
    const left = g.cells[i].ring - 1;
    g.cells[i] = { ...g.cells[i], ring: left || g.cells[i].every };
    if (left > 0) continue;
    let act = foeAct(g.cells[i]);
    const colors = ALL.filter((j) => isColor(g.cells[j]) && !held(g.cells[j]));
    if (act === 'стрела' || act === 'паутина') { // две фишки подальше: прибиты стрелой или в паутине
      const far = colors.filter((j) => !near(i, j));
      for (let n = 0; n < 2 && far.length; n++) {
        const j = pick(far);
        g.cells[j] = { ...g.cells[j], ...(act === 'стрела' ? { pin: 2 } : { web: true }) }; // два следующих хода игрока
        struck.push([i, j, act]);
      }
      continue;
    }
    const thief = act === 'вороны' ? 'вороны' : 'кража'; // вороны уносят бонус так же, как гоблин
    if (act === 'вороны') act = 'кража';
    if (act === 'кража') {
      const loot = ALL.filter((j) => isSpecial(g.cells[j]));
      if (loot.length) { // бонус становится фишкой того цвета, что не сложит готового ряда
        const j = pick(loot);
        for (const c of [...g.colors].sort(() => g.rng() - 0.5)) { g.cells[j] = piece(c); if (!findGroups(g.cells).length) break; }
        struck.push([i, j, thief]);
        continue;
      }
      act = 'щит'; // красть нечего – колется
    }
    if (act === 'дубина') {
      const line = ALL.filter((k) => row(k) === row(i) && isColor(g.cells[k]));
      if (line.length > 1) { stir(g, line); struck.push([i, i, act]); } // удар дубиной трясёт ряд, и рядом всё равно встаёт щит
      act = 'щит';
    }
    if (act === 'пепел') { // подальше от себя: пепел летит через поле
      const far = colors.filter((j) => !near(i, j));
      for (let n = 0; n < 2; n++) {
        const places = far.length ? far : colors.filter((j) => isColor(g.cells[j]));
        if (places.length) thorn(i, pick(places), act);
      }
      continue;
    }
    const around = colors.filter((j) => near(i, j));
    for (let n = act === 'два щита' ? 2 : 1; n > 0; n--) {
      const places = around.length ? around : colors.filter((j) => isColor(g.cells[j]));
      if (!places.length) break;
      thorn(i, pick(places), act);
    }
  }
  return struck;
}

function shuffle(g) {
  const places = ALL.filter((i) => isColor(g.cells[i]));
  for (let attempt = 0; ; attempt++) {
    // Если из этих фишек ход не сложить, берём новые цвета.
    const pool = places.map((i) => (attempt < 50 ? g.cells[i] : piece(randomColor(g))));
    for (let k = pool.length - 1; k > 0; k--) {
      const n = Math.floor(g.rng() * (k + 1));
      [pool[k], pool[n]] = [pool[n], pool[k]];
    }
    places.forEach((i, k) => { g.cells[i] = pool[k]; });
    if (!findGroups(g.cells).length && findMove(g)) return;
  }
}

// Подарки (встреча, письмо, Мох, Шанти) ставятся рядом с бонусом на поле или друг с другом: готовая пара для комбинации.
// Без этого пара бонусов рядом бывала в 1–3% ходов, и комбинаций игрок почти не видел.
function placeNear(g, kinds, rng = g.rng) {
  for (const kind of kinds) {
    const free = ALL.filter((j) => isColor(g.cells[j]) && !g.fog.includes(j));
    if (!free.length) break;
    const close = free.filter((j) => g.cells.some((p, a) => isSpecial(p) && near(a, j)));
    const pool = close.length ? close : free;
    g.cells[pool[Math.floor(rng() * pool.length)]] = piece(kind);
  }
  return g;
}

// Салют после победы: каждый оставшийся ход (не больше 10) – стрела на случайной фишке, она срабатывает с каскадами.
// Собранное идёт в поручения деревни. Ходы сгорают: g.left хранит, сколько их было.
function salute(g) {
  g.left = g.moves;
  const frames = [];
  for (let n = Math.min(g.moves, 10); n > 0; n--) {
    g.moves--;
    const free = ALL.filter((j) => isColor(g.cells[j]));
    if (!free.length) break;
    const at = free[Math.floor(g.rng() * free.length)];
    g.cells[at] = piece(g.rng() < 0.5 ? 'ракета-' : 'ракета|');
    frames.push(frame(g, 'salute'), ...resolve(g, [at], []));
  }
  g.moves = 0;
  return frames;
}

function status(g) {
  if (Object.values(g.goals).every((n) => n === 0)) return 'win';
  return g.moves > 0 ? 'play' : 'lose';
}

if (typeof module !== 'undefined') {
  module.exports = { COLS, ROWS, SIZE, COLORS, RING, GROW, ACTS, foeAct, grow, BONUSES, TEAM, CHARGE, PAIRS, pairKey, pair, piece, isBlocker, createGame, findGroups, allMoves, best, charge, useSkill, play, salute, placeNear, shuffle, status, ring, attack, near, canSwap, resolve, BLOCKERS };
}
