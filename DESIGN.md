# Dizayn sistema: suhrobrajabov.ru

Bu fayl saytning dizayn qoidalarini jamlaydi. Saytga, vizitkaga, postlarga va mijozga taklifga yangi narsa qo'shilsa, shu qoidalarga amal qilinadi. Claude ham shu faylga qarab ishlaydi.

## Ranglar
| Nomi (CSS) | Yorug' | Qorong'i | Qayerda |
|---|---|---|---|
| `--yashil` | #1b7f3b | #4cc274 | asosiy rang: tugmalar, ikonlar, belgilar |
| `--toq` | #0f5c2a | #8fe0aa | sarlavha urg'usi, narx |
| `--och` | #eaf6ee | #16261c | ikon foni, teglar |
| `--sariq` | #ffd54a | — | faqat asosiy CTA tugmasi va shior |
| `--matn` | #1f2d24 | #e4eee7 | asosiy matn |
| `--kul` | #5c6b61 | #9db0a4 | ikkinchi darajali matn |
| `--chiziq` | #dde7e0 | #243329 | ramkalar |
| `--fon` / `--oq` | #f7faf8 / #fff | #0c130f / #131d17 | sahifa foni va kartalar |

Qoidalar:
- Sariq rang sahifada faqat **bitta asosiy harakat** uchun ishlatiladi (Telegramda yozish yoki ariza).
- Yangi rang qo'shilmaydi. Kerak bo'lsa, avval shu jadvalga yoziladi.

## Shrift
- **Onest** (Google Fonts), qalinliklari: 400, 500, 600, 700, 800. U lotin va kirill harflarini bir xil chiroyli ko'rsatadi, shuning uchun ikkala sahifaga ham mos.
- Sarlavhalar: H1 46px/800, H2 32px/800, H3 17–22px/700. Asosiy matn 15–17px/400.
- Bitta sahifada faqat bitta shrift oilasi ishlatiladi.

## Ikonlar
- **Faqat Tabler Icons** (outline) ishlatiladi. Ijtimoiy tarmoq logolari uchun Simple Icons. Kutubxona: `~/Projects/oqish/resurslar/ikonlar/`.
- **Emoji ikon sifatida ishlatilmaydi.** Telegram xabari namunasidagi emoji bundan mustasno, chunki u haqiqiy xabarni ko'rsatadi.
- SVG HTML ichiga qo'yiladi (inline), `class="ik"` va `aria-hidden="true"` bilan. Rang `currentColor`, chiziq qalinligi 1.75.
- O'lchamlar: matn ichida 1.15em, tugmada 20px, karta ikoni 28px. Karta ikoni 52px kvadrat ichida turadi: `--och` fon, 14px burchak.

## Shakl va masofa
- Burchak radiusi: kartalar 18px, tugma va maydon 12–14px, teglar 99px.
- Soya faqat hover holatida beriladi: `0 14px 30px var(--soya)`.
- Animatsiya: hover'da 4px yuqoriga ko'tariladi. `prefers-reduced-motion` yoqilgan bo'lsa, animatsiya o'chadi.
