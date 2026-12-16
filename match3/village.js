// Собирает места деревни текущей главы и лесную тропу из картинок. look – выбранные варианты { id квеста: номер }, extra – выполненные поручения.
// x – середина, y – низ, w – ширина. Высота берётся из пропорций файла.
const pic = (name, x, y, w, more = '') => `<image href="img/${name}.webp" x="${x - w / 2}" y="${y - 300}" width="${w}" height="300" preserveAspectRatio="xMidYMax meet" ${more}/>`;

function drawPlace(place, look, extra) {
  const has = (id) => look[id] !== undefined;
  const one = (id, variants) => (has(id) ? variants[look[id]] : '');
  const ids = QUESTS.filter((q) => q.place === place).map((q) => q.id);
  const gray = 1 - ids.filter(has).length / ids.length;

  const art = [[
    () => `${one('lights', ['', '', [[168, 262, 34], [232, 250, 28], [214, 284, 40]].map(([x, y, w]) => pic('lily', x, y, w)).join('')])}
      ${extra.includes('boat') ? pic('boat', 196, 292, 62) : ''}
      ${has('deck') ? pic('deck' + look.deck, 207, 236, 176) : ''}
      ${has('rails') ? pic('rails' + look.rails, 207, 198, 166) : ''}
      ${one('lights', [pic('crystal', 118, 226, 22) + pic('crystal', 298, 226, 22), pic('garland', 207, 206, 196), ''])}
      ${one('builder', [pic('board', 338, 262, 62) + '<text x="338" y="222" font-size="11" fill="#3b2616" text-anchor="middle">ЙОРВЕН</text>', pic('notes', 207, 128, 120)])}
      ${pic(extra.includes('scarf') ? 'moh-scarf' : 'moh', 78, 262, 46)}
      ${typeof mossCan === 'function' && mossCan(mossDay()) ? '<circle class="mohfly" cx="62" cy="244" r="5"/>' : ''}
      ${has('supper') ? '' : pic('pp_faelan', 32, 298, 48)}`,

    () => `${has('roof') ? pic('roof' + look.roof, 200, 226, 206) : pic('roof2', 200, 226, 206, 'opacity=".4" style="filter:grayscale(1)"')}
      ${has('sign') ? pic('sign' + look.sign, 330, 234, 62) : ''}
      ${extra.includes('flowers') ? pic('flowers', 290, 250, 54) : ''}
      ${one('tables', [pic('table0', 118, 276, 112), pic('table1', 92, 268, 62) + pic('table1', 166, 282, 62), pic('table2', 92, 268, 62) + pic('table2', 166, 282, 62)])}
      ${one('supper', [pic('chair', 246, 284, 32), look.tables ? pic('cups', 92, 224, 40) + pic('cups', 166, 238, 40) : pic('cups', 118, 236, 44)])}
      ${has('supper') ? pic('pp_faelan_sit', 38, 298, 62) + pic('pp_ivenna_sit', 348, 296, 62) : pic('pp_ivenna', 355, 294, 35)}`,

    () => `${has('ground') ? pic('ground' + look.ground, 200, 280, 250) : ''}
      ${has('tree') ? pic('tree' + look.tree, 168, 224, 108) : ''}
      ${has('center') ? pic('center' + look.center, 232, 270, 84) : ''}
      ${one('memory', [pic('stone', 128, 274, 44), pic('lamp', 128, 274, 30)])}
      ${pic('pp_liel', 338, 290, 37)}`,
  ], [
    () => `${has('sails') ? pic('sails' + look.sails, 123, 99, 72) : ''}
      ${one('storm', ['', pic('vane', 123, 58, 24)])}
      ${one('flags', [pic('bunting', 168, 128, 110), pic('ribbons', 212, 142, 24)])}
      ${has('flight') ? pic('dragon1', 318, 128, 66) : ''}
      ${has('quern') ? pic('quern' + look.quern, 122, 270, 70) : ''}
      ${one('storm', [pic('boot', 290, 288, 64), ''])}
      ${extra.includes('sheaf') ? pic('sheaf', 58, 292, 58) : ''}
      ${pic('pp_bran', 205, 270, 44)}`,

    () => `${has('bsign') ? pic('bsign' + look.bsign, 176, 168, 38) : ''}
      ${has('oven') ? pic('oven' + look.oven, 292, 252, 64) : ''}
      ${has('btable') ? pic('btable' + look.btable, 205, 286, [110, 70, 100][look.btable]) : ''}
      ${one('feast', [pic('bread', 202, 240, 40), pic('pie', 205, 238, 44)])}
      ${extra.includes('flour') ? pic('flour', 95, 288, 36) : ''}
      ${extra.includes('jug') ? pic('jug', 340, 294, 40) : ''}
      ${pic('pp_mira', 44, 294, 46)}`,

    () => `${has('hay') ? pic('hay' + look.hay, 200, 174, 110) : ''}
      ${has('flight') ? pic('dragon1', 205, 192, 150) : pic('dragon0', 296, 294, 120)}
      ${has('bands') ? pic('band' + look.bands, 72, 276, 50) : ''}
      ${has('kite') ? pic('kite' + look.kite, has('flight') ? 330 : 110, has('flight') ? 92 : 292, 44) : ''}
      ${pic('pp_sim', 205, 294, 40)}`,
  ], [
    // Глава 3, Звонград. Верёвка через площадь нарисована на фоне 51, поэтому «снять» её пока не видно.
    () => `${has('lanterns') ? pic('lights' + look.lanterns, 200, 112, 150) : ''}
      ${has('plates') ? pic('plate' + look.plates, 37, 176, 30) + pic('plate' + look.plates, 365, 176, 30) : ''}
      ${one('rope', ['', pic('rope1', 212, 216, 150)])}
      ${has('stall') ? pic('tea' + look.stall, 108, 288, 118) : ''}
      ${extra.includes('tea') ? pic('basket', 300, 290, 50) : ''}
      ${has('stall') ? pic('pp_shroom', 176, 294, 34) : ''}
      ${pic('pp_nisa', 330, 296, 30)}`,

    () => `${has('forge') ? pic('forge' + look.forge, 140, 200, 50) : ''}
      ${has('tower') ? pic('door' + look.tower, 256, 128, 18) : ''}
      ${has('tongue') ? pic('tongue' + look.tongue, 300, 214, 14) : ''}
      ${one('oldbell', [pic('bell_new', 342, 288, 62), pic('bell_old', 342, 288, 74)])}
      ${extra.includes('copper') ? pic('ladle', 205, 290, 46) : ''}
      ${has('oldbell') ? pic('pp_gorn_sit', 64, 298, 46) : pic('pp_gorn', 64, 296, 34)}`,

    // Кукольный квартал, лист 56.
    () => `${has('stage') ? pic('stage' + look.stage, 200, 262, 120) : ''}
      ${has('strings') ? pic('strings' + look.strings, 118, 236, 52) : ''}
      ${has('oldman') ? pic('oldman' + look.oldman, 300, 276, 52) : ''}
      ${one('dance', [pic('minibell', 352, 284, 36), pic('pinwheels', 352, 284, 40)])}
      ${has('dance') ? pic('dancers', 200, 232, 46) : ''}
      ${has('dance') ? pic('pp_tilda_sit', 56, 298, 50) : pic('pp_tilda', 56, 296, 26)}
      ${has('strings') ? pic('pp_yan', 262, 298, 28) : ''}`,

    // Городской архив, лист 58. Книга имён пустая до чернил, светится после записи о празднике.
    () => `${has('shelves') ? pic('shelf' + look.shelves, 88, 286, 120) : ''}
      ${has('ink') ? pic('ink' + look.ink, 304, 188, 16) : ''}
      ${has('shelves') ? pic(has('record') ? 'book2' : has('ink') ? 'book1' : 'book0', 266, 190, has('ink') ? 58 : 40) : ''}
      ${has('feast3') ? pic('bunting', 200, 120, 170) + pic('readlamp', 330, 280, 30) : ''}
      ${extra.includes('quills') ? pic('quills', 300, 290, 34) : ''}
      ${has('feast3') ? pic('pp_kids', 200, 298, 60) : ''}`,
  ], [
    // Глава 4, Затон: причал (листы 79–80), дома на сваях (81–82), остров с ивой (83–84). Жители – лист 78.
    () => `${extra.includes('floats') ? pic('flatboat', 150, 150, 70) : ''}
      ${has('nets') ? pic('net' + look.nets, 52, 206, 84) : ''}
      ${has('lilies') ? [[300, 182, 40], [250, 164, 30], [346, 156, 28]].map(([x, y, w]) => pic('wlight' + look.lilies, x, y, w)).join('') : ''}
      ${has('pier') ? pic('pdeck' + look.pier, 200, 298, 180) : ''}
      ${has('notch') ? pic('notchpost', 352, 268, 40) : ''}
      ${extra.includes('catch') ? pic('fishbasket', 270, 296, 50) : ''}
      ${has('home') ? '' : pic('taven', 98, 298, 34)}`,

    () => `${has('reeds') ? pic('sroof' + look.reeds, 95, 120, 96) : ''}
      ${has('stitch') ? pic('embroid' + look.stitch, 122, 166, 34) : ''}
      ${has('hearth') ? pic('hearth' + look.hearth, 250, 228, 70) : ''}
      ${one('palisade', [pic('fence0', 345, 262, 90), pic('fence1', 345, 262, 80), pic('bellpost', 350, 262, 46)])}
      ${pic('oda', 205, 252, 28)}
      ${pic('olh', 300, 264, 30)}`,

    () => `${one('willow', [pic('wprop', 150, 215, 50), pic('wring', 205, 222, 90), pic('wlilies', 260, 215, 60)])}
      ${has('ferry') ? pic('wboat' + look.ferry, 300, 262, 100) : ''}
      ${one('kin', [pic('wdrawing', 90, 290, 60), pic('wnotches', 90, 290, 64), pic('wwreath', 90, 290, 52)])}
      ${pic('kaira', 175, 298, 34)}`,
  ], [
    // Глава 5, замок: залы 96–100. После выбора спутника в окне залы проступает деревня («живые окна», рама – лист 128).
    () => `${has('olhletter') ? win('bridge', 290, 176, 46) + pic('vedan_write', 112, 292, 46) : ''}`,
    () => `${has('letters') ? win('mills', 104, 206, 60) : ''}`,
    () => `${has('castlebell') ? win('market', 200, 168, 46) : ''}`,
    () => `${has('rattle') ? win('pier', 200, 196, 40) : ''}`,
    () => `${has('yorven') ? pic('yorven2', 186, 272, 50) + pic('skarn_fallen', 318, 292, 86) + pic('shanti_cat', 104, 296, 40)
      : pic('yorven0', 186, 266, 50) + (has('ascend') ? pic('skarn_stand', 312, 290, 52) : '')}`,
  ]][CHAPTER][place]();
  // Над местом есть полоса неба (фон *_tall, 400×400). Рамка 4:3 срезает её по низу, на вытянутых экранах рамка квадратная и небо видно.
  // Обычный фон лежит поверх с мягким верхним краем: если высокий нарисован чуть иначе, стыка не видно, а предметы стоят как раньше.
  const back = VILLAGE.backs[place];
  return `<svg class="tall" viewBox="0 -100 400 400" preserveAspectRatio="xMidYMax slice" role="img" aria-label="${PLACES[place]}" style="filter:grayscale(${gray * 0.9}) brightness(${1 - gray * 0.15})">
    <defs><linearGradient id="fadeTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#fff"/></linearGradient><mask id="soft"><rect width="400" height="300" fill="url(#fadeTop)"/></mask></defs>
    <image href="img/${back}_tall.webp" y="-100" width="400" height="400"/><image href="img/${back}.webp" width="400" height="300" mask="url(#soft)"/>${art}</svg>`;
}

