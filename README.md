<p align="center"><img src="docs/readme/cover.jpg" alt="Naeril: A Thousand-Year Journey" width="720"></p>

# Наэриль: тысяча лет пути

**Naeril: A Thousand-Year Journey** is a story-driven match-3 for the browser, Android and desktop. An elf and her fox spirit travel from village to village, and every level gives people back something the Mist of Forgetting took from them. 84 levels, four villages to rebuild, companions with their own magic; English, Russian and Turkish. No timers, no lives, no ads.

**[Играть в браузере на itch.io](https://yaroslavcevnikolaygames.itch.io/naeril)** · [Newgrounds](https://www.newgrounds.com/portal/view/1068482) · [Сборки: веб, Windows, Linux, Android](../../releases/latest)

<p align="center">
  <img src="docs/readme/gameplay.gif" alt="Игровой процесс" width="240">
  <img src="docs/readme/title.jpg" alt="Титульный экран" width="240">
  <img src="docs/readme/village.jpg" alt="Деревня и разговор" width="240">
</p>
<p align="center">
  <img src="docs/readme/level.jpg" alt="Уровень с бонусами" width="240">
  <img src="docs/readme/trail.jpg" alt="Тропа между деревнями" width="240">
  <img src="docs/readme/fight.jpg" alt="Бой с гоблином" width="240">
</p>

## Об игре

Туман забвения ползёт по краю. В Лунном Броде забыли свои песни, на Ветряном Холме стоят мельницы без ветра, а в Звонграде люди не помнят имён друг друга. Эльфийка Наэриль идёт по этой земле тысячу лет вместе с духом-лисёнком Мохом и возвращает людям забытое.

- 84 уровня «три в ряд»: туман, терновник, каменные големы, корни, кувшинки, колокола и бои с ордой Тернового мага
- бонусы (стрела света, сфера, светлячок, кристалл) и их сочетания
- четыре деревни, которые игрок отстраивает сам, выбирая вид построек
- тропы между деревнями: встречи с лесными существами и выбор, как помочь
- спутники с магией, которая заряжается от фишек своего цвета
- лисёнок Мох: его можно гладить, и каждый день он что-нибудь находит
- вертикальный экран на телефоне, на ПК колонка 9:16 с размытым лесом по бокам

## Где выложена

| Площадка | Состояние |
|---|---|
| [itch.io](https://yaroslavcevnikolaygames.itch.io/naeril) | опубликована: браузер, Windows, Linux |
| [Newgrounds](https://www.newgrounds.com/portal/view/1068482) | опубликована |
| CrazyGames | на проверке |
| Яндекс Игры | черновик готов, ждёт открытия приёма новых игр |

## Как сделана

Обычный HTML, CSS и JavaScript без фреймворков и без шага сборки: игра открывается прямо из `match3/index.html`.

- **Правила отдельно от экрана.** `match3/game.js` (поле, ходы, каскады, бонусы, помехи) не трогает DOM, поэтому его проверяют тесты: `node --test` в `match3/` (55 тестов, включая прогон сложности уровней).
- **Сюжет и уровни данными:** главы, задания, тропы и встречи лежат в отдельных модулях (`story.js`, `village.js`, `forest.js` и другие).
- **Три языка:** русский в коде, английский и турецкий – словари `en.js` и `tr.js`; язык берётся с площадки или из браузера.
- **Одна игра на всех площадках:** сборки отличаются только тонкой прослойкой площадки.
  - Яндекс Игры – SDK, Game Ready, отметки игрового процесса (`tools/yandex/`)
  - CrazyGames – SDK v3: сохранение через Data Module, язык площадки (`tools/crazygames/`)
  - Android – Capacitor, подписанные APK и AAB (`app/`)
  - Windows и Linux – Electron (`desktop/`)
- **Проверки в браузере** через Playwright: раскладка на ПК и телефоне, касания, проходимость уровней, английский текст на экранах (`match3/check/`), требования Яндекс Игр (`tools/yandex/check.py`).
- **Картинки для витрин** снимаются из самой игры скриптами: скриншоты на трёх языках, обложки, ролики (`store/shots.py`, `tools/crazygames/`).

Игра сделана с помощью ИИ-инструментов: код писал Claude Code, иллюстрации нарисованы в Gemini. Геймдизайн, сюжет, выбор и проверка каждого уровня и реплики – мои. Звуки синтезируются в коде, шрифты под лицензией OFL.

<p align="center"><img src="docs/readme/desktop.jpg" alt="Версия для ПК" width="720"></p>

## Запуск и сборка

```bash
# играть: открыть match3/index.html в браузере
cd match3 && node --test                # тесты правил
python tools/web/build.py               # веб-версия → dist/naeril-web.zip
cd desktop && npm install && npm run dist   # Windows и Linux → dist/naeril-windows.zip, dist/naeril-linux.zip
cd app && npm install && npm run release    # Android → app/naeril-1.0.apk и .aab (нужен свой ключ подписи)
```

## Структура

| Папка | Что внутри |
|---|---|
| `match3/` | сама игра: правила, сюжет, переводы, картинки, тесты |
| `app/` | обёртка Android (Capacitor) |
| `desktop/` | обёртка для Windows и Linux (Electron) |
| `tools/` | сборки и проверки для площадок |
| `store/` | тексты витрин и скрипт скриншотов |
| `art/` | исходники иллюстраций и материалы витрин |
| `docs/` | лор, главы, заметки по выкладке |
