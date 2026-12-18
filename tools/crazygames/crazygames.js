// CrazyGames: связь игры с SDK v3. Подключает только сборка tools/crazygames/build.py, после SDK площадки и до game.js.
// Сохранение: CrazyGames требует хранить прогресс только в Data Module (тот же API, что у localStorage; у гостей он сам
// пишет в localStorage, у вошедших – в облако). Поэтому ключ игры перенаправлен в SDK.data, а до готовности SDK
// сохранения не видно и касания не проходят. Отметки уровня – window.CG.gameplay (GP в index.html).
(() => {
  const KEY = 'poka-pomnyat-match3';
  // Язык – площадки, а не браузера: CrazyGames кладёт его в адрес игры (?__nextLocale=en-US, путь /en_US/).
  // Нет его – английский (их правило); locale из SDK позже меняет язык, только если игра ещё русская.
  const q = new URLSearchParams(location.search).get('__nextLocale');
  window.STORE_LANG = q || (location.pathname.match(/^\/([a-z]{2})_[A-Z]{2}\//) || [])[1] || '';
  const SDK = window.CrazyGames && window.CrazyGames.SDK;
  const root = document.documentElement;
  root.classList.add('cg-wait');
  const style = document.createElement('style');
  // cg-ad – ищем ролик между уровнями: экран чуть темнеет, чтобы блок касаний не выглядел зависанием
  style.textContent = 'html.cg-wait body { pointer-events: none; } html.cg-ad body { filter: brightness(.75); cursor: progress; transition: filter .3s; }';
  document.head.append(style);

  const P = Storage.prototype, get = P.getItem, set = P.setItem, del = P.removeItem;
  let data = null; // SDK.data, когда SDK готов
  P.getItem = function (k) { return k !== KEY ? get.call(this, k) : data ? data.getItem(k) : null; };
  P.setItem = function (k, v) { if (k !== KEY) return set.call(this, k, v); if (data) data.setItem(k, v); };
  P.removeItem = function (k) { if (k !== KEY) return del.call(this, k); if (data) data.removeItem(k); };

  let playing = false;
  window.CG = {
    // gameplayStart – уровень пошёл (и после +5 ходов), gameplayStop – итог уровня или выход
    gameplay(on) {
      if (!data || on === playing) return;
      playing = on;
      try { if (on) SDK.game.gameplayStart(); else SDK.game.gameplayStop(); } catch (e) { console.error(e); }
    },
    // Ролик за награду (+5 ходов, вторая находка Моха): тот же договор, что у yandex.js. Звук гасим только когда
    // ролик пошёл (adStarted), награда – по adFinished, adError – ролика нет, награды нет. Реклама выключена
    // на сессию (adsDisabled: Basic Launch, детский режим; или SDK не запустился) – done(false, true): игра даст награду
    // сама, кнопка без действия по их правилам – отказ в публикации.
    rewarded({ open, reward, done }) { ad('rewarded', open, () => { reward(); done(true); }, () => done(false, off)); },
    // Реклама между уровнями: игрок вернулся с уровня в деревню. Частоту (не чаще раза в 3 мин) решает площадка,
    // слишком рано – adError, игра идёт дальше. Первый возврат – после обучающего уровня – без рекламы.
    between() {
      if (++back < 2 || off) return;
      root.classList.add('cg-wait', 'cg-ad'); // пока площадка ищет ролик, касания не проходят (их требование)
      const free = () => { background(false, 'ad'); root.classList.remove('cg-wait', 'cg-ad'); };
      ad('midgame', () => {}, free, free);
    },
  };
  let back = 0, off = false;
  function ad(kind, open, finished, failed) {
    if (!data) { off = true; return failed(); }
    try {
      SDK.ad.requestAd(kind, {
        adStarted: () => { background(true, 'ad'); open(); },
        adFinished: finished,
        adError: (e) => { console.warn('реклама', kind, e); if (e && e.code === 'adsDisabled') off = true; failed(); },
      });
    } catch (e) { console.error(e); failed(); }
  }

  // Сохранение появилось после запуска: игра уже на заставке – обновить кнопки «Продолжить» на титуле.
  const reload = () => {
    const saved = load();
    if (!saved) return;
    s = saved;
    if (document.getElementById('title').checkVisibility()) showTitle();
  };

  Promise.resolve()
    .then(() => SDK.init())
    .then(() => {
      if (SDK.environment !== 'crazygames' && SDK.environment !== 'local') throw new Error('окружение ' + SDK.environment);
      const old = get.call(localStorage, KEY); // играл раньше без SDK – перенести
      if (old && !SDK.data.getItem(KEY)) SDK.data.setItem(KEY, old);
      data = SDK.data;
      setLang(yaLang((SDK.user.systemInfo.locale || 'en').slice(0, 2))); // язык уже выбран по браузеру – не сменится
      reload();
    })
    .catch((e) => {
      // без SDK – обычный localStorage, как в веб-сборке
      console.error('SDK CrazyGames не запустился', e);
      P.getItem = get; P.setItem = set; P.removeItem = del;
      reload();
    })
    .finally(() => root.classList.remove('cg-wait'));
})();
