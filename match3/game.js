// Правила «три в ряд». Без DOM: этот же файл проверяет test.js.
const COLS = 7;
const ROWS = 8;
const SIZE = COLS * ROWS;
const COLORS = ['ягода', 'лист', 'капля', 'огонёк', 'гриб'];

// Фишка: { id, kind }, где kind – цвет из COLORS, помеха из BLOCKERS, 'ракета-', 'ракета|' или 'бомба'.
// Помехи не двигаются игроком и снимаются рядом вплотную или взрывом. Голем просыпается от первого удара (голем1) и уходит от второго.
// Бродяга после каждого хода переходит на соседнюю клетку.
const BLOCKERS = ['терновник', 'голем', 'голем1', 'бродяга'];
const ON_MAP = { x: 'терновник', g: 'голем', w: 'бродяга' };
let nextId = 1;
const piece = (kind) => ({ id: nextId++, kind });
const isColor = (p) => !!p && COLORS.includes(p.kind);
const isSpecial = (p) => !!p && (p.kind.startsWith('ракета') || p.kind === 'бомба');
const isBlocker = (p) => !!p && BLOCKERS.includes(p.kind);
const col = (i) => i % COLS;
const row = (i) => Math.floor(i / COLS);
const near = (a, b) => Math.abs(col(a) - col(b)) + Math.abs(row(a) - row(b)) === 1;
const ALL = [...Array(SIZE).keys()];

function createGame(level, rng = Math.random) {
  const map = (level.map || []).join('');
  const g = {
    cells: ALL.map((i) => (ON_MAP[map[i]] ? piece(ON_MAP[map[i]]) : null)),
    fog: ALL.filter((i) => map[i] === 'f'),
    goals: { ...level.goals },
    moves: level.moves,
    colors: COLORS.slice(0, level.colors),
    got: {},
    rng,
  };
  const empty = ALL.filter((i) => !g.cells[i]);
  do {
    for (const i of empty) g.cells[i] = piece(randomColor(g));
  } while (findGroups(g.cells).length || !findMove(g));
  return g;
}

const randomColor = (g) => g.colors[Math.floor(g.rng() * g.colors.length)];

// Ряды от трёх; пересекающиеся ряды одного цвета – одна группа.
function findGroups(cells) {
  const runs = [];
  const scan = (line, dir) => {
    let start = 0;
    for (let k = 1; k <= line.length; k++) {
      const a = cells[line[start]];
      const b = cells[line[k]];
      if (k < line.length && isColor(a) && b && b.kind === a.kind) continue;
      if (isColor(a) && k - start >= 3) runs.push({ cells: line.slice(start, k), dir, longest: k - start, kind: a.kind });
      start = k;
    }
  };
  for (let r = 0; r < ROWS; r++) scan(ALL.filter((i) => row(i) === r), '-');
  for (let c = 0; c < COLS; c++) scan(ALL.filter((i) => col(i) === c), '|');

  const groups = [];
  for (let run of runs) {
    for (let i = groups.length - 1; i >= 0; i--) {
      const other = groups[i];
      if (other.kind !== run.kind || !other.cells.some((c) => run.cells.includes(c))) continue;
      groups.splice(i, 1);
      run = {
        cells: [...new Set([...run.cells, ...other.cells])],
        dir: '+',
        longest: Math.max(run.longest, other.longest),
        kind: run.kind,
      };
    }
    groups.push(run);
  }
  return groups;
}

function blast(p, i) {
  if (!isSpecial(p)) return [];
  if (p.kind === 'ракета-') return ALL.filter((j) => row(j) === row(i));
  if (p.kind === 'ракета|') return ALL.filter((j) => col(j) === col(i));
  return ALL.filter((j) => Math.abs(col(j) - col(i)) <= 2 && Math.abs(row(j) - row(i)) <= 2);
}

function reward(group) {
  if (group.longest >= 5 || group.dir === '+') return 'бомба';
  if (group.longest === 4) return group.dir === '-' ? 'ракета|' : 'ракета-';
  return null;
}

function count(g, key) {
  g.got[key] = (g.got[key] || 0) + 1;
  if (g.goals[key]) g.goals[key]--;
}

const frame = (g, type) => ({ type, cells: [...g.cells], fog: [...g.fog], goals: { ...g.goals }, moves: g.moves });

// Взрывает seeds и все ряды, роняет фишки и повторяет, пока есть что убирать.
function resolve(g, seeds, focus) {
  const frames = [];
  for (;;) {
    const groups = findGroups(g.cells);
    const matched = groups.flatMap((x) => x.cells);
    const hit = new Set([...seeds, ...matched]);
    if (!hit.size) return frames;
    for (const i of hit) blast(g.cells[i], i).forEach((j) => hit.add(j));
    for (const i of matched) ALL.filter((j) => near(i, j) && isBlocker(g.cells[j])).forEach((j) => hit.add(j));

    for (const i of hit) {
      if (g.cells[i].kind === 'голем') {
        g.cells[i] = piece('голем1');
        continue;
      }
      count(g, g.cells[i].kind === 'голем1' ? 'голем' : g.cells[i].kind);
      g.cells[i] = null;
      if (g.fog.includes(i)) {
        g.fog = g.fog.filter((f) => f !== i);
        count(g, 'туман');
      }
    }
    for (const x of groups) {
      const kind = reward(x);
      if (!kind) continue;
      const at = focus.find((i) => x.cells.includes(i)) ?? x.cells[Math.floor(x.cells.length / 2)];
      g.cells[at] = piece(kind);
      if (kind !== 'бомба') count(g, 'ракета');
    }
    frames.push(frame(g, 'clear'));

    for (let c = 0; c < COLS; c++) {
      const column = ALL.filter((i) => col(i) === c);
      const kept = column.map((i) => g.cells[i]).filter(Boolean);
      while (kept.length < ROWS) kept.unshift(piece(randomColor(g)));
      column.forEach((i, r) => { g.cells[i] = kept[r]; });
    }
    frames.push(frame(g, 'fall'));
    seeds = [];
    focus = [];
  }
}

function swapped(cells, a, b) {
  const copy = [...cells];
  [copy[a], copy[b]] = [copy[b], copy[a]];
  return copy;
}

function canSwap(g, a, b) {
  if (!near(a, b) || isBlocker(g.cells[a]) || isBlocker(g.cells[b])) return false;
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

// Ход: обмен соседних клеток или нажатие на ракету/бомбу (a === b).
// Возвращает кадры для анимации или null, если ход невозможен.
function play(g, a, b) {
  if (status(g) !== 'play') return null;
  if (a === b ? !isSpecial(g.cells[a]) : !canSwap(g, a, b)) return null;
  g.moves--;
  g.cells = swapped(g.cells, a, b);
  const frames = [frame(g, 'swap')];
  frames.push(...resolve(g, [...new Set([a, b])].filter((i) => isSpecial(g.cells[i])), [b, a]));
  if (status(g) === 'play' && wander(g)) frames.push(frame(g, 'wander'));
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

function status(g) {
  if (Object.values(g.goals).every((n) => n === 0)) return 'win';
  return g.moves > 0 ? 'play' : 'lose';
}

if (typeof module !== 'undefined') {
  module.exports = { COLS, ROWS, SIZE, COLORS, piece, isBlocker, createGame, findGroups, allMoves, play, shuffle, status };
}
