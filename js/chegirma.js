// Bayram chegirmasi. Belgilangan vaqtda o'zi yoqiladi va o'zi o'chadi: HTML'dagi asl narxlarga tegilmaydi.
// O'zgartirish kerak bo'lsa, faqat shu uch qatorni o'zgartiring. Darhol o'chirish: FOIZ = 0.
(function () {
  var FOIZ = 50;
  var BOSH = Date.parse('2027-01-01T00:00:00+03:00');  // Moskva vaqti
  var OXIR = Date.parse('2027-01-04T00:00:00+03:00');  // 72 soat: shu paytdan eski narx qaytadi

  var hozir = Date.now();
  // Sinov uchun: faqat kompyuterdagi nusxada ?chegirma=1 yoki ?chegirma=0
  var sinov = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && /[?&]chegirma=([01])/.exec(location.search);
  var yoqiq = FOIZ > 0 && (sinov ? sinov[1] === '1' : hozir >= BOSH && hozir < OXIR);

  var ru = document.documentElement.lang === 'ru';
  function yangi(n) { return Math.round(n * (100 - FOIZ) / 100); }
  function yoz(n) { return String(n).replace(/\B(?=(\d{3})+$)/g, ' '); }

  // Kalkulyator shu funksiyani chaqiradi: paket narxlari chegirma bilan hisoblanadi.
  window.chegirmaPaket = function (D) {
    if (!yoqiq) return;
    Object.keys(D.paketlar).forEach(function (k) { D.paketlar[k][1] = yangi(D.paketlar[k][1]); });
    D.forma_matn += ru ? ' Праздничная скидка ' + FOIZ + '%.' : ' Bayram chegirmasi: ' + FOIZ + '%.';
  };
  // Boshlanishidan oldin lentada "boshlanishiga", chegirma paytida "tugashiga" qolgan vaqt sanaladi.
  var kutish = !yoqiq && !sinov && FOIZ > 0 && hozir < BOSH && BOSH - hozir < 864e5;
  if (!yoqiq && !kutish) return;

  // Faqat paket narxlari (oylik texnik yordam va namunadagi narxlar o'zgarmaydi).
  var NARX = ru ? /(15 000|18 000|30 000|45 000)(?= ₽)/g : /(1 200 000|1 500 000|3 500 000|5 000 000)/g;

  var css = '.chegirma-lenta{display:block;background:#0f5c2a;color:#fff;text-align:center;font-weight:600;font-size:15px;line-height:1.4;padding:12px 16px;text-decoration:none}' +
    '.chegirma-lenta b{font-weight:800}.chegirma-lenta u{text-underline-offset:3px;white-space:nowrap}' +
    '.chegirma-lenta{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 28px}' +
    '.chegirma-soat{display:inline-flex;align-items:center;gap:12px;white-space:nowrap}' +
    '.chegirma-soat .r{display:inline-flex;gap:6px}.chegirma-soat .r span{min-width:52px;padding:5px 6px 4px;border-radius:10px;background:#fff;color:#0f5c2a;font-size:11px;font-weight:600;line-height:1.2;text-align:center}' +
    '.chegirma-soat .r b{display:block;font-size:21px;line-height:1.1;font-variant-numeric:tabular-nums}' +
    's.eski-narx{color:var(--kul);font-weight:600;font-size:.68em;letter-spacing:0;text-decoration-thickness:1.5px;white-space:nowrap}' +
    '.narx s.eski-narx{display:block;margin-bottom:2px}p s.eski-narx{font-size:1em}' +
    '.kalk-chegirma{font-size:14px;font-weight:700;color:var(--yashil);margin-top:2px}';

  function almashtir(tugun) {
    var m, matn = tugun.nodeValue, oxirgi = 0, f = document.createDocumentFragment();
    NARX.lastIndex = 0;
    while ((m = NARX.exec(matn))) {
      f.appendChild(document.createTextNode(matn.slice(oxirgi, m.index)));
      var s = document.createElement('s'); s.className = 'eski-narx'; s.textContent = m[1] + (ru ? ' ₽' : '');
      f.appendChild(s);
      f.appendChild(document.createTextNode(' ' + yoz(yangi(+m[1].replace(/ /g, '')))));
      oxirgi = m.index + m[1].length;
    }
    if (!oxirgi) return;
    f.appendChild(document.createTextNode(matn.slice(oxirgi)));
    tugun.parentNode.replaceChild(f, tugun);
  }

  function boshla() {
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

    if (yoqiq) {
      document.querySelectorAll('.xk-narx, .paket .narx, .s-narx').forEach(function (el) {
        var w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), t = [];
        while (w.nextNode()) t.push(w.currentNode);
        t.forEach(almashtir);
        // Katta narxda eski narx tepada alohida turadi ("от" yangi narx yonida qoladi)
        var katta = el.matches('.narx') ? el : el.querySelector('.narx');
        var eski = katta && katta.querySelector('s.eski-narx');
        if (eski) katta.insertBefore(eski, katta.firstChild);
      });
    }

    var lenta = document.createElement('a');
    lenta.className = 'chegirma-lenta';
    lenta.href = document.getElementById('narxlar') ? '#narxlar' : (ru ? 'ru.html#narxlar' : '/#narxlar');
    var nom = ru ? ['ч', 'мин', 'сек'] : ['soat', 'daqiqa', 'soniya'];
    lenta.innerHTML = '<span>' + (ru
      ? 'В честь Нового года <b>скидка ' + FOIZ + '%</b> на все пакеты. <u>Смотреть цены</u>'
      : "Yangi yil munosabati bilan hamma paketlarga <b>" + FOIZ + "% chegirma</b>. <u>Narxlarni ko'rish</u>") +
      '</span><span class="chegirma-soat" role="timer"><span>' +
      (kutish ? (ru ? 'Начнётся через' : 'Boshlanishiga') : (ru ? 'До конца' : 'Tugashiga')) +
      '</span><span class="r">' + nom.map(function (n) { return '<span><b>00</b>' + n + '</span>'; }).join('') + '</span></span>';
    document.body.insertBefore(lenta, document.body.firstChild);

    var raqam = lenta.querySelectorAll('.r b'), tugash = kutish ? BOSH : OXIR, taymer;
    function sana() {
      var q = Math.max(0, Math.ceil((tugash - Date.now()) / 1000));
      [Math.floor(q / 3600), Math.floor(q / 60) % 60, q % 60].forEach(function (n, i) { raqam[i].textContent = (n < 10 ? '0' : '') + n; });
      if (q > 0) return;
      clearInterval(taymer);
      // Vaqt keldi: narxlar yangilanishi uchun sahifa qayta ochiladi (mijoz forma to'ldirayotgan bo'lsa, tegilmaydi)
      var band = [].some.call(document.querySelectorAll('form input, form textarea'), function (e) { return e.type !== 'hidden' && e.type !== 'checkbox' && e.type !== 'radio' && e.value !== e.defaultValue; });
      if (!band && !sinov) setTimeout(function () { location.reload(); }, 1000);
    }
    sana(); taymer = setInterval(sana, 1000);

    var summa = document.querySelector('.kalk-natija .summa');
    if (summa && yoqiq) {
      var k = document.createElement('div'); k.className = 'kalk-chegirma';
      k.textContent = ru ? 'Скидка ' + FOIZ + '% уже учтена' : FOIZ + '% chegirma hisobga olingan';
      summa.insertAdjacentElement('afterend', k);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boshla); else boshla();
})();
