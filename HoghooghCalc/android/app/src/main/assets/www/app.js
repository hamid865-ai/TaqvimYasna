'use strict';
const $ = id => document.getElementById(id);
const digits = s => String(s ?? '').replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
const num = id => {
  const raw = digits($(id)?.value ?? '').replace(/[٬,،\s]/g, '').replace(/٫/g, '.');
  const n = Number(raw);
  return Number.isFinite(n) ? n : 0;
};
const fmt = n => new Intl.NumberFormat('fa-IR', { maximumFractionDigits: 2 }).format(Number.isFinite(n) ? n : 0);
const money = n => `${fmt(n)} ریال <small>(${fmt(n / 10)} تومان)</small>`;
const amount = (id, unitId) => num(id) * ($(unitId).value === 'toman' ? 10 : 1);
const show = (id, html) => { $(id).innerHTML = html; };
const escapeHtml = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// Navigation and theme
 document.querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.tab,.panel').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); $(b.dataset.page).classList.add('active');
}));
$('themeBtn').onclick = () => {
  document.body.classList.toggle('light');
  localStorage.setItem('legalTheme', document.body.classList.contains('light') ? 'light' : 'dark');
};
if (localStorage.getItem('legalTheme') === 'light') document.body.classList.add('light');

// Built-in Central Bank consumer-price index series (base 1395=100).
// Monthly values available in the referenced published table through Aban 1405.
const indexRows = [
 ['1404-01','فروردین ۱۴۰۴',1589.5],['1404-02','اردیبهشت ۱۴۰۴',1625.7],['1404-03','خرداد ۱۴۰۴',1689.2],
 ['1404-04','تیر ۱۴۰۴',1742.7],['1404-05','مرداد ۱۴۰۴',1802.6],['1404-06','شهریور ۱۴۰۴',1877.9],
 ['1404-07','مهر ۱۴۰۴',1967.6],['1404-08','آبان ۱۴۰۴',2033.7],['1404-09','آذر ۱۴۰۴',2100.9],
 ['1404-10','دی ۱۴۰۴',2220.7],['1404-11','بهمن ۱۴۰۴',2408.4],['1404-12','اسفند ۱۴۰۴',2481.3],
 ['1405-01','فروردین ۱۴۰۵',2654.9],['1405-02','اردیبهشت ۱۴۰۵',2880.4],['1405-03','خرداد ۱۴۰۵',3092.3],
 ['1405-04','تیر ۱۴۰۵',3205.1],['1405-05','مرداد ۱۴۰۵',3323.9],['1405-06','شهریور ۱۴۰۵',3452.1],
 ['1405-07','مهر ۱۴۰۵',3611.1],['1405-08','آبان ۱۴۰۵',3777.8]
];
const monthOptions = indexRows.map(([key,label]) => `<option value="${key}">${label}</option>`).join('');
$('dStartMonth').innerHTML = monthOptions;
$('dEndMonth').innerHTML = monthOptions;
$('dStartMonth').value = '1404-01';
$('dEndMonth').value = '1405-08';
function indexFor(key) { const row = indexRows.find(x => x[0] === key); return row ? row[2] : null; }
$('calcDelay').onclick = () => {
  const principal = amount('dPrincipal', 'dUnit');
  const startKey = $('dStartMonth').value, endKey = $('dEndMonth').value;
  const startRow = indexRows.find(x => x[0] === startKey), endRow = indexRows.find(x => x[0] === endKey);
  if (!(principal > 0) || !startRow || !endRow) { show('delayResult', 'مبلغ بدهی و هر دو ماه را مشخص کنید.'); return; }
  if (endKey < startKey) { show('delayResult', 'ماه پرداخت نمی‌تواند قبل از ماه سررسید باشد.'); return; }
  const adjusted = principal * endRow[2] / startRow[2], damage = adjusted - principal;
  show('delayResult', `مبلغ به‌روز‌شده با شاخص: <span class="big">${money(adjusted)}</span>خسارت تأخیر تأدیه: <strong>${money(damage)}</strong><hr>شاخص ${startRow[1]}: <strong>${fmt(startRow[2])}</strong><br>شاخص ${endRow[1]}: <strong>${fmt(endRow[2])}</strong><br>نسبت شاخص پرداخت به سررسید: <strong>${fmt(endRow[2] / startRow[2])}</strong><br><small>فرمول رأی وحدت‌رویه ۸۵۰: اصل دین × شاخص زمان تأدیه ÷ شاخص زمان سررسید/مطالبه. شاخص‌ها از جدول ماهانه شاخص بهای کالاها و خدمات مصرفی با پایه ۱۳۹۵=۱۰۰ انتخاب شده‌اند. شرایط ماده ۵۲۲، از جمله مطالبه طلب، تمکن و امتناع مدیون، باید جداگانه احراز شود. برای ماه‌های پس از آبان ۱۴۰۵، با انتشار شاخص جدید، جدول برنامه باید به‌روزرسانی شود.</small>`);
};

