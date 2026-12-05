#!/usr/bin/env python3
"""How We Say Goodbye: build one episode from its episode.json.

Steps (each is skipped when its output already exists, so a run can resume):
  voice    narration per scene with OpenAI TTS            -> work/audio/NN.mp3
  images   paper-diorama stills with OpenAI image model   -> work/img/NN.png
  thumb    two thumbnail candidates                       -> out/thumb_a.jpg, thumb_b.jpg
  long     16:9 film with Ken Burns motion, music, SRT    -> out/long.mp4, out/long.srt
  short    9:16 Short with burned-in captions             -> out/short.mp4

Usage: make_episode.py EPISODE_DIR [step ...]   (default: all steps)
Music files are optional: put music/dirge.mp3 and music/bright.mp3 in the episode dir.
The OpenAI key comes from OPENAI_API_KEY (a dummy works where a proxy injects it).
"""
import base64
import json
import os
import subprocess
import sys
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

API = "https://api.openai.com/v1"
KEY = os.environ.get("OPENAI_API_KEY", "sk-proxy-injected")
HDR = {"Authorization": f"Bearer {KEY}"}
TTS_MODEL = os.environ.get("HWSG_TTS_MODEL", "gpt-4o-mini-tts")
IMG_MODEL = os.environ.get("HWSG_IMG_MODEL", "gpt-image-2")
PAD = 0.7          # seconds of silence after each narrated scene
FPS = 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-3000:]}")
    return r.stdout


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(path)]).strip())


def post(url, payload, tries=4):
    for i in range(tries):
        try:
            r = requests.post(url, headers=HDR, json=payload, timeout=300)
            if r.status_code == 200:
                return r
            err = f"{r.status_code} {r.text[:300]}"
        except requests.RequestException as e:
            err = str(e)
        print(f"  retry {i + 1}/{tries}: {err}", flush=True)
        time.sleep(5 * (i + 1))
    sys.exit(f"request failed: {url}: {err}")


# ---------- voice ----------
def tts(text, voice, instructions, out):
    if out.exists():
        return
    r = post(f"{API}/audio/speech", {"model": TTS_MODEL, "voice": voice, "input": text,
                                     "instructions": instructions, "response_format": "mp3"})
    out.write_bytes(r.content)


def step_voice(ep, d):
    a = d / "work/audio"
    a.mkdir(parents=True, exist_ok=True)
    jobs = [(s["n"], a / f"{i:02d}.mp3") for i, s in enumerate(ep["scenes"])]
    jobs.append((ep["short"]["closing_line"], a / "short_close.mp3"))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: tts(j[0], ep["voice"], ep["voice_instructions"], j[1]), jobs))
    print(f"voice: {len(jobs)} clips")


# ---------- images ----------
def image(prompt, out, size="1536x1024", quality="high"):
    if out.exists():
        return
    r = post(f"{API}/images/generations", {"model": IMG_MODEL, "prompt": prompt, "size": size,
                                           "quality": quality, "n": 1})
    out.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))


def step_images(ep, d):
    g = d / "work/img"
    g.mkdir(parents=True, exist_ok=True)
    jobs = [(f"{s['img']}. Style: {ep['style']}", g / f"{i:02d}.png") for i, s in enumerate(ep["scenes"])]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: image(*j), jobs))
    print(f"images: {len(jobs)}")


def step_thumb(ep, d):
    o = d / "out"
    o.mkdir(parents=True, exist_ok=True)
    for key, t in ep.get("thumbnails", {}).items():
        png = d / f"work/thumb_{key}.png"
        image(f"{t['prompt']}. Style: {ep['style'].replace('no text, no lettering, no logos, ', '')}", png)
        run(["ffmpeg", "-y", "-v", "error", "-i", png, "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
             "-q:v", "3", o / f"thumb_{key}.jpg"])
    print("thumbnails done")


# ---------- render helpers ----------
def ken_burns(img, dur, w, h, idx, out, vertical=False):
    frames = int(round(dur * FPS))
    zin = idx % 2 == 0
    z = f"'min(1+0.10*on/{frames},1.10)'" if zin else f"'1.10-0.10*on/{frames}'"
    if vertical:
        # blurred full-frame background with the whole picture fitted on top
        vf = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:3,eq=brightness=-0.12[bg];"
              f"[0:v]scale={w * 2}:-2,zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:"
              f"s={int(w * 1.4) // 2 * 2}x{int(w * 1.4 * 2 / 3) // 2 * 2}:fps={FPS},crop={w}:ih[fg];"
              f"[bg]loop=loop=-1:size=1,trim=duration={dur},fps={FPS}[bgl];[bgl][fg]overlay=0:(H-h)/2-140,format=yuv420p")
    else:
        vf = (f"[0:v]scale={w * 2}:-2,zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={FPS},"
              f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(dur - 0.35, 0)}:d=0.35,format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-filter_complex", vf, "-t", f"{dur:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "19", out])


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def caption_chunks(text, start, dur, width=42):
    """Split a scene's narration into caption cues, timed by character share."""
    parts = textwrap.wrap(text, width * 2)
    total = sum(len(p) for p in parts)
    t, cues = start, []
    for p in parts:
        span = dur * len(p) / total
        cues.append((t, t + span, "\n".join(textwrap.wrap(p, width))))
        t += span
    return cues


