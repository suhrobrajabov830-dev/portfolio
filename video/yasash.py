"""Saytdagi 3 ta videoni qayta yig'adi: yangi o'zbekcha diktor ovozi, yangi yakuniy karta, fon musiqa.

Manba: video/manba/*.mp4 (eski videolarning tasviri). Matn va vaqtlar: video/ssenariy.json.
Natija: media/<nom>.mp4

Ishga tushirish:
    python3 -m venv /tmp/vvenv && /tmp/vvenv/bin/pip install edge-tts
    /tmp/vvenv/bin/python video/yasash.py            # hammasi
    /tmp/vvenv/bin/python video/yasash.py reklama    # bittasi

Kerak: ffmpeg (brew install ffmpeg), Google Chrome.
"""
import asyncio
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts

PAPKA = Path(__file__).resolve().parent
LOYIHA = PAPKA.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30
VIDEO_KOD = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AUDIO_KOD = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def davomiylik(fayl):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(fayl)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def imlo(matn):
    """O'zbek lotin imlosi: o' g' -> oʻ gʻ (U+02BB), qolgan ' -> ʼ (U+02BC). AI ovoz shunda to'g'ri o'qiydi."""
    matn = re.sub(r"([oOgG])['’‘`]", lambda m: m.group(1) + "ʻ", matn)
    return re.sub(r"['’‘`]", "ʼ", matn)


def ovoz_yasa(matn, ss, fayl):
    asyncio.run(edge_tts.Communicate(imlo(matn), ss["ovoz"], rate=ss["tezlik"]).save(str(fayl)))
    return davomiylik(fayl)


def sahna_klipi(manba, s, ovoz, ovoz_davom, chiqish):
    """Manbadan [bosh, oxir] bo'lagini oladi; ovoz uzunroq bo'lsa, oxirgi kadr to'xtab turadi."""
    bolak = s["oxir"] - s["bosh"]
    davom = max(bolak, ovoz_davom + 0.6)
    vf = (f"trim=start={s['bosh']}:end={s['oxir']},setpts=PTS-STARTPTS,"
          f"tpad=stop_mode=clone:stop_duration={davom:.2f},trim=duration={davom:.2f},fps={FPS}")
    af = f"adelay=150|150,apad,atrim=duration={davom:.2f}"
    ffmpeg("-i", str(manba), "-i", str(ovoz), "-filter_complex", f"[0:v]{vf}[v];[1:a]{af}[a]",
           "-map", "[v]", "-map", "[a]", *VIDEO_KOD, *AUDIO_KOD, str(chiqish))


