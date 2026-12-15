"""Пробная озвучка 5 реплик Наэриль (Chatterbox Multilingual).

Запуск: tools/voice/.venv/Scripts/python.exe tools/voice/try_naeril.py [--style S] [--eho] [образец.wav ...]
Без образцов: встроенный (мужской) голос во всех вариантах. С образцами (~10 с, женские
синтетические лежат в refs/): каждый образец в варианте --style (по умолчанию b-teplo).
--eho дополнительно сохраняет копию с мягким лесным эхом. Файлы в tools/voice/out/.
"""
import argparse
from pathlib import Path

import numpy as np
import torch
import torchaudio as ta
from scipy.signal import fftconvolve
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

LINES = [  # из match3/story.js; ударение – знак U+0301 после гласной, иначе модель ошибается
    "Лу́нный Брод. Вот и пришли́, Мох.",
    "Здесь прошёл тума́н забве́ния. Мой по́сох возвраща́ет забы́тое, то́лько ему́ нужны́ и́скры.",
    "Мост ожи́л. Мо́жно идти́ в дере́вню.",
    "Оста́лась поля́на. А чай ещё горя́чий?",
    "Меня́ ждёт доро́га. Но э́льфы живу́т до́лго. Я ещё верну́сь.",
]
VARIANTS = {  # имя: (exaggeration, cfg_weight, temperature)
    "a-spokoyno": (0.35, 0.5, 0.8),
    "b-teplo": (0.5, 0.5, 0.8),
    "c-zhivo": (0.75, 0.3, 0.8),
    "skazka": (0.8, 0.25, 0.7),  # медленнее и выразительнее, как рассказчица
}


def eho(wav, sr, seconds=1.2, wet=0.22):
    """Мягкая реверберация: свёртка с затухающим шумом, без внешних зависимостей."""
    rng = np.random.default_rng(0)
    t = np.arange(int(sr * seconds)) / sr
    ir = rng.standard_normal(t.size) * np.exp(-t * 5.0)
    ir[0] = 0
    dry = wav.squeeze(0).numpy()
    tail = fftconvolve(dry, ir)[: dry.size + ir.size // 2]
    tail *= wet * np.abs(dry).max() / (np.abs(tail).max() + 1e-9)
    mix = np.pad(dry, (0, tail.size - dry.size)) + tail
    return torch.from_numpy((mix / max(1.0, np.abs(mix).max() / 0.95)).astype(np.float32)).unsqueeze(0)


ap = argparse.ArgumentParser()
ap.add_argument("--style", choices=VARIANTS)
ap.add_argument("--eho", action="store_true")
ap.add_argument("refs", nargs="*")
args = ap.parse_args()

out = Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
if args.refs:
    style = args.style or "b-teplo"
    suffix = "" if style == "b-teplo" else f"-{style}"
    jobs = [(Path(r).stem + suffix, r, *VARIANTS[style]) for r in args.refs]
else:
    names = [args.style] if args.style else list(VARIANTS)
    jobs = [(n, None, *VARIANTS[n]) for n in names]

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda", t3_model="v3")
for name, prompt, exag, cfg, temp in jobs:
    for i, text in enumerate(LINES, 1):
        wav = model.generate(text, language_id="ru", audio_prompt_path=prompt,
                             exaggeration=exag, cfg_weight=cfg, temperature=temp)
        wav = wav * (0.95 / max(0.95, wav.abs().max().item()))  # без перегруза
        ta.save(str(out / f"{name}-{i}.wav"), wav, model.sr)
        if args.eho:
            ta.save(str(out / f"{name}-eho-{i}.wav"), eho(wav, model.sr), model.sr)
        print(name, i)
