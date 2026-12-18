# Наэриль: тысяча лет пути

**Русский** · [English](README.en.md)

Сюжетная «три в ряд» для браузера, Android и ПК. Эльфийка Наэриль и дух-лисёнок Мох идут от деревни к деревне, и каждый пройденный уровень возвращает людям что-то, что забрал Туман забвения. В игре 84 уровня, четыре деревни, которые игрок отстраивает сам, тропы между ними и спутники со своей магией. Языки: русский, английский, турецкий. Таймеров и «жизней» нет.

- Играть: https://yaroslavcevnikolaygames.itch.io/naeril
- Game Jolt: https://gamejolt.com/games/naeril/1131334
- Сборки для Windows, Linux, Android и веб-версия: [последний релиз](../../releases/latest)

<p align="center">
  <img src="docs/readme/gameplay.gif" alt="Игровой процесс" width="240">
  <img src="docs/readme/title.jpg" alt="Титульный экран" width="240">
  <img src="docs/readme/village.jpg" alt="Деревня" width="240">
</p>
<p align="center">
  <img src="docs/readme/level.jpg" alt="Уровень с бонусами" width="240">
  <img src="docs/readme/trail.jpg" alt="Тропа между деревнями" width="240">
  <img src="docs/readme/fight.jpg" alt="Бой с гоблином" width="240">
</p>

Стек: HTML, CSS и JavaScript без фреймворков и без шага сборки; Capacitor для Android, Electron для Windows и Linux; тесты на `node:test`, проверки в браузере на Playwright (Python).

## Где выложена

| Площадка | Состояние |
|---|---|
| [itch.io](https://yaroslavcevnikolaygames.itch.io/naeril) | опубликована: браузер, Windows, Linux |
| [Game Jolt](https://gamejolt.com/games/naeril/1131334) | опубликована: браузер, Windows, Linux |
| [Playgama](https://playgama.com/game/hxr2eu2iyjhdxu) | опубликована в разделе New, квалификация: после набора целей – каталог и партнёрские сайты |
| CrazyGames | на проверке |
| Poki | заявка отправлена |
| [Uptodown](https://naeril-a-thousand-year-journey.en.uptodown.com/android) | опубликована: Android и Windows |
| APKPure | на проверке (Android) |
| Яндекс Игры | черновик готов, ждёт открытия приёма новых игр |

## Запуск

Игра открывается прямо из `match3/index.html`, сборка не нужна.

```sh
cd match3 && node --test                     # тесты правил: 55 тестов, включая прогон сложности уровней
python tools/web/build.py                    # веб-версия → dist/naeril-web.zip
cd desktop && npm install && npm run dist    # Windows и Linux → dist/naeril-windows.zip, dist/naeril-linux.zip
cd app && npm install && npm run release     # Android → app/naeril-1.0.apk и .aab
```

Для Android нужен свой ключ подписи: путь и пароли лежат в `app/android/keystore.properties`, в репозиторий этот файл не входит.

## Правила

- Поле 7×8. Соседние фишки меняются местами свайпом или двумя нажатиями, чтобы собрать три одинаковых в ряд.
- Цель уровня написана вверху: собрать фишки, растопить туман или убрать терновник.
- Четыре в ряд дают стрелу света, уголок или крест дают сферу, квадрат 2×2 даёт светлячка, пять в ряд дают кристалл. Два бонуса, поменянные местами, срабатывают вместе.
- Помехи: терновник, туман, корни, кувшинки, големы (снимаются двумя ударами), бродячие грибы и колокола, которые раз в несколько ходов перемешивают свой столбец.
- Спутники под полем заряжаются от фишек своего цвета; полное кольцо можно нажать, ход не тратится.
- За победы посох получает искры, их тратят на просьбы жителей и отстройку деревни.
- После проигрыша лисёнок Мох один раз за попытку даёт +5 ходов.

## Как устроено

- `match3/game.js` – правила: поле, ходы, каскады, бонусы, помехи. Файл не трогает DOM, поэтому его проверяет `match3/test.js`.
- Сюжет и уровни лежат данными в отдельных модулях: `story.js`, `village.js`, `forest.js`, `marsh.js`, `castle.js` и другие.
- Тексты написаны по-русски, английский и турецкий лежат словарями в `en.js` и `tr.js`. Язык берётся с площадки или из браузера.
- Под каждую площадку есть тонкая прослойка, сама игра одна:
  - Яндекс Игры: SDK, Game Ready, отметки игрового процесса (`tools/yandex/`);
  - CrazyGames: SDK v3, сохранение через Data Module, язык площадки, ролик за награду и реклама между уровнями (`tools/crazygames/`);
  - Playgama: Bridge v2, запуск игры после инициализации SDK, сохранение в хранилище площадки, ролик за награду и реклама между уровнями (`tools/playgama/`);
  - Android: Capacitor (`app/`);
  - Windows и Linux: Electron (`desktop/`).
- Проверки в браузере (`match3/check/`, `tools/yandex/check.py`): раскладка на ПК и телефоне, касания, проходимость уровней, английский текст на экранах, требования Яндекс Игр.
- Скриншоты, обложки и ролики для витрин снимаются из самой игры скриптами (`store/shots.py`, `tools/crazygames/`).

<p align="center"><img src="docs/readme/desktop.jpg" alt="Версия для ПК" width="720"></p>

Игра сделана с ИИ-инструментами: код писал Claude Code, иллюстрации нарисованы в Gemini. Геймдизайн, сюжет, выбор и проверка каждого уровня и реплики мои. Звуки и музыка – записи под CC0 с OpenGameArt и Kenney (список в `match3/snd/CREDITS.txt`), шрифты Alice и Great Vibes под лицензией OFL.

## Структура

| Папка | Что внутри |
|---|---|
| `match3/` | игра: правила, сюжет, переводы, картинки, тесты |
| `app/` | обёртка для Android (Capacitor) |
| `desktop/` | обёртка для Windows и Linux (Electron) |
| `tools/` | сборки и проверки для площадок |
| `store/` | тексты витрин и скрипт скриншотов |
| `art/` | исходники иллюстраций и материалы витрин |
| `docs/` | лор, главы, заметки по выкладке |