// Court fees 1405: progressive first-instance rate, not a flat rate on the whole claim.
$('calcCourt').onclick = () => {
  const type = $('cType').value, stage = $('cStage').value, base = amount('cAmount', 'cUnit');
  let fee = 0, note = '';
  if (type === 'unknown') {
    fee = 1500000; note = 'هزینه علی‌الحساب برای خواسته‌ای که هنگام ثبت، بهای آن مشخص نیست؛ پس از تعیین بها ممکن است مابه‌التفاوت مطالبه شود.';
  } else if (type === 'nonfinancial') {
    fee = num('cNon');
    if (fee < 400000 || fee > 1800000) { show('courtResult', 'مبلغ دعوای غیرمالی را در بازه ۴۰۰٬۰۰۰ تا ۱٬۸۰۰٬۰۰۰ ریال و مطابق ردیف دقیق تعرفه انتخاب کنید.'); return; }
    note = 'دعاوی غیرمالی بازه تعرفه دارند؛ رقم دقیق باید با نوع دعوا و مرجع رسیدگی تطبیق داده شود.';
  } else {
    if (!(base > 0)) { show('courtResult', 'بهای خواسته را وارد کنید.'); return; }
    if (stage === 'first') {
      fee = Math.min(base, 200000000) * 0.025 + Math.max(0, base - 200000000) * 0.035;
      note = 'مرحله بدوی: ۲٫۵٪ تا ۲۰۰ میلیون ریال و ۳٫۵٪ فقط نسبت به مازاد.';
    } else if (stage === 'appeal') {
      fee = base * 0.045; note = 'واخواهی / تجدیدنظر: ۴٫۵٪ مبلغ مورد اعتراض.';
    } else {
      fee = base * 0.055; note = 'فرجام‌خواهی / اعاده دادرسی / اعتراض ثالث: ۵٫۵٪ مبلغ مبنای اعتراض، حسب مورد.';
    }
  }
  show('courtResult', `هزینه دادرسی برآوردی: <span class="big">${money(fee)}</span>${note}<br><small>تعرفه خدمات دفاتر، کارشناسی، اجرای احکام، هزینه‌های ابلاغ و سایر اقلام مستقل در این رقم نیستند. پیش از پرداخت، ردیف دقیق جدول شماره ۱۶ قانون بودجه ۱۴۰۵ و نوع مرجع رسیدگی کنترل شود.</small>`);
};

// Article 9 tariff for financial civil claims.
function tierFee(x) {
  const bands = [[500000000, .08], [1500000000, .07], [8000000000, .05], [20000000000, .04], [Infinity, .03]];
  let left = x, sum = 0;
  for (const [cap, rate] of bands) { const part = Math.min(left, cap); if (part > 0) sum += part * rate; left -= part; if (left <= 0) break; }
  return sum;
}
$('calcFee').onclick = () => {
  const type = $('fType').value, base = amount('fAmount', 'fUnit'), agreed = num('fAgreed');
  if (type !== 'financial') { show('feeResult', 'تعرفه دعاوی غیرمالی، کیفری، خانواده و امور خاص تابع مواد جداگانه آیین‌نامه است و نباید با فرمول ماده ۹ دعاوی مالی محاسبه شود. برای جلوگیری از اعلام رقم نادرست، این دسته در این نسخه به‌صورت خودکار محاسبه نمی‌شود.'); return; }
  if (!(base > 0)) { show('feeResult', 'بهای خواسته را وارد کنید.'); return; }
  const tariff = $('fFinal').value === 'final' ? base * .10 : tierFee(base);
  const taxBasis = Math.max(tariff, agreed || 0);
  show('feeResult', `حق‌الوکاله تعرفه‌ای ماده ۹: <span class="big">${money(tariff)}</span>${agreed > 0 ? `مبلغ توافقی واردشده: <strong>${money(agreed)}</strong><br>مبنای حداقلی بررسی تمبر با لحاظ مبلغ توافقی/تعرفه: <strong>${money(taxBasis)}</strong><br>` : ''}<small>در حالت رأی قطعی از حیث بهای خواسته، ۱۰٪ بهای خواسته؛ در غیر این صورت نرخ‌های پلکانی ماده ۹. این محاسبه تعرفه کل است و تقسیم بین مراحل، قرارداد، نوع دعوا و مقررات خاص باید جداگانه بررسی شود.</small>`);
};

// Article 103 stamp: 5% of the relevant base, but not below the statutory tariff floor.
$('calcStamp').onclick = () => {
  const agreed = num('sFee'), minimum = num('sMin');
  if (!(agreed > 0 || minimum > 0)) { show('stampResult', 'مبلغ حق‌الوکاله دریافتی/قراردادی یا حداقل تعرفه قانونی این مرحله را وارد کنید.'); return; }
  const basis = Math.max(agreed, minimum), tax = basis * .05;
  show('stampResult', `تمبر مالیاتی علی‌الحساب (۵٪): <span class="big">${money(tax)}</span>مبنای محاسبه: ${money(basis)}<br><small>${minimum > agreed ? 'حداقل تعرفه قانونی به دلیل بیشتر بودن، مبنا قرار گرفت.' : 'مبلغ قراردادی/دریافتی مبنا قرار گرفت؛ مشروط به اینکه کمتر از حداقل تعرفه قانونی نباشد.'} ماده ۱۰۳ قانون مالیات‌های مستقیم برای هر مرحله و حسب نوع دعوا قواعد حداقل جداگانه دارد. این بخش سهم کانون، مرکز و صندوق را محاسبه نمی‌کند.</small>`);
};

// PWA service worker
if ('serviceWorker' in navigator) window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