def yakun_qatlami(v, ss, chiqish):
    """Yakuniy karta yozuvlari: shaffof fonli PNG (Chrome orqali)."""
    qatorlar = "<br>".join(html.escape(q) for q in v["yakun_shior"])
    kontakt = "".join(f"<div>{html.escape(k)}</div>" for k in ss["kontakt"])
    qosh = f"<div class='qosh'>{html.escape(v['yakun_qoshimcha'])}</div>" if v.get("yakun_qoshimcha") else ""
    sahifa = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      html,body{{margin:0;background:transparent;width:1080px;height:1920px;font-family:-apple-system,"SF Pro Display",Arial,sans-serif}}
      .q{{position:absolute;top:720px;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:56px}}
      .shior{{background:#ffd54a;color:#1f2d24;font-weight:800;font-size:50px;line-height:1.3;text-align:center;white-space:nowrap;
              padding:30px 44px;border-radius:34px;transform:rotate(-2deg);box-shadow:0 22px 50px rgba(0,0,0,.28)}}
      .kontakt{{color:#fff;font-weight:700;font-size:48px;line-height:1.6;text-align:center;text-shadow:0 3px 12px rgba(0,0,0,.25)}}
      .qosh{{color:#fff;opacity:.9;font-weight:600;font-size:40px;margin-top:10px}}
    </style></head><body><div class="q"><div class="shior">{qatorlar}</div>
      <div class="kontakt">{kontakt}{qosh}</div></div></body></html>"""
    html_fayl = chiqish.with_suffix(".html")
    html_fayl.write_text(sahifa, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1080,1920", "--default-background-color=00000000",
                    f"--screenshot={chiqish}", html_fayl.as_uri()], check=True, capture_output=True)


def yakun_klipi(manba, v, ss, ish, ovoz, ovoz_davom, chiqish):
    fon = ish / "yakun-fon.png"
    ffmpeg("-ss", str(v["yakun_fon"]), "-i", str(manba), "-frames:v", "1", str(fon))
    qatlam = ish / "yakun-qatlam.png"
    yakun_qatlami(v, ss, qatlam)
    davom = ovoz_davom + 2.0
    filtr = (f"[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[q];"
             f"[0:v][q]overlay=0:0,fade=t=out:st={davom - 0.4:.2f}:d=0.4,fps={FPS}[v];"
             f"[2:a]adelay=500|500,apad,atrim=duration={davom:.2f}[a]")
    ffmpeg("-loop", "1", "-t", f"{davom:.2f}", "-i", str(fon), "-loop", "1", "-t", f"{davom:.2f}", "-i", str(qatlam),
           "-i", str(ovoz), "-filter_complex", filtr, "-map", "[v]", "-map", "[a]", *VIDEO_KOD, *AUDIO_KOD, str(chiqish))


def musiqa_qosh(kirish, chiqish):
    """O'zimiz sintez qilgan fon musiqa (mualliflik huquqi muammosi yo'q).

    120 BPM: baraban, xet, Am-F-C-G akkordlari va arpedjio. Diktor gapirganda musiqa pasayadi.
    """
    davom = davomiylik(kirish)
    r = "if(lt(mod(t,8),2),110,if(lt(mod(t,8),4),87.31,if(lt(mod(t,8),6),130.81,98)))"
    qadam = "floor(mod(t,1)*4)"
    kopaytma = f"if(eq({qadam},0),4,if(eq({qadam},1),6,if(eq({qadam},2),8,6)))"
    kick = "0.8*sin(2*PI*(45+90*exp(-mod(t,0.5)*35))*mod(t,0.5))*exp(-mod(t,0.5)*9)"
    xet = "0.06*(2*random(0)-1)*exp(-mod(t+0.25,0.5)*70)"
    pad = f"0.09*(sin(2*PI*2*{r}*t)+0.7*sin(2*PI*3*{r}*t)+0.5*sin(2*PI*4*{r}*t))"
    arp = f"0.11*sin(2*PI*{r}*{kopaytma}*t)*exp(-mod(t,0.25)*14)"
    ifoda = f"{kick}+{xet}+{pad}+{arp}".replace(",", "\\,")
    manba = f"aevalsrc=exprs={ifoda}:s=44100:d={davom:.2f}"
    filtr = (
        f"[1:a]volume=0.32,lowpass=f=7000,afade=t=in:d=1,"
        f"afade=t=out:st={davom - 1.5:.2f}:d=1.5,aformat=channel_layouts=stereo[m];"
        "[0:a]asplit=2[v][sc];"
        "[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
        "[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )
    ffmpeg("-i", str(kirish), "-f", "lavfi", "-i", manba, "-filter_complex", filtr, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(chiqish))


def video_yasa(nom, v, ss):
    manba = PAPKA / v["manba"]
    ish = Path(tempfile.mkdtemp(prefix=f"video-{nom}-"))
    klips = []
    for i, s in enumerate(v["sahnalar"]):
        ovoz = ish / f"ovoz{i}.mp3"
        d = ovoz_yasa(s["ovoz"], ss, ovoz)
        klip = ish / f"klip{i}.mp4"
        sahna_klipi(manba, s, ovoz, d, klip)
        klips.append(klip)
        print(f"  sahna {i + 1}: ovoz {d:.1f} s, klip {davomiylik(klip):.1f} s")
    ovoz = ish / "ovoz-yakun.mp3"
    d = ovoz_yasa(v["yakun_ovoz"], ss, ovoz)
    klip = ish / "klip-yakun.mp4"
    yakun_klipi(manba, v, ss, ish, ovoz, d, klip)
    klips.append(klip)
    print(f"  yakun: {davomiylik(klip):.1f} s")

    musiqasiz = ish / "musiqasiz.mp4"
    kirishlar = [a for k in klips for a in ("-i", str(k))]
    ulash = "".join(f"[{i}:v][{i}:a]" for i in range(len(klips))) + f"concat=n={len(klips)}:v=1:a=1[v][a]"
    ffmpeg(*kirishlar, "-filter_complex", ulash, "-map", "[v]", "-map", "[a]", *VIDEO_KOD, *AUDIO_KOD, str(musiqasiz))
    chiqish = LOYIHA / "media" / f"{nom}.mp4"
    musiqa_qosh(musiqasiz, chiqish)
    print(f"Tayyor: {chiqish} ({davomiylik(chiqish):.1f} s)")
    shutil.rmtree(ish, ignore_errors=True)


def main():
    ss = json.loads((PAPKA / "ssenariy.json").read_text(encoding="utf-8"))
    nomlar = sys.argv[1:] or list(ss["videolar"])
    for nom in nomlar:
        print(f"== {nom}")
        video_yasa(nom, ss["videolar"][nom], ss)


if __name__ == "__main__":
    main()