def write_srt(cues, path):
    path.write_text("".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n"
                            for i, (a, b, txt) in enumerate(cues, 1)))


def mix_audio(d, narr, total, music_cut, out):
    """Narration plus optional dirge/bright music, music ducked under the voice."""
    dirge, bright = d / "music/dirge.mp3", d / "music/bright.mp3"
    if not dirge.exists():
        run(["ffmpeg", "-y", "-v", "error", "-i", narr, "-af", f"apad,atrim=0:{total},loudnorm=I=-16:TP=-1.5",
             "-c:a", "aac", "-b:a", "192k", out])
        return
    parts = [f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{music_cut},afade=t=out:st={max(music_cut - 1.5, 0)}:d=1.5[m1]"]
    inputs = ["-i", narr, "-i", dirge]
    if bright.exists() and music_cut < total:
        inputs += ["-i", bright]
        parts.append(f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{total - music_cut},afade=t=in:d=1,"
                     f"afade=t=out:st={max(total - music_cut - 3, 0)}:d=3,adelay={int(music_cut * 1000)}:all=1[m2]")
        parts.append("[m1][m2]amix=inputs=2:normalize=0[m]")
    else:
        parts.append("[m1]anull[m]")
    parts += ["[m]volume=0.35[mv]", "[0:a]apad,atrim=0:" + str(total) + ",asplit=2[v1][v2]",
              "[mv][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]",
              "[duck][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]"]
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(parts), "-map", "[a]",
         "-c:a", "aac", "-b:a", "192k", out])


def build(ep, d, indices, vertical, name, extra_close=None):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    tmp = d / f"work/{name}"
    tmp.mkdir(parents=True, exist_ok=True)
    clips, auds, cues, t, music_cut = [], [], [], 0.0, None
    seq = [(i, d / f"work/audio/{i:02d}.mp3", ep["scenes"][i]["n"]) for i in indices]
    if extra_close:
        seq.append((indices[-1], d / "work/audio/short_close.mp3", extra_close))
    bright_at = ep.get("music", {}).get("bright_starts_at_scene")
    for k, (i, aud, text) in enumerate(seq):
        dur = duration(aud) + PAD
        if bright_at is not None and music_cut is None and i >= bright_at:
            music_cut = t
        clip = tmp / f"{k:02d}.mp4"
        if not clip.exists():
            ken_burns(d / f"work/img/{i:02d}.png", dur, w, h, k, clip, vertical)
        clips.append(clip)
        auds.append((aud, dur))
        cues += caption_chunks(text, t, dur - PAD, 30 if vertical else 42)
        t += dur
    total = t
    (tmp / "v.txt").write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", tmp / "v.txt", "-c", "copy", tmp / "video.mp4"])
    # narration track: each clip padded to its scene length
    filt = "".join(f"[{k}:a]apad,atrim=0:{dur:.3f}[a{k}];" for k, (_, dur) in enumerate(auds))
    filt += "".join(f"[a{k}]" for k in range(len(auds))) + f"concat=n={len(auds)}:v=0:a=1[out]"
    ins = [x for a, _ in auds for x in ("-i", a)]
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", filt, "-map", "[out]", tmp / "narr.wav"])
    mix_audio(d, tmp / "narr.wav", total, music_cut if music_cut is not None else total, tmp / "mix.m4a")
    out = d / f"out/{name}.mp4"
    srt = d / f"out/{name}.srt"
    write_srt(cues, srt)
    vf = []
    if vertical:  # burned-in captions for Shorts
        style = "FontName=DejaVu Sans,FontSize=11,Bold=1,PrimaryColour=&H00F0F8FF,OutlineColour=&H00201810,BorderStyle=1,Outline=2,Shadow=0,MarginV=60,Alignment=2"
        vf = ["-vf", f"subtitles={srt}:force_style='{style}'"]
    run(["ffmpeg", "-y", "-v", "error", "-i", tmp / "video.mp4", "-i", tmp / "mix.m4a", *vf, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", "-shortest", out])
    print(f"{name}: {out} ({total:.1f}s)")


def step_long(ep, d):
    (d / "out").mkdir(exist_ok=True)
    build(ep, d, list(range(len(ep["scenes"]))), False, "long")


def step_short(ep, d):
    (d / "out").mkdir(exist_ok=True)
    s = ep["short"]
    build(ep, d, s["scene_indices"], True, "short", extra_close=s.get("closing_line"))


STEPS = {"voice": step_voice, "images": step_images, "thumb": step_thumb, "long": step_long, "short": step_short}

if __name__ == "__main__":
    d = Path(sys.argv[1]).resolve()
    ep = json.loads((d / "episode.json").read_text())
    for name in sys.argv[2:] or list(STEPS):
        STEPS[name](ep, d)
