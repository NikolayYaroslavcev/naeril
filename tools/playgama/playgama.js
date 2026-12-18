// Playgama Bridge: связь игры с SDK. Подключает только сборка tools/playgama/build.py, сразу после SDK в <head>;
// скрипты игры там помечены type="text/x-game" и запускаются отсюда, после bridge.initialize() (порядок запуска Bridge).
// Сохранение – только через bridge.storage (ключ игры перенаправлен), язык – bridge.platform.language,
// звук и пауза – события площадки, межстраничная реклама – при возврате с уровня в деревню (window.CG.between),
// ролик за награду – по желанию игрока (window.CG.rewarded).
(() => {
  const KEY = 'poka-pomnyat-match3', PG = 'naeril-save'; // PG – ключ в bridge.storage: другой, ведь Bridge сам может писать в localStorage
  const root = document.documentElement;
  root.classList.add('pg-wait'); // до game_ready игры не видно: площадка показывает свою загрузку
  const style = document.createElement('style');
  style.textContent = 'html.pg-wait body { visibility: hidden; }';
  document.head.append(style);

  // Сохранение: весь прогресс – одна строка под KEY. Читаем один раз при запуске, пишем не чаще раза в 3 с
  // и сразу при сворачивании, чтобы не дёргать хранилище на каждый ход.
  const P = Storage.prototype, get = P.getItem, set = P.setItem, del = P.removeItem;
  let saved = null, timer = 0;
  const flush = () => { clearTimeout(timer); timer = 0; bridge.storage.set([PG], [saved]).catch((e) => console.error(e)); };
  P.getItem = function (k) { return k === KEY ? saved : get.call(this, k); };
  P.setItem = function (k, v) {
    if (k !== KEY) return set.call(this, k, v);
    saved = String(v);
    if (!timer) timer = setTimeout(flush, 3000);
  };
  P.removeItem = function (k) {
    if (k !== KEY) return del.call(this, k);
    saved = null; clearTimeout(timer); timer = 0;
    bridge.storage.delete([PG]).catch((e) => console.error(e));
  };
  document.addEventListener('visibilitychange', () => { if (document.hidden && timer) flush(); });

  // Отметки уровня для игры (GP в index.html) и место для рекламы: игрок вернулся с уровня в деревню.
  // Как часто показывать, решает Bridge (не чаще раза в 60 с); первый возврат – после обучающего уровня – без рекламы.
  // Для каталога Playgama нужно 0,5 показа на игру, поэтому не позже второго возврата.
  let back = 0;
  window.CG = {
    gameplay() {},
    between() { if (++back > 1) bridge.advertisement.showInterstitial('level_completed'); },
  };

  // Скрипты игры стоят в документе после этого файла: ищем их, когда разбор документа закончен.
  const parsed = new Promise((ok) => document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', ok) : ok());
  let scripts = [];
  const run = (el, i) => new Promise((done, fail) => {
    const s = document.createElement('script');
    if (el.dataset.src) { s.src = el.dataset.src; s.onload = done; s.onerror = () => fail(new Error(el.dataset.src)); }
    else s.textContent = el.textContent;
    el.replaceWith(s);
    if (!el.dataset.src) done();
    bridge.setGameLoadingProgress(Math.round(((i + 1) / scripts.length) * 90));
  });

  Promise.all([bridge.initialize(), parsed])
    .then(() => bridge.storage.get([PG]))
    .then(([data]) => {
      saved = data == null ? null : typeof data === 'string' ? data : JSON.stringify(data);
      window.STORE_LANG = bridge.platform.language || 'en';
      // Ролик за награду (+5 ходов, вторая находка Моха): тот же договор, что у yandex.js. Задаём до запуска игры –
      // index.html решает по window.CG.rewarded, показывать ли кнопки роликов. Награда – только в состоянии rewarded.
      if (bridge.advertisement.isRewardedSupported) {
        let ad = null;
        bridge.advertisement.on(bridge.EVENT_NAME.REWARDED_STATE_CHANGED, (st) => {
          if (!ad) return;
          if (st === 'opened') ad.open();
          else if (st === 'rewarded' && !ad.got) { ad.got = true; ad.reward(); }
          else if (st === 'closed' || st === 'failed') { const a = ad; ad = null; a.done(a.got); }
        });
        window.CG.rewarded = ({ open, reward, done }) => {
          if (ad) return done(false);
          ad = { open, reward, done, got: false };
          try { bridge.advertisement.showRewarded('extra'); } catch (e) { console.error(e); ad = null; done(false); }
        };
      }
      scripts = [...document.querySelectorAll('script[type="text/x-game"]')];
      return scripts.reduce((p, el, i) => p.then(() => run(el, i)), Promise.resolve());
    })
    .then(() => {
      if (document.readyState !== 'loading') setLang(askLang); // lang.js ждёт DOMContentLoaded, а он уже прошёл
      const E = bridge.EVENT_NAME;
      if (!bridge.platform.isAudioEnabled) background(true, 'pg-audio');
      bridge.platform.on(E.AUDIO_STATE_CHANGED, (on) => background(!on, 'pg-audio'));
      bridge.platform.on(E.PAUSE_STATE_CHANGED, (paused) => background(paused, 'platform'));
      bridge.advertisement.on(E.INTERSTITIAL_STATE_CHANGED, (st) => {
        if (st === 'opened') background(true, 'ad');
        else if (st === 'closed' || st === 'failed') background(false, 'ad');
      });
      return document.fonts.ready;
    })
    .then(() => {
      bridge.setGameLoadingProgress(100);
      root.classList.remove('pg-wait');
      requestAnimationFrame(() => bridge.platform.sendMessage('game_ready'));
    })
    .catch((e) => { console.error('Playgama Bridge', e); root.classList.remove('pg-wait'); });
})();