// Окно с видом на деревню: фон места внутри прозрачной рамы window (600×999), x – середина, y – низ.
function win(back, x, y, w) {
  const h = (w * 999) / 600, left = x - w / 2, top = y - h;
  return `<image href="img/${back}.webp" x="${left + w * 0.15}" y="${top + h * 0.1}" width="${w * 0.7}" height="${h * 0.76}" preserveAspectRatio="xMidYMid slice"/>${pic('window', x, y, w)}`;
}

// Карта тропы: очищенные камни светятся, Мох сидит на текущей остановке.
const STOPS = [
  [[410, 972], [515, 866], [255, 752], [560, 616], [296, 502], [584, 382], [264, 292], [462, 240]],
  [[413, 997], [289, 798], [344, 674], [509, 550], [440, 481], [481, 330], [385, 261], [413, 206]],
  [[302, 1018], [412, 944], [582, 903], [275, 807], [266, 559], [587, 610], [596, 330], [247, 170], [431, 105]], // map3: точки у камней, костра, пня и доспеха
  [[131, 1272], [426, 1189], [378, 914], [522, 564], [337, 385], [151, 323], [557, 192]], // map4: камень, носильщики, гать, хутор, два камня, ворота
];
const MAPS = ['map', 'map2', 'map3', 'map4'];
const MAP_H = [1100, 1100, 1100, 1466]; // высота карты при ширине 825: map4 нарисована 9:16 и не обрезается
// Где стоит Мох на остановке i: у камня чуть сбоку, на встрече – на метке.
function mohAt(i) {
  const [x, y] = STOPS[s.trailOf || 0][i];
  const k = 0.55 + Math.min(y, 1100) / 2000;
  return [x + (path(s)[i].level ? (i ? 70 : -70) * k : 0), y + 24 * k, k];
}

