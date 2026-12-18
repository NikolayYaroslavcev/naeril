# Naeril: A Thousand-Year Journey

[Русский](README.md) · **English**

A story-driven match-3 for the browser, Android and desktop. Naeril the elf and Moss, a little fox spirit, travel from village to village, and every level gives people back something the Mist of Forgetting took from them. The game has 84 levels, four villages the player rebuilds, trails between them and companions with their own magic. Languages: English, Russian, Turkish. No timers, no lives.

- Play: https://yaroslavcevnikolaygames.itch.io/naeril
- Game Jolt: https://gamejolt.com/games/naeril/1131334
- Windows, Linux, Android and web builds: [latest release](../../releases/latest)

<p align="center">
  <img src="docs/readme/gameplay.gif" alt="Gameplay" width="240">
  <img src="docs/readme/title.jpg" alt="Title screen" width="240">
  <img src="docs/readme/village.jpg" alt="Village" width="240">
</p>
<p align="center">
  <img src="docs/readme/level.jpg" alt="Level with bonuses" width="240">
  <img src="docs/readme/trail.jpg" alt="Trail between villages" width="240">
  <img src="docs/readme/fight.jpg" alt="Goblin fight" width="240">
</p>

Stack: HTML, CSS and JavaScript with no framework and no build step; Capacitor for Android, Electron for Windows and Linux; tests on `node:test`, browser checks with Playwright (Python).

## Where it is published

| Platform | Status |
|---|---|
| [itch.io](https://yaroslavcevnikolaygames.itch.io/naeril) | published: browser, Windows, Linux |
| [Game Jolt](https://gamejolt.com/games/naeril/1131334) | published: browser, Windows, Linux |
| [Playgama](https://playgama.com/game/hxr2eu2iyjhdxu) | live in the New section, qualification: catalog and partner sites once the targets are met |
| CrazyGames | in review |
| Poki | submitted |
| [Uptodown](https://naeril-a-thousand-year-journey.en.uptodown.com/android) | live: Android; Windows in review |
| APKPure | in review (Android) |
| Yandex Games | draft ready, waiting for new submissions to reopen |

## Running

The game opens straight from `match3/index.html`, no build needed.

```sh
cd match3 && node --test                     # rule tests: 55 tests, including a level difficulty run
python tools/web/build.py                    # web build → dist/naeril-web.zip
cd desktop && npm install && npm run dist    # Windows and Linux → dist/naeril-windows.zip, dist/naeril-linux.zip
cd app && npm install && npm run release     # Android → app/naeril-1.0.apk and .aab
```

Android needs your own signing key: its path and passwords go in `app/android/keystore.properties`, which is not in the repository.

## Rules

- The board is 7×8. Swap neighboring tiles with a swipe or two taps to line up three of the same kind.
- The level goal is shown at the top: collect tiles, melt the mist or clear the thorns.
- Four in a row make an Arrow of Light, an L or a cross makes a Sphere, a 2×2 square makes a Firefly, five in a row make a Crystal. Swap two bonuses and they work together.
- Obstacles: thorns, mist, roots, water lilies, golems (two hits), wandering mushrooms and bells that shuffle their column every few moves.
- Companions below the board charge from tiles of their color; tap a full ring to use them, it costs no move.
- Wins give the staff sparks, which go to villagers' requests and rebuilding the village.
- After a loss, Moss gives +5 moves once per attempt.

## How it works

- `match3/game.js` holds the rules: board, moves, cascades, bonuses, obstacles. It never touches the DOM, so `match3/test.js` tests it.
- Story and levels are data in separate modules: `story.js`, `village.js`, `forest.js`, `marsh.js`, `castle.js` and others.
- Texts are written in Russian; English and Turkish are dictionaries in `en.js` and `tr.js`. The language comes from the platform or the browser.
- Each platform gets a thin layer, the game itself is one:
  - Yandex Games: SDK, Game Ready, gameplay markers (`tools/yandex/`);
  - CrazyGames: SDK v3, saves through the Data Module, platform language, rewarded video and ads between levels (`tools/crazygames/`);
  - Playgama: Bridge v2, the game starts after the SDK initializes, saves in platform storage, rewarded video and ads between levels (`tools/playgama/`);
  - Android: Capacitor (`app/`);
  - Windows and Linux: Electron (`desktop/`).
- Browser checks (`match3/check/`, `tools/yandex/check.py`): desktop and phone layout, touch input, level completability, English text on screens, Yandex Games requirements.
- Store screenshots, covers and videos are captured from the game itself by scripts (`store/shots.py`, `tools/crazygames/`).

<p align="center"><img src="docs/readme/desktop.jpg" alt="Desktop version" width="720"></p>

The game was made with AI tools: Claude Code wrote the code, the illustrations were drawn in Gemini. Game design, story, and choosing and checking every level and line are mine. Sound effects and music are CC0 recordings from OpenGameArt and Kenney (listed in `match3/snd/CREDITS.txt`); the Alice and Great Vibes fonts are under the OFL.

## Structure

| Folder | Contents |
|---|---|
| `match3/` | the game: rules, story, translations, images, tests |
| `app/` | Android wrapper (Capacitor) |
| `desktop/` | Windows and Linux wrapper (Electron) |
| `tools/` | builds and checks for each platform |
| `store/` | store texts and the screenshot script |
| `art/` | source illustrations and store materials |
| `docs/` | lore, chapters, publishing notes |
