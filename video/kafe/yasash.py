"""Kafe uchun reklama videosi (namunaviy demo): kadr.html dagi ekranlar + diktor ovozi + fon musiqa.

Ishga tushirish (edge-tts o'rnatilgan Python bilan):
    python video/kafe/yasash.py        # o'zbekcha -> media/kafe.mp4, media/kafe.jpg
    python video/kafe/yasash.py ru     # ruscha    -> media/kafe-ru.mp4, media/kafe-ru.jpg
    python video/kafe/yasash.py ru ssenariy-biznes-ru.json  # Rossiyadagi biznes egalari uchun umumiy video
Kerak: ffmpeg, Google Chrome.
"""
import json
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

PAPKA = Path(__file__).resolve().parent
sys.path.insert(0, str(PAPKA.parent))
from yasash import (CHROME, FPS, VIDEO_KOD, AUDIO_KOD, ffmpeg, davomiylik,  # noqa: E402
                    ovoz_yasa, yakun_qatlami, musiqa_qosh)

LOYIHA = PAPKA.parent.parent
_ovoz_yasa = ovoz_yasa


def ovoz_yasa(matn, ss, fayl, urinish=25):
    """Ovoz xizmati ba'zan so'rovlarni cheklaydi: kutib, qayta urinamiz."""
    import time
    for n in range(urinish):
        try:
            d = _ovoz_yasa(matn, ss, fayl)
            time.sleep(3)
            return d
        except Exception as xato:  # edge-tts ulanishi uzilsa
            print(f"    ovoz xatosi, qayta urinish {n + 1}")
            time.sleep(4)
    raise SystemExit("Ovoz yasab bo'lmadi")


def kadr_chiz(param, chiqish):
    url = (PAPKA / "kadr.html").as_uri() + "?" + urllib.parse.urlencode(param)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1080,1920", "--virtual-time-budget=3000", f"--screenshot={chiqish}", url],
                   check=True, capture_output=True)


def klip(kadr, ovoz, ovoz_davom, chiqish, qoshimcha=0.6):
    davom = ovoz_davom + qoshimcha
    n = int(davom * FPS)
    vf = (f"scale=2160:3840,zoompan=z='min(zoom+0.0004,1.04)':d={n}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":s=1080x1920:fps={FPS},fade=t=in:st=0:d=0.25,fade=t=out:st={davom - 0.25:.2f}:d=0.25")
    ffmpeg("-loop", "1", "-i", str(kadr), "-i", str(ovoz), "-filter_complex",
           f"[0:v]{vf}[v];[1:a]adelay=150|150,apad,atrim=duration={davom:.2f}[a]",
           "-map", "[v]", "-map", "[a]", "-t", f"{davom:.2f}", *VIDEO_KOD, *AUDIO_KOD, str(chiqish))


def main():
    til = sys.argv[1] if len(sys.argv) > 1 else "uz"
    oxiri = "" if til == "uz" else f"-{til}"
    fayl = sys.argv[2] if len(sys.argv) > 2 else f"ssenariy{oxiri}.json"  # boshqa ssenariy ham berish mumkin
    ss = json.loads((PAPKA / fayl).read_text(encoding="utf-8"))
    umumiy = json.loads((PAPKA.parent / "ssenariy.json").read_text(encoding="utf-8"))
    ss.setdefault("kontakt", umumiy["kontakt"])
    ish = Path(tempfile.mkdtemp(prefix="video-kafe-"))
    print("Ish papkasi:", ish)
    klips = []
    for i, s in enumerate(ss["sahnalar"]):
        param = {**{k: v for k, v in s.items() if k != "ovoz"}, "til": til}
        kadr_chiz(param, ish / f"kadr{i}.png")
        d = ovoz_yasa(s["ovoz"], ss, ish / f"ovoz{i}.mp3")
        klip(ish / f"kadr{i}.png", ish / f"ovoz{i}.mp3", d, ish / f"klip{i}.mp4")
        klips.append(ish / f"klip{i}.mp4")
        print(f"  sahna {i + 1}: {d:.1f} s")

    # Yakun: bo'sh fon + shior va kontakt qatlami
    kadr_chiz({"kadr": "bosh", "til": til}, ish / "fon.png")
    yakun_qatlami(ss["yakun"], ss, ish / "qatlam.png")
    d = ovoz_yasa(ss["yakun"]["ovoz"], ss, ish / "ovoz-yakun.mp3")
    davom = d + 2.0
    ffmpeg("-loop", "1", "-t", f"{davom:.2f}", "-i", str(ish / "fon.png"), "-loop", "1", "-t", f"{davom:.2f}",
           "-i", str(ish / "qatlam.png"), "-i", str(ish / "ovoz-yakun.mp3"), "-filter_complex",
           f"[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[q];[0:v][q]overlay=0:0,"
           f"fade=t=out:st={davom - 0.4:.2f}:d=0.4,fps={FPS}[v];[2:a]adelay=500|500,apad,atrim=duration={davom:.2f}[a]",
           "-map", "[v]", "-map", "[a]", *VIDEO_KOD, *AUDIO_KOD, str(ish / "klip-yakun.mp4"))
    klips.append(ish / "klip-yakun.mp4")

    kir = [a for k in klips for a in ("-i", str(k))]
    ulash = "".join(f"[{i}:v][{i}:a]" for i in range(len(klips))) + f"concat=n={len(klips)}:v=1:a=1[v][a]"
    ffmpeg(*kir, "-filter_complex", ulash, "-map", "[v]", "-map", "[a]", *VIDEO_KOD, *AUDIO_KOD, str(ish / "m.mp4"))
    nom = ss.get("chiqish", f"kafe{oxiri}")
    chiqish = LOYIHA / "media" / f"{nom}.mp4"
    musiqa_qosh(ish / "m.mp4", chiqish)
    ffmpeg("-ss", "1.0", "-i", str(chiqish), "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "4",
           str(LOYIHA / "media" / f"{nom}.jpg"))
    print(f"Tayyor: {chiqish} ({davomiylik(chiqish):.1f} s)")


if __name__ == "__main__":
    main()