// from – остановка, откуда Мох идёт: он рисуется там, а index.html снимает сдвиг, и CSS ведёт его к новой.
function drawTrail(now, from = null) {
  const trail = path(s), stops = STOPS[s.trailOf || 0];
  const points = stops.map(([x, y], i) => {
    const k = 0.55 + Math.min(y, 1100) / 2000;
    const here = i === now ? `<circle class="here" cx="${x}" cy="${y - (trail[i].level ? 10 : 0) * k}" r="${(trail[i].level ? 60 : 34) * k}"/>` : ''; // куда идти сейчас
    if (trail[i].level) return `${here}${i < now ? `<circle cx="${x}" cy="${y - 25 * k}" r="${62 * k}" fill="#ffd98a" opacity=".6"/>` : ''}${pic(i < now ? 'ward1' : 'ward0', x, y + 18 * k, (i < now ? 70 : 84) * k)}`;
    if (!trail[i].choices && !trail[i].rest) return '';
    return `${here}<circle cx="${x}" cy="${y}" r="${24 * k}" fill="${i < now ? '#f0b54a' : '#2c3b3a'}" stroke="#fff3cf" stroke-width="4"/><text x="${x}" y="${y + 11 * k}" font-size="${32 * k}" fill="${i < now ? '#1d2829' : '#fff3cf'}" text-anchor="middle">${i < now ? '✓' : '?'}</text>`;
  }).join('');
  const [x, y, k] = mohAt(now);
  const [x0, y0] = from === null ? [x, y] : mohAt(from);
  const h = MAP_H[s.trailOf || 0];
  return `<svg viewBox="0 0 825 ${h}" role="img" aria-label="Карта: ${trail.name}"><image href="img/${MAPS[s.trailOf || 0]}.webp" width="825" height="${h}"/>${points}<g class="walker" style="transform:translate(${x0 - x}px,${y0 - y}px)">${pic('moh', x, y, 96 * k)}</g></svg>`;
}

// Встреча крупным планом.
function drawMeeting(name, back = 'meeting', w = 88) {
  return `<svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" role="img" aria-label="${path(s)[s.trail].title}"><image href="img/${back}.webp" width="400" height="300"/>${name ? pic(name, w > 100 ? 280 : 240, w > 100 ? 290 : 264, w) : ''}${pic('moh', 140, 278, 62)}</svg>`;
}
