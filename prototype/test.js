// Запуск: node --test
const test = require('node:test');
const assert = require('node:assert');
const g = require('./game.js');

const sourceOf = (chain) => Number(Object.keys(g.SOURCES).find((i) => g.SOURCES[i] === chain));
const toTask = (s) => { while (g.step(s).type !== 'task') g.advance(s); };

function findPair(s) {
  for (let a = 0; a < g.SIZE; a++) {
    if (!s.cells[a] || s.cells[a][1] === '5') continue;
    const b = s.cells.indexOf(s.cells[a], a + 1);
    if (b > 0) return [a, b];
  }
  return null;
}

// Делает ровно один предмет нужного уровня.
function make(s, item) {
  const n = Number(item[1]);
  if (n === 1) return g.tapSource(s, sourceOf(item[0]));
  const a = make(s, item[0] + (n - 1));
  const b = make(s, item[0] + (n - 1));
  assert.equal(g.drop(s, a, b), 'merge');
  return b;
}

test('глава проходится за 208 нажатий и 188 слияний', () => {
  const s = g.newState();
  while (g.step(s).type !== 'final') {
    const st = g.step(s);
    if (st.type === 'say') g.advance(s);
    else if (st.type === 'pick') g.choose(s, 0);
    else {
      assert.equal(g.canDeliver(s), false);
      st.need.forEach((n) => make(s, n));
      assert.equal(g.deliver(s), true);
    }
  }
  assert.deepEqual([s.taps, s.merges], [208, 188]);
  assert.equal(s.cells.filter(Boolean).length, 0);
});

test('заполненное поле не заходит в тупик при случайной игре', () => {
  let full = 0;
  for (let game = 0; game < 300; game++) {
    const s = g.newState();
    s.step = g.STEPS.findIndex((x) => x.place === 2 && x.type === 'task');
    for (let i = 0; i < 400; i++) {
      const src = [26, 27, 28][Math.floor(Math.random() * 3)];
      if (g.tapSource(s, src) !== 'full') continue;
      full++;
      const pair = findPair(s);
      if (pair) assert.equal(g.drop(s, ...pair), 'merge');
      else {
        const top = s.cells.findIndex((c) => c && c[1] === '5');
        assert.ok(top >= 0, 'тупик: нет ни пары, ни предмета 5 уровня');
        g.release(s, top);
      }
    }
  }
  assert.ok(full > 0);
});

test('нельзя: чужой предмет, туман, источник, слияние 5 уровня', () => {
  const s = g.newState();
  toTask(s);
  s.cells[10] = 'Д1'; s.cells[11] = 'Т1'; s.cells[12] = 'Д5'; s.cells[13] = 'Д5';
  for (const [a, b] of [[10, 11], [10, 0], [10, 26], [12, 13], [10, 10], [20, 10]]) {
    const before = JSON.stringify(s.cells);
    assert.equal(g.drop(s, a, b), null);
    assert.equal(JSON.stringify(s.cells), before);
  }
});

test('туман исчезает только рядом со слиянием по стороне', () => {
  const s = g.newState();
  s.cells[10] = 'Д1'; s.cells[11] = 'Д1';
  g.drop(s, 10, 11);
  assert.equal(s.fog.includes(6), false);
  assert.equal(s.fog.length, 7);
});

test('очаг закрыт на мосту и открыт в таверне', () => {
  const s = g.newState();
  assert.equal(g.tapSource(s, 28), 'locked');
  s.step = g.STEPS.findIndex((x) => x.place === 1);
  assert.equal(typeof g.tapSource(s, 28), 'number');
});
