#!/usr/bin/env python3
"""Turns sky pictures, a greeting and a day off into everything Sulo needs, and prints the text for config.json.

  python3 siapkan.py <name> <first day> [--sampai <last day>] [--terang a.png --gelap b.png [--pagi c.png] [--sore d.png]]
                     [--judul "..." --judul-en "..." --baris "..." --baris-en "..."] [--libur "<name of the day off>"] [--ke <folder>]

--khusus hari-terang=c.png gives one place a picture of its own, and may be repeated.
Pictures, greeting and day off may each stand alone. The last two need a last day.

Needs ffmpeg and cwebp. Each picture is cut from its middle, so nothing that matters should stand near an edge.
"""
import argparse, datetime, hashlib, json, pathlib, re, subprocess, sys, tempfile

SIZES = {"hari": (1440, 1850), "penuh": (1440, 3120), "tablet": (2400, 1600), "lebar": (2560, 1000), "popup": (800, 600)}
MOST = 300_000


def run(*command, **more):
    return subprocess.run([str(c) for c in command], check=True, capture_output=True, **more).stdout


def size_of(path):
    out = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path)
    return tuple(int(n) for n in out.decode().strip().split(",")[:2])


def cut(source, target, size, folder):
    """Fills the size, then the best quality that stays under the limit."""
    w, h = size
    whole = pathlib.Path(folder) / "cut.png"
    run("ffmpeg", "-y", "-v", "error", "-i", source, "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}", "-frames:v", "1", whole)
    for quality in (88, 82, 76, 70, 62, 54):
        run("cwebp", "-quiet", "-q", quality, "-m", "6", "-sharp_yuv", whole, "-o", target)
        if target.stat().st_size <= MOST:
            return quality
    sys.exit(f"{source}: masih lebih dari 300 KB. Coba gambar yang lebih polos.")


def brightness(source):
    """Of the upper two thirds, where the words stand: 0 is black, 255 white."""
    small = run("ffmpeg", "-v", "error", "-i", source, "-vf", "crop=iw:ih*2/3:0:0,scale=16:16:flags=area,format=gray", "-frames:v", "1", "-f", "rawvideo", "-")
    return min(small), max(small), sum(small) / len(small)


def day(text):
    return datetime.date.fromisoformat(text).isoformat()


p = argparse.ArgumentParser()
p.add_argument("nama")
p.add_argument("mulai", type=day)
p.add_argument("--sampai", type=day)
p.add_argument("--ke", default=pathlib.Path(__file__).resolve().parent.parent / "tema")
for light in ("terang", "gelap"):
    p.add_argument(f"--{light}", type=pathlib.Path)
for light in ("pagi", "sore"):
    p.add_argument(f"--{light}", type=pathlib.Path)
p.add_argument("--khusus", action="append", default=[])
GREETING = {"judul": 32, "judul_en": 32, "baris": 45, "baris_en": 45}
for name in (*GREETING, "libur"):
    p.add_argument(f"--{name.replace('_', '-')}")
a = p.parse_args()
if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", a.nama):
    sys.exit("Nama hanya boleh huruf kecil, angka, dan tanda hubung.")
if a.sampai and a.sampai < a.mulai:
    sys.exit("Hari terakhir lebih awal dari hari pertama.")
if (a.terang is None) != (a.gelap is None) or (a.terang is None and (a.pagi or a.sore)):
    sys.exit("Gambar terang dan gelap harus ada dua-duanya.")
said = {name: getattr(a, name).strip() for name in GREETING if getattr(a, name)}
if said and len(said) < len(GREETING):
    sys.exit("Sapaan butuh keempatnya: --judul, --judul-en, --baris, --baris-en.")
for name, text in {**said, **({"libur": a.libur.strip()} if a.libur else {})}.items():
    most = GREETING.get(name, 45)
    if not 0 < len(text) <= most or re.search(r"https?:|www\.", text, re.I):
        sys.exit(f"--{name.replace('_', '-')} harus 1 sampai {most} huruf dan tanpa tautan.")
if (said or a.libur) and not a.sampai:
    sys.exit("Sapaan dan hari libur butuh hari terakhir: tambahkan --sampai.")
if a.libur and (datetime.date.fromisoformat(a.sampai) - datetime.date.fromisoformat(a.mulai)).days >= 14:
    sys.exit("Hari libur paling lama 14 hari per entri.")
if not (a.terang or said or a.libur):
    sys.exit("Isi paling sedikit satu: gambar, sapaan, atau --libur.")
own = {}
for pair in a.khusus:
    place, _, file = pair.partition("=")
    surface, _, light = place.partition("-")
    if surface not in SIZES or not light in ("terang", "gelap", "pagi", "sore") or not getattr(a, light) or not file:
        sys.exit(f"--khusus {pair}: tulis seperti hari-terang=gambar.png, dengan cahaya yang gambarnya juga diberikan.")
    own[place] = pathlib.Path(file)
folder = pathlib.Path(a.ke) / a.nama
if a.terang:
    folder.mkdir(parents=True, exist_ok=True)
pictures = {}
with tempfile.TemporaryDirectory() as work:
    for light in ("terang", "gelap", "pagi", "sore"):
        source = getattr(a, light)
        if source is None:
            continue
        w, h = size_of(source)
        need = max(max(tw / w, th / h) for tw, th in SIZES.values())
        if need > 1.25:
            print(f"Perhatian: {source.name} ({w}x{h}) akan diperbesar sampai {need:.1f} kali dan bisa terlihat buram.", file=sys.stderr)
        low, high, mean = brightness(source)
        if light == "gelap" and high > 150:
            print(f"Perhatian: {source.name} punya bagian terang. Tulisan putih di atasnya bisa sulit dibaca.", file=sys.stderr)
        if light != "gelap" and low < 90:
            print(f"Perhatian: {source.name} punya bagian gelap. Tulisan gelap di atasnya bisa sulit dibaca.", file=sys.stderr)
        for surface, size in SIZES.items():
            file = folder / f"{surface}-{light}.webp"
            cut(own.get(file.stem, source), file, size, work)
            data = file.read_bytes()
            pictures[file.stem] = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
theme = {"id": a.nama, "start": a.mulai, **({"end": a.sampai} if a.sampai else {})}
if pictures:
    theme["pictures"] = pictures
if said:
    theme["greeting"] = {"title": {"id": said["judul"], "en": said["judul_en"]}, "line": {"id": said["baris"], "en": said["baris_en"]}}
if a.libur:
    theme["holiday"] = a.libur.strip()
if pictures:
    print(f"Gambar ada di {folder}.", file=sys.stderr)
print("Tambahkan ini ke \"themes\" di config.json:", file=sys.stderr)
print(json.dumps(theme, indent=2, ensure_ascii=False))
