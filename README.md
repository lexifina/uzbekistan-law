# Oʻzbekiston: qonunlar tarixi

**Oʻzbekcha** · **[Read it in English](README.en.md)**

Bu repozitoriy Oʻzbekiston (UZ) qonunchiligini tarix sifatida saqlaydi: har bir qoida uchun bitta fayl va kuchga kirgan har bir qonun uchun bitta commit, u kuchga kirgan kun bilan sanalangan, har bir oʻzgarishni kiritgan qonun esa commit muallifi sifatida. U [lexifina/global-law](https://github.com/lexifina/global-law) ning umumiy tuzilishiga amal qiladi, u esa bu repozitoriyni jahon daraxtida `uz/` ga joylashtiradi.

**Hozir unda nima bor:** faqat Konstitutsiya. [`constitution/`](constitution/README.md) da 2026-yil 13-iyuldagi OʻRQ-1158-son Konstitutsiyaviy qonun bilan oʻzgartirilgan 2023-yilgi Konstitutsiya (amaldagi matn, 2026-yil 25-iyuldan kuchda), [`constitution/1992/`](constitution/1992/README.md) da esa 1992-yilgi Konstitutsiyaning 1992-yil 8-dekabrdan 2023-yil 1-mayda almashtirilgunga qadar barcha tahrirlari (16 ta tahrir), har biri oʻzbek (lotin va kirill yozuvida) va rus tillarida, Lex.uz dan. Har bir tahrir oʻz kunini `In-force:` treylerida saqlaydi. Boshqa qonunlar hali yoʻq.

**Uni qurish mumkinmi?** Sanalar boʻyicha oʻtgan tahrirlar internetda mavjud, ammo API yoki ommaviy yuklab olish imkoni yoʻq, shuning uchun qurish saytni sahifama-sahifa oʻqishi kerak.

**Commit sanalari tartibda emas.** Konstitutsiya tahrirlari faqat manbalarni qayd etgan birinchi commit ustiga, 1992-yilgi tahrirlar esa 2023-yilgi matndan keyin qoʻshilgan, shuning uchun `main` dagi sanalar orqaga ketadi. Sanani `git log --before` bilan emas, `In-force:` treylerlaridan oʻqing; toʻliq qurish bu tarixni sana tartibida qayta qurishi kerak.

**Rasmiy manbalar**

- [Lex.uz](https://lex.uz): tahrirlarni saqlaydi, rus va ingliz tillarida ham.

Barcha manbalar, holati bilan, [SOURCES.md](SOURCES.md) da. Bu fayllar qanday yaratilgani [REPRODUCE.md](REPRODUCE.md) da.

Bu repozitoriy huquqiy maslahat emas; muhim narsa uchun matnni Lex.uz da oʻqing.
## Vizualizatsiyalar

- [visualisations/](visualisations/): bu repozitoriydan chizilgan diagrammalar. Hali chizilmagan.

## Qanday tekshiriladi

- [vulnerabilities/](vulnerabilities/): global-law detektorlari topgan va qoʻlda tekshirilgan, bu qonundagi ehtimoliy tahririy xatolar. Hali ishga tushirilmagan.
