// Яндекс Игры: связь игры с SDK площадки. Подключает только сборка tools/yandex/build.py, после /sdk.js и до game.js;
// в приложении и браузере этого файла нет, и игра работает без рекламы.
// Игра видит window.YA: ролик за награду, отметки «идёт игра», язык. Паузу площадки (реклама на старте, смена вкладки)
// игра получает как причину тишины 'platform' в background() из index.html.
(() => {
  let ysdk = null, playing = false, paused = false, touched = false;
  // Заставка: пока идёт загрузка, карточка «Играть» или стартовая реклама, игрок её не видит (замер 16.12.2026: заставка
  // кончалась на 7-й секунде, игру открывали на 11-й, после рекламы – на 59-й). Показываем после ready и снова после
  // стартовой рекламы, если игрок ещё ни разу не коснулся игры.
  addEventListener('pointerdown', () => { touched = true; }, { capture: true, once: true });
  const splash = () => { if (!touched && !paused && YA.splash && !document.getElementById('splash')) YA.splash(); };
  // Пока SDK не готов, касания не проходят: Game Ready (п. 1.19.2) – только когда играть уже можно.
  const root = document.documentElement;
  root.classList.add('ya-wait');
  const style = document.createElement('style');
  style.textContent = 'html.ya-wait body { pointer-events: none; }';
  document.head.append(style);
  const loaded = new Promise((done) => (document.readyState === 'complete' ? done() : addEventListener('load', done, { once: true })))
    .then(() => document.fonts.ready);

  window.YA = {
    lang: 'ru',
    // GameplayAPI: start – уровень пошёл (и после +5 ходов), stop – итог уровня или выход.
    gameplay(on) {
      if (!ysdk || on === playing) return;
      playing = on;
      if (on) ysdk.features.GameplayAPI.start(); else ysdk.features.GameplayAPI.stop();
    },
    // Ролик за награду: reward – один раз и только за засчитанный просмотр; done(got) – ролик закрыт, не показан или ошибка.
    rewarded({ open, reward, done }) {
      let got = false, over = false;
      const end = () => { if (!over) { over = true; done(got); } };
      if (!ysdk) return end();
      try {
        ysdk.adv.showRewardedVideo({ callbacks: {
          onOpen: open,
          onRewarded: () => { if (!got) { got = true; reward(); } },
          onClose: end,
          onError: end,
        } });
      } catch (e) { console.error(e); end(); }
    },
  };

  Promise.resolve()
    .then(() => YaGames.init())
    .then((sdk) => {
      ysdk = sdk;
      YA.lang = sdk.environment.i18n.lang; // п. 2.14: язык при запуске – русский или английский (lang.js)
      setLang(yaLang(YA.lang));
      sdk.on('game_api_pause', () => { paused = true; background(true, 'platform'); });
      sdk.on('game_api_resume', () => { paused = false; background(false, 'platform'); splash(); });
      return loaded;
    })
    .then(() => { ysdk.features.LoadingAPI.ready(); root.classList.remove('ya-wait'); setTimeout(splash, 300); })
    .catch((e) => { console.error('SDK Яндекса не запустился', e); root.classList.remove('ya-wait'); splash(); });
})();
