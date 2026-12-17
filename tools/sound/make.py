"""Звуки игры из наборов CC0 → match3/snd/*.mp3 и match3/snd/CREDITS.txt.
Запуск: python tools/sound/make.py ПАПКА_С_ЗАГРУЗКАМИ (архивы распакованы в x_<имя архива>, см. SRC).
Эффекты: моно, тишина по краям срезана, пик −3 дБ. Музыка: стерео, громкость −20 LUFS (фон под эффектами)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "match3" / "snd"
DL = Path(sys.argv[1])
KI, KR, KJ = "x_kenney_interfaceSounds/Audio", "x_RPGsounds_Kenney/OGG", "x_jingleSounds_Kenney/OGG/jingles_PIZZA"
RP = "x_rpg_sound_pack/RPG Sound Pack"

# имя в игре: (файл в загрузках, доп. фильтр ffmpeg или "")
SFX = {
    "tap": (f"{KI}/click_001.ogg", ""),
    "swap": (f"{KI}/maximize_004.ogg", ""),
    "match": (f"{KI}/glass_001.ogg", ""),  # высоту даёт игра: playbackRate по пентатонике
    "bell": (f"{RP}/inventory/metal-ringing.wav", ""),
    "chime": (f"{KI}/confirmation_002.ogg", ""),
    "wrong": (f"{KI}/error_004.ogg", ""),
    "wood": (f"{RP}/inventory/wood-small.wav", ""),
    "rattle": (f"{RP}/inventory/beads.wav", ""),
    "boom": (f"{RP}/battle/magic1.wav", ""),
    "purr": (f"{KR}/cloth2.ogg", ""),
    "creak": (f"{KR}/creak1.ogg", ""),
    "win": (f"{KJ}/jingles_PIZZA02.ogg", ""),
    "lose": (f"{KJ}/jingles_PIZZA01.ogg", ""),
    "wind": ("x_wind/wind/Wind.ogg", "atrim=0:2.6,afade=t=in:d=0.4,afade=t=out:st=1.8:d=0.8"),
    "water": ("park_ambience_river.wav", "atrim=30:32.5,afade=t=in:d=0.3,afade=t=out:st=1.7:d=0.8"),
}
MUSIC = {  # главы 1–2, 3, 4 (в замке – трек главы 1 ниже и медленнее, это делает игра)
    "village": "peacful_town_0.mp3",
    "town": "TownTheme.mp3",
    "marsh": "The_Old_Tower_Inn.mp3",
}
CREDITS = """Звуки и музыка «Наэриль: тысяча лет пути» – чужие работы под CC0 (общественное достояние), с OpenGameArt.org.
Указание авторов не обязательно, но мы благодарим их.

Kenney (kenney.nl), «Interface Sounds» – https://opengameart.org/content/interface-sounds
  tap, swap, match, chime, wrong
Kenney, «50 RPG sound effects» – https://opengameart.org/content/50-rpg-sound-effects
  purr, creak
Kenney, «85 Short music jingles» – https://opengameart.org/content/85-short-music-jingles
  win, lose
artisticdude, «RPG Sound Pack» – https://opengameart.org/content/rpg-sound-pack
  wood, rattle, boom, bell
IgnasD, «Wind» – https://opengameart.org/content/wind
  wind
«Park ambiences» – https://opengameart.org/content/park-ambiences
  water
ARoachIFoundOnMyPillow, «Peaceful Town» – https://opengameart.org/content/peaceful-town
  village
cynicmusic, «Town Theme RPG» – https://opengameart.org/content/town-theme-rpg
  town
RandomMind, «Medieval: The Old Tower Inn» – https://opengameart.org/content/medieval-the-old-tower-inn
  marsh
"""


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


OUT.mkdir(parents=True, exist_ok=True)
for name, (src, extra) in SFX.items():
    trim = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"
    chain = extra or trim  # у фоновых (ветер, вода) края уже заданы затуханием, тишину не режем
    tmp = OUT / f"_{name}.wav"
    ff("-i", str(DL / src), "-af", chain, "-ac", "1", "-ar", "44100", str(tmp))
    peak = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mx = float(peak.split("max_volume:")[1].split("dB")[0])
    ff("-i", str(tmp), "-af", f"volume={-3 - mx}dB", "-codec:a", "libmp3lame", "-b:a", "96k", str(OUT / f"{name}.mp3"))
    tmp.unlink()
for name, src in MUSIC.items():
    ff("-i", str(DL / src), "-af", "loudnorm=I=-20:TP=-2", "-ar", "44100", "-ac", "2", "-codec:a", "libmp3lame", "-b:a", "96k", str(OUT / f"{name}.mp3"))
(OUT / "CREDITS.txt").write_text(CREDITS, encoding="utf-8")
files = sorted(OUT.glob("*.mp3"))
print(f"{len(files)} файлов, {sum(f.stat().st_size for f in files) / 1e6:.1f} МБ → {OUT}")
