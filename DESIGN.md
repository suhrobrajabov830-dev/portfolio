# Dizayn sistema: suhrobrajabov.ru

Bu fayl saytning dizayn qoidalarini jamlaydi. Saytga, vizitkaga, postlarga va mijozga taklifga yangi narsa qo'shilsa, shu qoidalarga amal qilinadi. Claude ham shu faylga qarab ishlaydi.

## Ranglar
| Nomi (CSS) | Yorug' | Qorong'i | Qayerda |
|---|---|---|---|
| `--yashil` | #1b7f3b | #4cc274 | asosiy rang: tugmalar, ikonlar, belgilar |
| `--toq` | #0f5c2a | #8fe0aa | sarlavha urg'usi, narx |
| `--och` | #eaf6ee | #16261c | ikon foni, teglar |
| `--matn` | #1f2d24 | #e4eee7 | asosiy matn |
| `--kul` | #5c6b61 | #9db0a4 | ikkinchi darajali matn |
| `--chiziq` | #dde7e0 | #243329 | ramkalar |
| `--fon` / `--oq` | #f7faf8 / #fff | #0c130f / #131d17 | sahifa foni va kartalar |

Qoidalar:
- **Bitta urg'u rangi: yashil.** Sariq rang olib tashlandi (v2, 2026-12-15). Asosiy tugma yashil rangda, ikkinchi darajali tugma oq fonda ramka bilan.
- Bo'limlar navbatma-navbat `--fon` va oq (`--fon2`) fonda turadi.
- Yangi rang qo'shilmaydi. Kerak bo'lsa, avval shu jadvalga yoziladi.

## Shrift
- **Onest** (Google Fonts), qalinliklari: 400, 500, 600, 700, 800. U lotin va kirill harflarini bir xil chiroyli ko'rsatadi, shuning uchun ikkala sahifaga ham mos.
- Sarlavhalar: H1 38–64px/800 (ekranga qarab o'zgaradi), H2 28–40px/800, H3 17–22px/700. Asosiy matn 15–17px/400.
- Bitta sahifada faqat bitta shrift oilasi ishlatiladi.

## Ikonlar
- **Faqat Tabler Icons** (outline) ishlatiladi. Ijtimoiy tarmoq logolari uchun Simple Icons. Kutubxona: `~/Projects/oqish/resurslar/ikonlar/`.
- **Emoji ikon sifatida ishlatilmaydi.** Telegram xabari namunasidagi emoji bundan mustasno, chunki u haqiqiy xabarni ko'rsatadi.
- SVG HTML ichiga qo'yiladi (inline), `class="ik"` va `aria-hidden="true"` bilan. Rang `currentColor`, chiziq qalinligi 1.75.
- O'lchamlar: matn ichida 1.15em, tugmada 20px, karta ikoni 28px. Karta ikoni 52px kvadrat ichida turadi: `--och` fon, 14px burchak.

## Tuzilish
- **Menyu** sahifa tepasiga yopishib turadi, xira-shaffof fonda. Unda 4 ta havola, til tugmasi va yashil "Ariza" tugmasi bor. Telefonda faqat ism, til, "Ariza" va mavzu tugmasi ko'rinadi.
- **Bosh qism** ochiq fonda, yumshoq yashil nur bilan. Kichik belgi (pill), keyin katta sarlavha (64px gacha), sarlavhadagi almashadigan so'z yashil rangda.
- **Bo'lim** orasidagi masofa 96px, telefonda 64px.

## Shakl va masofa
- Burchak radiusi: kartalar 20px, tugma va maydon 12–14px, teglar 99px.
- Soya faqat hover holatida beriladi: `0 14px 30px var(--soya)`.
- Animatsiya: hover'da 4px yuqoriga ko'tariladi. `prefers-reduced-motion` yoqilgan bo'lsa, animatsiya o'chadi.

## 1-bosqich qo'shimchalari (2026-12-16)
- **Shrift** endi saytning o'zidan yuklanadi: `fonts/onest-*.woff2` (o'zgaruvchan shrift, 400–800). Google Fonts ishlatilmaydi.
- **Telefon menyusi:** 860px dan kichik ekranda "☰" tugmasi, ichida bo'limlar havolalari. 400px dan kichikda til havolasi menyu ichiga o'tadi.
- **Suzuvchi Telegram tugmasi** (`.tg-suzuvchi`): faqat telefonda, bosh qism, forma va footer ko'rinmaganda chiqadi. Rangi `--yashil`.
- **Telegram havolalari** tayyor matn bilan ochiladi: `t.me/suhrobrajab?text=...`.
- **Belgi:** `media/belgi.svg` (yashil kvadratda "SR"), `favicon.ico`, `apple-touch-icon.png`. Ulashish rasmi: `media/og.jpg`, `media/og-ru.jpg` (1200×630).
- Bosiladigan havolalar kamida 44px balandlikda.

## Birinchi ekran qoidalari (2026-12-29)
- Matn ustuni ostida bezak bo'lmaydi: 3D uychalar faqat videoning o'ng tomonida, telefonda umuman yuklanmaydi.
- Xizmatlar qatori ramkasiz, asosiy tugma soyasiz. Video ostidagi yozuv to'liq rangli fonda (`--oq` / `--matn`).
- Matn kontrasti ikkala mavzuda kamida 4,5:1. Qorong'i mavzuda `--yashil` ustidagi yozuv `#0c130f` bo'ladi, oq emas.
- Blokning faqat bir chetiga qo'yilgan rangli chiziq ishlatilmaydi.
