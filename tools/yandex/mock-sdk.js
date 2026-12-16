// Поддельный SDK Яндекса для проверок tools/yandex (в сборку не попадает). __ya.mode: reward – досмотрен, error – ошибка, close – закрыт раньше.
window.__ya = { calls: [], on: {}, mode: 'reward' };
window.YaGames = { init: () => new Promise((ok) => setTimeout(() => ok({
  environment: { i18n: { get lang() { __ya.calls.push('lang'); return new URLSearchParams(location.search).get('yalang') || 'ru'; } } },
  features: { LoadingAPI: { ready: () => __ya.calls.push('ready') },
              GameplayAPI: { start: () => __ya.calls.push('start'), stop: () => __ya.calls.push('stop') } },
  on: (e, f) => { __ya.on[e] = f; },
  adv: { showRewardedVideo: ({ callbacks: c }) => { __ya.calls.push('ad'); c.onOpen();
    setTimeout(() => { if (__ya.mode === 'reward') c.onRewarded(); if (__ya.mode === 'error') c.onError({}); c.onClose(__ya.mode !== 'error'); }, 300); } },
}), 400)) };
