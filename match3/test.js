// Запуск: node --test. Сложность уровней: node test.js balance [номера]
const test = require('node:test');
const assert = require('node:assert');
const g3 = require('./game.js');
const st = require('./story.js');
const fo = require('./forest.js');
const trailLevels = (t) => t.filter((x) => x.level).map((x) => x.level);
// Уровни по порядку игры: глава, её тропа, следующая глава… Номера – в НАЧНИ-ЗДЕСЬ.md, «Для Claude».
const LEVELS = st.CHAPTERS.flatMap((c, i) => [...c.levels, ...(fo.TRAILS[i] ? trailLevels(fo.TRAILS[i]) : [])]);
const FIRST = st.CHAPTERS.map((c) => LEVELS.indexOf(c.levels[0])); // номер первого уровня главы в LEVELS
const chapterState = (n) => { const s = st.newState(); if (n) st.startChapter(s, n); return s; };

function seeded(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const left = (g) => Object.values(g.goals).reduce((a, b) => a + b, 0);

// Внимательный игрок: видит ход, который сразу ближе всего к цели, но не знает, что упадёт сверху.
// Та же функция подсказывает лучший ход в игре (способность Ведана).
const careful = (g, rng) => g3.best(g, rng, () => seeded(1));
// Со спутниками (с тропы 3): заряженного зовёт сразу. Горн бьёт помеху нужной цели или туман, Шанти и Дарен – как в игре без пальца.
const skilled = (g, rng) => {
  for (const { who } of g3.TEAM) {
    if (who === 'Ведан' || g3.charge(g, who) < 1 || g3.status(g) !== 'play') continue;
    const aim = who === 'Горн' ? g.cells.findIndex((p, i) => (g3.isBlocker(p) && p.kind !== 'враг' && g.goals[p.kind]) || (g.goals['туман'] && g.fog.includes(i))) : undefined;
    g3.useSkill(g, who, aim === -1 ? undefined : aim);
  }
  return g3.status(g) === 'play' ? careful(g, rng) : [0, 0]; // способность могла закончить уровень
};
const random = (g, rng) => { const m = g3.allMoves(g); return m[Math.floor(rng() * m.length)]; };

function runLevel(n, seed, bot) {
  const rng = seeded(seed);
  const g = g3.createGame(LEVELS[n], rng);
  while (g3.status(g) === 'play') g3.play(g, ...bot(g, rng));
  return g;
}

if (process.argv[2] === 'balance') {
  const N = 100;
  const withSkills = process.argv.includes('skills'); // node test.js balance skills 51 52 – ещё столбец «со спутниками»
  const only = process.argv.slice(3).filter((x) => x !== 'skills').map(Number);
  LEVELS.forEach((level, n) => {
    if (only.length && !only.includes(n + 1)) return;
    const rate = (bot) => {
      const games = Array.from({ length: N }, (_, i) => runLevel(n, i + 1, bot));
      const won = games.filter((g) => g3.status(g) === 'win');
      const lost = games.filter((g) => g3.status(g) !== 'win').map(left);
      // Нехватка при проигрыше: сколько фишек цели не добрал; «почти» – не хватило 1–3 (к месту ролик за +5 ходов).
      const short = lost.length ? `не хватило ${(lost.reduce((a, b) => a + b, 0) / lost.length).toFixed(1)}, почти ${Math.round((lost.filter((x) => x <= 3).length / lost.length) * 100)}%` : '';
      return [Math.round((won.length / N) * 100), won.length ? (won.reduce((a, g) => a + g.moves, 0) / won.length).toFixed(1) : '-', short];
    };
    const [c, spare, short] = rate(careful);
    const [r, , rshort] = rate(random);
    const sk = withSkills ? `\tсо спутниками ${rate(skilled)[0]}%` : '';
    console.log(`${n + 1}\tходов ${level.moves}\tвнимательный ${c}% (остаток ${spare}${short && '; ' + short})\tслучайный ${r}%${rshort && ' (' + rshort + ')'}${sk}`);
  });
  return;
}

const board = (rows) => {
  const key = { я: 'ягода', л: 'лист', к: 'капля', о: 'огонёк', г: 'гриб', x: 'терновник', g: 'голем', G: 'голем1', w: 'бродяга', d: 'находка', b: 'колокол', B: 'колокол1', e: 'враг', r: 'корень', l: 'кувшинка', L: 'кувшинка1', '-': 'ракета-', '|': 'ракета|', б: 'бомба', S: 'светлячок', '*': 'кристалл' };
  return rows.join('').split('').map((c) => g3.piece(key[c]));
};
// Фон без единого ряда: соседние фишки всегда разные.
const plain = () => ['лкогрлк', 'огрлког', 'рлкогрл', 'когрлко', 'грлкогр', 'лкогрлк', 'огрлког', 'рлкогрл'].map((r) => r.replaceAll('р', 'я'));
const make = (rows, extra = {}) => ({ cells: board(rows), fog: [], goals: { лист: 999 }, moves: 10, colors: g3.COLORS, got: {}, rng: seeded(7), ...extra });
const put = (rows, r, text) => rows.map((x, i) => (i === r ? text : x));

test('у каждого фона места есть высокая версия для вытянутых экранов', () => {
  // Фон, которого ещё нет (dolls, archive), подменяет заглушка STANDIN в index.html вместе с её *_tall.
  const has = (name) => require('node:fs').existsSync(`${__dirname}/img/${name}.webp`);
  const missing = st.CHAPTERS.flatMap((c) => c.backs).filter((b) => has(b) && !has(`${b}_tall`));
  assert.deepStrictEqual(missing, [], 'сделать: python art/tall.py <имя> (временный) или нарисовать по промптам 110–117');
});

test('фон для тестов без готовых рядов', () => {
  assert.equal(g3.findGroups(board(plain())).length, 0);
});

test('обмен без ряда не тратит ход, с рядом тратит', () => {
  const g = make(plain());
  const before = g.cells.map((p) => p.id).join();
  let bad = null;
  for (let i = 0; i < g3.SIZE - 1 && !bad; i++) {
    if (i % g3.COLS < g3.COLS - 1 && !g3.allMoves(g).some(([a, b]) => a === i && b === i + 1)) bad = i;
  }
  assert.equal(g3.play(g, bad, bad + 1), null);
  assert.equal(g3.play(g, 0, 20), null);
  assert.equal(g.moves, 10);
  assert.equal(g.cells.map((p) => p.id).join(), before);
});

test('четыре в ряд дают ракету, пять и угол дают бомбу', () => {
  const kinds = (rows) => {
    const g = make(rows);
    const group = g3.findGroups(g.cells);
    assert.equal(group.length, 1);
    return g;
  };
  let g = kinds(put(plain(), 7, 'ккккгял'));
  assert.equal(g3.findGroups(g.cells)[0].longest, 4);
  g = kinds(put(plain(), 7, 'гккккко'));
  assert.equal(g3.findGroups(g.cells)[0].longest, 5);
  // Настоящий ход: капля сверху достраивает четвёрку.
  const rows = put(put(plain(), 7, 'ккгкяол'), 6, 'оякогло');
  g = make(rows);
  const frames = g3.play(g, 44, 51);
  assert.ok(frames.find((f) => f.type === 'clear').cells.some((p) => p && p.kind === 'ракета|'));
});

test('ракета сносит ряд, бомба 5×5, соседние взрываются цепочкой', () => {
  let g = make(put(plain(), 3, 'ког-лко'));
  let clear = g3.play(g, 24, 24).find((f) => f.type === 'clear');
  assert.deepEqual(clear.cells.map((p, i) => (p ? -1 : i)).filter((i) => i >= 0), [21, 22, 23, 24, 25, 26, 27]);
  g = make(put(plain(), 3, 'когблко'));
  clear = g3.play(g, 24, 24).find((f) => f.type === 'clear');
  assert.equal(clear.cells.filter((p) => !p).length, 25);
  g = make(put(plain(), 3, '|ог-лко'));
  clear = g3.play(g, 24, 24).find((f) => f.type === 'clear');
  assert.equal(clear.cells.filter((p) => !p).length, 7 + 8 - 1);
});

test('ряд рядом с терновником убирает его, туман уходит под рядом', () => {
  const rows = put(put(plain(), 7, 'ккгxяол'), 6, 'оякогло');
  const g = make(rows, { fog: [49, 0], goals: { терновник: 1, туман: 2 } });
  g3.play(g, 44, 51);
  assert.equal(g.got['терновник'], 1);
  assert.equal(g.fog.includes(49), false);
  assert.equal(g.goals['терновник'], 0);
});

test('рамка воспоминания освобождается рядом или бонусом внутри, двух клеток мало', () => {
  const rows = put(put(plain(), 7, 'ккгxяол'), 6, 'оякогло');
  const g = make(rows, { memo: [[42, 43, 44, 49, 50, 51], [36, 37, 38, 29, 30, 31]], goals: { рамка: 2 } });
  g3.play(g, 44, 51); // ряд 49–51 целиком в первой рамке
  assert.deepEqual(g.memo, [[36, 37, 38, 29, 30, 31]]);
  assert.equal(g.goals['рамка'], 1);
  const side = make(rows, { memo: [[36, 37, 43, 44, 50, 51]], goals: { рамка: 1 } });
  g3.play(side, 44, 51); // в рамку попали только 50 и 51
  assert.equal(side.memo.length, 1);
  const rocket = make(put(plain(), 3, 'ког-лко'), { memo: [[21, 22, 23, 28, 29, 30]], goals: { рамка: 1 } });
  g3.play(rocket, 24, 24);
  assert.equal(rocket.goals['рамка'], 0);
  const level = g3.createGame({ moves: 9, colors: 5, goals: { рамка: 2 }, map: ['ooo....', 'ooo....', '.......', '.......', '....oo.', '....oo.', '....oo.', '.......'] });
  assert.deepEqual(level.memo, [[0, 1, 2, 7, 8, 9], [32, 33, 39, 40, 46, 47]]);
});

test('голем просыпается от первого ряда рядом и уходит от второго', () => {
  const first = make(put(put(plain(), 7, 'ккгgяол'), 6, 'оякогло'), { goals: { голем: 1 } });
  g3.play(first, 44, 51);
  assert.equal(first.cells[52].kind, 'голем1');
  assert.equal(first.goals['голем'], 1);
  const second = make(put(put(plain(), 7, 'ккгGяол'), 6, 'оякогло'), { goals: { голем: 1 } });
  g3.play(second, 44, 51);
  assert.equal(second.goals['голем'], 0);
  assert.equal(second.cells.some((p) => p.kind.startsWith('голем')), false);
});

test('бродяга после хода переходит на соседнюю клетку и не складывает ряд', () => {
  const g = make(put(put(put(plain(), 0, 'лкогялw'), 7, 'ккгxяол'), 6, 'оякогло')); // столбец 6 ход не задевает
  g3.play(g, 44, 51);
  assert.notEqual(g.cells[6].kind, 'бродяга');
  assert.equal(g.cells.filter((p) => p.kind === 'бродяга').length, 1);
  assert.ok([5, 13].includes(g.cells.findIndex((p) => p.kind === 'бродяга')));
  assert.equal(g3.findGroups(g.cells).length, 0);
});

test('терновник нельзя двигать, цели не уходят ниже нуля', () => {
  const g = make(put(plain(), 7, 'кxокгял'), { goals: { лист: 1, капля: 1 } });
  assert.equal(g3.play(g, 49, 50), null);
  for (let n = 0; n < LEVELS.length; n++) {
    const end = runLevel(n, 99, random);
    assert.ok(Object.values(end.goals).every((x) => x >= 0));
    assert.ok(end.moves >= 0);
  }
});

test('инварианты на случайных партиях: поле полное, готовых рядов нет, ход есть', () => {
  for (let seed = 0; seed < 120; seed++) {
    const rng = seeded(seed);
    const g = g3.createGame(LEVELS[seed % LEVELS.length], rng);
    while (g3.status(g) === 'play') {
      assert.ok(g.cells.every(Boolean));
      assert.equal(new Set(g.cells.map((p) => p.id)).size, g3.SIZE);
      assert.equal(g3.findGroups(g.cells).length, 0);
      assert.ok(g3.allMoves(g).length);
      g3.play(g, ...random(g, rng));
    }
  }
});

test('перемешивание сохраняет терновник и даёт ход', () => {
  const g = make(put(plain(), 7, 'xxxxxxx'));
  g3.shuffle(g);
  assert.equal(g.cells.filter((p) => p.kind === 'терновник').length, 7);
  assert.ok(g3.allMoves(g).length);
  assert.equal(g3.findGroups(g.cells).length, 0);
});

test('цели уровней выполнимы: помех и тумана на карте ровно столько, сколько в целях', () => {
  LEVELS.forEach((level, n) => {
    const map = (level.map || []).join('');
    if (level.map) assert.ok(level.map.length === 8 && level.map.every((r) => r.length === 7), `карта ${n + 1}`);
    assert.equal((level.goals['терновник'] || 0), map.split('x').length - 1, `терновник ${n + 1}`);
    assert.equal((level.goals['туман'] || 0), map.split('f').length - 1, `туман ${n + 1}`);
    assert.equal((level.goals['рамка'] || 0), g3.createGame(level, seeded(1)).memo.length, `рамка ${n + 1}`);
    assert.equal((level.goals['голем'] || 0), map.split('g').length - 1, `голем ${n + 1}`);
    assert.equal((level.goals['бродяга'] || 0), map.split('w').length - 1, `бродяга ${n + 1}`);
    assert.equal((level.goals['находка'] || 0), map.split('d').length - 1, `находка ${n + 1}`);
    assert.equal((level.goals['колокол'] || 0), map.split('b').length - 1, `колокол ${n + 1}`);
    assert.equal((level.goals['корень'] || 0), map.split('r').length - 1, `корень ${n + 1}`);
    assert.equal((level.goals['кувшинка'] || 0), map.split('l').length - 1, `кувшинка ${n + 1}`);
    assert.equal((level.goals['враг'] || 0), (map.split(/[eT]/).length - 1) * (level.enemy?.hp || 0), `враг ${n + 1}`);
    assert.equal((level.goals['якорь'] || 0), map.split('a').length - 1, `якорь ${n + 1}`);
    Object.keys(level.goals).filter((k) => g3.COLORS.includes(k)).forEach((k) => assert.ok(g3.COLORS.indexOf(k) < level.colors));
  });
});

test('в каждой главе искр хватает ровно на все квесты в любом порядке', () => {
  for (let seed = 0; seed < 100; seed++) {
    const rng = seeded(seed);
    const s = chapterState(seed % st.CHAPTERS.length);
    const count = st.CHAPTERS[seed % st.CHAPTERS.length].levels.length;
    while (!st.isFinished(s)) {
      const ready = st.openQuests(s).filter((q) => q.cost <= s.sparks);
      if (ready.length && rng() < 0.6) {
        const q = ready[Math.floor(rng() * ready.length)];
        assert.equal(st.doQuest(s, q.id, Math.floor(rng() * q.options.length)), true);
      } else if (s.level < count) st.finishLevel(s, true, {});
      else assert.ok(ready.length, 'застряли без искр');
    }
    assert.deepEqual([s.level, s.sparks], [count, 0]);
  }
});

test('квест: нельзя без искр и раньше времени, менять вид можно бесплатно', () => {
  const s = st.newState();
  assert.equal(st.doQuest(s, 'deck', 0), false);
  st.finishLevel(s, true, {});
  assert.equal(st.doQuest(s, 'rails', 0), false);
  assert.equal(st.doQuest(s, 'deck', 0), true);
  const talk = s.queue.length;
  assert.equal(st.doQuest(s, 'deck', 2), true);
  assert.deepEqual([s.sparks, s.done.deck, s.queue.length], [0, 2, talk]);
});

test('поручения успевают выполниться за главу', () => {
  for (const ch of st.CHAPTERS.keys()) {
    const s = chapterState(ch);
    for (let n = 0; n < st.CHAPTERS[ch].levels.length; n++) {
      for (let seed = 1; s.level === n; seed++) {
        assert.ok(seed < 300, `уровень ${FIRST[ch] + n + 1} не проходится`);
        const g = runLevel(FIRST[ch] + n, seed, careful);
        st.finishLevel(s, g3.status(g) === 'win', g.got);
      }
    }
    s.sparks = 99;
    while (!st.isFinished(s)) st.doQuest(s, st.openQuests(s)[0].id, 0);
    st.CHAPTERS[ch].errands.forEach((e) => assert.equal(st.claim(s, e.id), true, `${e.id}: ${s.got[e.key]}`));
    if (st.CHAPTERS[ch].errands.length) assert.equal(st.claim(s, st.CHAPTERS[ch].errands[0].id), false); // в замке поручений нет
  }
});

test('новая глава: уровни и искры с нуля, выборы прошлой главы на месте, id не повторяются', () => {
  const s = st.newState();
  s.done.deck = 2;
  s.level = 13;
  st.startChapter(s, 1);
  assert.deepEqual([s.chapter, s.level, s.sparks, s.done.deck], [1, 0, 0, 2]);
  assert.equal(st.openQuests(s)[0].id, 'sails');
  assert.equal(s.queue.at(-1)[1], st.CHAPTERS[1].intro[0].at(-1)[1]);
  const ids = st.CHAPTERS.flatMap((c) => [...c.quests, ...c.errands].map((q) => q.id));
  assert.equal(new Set(ids).size, ids.length);
  st.CHAPTERS.forEach((c) => assert.equal(c.places.length, c.intro.length));
  st.CHAPTERS.forEach((c) => assert.equal(c.backs.length, c.places.length));
  st.newState();
});

test('каждая тропа проходится при любом выборе, подарок действует до победы', () => {
  for (const [ch, TRAIL] of fo.TRAILS.entries()) for (const option of [0, 1]) {
    const s = chapterState(ch);
    const queued = s.queue.length;
    fo.enterForest(s);
    fo.enterForest(s); // повторный вход не сбрасывает путь и не дублирует реплики
    assert.equal(s.queue.length, queued + TRAIL[0].intro.length);
    assert.equal(fo.path(s), TRAIL);
    while (s.trail < TRAIL.length - 1) {
      const stop = TRAIL[s.trail];
      if (stop.rest) {
        fo.rest(s);
        assert.equal(s.gift, stop.rest);
        continue;
      }
      if (stop.choices) {
        const talk = s.queue.length;
        fo.choose(s, option);
        assert.equal(s.queue.length, talk + stop.choices[option][2].length + (stop.outro || []).length + TRAIL[s.trail].intro.length);
        assert.ok(fo.GIFTS[s.gift]);
        continue;
      }
      const g = fo.forestGame(s, seeded(s.trail));
      const special = g.cells.filter((p) => p.kind === 'бомба' || p.kind.startsWith('ракета')).length;
      assert.equal(special, { сфера: 1, стрелы: 2 }[s.gift] || 0);
      assert.equal(g.moves, stop.level.moves + (s.gift === 'ходы' ? 4 : 0));
      assert.equal(g3.findGroups(g.cells).length, 0);
      const { gift, trail } = s;
      fo.finishForestLevel(s, false);
      assert.deepEqual([s.gift, s.trail], [gift, trail]);
      const talk = s.queue.length;
      fo.finishForestLevel(s, true);
      assert.deepEqual([s.gift, s.trail], [undefined, trail + 1]);
      assert.equal(s.queue.length, talk + (stop.after || []).length + TRAIL[trail + 1].intro.length); // реплики после победы, затем приход на новую остановку
    }
    assert.ok(TRAIL.end.text && TRAIL.go && TRAIL.leave);
  }
});

// Пройденный лес из главы 1 не мешает выйти на перевал в главе 2: путь начинается заново.
test('тропа прошлой главы сбрасывается в новой главе', () => {
  const s = st.newState();
  fo.enterForest(s);
  Object.assign(s, { trail: 7, gift: 'ходы' });
  st.startChapter(s, 1);
  fo.enterForest(s);
  assert.deepEqual([s.trail, s.trailOf, s.gift], [0, 1, undefined]);
  assert.equal(s.queue.at(-1)[1], fo.TRAILS[1][0].intro.at(-1)[1]);
  st.newState();
});

test('находка лопается от ряда вплотную, двигать её нельзя', () => {
  const g = make(put(put(plain(), 7, 'ккгdяол'), 6, 'оякогло'), { goals: { находка: 1 } });
  assert.equal(g3.play(g, 52, 53), null);
  g3.play(g, 44, 51);
  assert.equal(g.goals['находка'], 0);
  assert.equal(g.cells.some((p) => p.kind === 'находка'), false);
});

test('кувшинка от первого ряда сплывает на соседнюю фишку, от второго уходит', () => {
  const first = make(put(put(plain(), 7, 'ккгlяол'), 6, 'оякогло'), { goals: { кувшинка: 1 } });
  g3.play(first, 44, 51);
  assert.equal(first.goals['кувшинка'], 1);
  assert.equal(first.cells.filter((p) => p.kind === 'кувшинка1').length, 1);
  assert.equal(first.cells.some((p) => p.kind === 'кувшинка'), false);
  const second = make(put(put(plain(), 7, 'ккгLяол'), 6, 'оякогло'), { goals: { кувшинка: 1 } });
  g3.play(second, 44, 51);
  assert.equal(second.goals['кувшинка'], 0);
  assert.equal(second.cells.some((p) => p.kind.startsWith('кувшинка')), false);
});

test('корень снимается одним рядом, а раз в GROW ходов прорастает на соседнюю фишку', () => {
  const g = make(put(plain(), 0, 'rкогялк'), { goals: { корень: 1 } });
  g.cells[0] = g3.piece('корень');
  for (let k = 1; k < g3.GROW; k++) assert.deepEqual(g3.grow(g), []);
  const [[from, to]] = g3.grow(g);
  assert.equal(from, 0);
  assert.ok([1, 7].includes(to));
  assert.equal(g.cells.filter((p) => p.kind === 'корень').length, 2);
  const cut = make(put(put(plain(), 7, 'ккгrяол'), 6, 'оякогло'), { goals: { корень: 1 } });
  g3.play(cut, 44, 51);
  assert.equal(cut.goals['корень'], 0);
});

test('колокол: первый ряд успокаивает, второй снимает', () => {
  const first = make(put(put(plain(), 7, 'ккгbяол'), 6, 'оякогло'), { goals: { колокол: 1 } });
  g3.play(first, 44, 51);
  assert.equal(first.cells[52].kind, 'колокол1');
  assert.equal(first.goals['колокол'], 1);
  const second = make(put(put(plain(), 7, 'ккгBяол'), 6, 'оякогло'), { goals: { колокол: 1 } });
  g3.play(second, 44, 51);
  assert.equal(second.goals['колокол'], 0);
  assert.equal(second.cells.some((p) => p.kind.startsWith('колокол')), false);
});

test('неуспокоенный колокол раз в RING ходов перемешивает свой столбец без готовых рядов', () => {
  const g = make(put(plain(), 0, 'лкbялко'));
  const column = () => g.cells.filter((_, i) => i % 7 === 2).map((p) => p.kind);
  const before = column();
  const shared = [...g.cells]; // копия поля, как у бота: счёт настоящего колокола не должен меняться
  for (let k = 1; k < g3.RING; k++) assert.deepEqual(g3.ring(g), []);
  assert.equal(shared[2].ring, g3.RING);
  assert.deepEqual(g3.ring(g), [2]);
  assert.equal(g.cells[2].ring, g3.RING);
  assert.equal(g3.findGroups(g.cells).length, 0);
  assert.deepEqual([...column()].sort(), [...before].sort());
  const calm = make(put(plain(), 0, 'лкBялко'));
  for (let k = 0; k < g3.RING * 2; k++) assert.deepEqual(g3.ring(calm), []);
});

// Враг с запасом сил hp на клетке i: на фоне board() фишка 'враг' без сил, их ставим здесь.
const withFoe = (g, i, hp, every = 99) => { g.cells[i] = { ...g.cells[i], hp, every, ring: every }; return g; };

test('враг: ряд вплотную снимает 1 силу, стрела – 2, без сил враг уходит и бой выигран', () => {
  const g = withFoe(make(put(put(plain(), 7, 'ккгeяол'), 6, 'оякогло'), { goals: { враг: 3 } }), 52, 3);
  assert.equal(g3.play(g, 52, 53), null); // двигать врага нельзя
  assert.equal(g3.play(g, 44, 51).find((f) => f.type === 'clear').goals['враг'], 2);
  const arrow = withFoe(make(put(plain(), 3, 'ког-eко'), { goals: { враг: 3 } }), 25, 3);
  assert.equal(g3.play(arrow, 24, 24).find((f) => f.type === 'clear').goals['враг'], 1);
  const last = withFoe(make(put(put(plain(), 7, 'ккгeяол'), 6, 'оякогло'), { goals: { враг: 1 } }), 52, 1);
  g3.play(last, 44, 51);
  assert.equal(last.cells.some((p) => p.kind === 'враг'), false);
  assert.equal(g3.status(last), 'win');
});

test('враг раз в every ходов ставит терновник рядом с собой, копии поля не трогает', () => {
  const g = withFoe(make(put(plain(), 3, 'когeлко')), 24, 1, 2);
  const shared = [...g.cells];
  assert.deepEqual(g3.attack(g), []);
  assert.equal(shared[24].ring, 2);
  const [[from, to]] = g3.attack(g);
  assert.equal(from, 24);
  assert.ok([17, 23, 25, 31].includes(to));
  assert.equal(g.cells[to].kind, 'терновник');
  assert.equal(g.cells[24].ring, 2);
});

// Приёмы врагов (16.12.2026): у каждого свой, Скарн меняет приём по стадиям.
const actFoe = (rows, i, act, hp = 6) => { const g = make(rows); g.cells[i] = { ...g.cells[i], hp, max: hp, every: 1, ring: 1, act }; return g; };

test('гоблин крадёт бонус с поля, а без бонусов ставит щит', () => {
  const g = actFoe(put(plain(), 3, 'когeлк*'), 24, 'кража');
  const [[from, to, act]] = g3.attack(g);
  assert.deepEqual([from, to, act], [24, 27, 'кража']);
  assert.ok(g3.COLORS.includes(g.cells[27].kind)); // сфера стала простой фишкой
  const bare = actFoe(put(plain(), 3, 'когeлко'), 24, 'кража');
  const [[, j, a2]] = g3.attack(bare);
  assert.equal(a2, 'щит');
  assert.equal(bare.cells[j].kind, 'терновник');
});

test('вождь ставит два щита рядом, шаман – два пепла подальше от себя', () => {
  const g = actFoe(put(plain(), 3, 'когeлко'), 24, 'два щита');
  const hits = g3.attack(g);
  assert.equal(hits.length, 2);
  assert.equal(new Set(hits.map(([, j]) => j)).size, 2);
  hits.forEach(([, j]) => { assert.ok([17, 23, 25, 31].includes(j)); assert.equal(g.cells[j].kind, 'терновник'); });
  const s = actFoe(put(plain(), 3, 'когeлко'), 24, 'пепел');
  const ash = g3.attack(s);
  assert.equal(ash.length, 2);
  ash.forEach(([, j, a]) => { assert.equal(a, 'пепел'); assert.ok(![17, 23, 25, 31].includes(j)); assert.equal(s.cells[j].kind, 'терновник'); });
});

test('тролль дубиной перемешивает свой ряд без готовых рядов и ставит щит рядом', () => {
  const g = actFoe(put(plain(), 3, 'когeлко'), 24, 'дубина');
  const before = g.cells.slice(21, 28).map((p) => p.kind);
  const [[, , act], [, j, shield]] = g3.attack(g);
  assert.deepEqual([act, shield], ['дубина', 'щит']);
  assert.ok([17, 23, 25, 31].includes(j));
  const after = g.cells.slice(21, 28).map((p, k) => (21 + k === j ? before[k] : p.kind)); // щит в ряду заменил одну фишку
  assert.equal(after.sort().join(), [...before].sort().join());
  assert.equal(g3.findGroups(g.cells).length, 0);
});

test('Скарн по стадиям: шипы, потом кража, потом пепел', () => {
  const skarn = (hp) => g3.foeAct({ hp, max: 16, act: ['щит', 'кража', 'пепел'] });
  assert.deepEqual([skarn(16), skarn(11), skarn(10), skarn(6), skarn(5), skarn(1)], ['щит', 'щит', 'кража', 'кража', 'пепел', 'пепел']);
  assert.equal(g3.foeAct({ hp: 3, max: 5 }), 'щит'); // без act – прежний щит
});

test('Скарн отвечает на способность: следующим ходом оплетает две фишки цвета спутника', () => {
  const g = g3.createGame({ moves: 9, colors: 5, goals: { враг: 16 }, map: ['.......', '...e...', '.......', '.......', '.......', '.......', '.......', '.......'], enemy: { hp: 16, every: 99, answer: true } }, seeded(3));
  g.got['капля'] = 12;
  g3.useSkill(g, 'Шанти');
  const hit = (frames) => frames.filter((f) => f.type === 'attack').flatMap((f) => f.struck).filter((x) => x[2] === 'ответ');
  const first = hit(g3.play(g, ...g3.allMoves(g)[0]));
  assert.equal(first.length, 2);
  assert.ok(first.every(([, j, , who]) => who === 'Шанти' && g.cells[j].kind === 'терновник'));
  assert.equal(hit(g3.play(g, ...g3.allMoves(g)[0])).length, 0); // без новой способности – без ответа
  const calm = g3.createGame({ moves: 9, colors: 5, goals: { враг: 5 }, map: ['.......', '...e...', '.......', '.......', '.......', '.......', '.......', '.......'], enemy: { hp: 5, every: 99 } }, seeded(3));
  calm.got['капля'] = 12;
  g3.useSkill(calm, 'Шанти');
  assert.equal(hit(g3.play(calm, ...g3.allMoves(calm)[0])).length, 0); // другие враги не отвечают
});

// Новые бонусы и комбинации (15.12.2026).
const removed = (frames) => frames.find((f) => f.type === 'clear').cells.map((p, i) => (p ? -1 : i)).filter((i) => i >= 0);
const kindsAfter = (frames) => frames.find((f) => f.type === 'clear').cells.filter(Boolean).map((p) => p.kind);

test('квадрат 2×2 даёт светлячка, пять в ряд – кристалл, угол – бомбу', () => {
  // Квадрат: капля справа встаёт к трём каплям в углу.
  let g = make(put(put(plain(), 6, 'ккялког'), 7, 'кгкогрл'.replaceAll('р', 'я')));
  assert.ok(kindsAfter(g3.play(g, 50, 51)).includes('светлячок'));
  g = make(put(put(plain(), 7, 'ккгккол'), 6, 'оякогло'));
  assert.ok(kindsAfter(g3.play(g, 44, 51)).includes('кристалл'));
  const [group] = g3.findGroups(board(put(put(plain(), 6, 'ккклгоя'), 7, 'ккяолго')));
  assert.equal(g3.findGroups(board(put(put(plain(), 6, 'ккклгоя'), 7, 'ккяолго'))).length, 1);
  assert.ok(group.square && group.cells.length >= 5); // ряд и квадрат под ним – одна группа, а не две
});

test('кристалл, обменянный с фишкой, убирает весь её цвет; нажатый – самый частый цвет', () => {
  const rows = put(plain(), 3, 'ког*лко');
  const g = make(rows);
  const leaves = g.cells.filter((p) => p.kind === 'лист').length;
  assert.equal(removed(g3.play(g, 24, 25)).length, leaves + 1);
  const h = make(rows);
  assert.ok(removed(g3.play(h, 24, 24)).length > 8);
});

test('пары бонусов: две стрелы – крест, стрела и сфера – три ряда и три столбца, две сферы – 7×7', () => {
  assert.equal(removed(g3.play(make(put(plain(), 3, 'ког-|ко')), 24, 25)).length, 7 + 8 - 1);
  assert.equal(removed(g3.play(make(put(plain(), 3, 'ког-бко')), 24, 25)).length, 3 * 7 + 3 * 8 - 9);
  assert.equal(removed(g3.play(make(put(plain(), 3, 'когббко')), 24, 25)).length, 6 * 7); // 7×7 вокруг клетки 25, обрезано правым краем
  assert.equal(removed(g3.play(make(put(plain(), 3, 'ког**ко')), 24, 25)).length, g3.SIZE);
});

test('светлячок летит к помехе из цели; кристалл со стрелой превращает цвет в стрелы', () => {
  const g = make(put(put(plain(), 3, 'когSлко'), 7, 'xгрлког'.replaceAll('р', 'я')), { goals: { терновник: 1 } });
  g3.play(g, 24, 24);
  assert.equal(g.goals['терновник'], 0);
  const h = make(put(plain(), 3, 'ког*-ко'));
  assert.ok(removed(g3.play(h, 24, 25)).length >= 20);
});

test('цель «стрелы» считает только стрелы, а не сферы и светлячков', () => {
  const g = make(put(put(plain(), 7, 'ккгккол'), 6, 'оякогло'), { goals: { ракета: 5 } });
  g3.play(g, 44, 51);
  assert.equal(g.goals['ракета'], 5);
});

test('Мох: находка раз в день, вторая только за ролик и после первой, пока прошлая не потрачена – новой нет', () => {
  const mo = require('./moss.js');
  const s = {};
  assert.equal(mo.mossVisit(s, 100).length, 1);
  assert.equal(mo.mossCanFind(s, 100, true), false);
  assert.deepEqual(mo.mossFind(s, 100), ['бомба']);
  assert.equal(mo.mossFind(s, 100), null);
  assert.equal(mo.mossFind(s, 100, true), null); // прошлая ещё не потрачена
  delete s.mossGift;
  assert.deepEqual(mo.mossFind(s, 100, true), ['ракета-', 'ракета|']);
  assert.equal(mo.mossFind(s, 100, true), null);
  delete s.mossGift;
  assert.equal(mo.mossVisit(s, 100).length, 1); // тот же день – новое воспоминание не открывается
  assert.equal(mo.mossVisit(s, 140).length, 2); // долгий перерыв ничего не отнимает
  assert.deepEqual(mo.mossFind(s, 140), ['светлячок']);
  const g = make(plain());
  mo.addGift(g, s.mossGift, seeded(3));
  assert.equal(g.cells.filter((p) => p.kind === 'светлячок').length, 1);
});

test('спутники: заряд от 12 фишек цвета, способность не тратит ход, неверная цель Горна не тратит заряд', () => {
  const g = make(plain(), { fog: [0, 50, 55, 51], goals: { туман: 4 } });
  assert.equal(g3.useSkill(g, 'Дарен'), null); // кольцо пустое
  assert.equal(g3.best(g3.createGame(st.CHAPTERS[0].levels[0], seeded(3))).length, 2); // как в игре, без своего генератора: не зацикливается
  g.got = { лист: 12, капля: 12, ягода: 12, огонёк: 12 };
  assert.equal(g3.charge(g, 'Ведан'), 1);
  assert.deepEqual(g3.useSkill(g, 'Ведан'), []);
  assert.equal(g3.charge(g, 'Ведан'), 0);
  g3.useSkill(g, 'Дарен');
  assert.deepEqual(g.fog, [0]); // три нижних клетки
  assert.equal(g.goals['туман'], 1);
  assert.equal(g.moves, 10);
  assert.equal(g3.useSkill(g, 'Горн', 30), null); // обычная фишка – не цель
  assert.equal(g3.charge(g, 'Горн'), 1);
  g.cells[30] = g3.piece('голем');
  g3.useSkill(g, 'Горн', 30);
  assert.equal(g.cells[30].kind, 'голем1'); // один слой
  g3.useSkill(g, 'Шанти');
  assert.equal(g.cells.filter((p) => p.kind === 'бомба').length, 1);
  assert.equal(g.moves, 10);
});

test('Горн по врагу под щитом якорей заряд не тратит, без якорей бьёт', () => {
  const g = make(plain(), { goals: { враг: 3 } });
  g.cells[24] = { ...g3.piece('враг'), hp: 3, max: 3, every: 9, ring: 9 };
  g.cells[10] = g3.piece('якорь');
  g.got = { ягода: 12, лист: 12, капля: 12, огонёк: 12 };
  assert.equal(g3.useSkill(g, 'Горн', 24), null);
  assert.equal(g3.charge(g, 'Горн'), 1);
  g.cells[10] = g3.piece('лист');
  assert.ok(g3.useSkill(g, 'Горн', 24));
  assert.equal(g.cells[24].hp, 2);
});

test('спутник на клетку: Шанти кладёт находку туда, Дарен светит вокруг неё', () => {
  const g = make(plain(), { fog: [0, 1, 2, 54, 55], goals: { туман: 5 } });
  g.got = { капля: 12, огонёк: 12 };
  g3.useSkill(g, 'Шанти', 24);
  assert.equal(g.cells[24].kind, 'бомба');
  g3.useSkill(g, 'Дарен', 8); // у верха: туман 0, 1, 2, а не нижний
  assert.deepEqual(g.fog, [54, 55]);
});

test('парный приём: тратит оба заряда, без готовых обоих не срабатывает', () => {
  const g = make(plain(), { fog: [0, 50, 51, 52], goals: { туман: 4 } });
  assert.equal(g3.pair(g, 'Ведан', 'Дарен'), null); // кольца пустые
  g.got = { лист: 12, капля: 12, ягода: 12, огонёк: 12 };
  assert.equal(g3.pair(g, 'Ведан', 'Ведан'), null);
  g3.pair(g, 'Дарен', 'Ведан');
  assert.deepEqual(g.fog, []);
  assert.equal(g.goals['туман'], 0);
  assert.equal(g3.charge(g, 'Ведан') + g3.charge(g, 'Дарен'), 0);
  assert.equal(g3.pair(g, 'Шанти', 'Дарен'), null); // Дарен пуст
  g3.pair(g, 'Шанти', 'Горн');
  assert.equal(g.cells.filter((p) => g3.BONUSES.includes(p.kind)).length, 3);
  assert.equal(g.moves, 10);
  assert.equal(Object.keys(g3.PAIRS).length, 6);
  for (const k of Object.keys(g3.PAIRS)) assert.equal(g3.pairKey(...k.split('+').reverse()), k);
});

test('Книга пути: письма только из пройденных деревень, одно в день, пока подарок не потрачен – нового нет', () => {
  const bk = require('./book.js');
  const s = { chapter: 0, done: {} };
  assert.equal(bk.mailCan(s, 100, false), false); // Брод ещё не построен
  assert.equal(bk.mailRead(s, 100, true).ch, 0);
  assert.deepEqual(s.mailGift, ['светлячок']);
  assert.equal(bk.mailRead(s, 101, true), null); // подарок не потрачен
  delete s.mailGift;
  assert.equal(bk.mailRead(s, 101, true).from, 'Фаэлан');
  delete s.mailGift;
  assert.equal(bk.mailRead(s, 101, true), null); // тот же день
  bk.mailRead(s, 102, true); delete s.mailGift;
  assert.equal(bk.mailCan(s, 103, true), false); // письма Брода кончились, Холм ещё не пройден
  s.chapter = 2;
  assert.equal(bk.mailRead(s, 103, false).ch, 1);
  assert.equal(bk.fyrOpen({ done: {} }).length, 1);
  assert.equal(bk.beastsMet({ chapter: 1 }).length, 3);
  assert.equal(bk.beastsMet({ chapter: 2, inForest: true, trailOf: 2, trail: 3 }).length, 8); // волк и гоблины пройдены
  for (const x of bk.BEASTS) assert.ok(require('node:fs').existsSync(`${__dirname}/img/${x.pic}.webp`), x.pic);
});

test('у клеток поля нет scale/rotate в CSS: они сдвигают позицию из transform (туман съезжал от фишек)', () => {
  const css = require('node:fs').readFileSync(`${__dirname}/index.html`, 'utf8');
  const rules = [...css.matchAll(/^\s*(\.fog|\.p|#board > \*)\s*\{([^}]*)\}/gm)];
  assert.ok(rules.length >= 2);
  for (const [, sel, body] of rules) assert.ok(!/(^|;)\s*(scale|rotate)\s*:/.test(body), `${sel}: ${body}`);
});

test('салют: после победы оставшиеся ходы (не больше 10) становятся стрелами, поле остаётся полным, собранное идёт в поручения', () => {
  let n = 7;
  const g = g3.createGame({ moves: 14, colors: 4, goals: { лист: 1 } }, () => (n = (n * 16807) % 2147483647) / 2147483647);
  g.goals['лист'] = 0;
  const before = Object.values(g.got).reduce((a, b) => a + b, 0);
  const frames = g3.salute(g);
  assert.equal(g.left, 14);
  assert.equal(g.moves, 0);
  assert.equal(frames.filter((f) => f.type === 'salute').length, 10);
  assert.ok(g.cells.every(Boolean));
  assert.ok(Object.values(g.got).reduce((a, b) => a + b, 0) >= before + 10 * 7);
  assert.equal(g3.status(g), 'win');
});

test('письма помнят выбор игрока: у каждого варианта своё письмо, без выбора – общее', () => {
  const bk = require('./book.js');
  for (const l of bk.LETTERS.filter((x) => x.by)) {
    const q = st.CHAPTERS[l.ch].quests.find((x) => x.id === l.on);
    assert.ok(q, l.on);
    assert.equal(l.by.length, q.options.length, l.on);
    l.by.forEach((t, i) => assert.equal(bk.letterText({ done: { [l.on]: i } }, l), t));
    assert.equal(bk.letterText({ done: {} }, l), l.text);
  }
});

test('подарки ставятся парой: две стрелы и сфера к ним – соседи, комбинация доступна сразу', () => {
  let n = 3;
  const rng = () => (n = (n * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 20; k++) {
    const g = g3.createGame({ moves: 10, colors: 5, goals: { лист: 5 } }, rng);
    g3.placeNear(g, ['ракета-', 'ракета|', 'бомба'], rng);
    const sp = g.cells.map((p, i) => i).filter((i) => g3.BONUSES.includes(g.cells[i].kind));
    const near = (a, b) => Math.abs((a % 7) - (b % 7)) + Math.abs(Math.floor(a / 7) - Math.floor(b / 7)) === 1;
    assert.ok(sp.length >= 3);
    assert.ok(sp.every((a) => sp.some((b) => near(a, b))), String(sp));
  }
});

// Поводы заглянуть каждый день (daily.js).
test('живые дела: только в пройденной деревне, раз в день, реплики по кругу, подарок не копится', () => {
  const dl = require('./daily.js');
  const s = { chapter: 2, done: {} };
  assert.equal(dl.deedCan(s, 2, 10, false), false); // своя деревня ещё строится
  assert.equal(dl.deedCan(s, 3, 10, false), false); // до Затона не дошли
  const a = dl.deedDo(s, 0, 10, false);
  assert.ok(a.gift && s.deedGift);
  assert.equal(dl.deedDo(s, 0, 10, false), null); // второй раз за день – нет
  const b = dl.deedDo(s, 1, 10, false); // другая деревня в тот же день – можно, но подарок ещё не потрачен
  assert.equal(b.gift, false);
  const c = dl.deedDo(s, 0, 11, false);
  assert.notDeepEqual(c.line, a.line);
  for (const d of dl.DEEDS) assert.ok(st.CHAPTERS[d.ch].places[d.place], d.title);
});

test('осколок тумана: после главы 3, раз в день, проигрыш ничего не тратит, имена по порядку', () => {
  const dl = require('./daily.js');
  assert.equal(dl.shardCan({ chapter: 2 }, 5), false);
  const s = { chapter: 3 };
  assert.equal(dl.shardDone(s, 5, false), null);
  assert.ok(dl.shardCan(s, 5));
  const first = dl.shardDone(s, 5, true);
  assert.equal(first.entry, dl.NAMELESS[0]);
  assert.equal(dl.shardCan(s, 5), false);
  assert.equal(dl.shardDone(s, 6, true).entry, dl.NAMELESS[1]);
  for (const level of dl.SHARD_LEVELS) assert.equal(level.goals['туман'], level.map.join('').split('f').length - 1);
});

test('серия побед: лесенка стрела – сфера – светлячок, проигрыш гасит без штрафа', () => {
  const dl = require('./daily.js');
  const s = {};
  assert.equal(dl.streakGift(s), null);
  const got = [];
  for (let k = 0; k < 4; k++) { dl.streakEnd(s, true); got.push(dl.streakGift(s)[0]); }
  assert.deepEqual(got, ['ракета-', 'бомба', 'светлячок', 'светлячок']);
  dl.streakEnd(s, false);
  assert.equal(dl.streakGift(s), null);
});

test('заходы: каждый 3-й – кристалл, каждый 7-й – открытка, пропуск дней не обнуляет', () => {
  const dl = require('./daily.js');
  const s = {};
  const got = [1, 2, 5, 9, 9, 20, 30, 31].map((day) => dl.visitDay(s, day));
  assert.deepEqual(got.map((x) => (x ? (x.card ? 'card' : 'gift') : '-')), ['-', '-', 'gift', '-', '-', '-', 'gift', 'card']);
  assert.deepEqual(s.visitGift, ['кристалл']);
  assert.deepEqual(dl.dayGifts({ mossGift: 1, deedGift: 1 }, true), ['deedGift']);
});

// Новые враги (docs/враги-и-магия.md, таблица орды).
const fight = (map, enemy, goals) => g3.createGame({ moves: 30, colors: 5, goals, map, enemy }, seeded(5));
const strikes = (frames, act) => frames.filter((f) => f.type === 'attack').flatMap((f) => f.struck).filter((x) => x[2] === act);
const EMPTY = ['.......', '.......', '.......', '.......', '.......', '.......', '.......', '.......'];
const one = (rows, r, text) => rows.map((x, i) => (i === r ? text : x));

test('лучник прибивает две фишки на два хода, паутина держит, пока рядом не сложат ряд', () => {
  const g = fight(one(EMPTY, 0, '...e...'), { hp: 5, every: 1, act: 'стрела' }, { враг: 5 });
  const hit = strikes(g3.play(g, ...g3.allMoves(g)[0]), 'стрела').map(([, j]) => j);
  assert.equal(hit.length, 2);
  hit.forEach((j) => assert.equal(g.cells[j].pin, 2));
  const j = hit.find((k) => g.cells[k].kind !== 'враг' && g3.near(k, k + 1));
  assert.ok(!g3.allMoves(g).some(([a, b]) => hit.includes(a) || hit.includes(b))); // прибитые не двигаются
  // паутина: фишка в ряд не складывается, ряд рядом её освобождает
  const w = make(put(put(plain(), 7, 'ккгxяол'), 6, 'оякогло'));
  w.cells[42] = { ...w.cells[42], web: true }; // над рядом 49–51
  assert.equal(g3.canSwap(w, 42, 43), false);
  g3.play(w, 44, 51);
  assert.ok(w.cells.every((p) => !p.web));
});

test('якоря держат щит над вожаком: пока стоит хоть один, силы не уходят', () => {
  const g = fight(one(one(EMPTY, 3, '..aea..'), 7, '.......'), { hp: 6, every: 99 }, { враг: 6, якорь: 2 });
  const e = g.cells.findIndex((p) => p.kind === 'враг');
  g3.resolve(g, [e], []); // удар прямо по вожаку
  assert.equal(g.cells[e].hp, 6);
  g.cells = g.cells.map((p) => (g3.BLOCKERS.includes(p.kind) && p.kind.startsWith('якорь') ? g3.piece('лист') : p));
  g3.resolve(g, [e], []);
  assert.ok(!g.cells[e] || g.cells[e].hp < 6);
});

test('тролль 2×2: удар по телу бьёт тролля один раз за взрыв, тело уходит вместе с ним', () => {
  const g = fight(one(EMPTY, 6, '..T....'), { hp: 2, every: 99 }, { враг: 2 });
  assert.deepEqual([44, 45, 51, 52].map((i) => g.cells[i].kind), ['враг', 'тело', 'тело', 'тело']);
  g3.resolve(g, [45, 51, 52], []);
  assert.equal(g.goals['враг'], 1);
  g3.resolve(g, [52], []);
  assert.equal(g.goals['враг'], 0);
  assert.ok(g.cells.every((p) => p && p.kind !== 'тело' && p.kind !== 'враг'));
});

test('вороны уносят бонус, как гоблин', () => {
  const g = fight(one(EMPTY, 0, '...e...'), { hp: 5, every: 1, act: 'вороны' }, { враг: 5 });
  g.cells[40] = g3.piece('бомба');
  const frames = g3.play(g, ...g3.allMoves(g).find(([a, b]) => a !== b && a !== 40 && b !== 40));
  assert.equal(strikes(frames, 'вороны').length, 1);
});

test('мешок: падает с полем, взрыв его не трогает, на нижнем ряду ложится в цель', () => {
  const rows = put(plain(), 3, 'ког-лко'); // стрела в ряду 3, мешок над ней
  const g = make(rows, { goals: { мешок: 1 } });
  g.cells[17] = g3.piece('мешок'); // ряд 2, столбец 3
  g3.play(g, 24, 24); // стрела сносит ряд 3 – мешок падает на 1 клетку, но цел
  assert.equal(g.cells[24].kind, 'мешок');
  const low = make(plain(), { goals: { мешок: 1 } });
  low.cells[45] = g3.piece('мешок'); // ряд 6
  low.cells[52] = g3.piece('ракета-'); // под ним стрела в нижнем ряду
  g3.play(low, 52, 52);
  assert.equal(low.goals['мешок'], 0);
  assert.ok(low.cells.every((p) => p && p.kind !== 'мешок'));
  // под мешком на картах уровней нет помех: иначе он застрянет не по вине игрока
  LEVELS.forEach((level, n) => {
    const map = (level.map || []).join('');
    [...map].forEach((ch, i) => { if (ch === 'v') for (let j = i + 7; j < 56; j += 7) assert.ok(!'xgbrladTew'.includes(map[j]), `мешок ${n + 1}`); });
    assert.equal((level.goals['мешок'] || 0), map.split('v').length - 1, `мешок ${n + 1}`);
  });
});
