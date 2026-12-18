'use strict';
// Version 0.4.2: live grouped numeric entry, author credit, and separate due/payment year-month selectors.
const $ = id => document.getElementById(id);
const digits = s => String(s ?? '').replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d));
function formatNumericInput(input) {
  if (!input || input.dataset.formatting === '1') return;
  const value = input.value;
  const caret = input.selectionStart == null ? value.length : input.selectionStart;
  const rawBefore = digits(value.slice(0, caret))
    .replace(/[٬,،\s]/g, '').replace(/[٫]/g, '.').replace(/[^0-9.]/g, '');
  let raw = digits(value)
    .replace(/[٬,،\s]/g, '').replace(/[٫]/g, '.').replace(/[^0-9.]/g, '');
  const firstDot = raw.indexOf('.');
  if (firstDot >= 0) raw = raw.slice(0, firstDot + 1) + raw.slice(firstDot + 1).replace(/\./g, '');
  const hasDot = raw.includes('.');
  let [whole, fraction = ''] = raw.split('.');
  whole = whole.replace(/\B(?=(\d{3})+(?!\d))/g, '٬');
  let formatted = whole + (hasDot ? '٫' + fraction : '');
  formatted = formatted.replace(/[0-9]/g, d => '۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
  const digitCountBeforeCaret = (rawBefore.match(/[0-9]/g) || []).length;
  let pos = 0, seenDigits = 0;
  while (pos < formatted.length && seenDigits < digitCountBeforeCaret) {
    if (/[۰-۹]/.test(formatted[pos])) seenDigits++;
    pos++;
  }
  input.dataset.formatting = '1';
  input.value = formatted;
  try { input.setSelectionRange(pos, pos); } catch (_) {}
  delete input.dataset.formatting;
}
function handleNumericInput(event) {
  const input = event.target;
  if (!input || typeof input.matches !== 'function' || !input.matches('input[inputmode="decimal"]')) return;
  if (event.isComposing) return;
  formatNumericInput(input);
}
// Delegated listeners also cover calculator fields created dynamically after page load.
document.addEventListener('input', handleNumericInput, true);
document.addEventListener('compositionend', handleNumericInput, true);
document.querySelectorAll('input[inputmode="decimal"]').forEach(formatNumericInput);

// Keep the author credit visible in the footer without changing the app theme.
const appFooter = document.querySelector('footer');
if (appFooter) {
  appFooter.innerHTML = '<span>ماشین حساب حقوقی</span><span class="credit">تهیه و تنظیم: سید حمیدرضا بخشیان</span><span>نسخه توسعه اندروید ۰.۴.۲</span>';
  const footerStyle = document.createElement('style');
  footerStyle.textContent = '.credit{color:var(--gold);font-weight:700;text-align:center}@media(max-width:560px){footer{flex-wrap:wrap;justify-content:center;gap:6px 16px;text-align:center}}';
  document.head.appendChild(footerStyle);
}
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

// Historical monthly table, transcribed from the published CBI index table (base 1395=100).
// Each row is stored in reverse calendar order (Esfand to Farvardin) as printed in the source PDF.
const historicalMonthlyRaw = [
[1375,4.826,4.746,4.706,4.625,4.545,4.464,4.424,4.344,4.344,4.344,4.344,4.344],
[1376,5.711,5.631,5.470,5.349,5.269,5.229,5.229,5.188,5.108,5.108,5.108,4.987],
[1377,6.797,6.636,6.516,6.435,6.274,6.194,6.113,6.033,6.033,5.953,5.953,5.953],
[1378,8.044,7.923,7.803,7.682,7.481,7.441,7.360,7.280,7.240,7.280,7.240,7.199],
[1379,8.929,8.768,8.688,8.647,8.486,8.406,8.326,8.285,8.165,8.245,8.124,8.124],
[1380,9.975,9.814,9.693,9.572,9.371,9.331,9.291,9.251,9.170,9.130,9.090,9.090],
[1381,11.744,11.583,11.382,11.141,10.940,10.779,10.779,10.618,10.578,10.578,10.417,10.176],
[1382,13.353,13.152,13.072,12.911,12.629,12.468,12.388,12.388,12.348,12.267,12.106,11.986],
[1383,15.440,15.160,15.000,14.800,14.640,14.520,14.360,14.320,14.240,14.080,13.880,13.720],
[1384,16.690,16.450,16.290,16.170,16.010,15.850,15.730,15.690,15.690,15.810,15.850,15.970],
[1385,19.310,19.100,18.860,18.500,18.060,17.900,17.660,17.330,17.250,17.250,16.970,16.810],
[1386,23.650,22.970,22.480,22.120,21.520,21.160,20.830,20.310,20.190,20.030,19.790,19.630],
[1387,27.830,27.710,27.830,27.950,27.590,27.390,26.950,25.940,25.460,25.340,24.780,24.370],
[1388,30.770,30.210,30.000,30.000,29.640,29.480,29.440,29.320,29.040,29.000,28.520,28.150],
[1389,36.840,35.630,34.750,33.870,33.340,32.980,32.380,32.140,31.730,31.410,31.170,31.050],
[1390,44.500,43.100,42.000,41.400,40.800,40.200,39.800,39.100,38.700,38.600,38.100,37.500],
[1391,62.900,60.500,57.500,56.400,55.200,52.700,50.300,48.900,48.100,47.100,46.600,45.500],
[1392,75.200,74.300,74.000,73.100,72.800,72.100,71.200,70.000,69.200,68.300,66.000,64.700],
[1393,87.400,86.300,85.600,85.400,83.800,82.600,81.400,80.400,79.300,78.200,76.900,76.000],
[1394,94.700,94.000,93.800,93.400,92.200,91.500,91.000,90.500,90.600,90.900,89.400,88.500],
[1395,105.900,103.700,102.500,101.700,100.200,100.000,99.600,99.200,98.300,97.700,96.300,95.000],
[1396,114.700,113.400,112.400,111.900,109.800,108.400,108.000,107.700,107.500,107.800,107.100,107.100],
[1397,176.800,167.700,162.100,159.300,153.600,148.400,141.900,133.800,126.800,122.600,117.500,115.600],
[1398,226.500,219.600,214.700,212.500,204.100,201.400,200.100,198.500,196.900,192.600,188.200,182.700],
[1399,374.200,363.000,347.500,338.900,326.100,302.800,281.300,270.800,261.800,249.800,240.200,229.900],
[1400,484.600,482.000,474.200,468.200,459.700,448.900,435.600,421.700,410.000,399.300,382.000,378.300],
[1401,794.300,745.100,713.400,679.800,663.500,649.500,631.000,614.800,600.400,575.400,520.400,495.100],
[1402,1097.300,1076.800,1066.100,1048.300,1014.800,995.900,971.600,940.600,908.800,885.800,858.300,834.900],
[1403,1531.200,1485.200,1433.600,1402.700,1379.300,1339.100,1306.400,1277.000,1242.200,1206.000,1159.600,1125.800]
];
const monthNamesFa=['فروردین','اردیبهشت','خرداد','تیر','مرداد','شهریور','مهر','آبان','آذر','دی','بهمن','اسفند'];
const historicalMonthlyRows=historicalMonthlyRaw.flatMap(row=>{
 const year=row[0], vals=row.slice(1).reverse();
 return vals.map((value,i)=>[String(year)+'-'+String(i+1).padStart(2,'0'),monthNamesFa[i]+' '+year,value]);
});
// Built-in Central Bank consumer-price index series (base 1395=100).
// Monthly values available in the referenced published table through Aban 1405.
const currentIndexRows = [
 ['1404-01','فروردین ۱۴۰۴',1589.5],['1404-02','اردیبهشت ۱۴۰۴',1625.7],['1404-03','خرداد ۱۴۰۴',1689.2],
 ['1404-04','تیر ۱۴۰۴',1742.7],['1404-05','مرداد ۱۴۰۴',1802.6],['1404-06','شهریور ۱۴۰۴',1877.9],
 ['1404-07','مهر ۱۴۰۴',1967.6],['1404-08','آبان ۱۴۰۴',2033.7],['1404-09','آذر ۱۴۰۴',2100.9],
 ['1404-10','دی ۱۴۰۴',2220.7],['1404-11','بهمن ۱۴۰۴',2408.4],['1404-12','اسفند ۱۴۰۴',2481.3],
 ['1405-01','فروردین ۱۴۰۵',2654.9],['1405-02','اردیبهشت ۱۴۰۵',2880.4],['1405-03','خرداد ۱۴۰۵',3092.3],
 ['1405-04','تیر ۱۴۰۵',3205.1],['1405-05','مرداد ۱۴۰۵',3323.9],['1405-06','شهریور ۱۴۰۵',3452.1],
 ['1405-07','مهر ۱۴۰۵',3611.1],['1405-08','آبان ۱۴۰۵',3777.8]
];
const indexRows = historicalMonthlyRows.concat(currentIndexRows);

const availableMonthlyYears = [...new Set(indexRows.map(row => row[0].slice(0, 4)))];
const yearOptions = availableMonthlyYears.map(year => `<option value="${year}">${year}</option>`).join('');
$('dStartYear').innerHTML = yearOptions;
$('dEndYear').innerHTML = yearOptions;
function populateDelayMonths(yearId, monthId, preferredMonth, chooseLast = false) {
  const year = $(yearId).value;
  const rows = indexRows.filter(row => row[0].startsWith(year + '-'));
  $(monthId).innerHTML = rows.map(row => {
    const month = Number(row[0].slice(5));
    return `<option value="${String(month).padStart(2, '0')}">${monthNamesFa[month - 1]}</option>`;
  }).join('');
  const preferred = String(preferredMonth || '').padStart(2, '0');
  if (rows.some(row => row[0].endsWith('-' + preferred))) $(monthId).value = preferred;
  else if (chooseLast && rows.length) $(monthId).value = rows[rows.length - 1][0].slice(5);
}
$('dStartYear').value = '1404';
$('dEndYear').value = '1405';
populateDelayMonths('dStartYear', 'dStartMonth', '01');
populateDelayMonths('dEndYear', 'dEndMonth', '08', true);
$('dStartYear').addEventListener('change', () => populateDelayMonths('dStartYear', 'dStartMonth', '01'));
$('dEndYear').addEventListener('change', () => populateDelayMonths('dEndYear', 'dEndMonth', '', true));
$('calcDelay').onclick = () => {
  const principal = amount('dPrincipal', 'dUnit');
  const startKey = $('dStartYear').value + '-' + $('dStartMonth').value;
  const endKey = $('dEndYear').value + '-' + $('dEndMonth').value;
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
      fee = base <= 200000000 ? base * 0.025 : base * 0.035;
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


// ===================== Extended legal calculators (version 0.4) =====================
const extraTools = [
 ['diya','محاسبه دیه','05 / DIYAH'],
 ['mehrieh','مهریه به نرخ روز','06 / MEHRIEH'],
 ['arbitration','حق‌الزحمه داور','07 / ARBITRATION'],
 ['expert','دستمزد کارشناس','08 / EXPERT FEE'],
 ['execution','هزینه اجرای احکام','09 / EXECUTION'],
 ['inheritance','محاسبه ارث','10 / INHERITANCE'],
 ['indices','بانک شاخص‌ها و PDF','11 / INDEX ARCHIVE']
];
const nav = document.querySelector('.tabs');
extraTools.forEach(([id,title,eyebrow]) => {
 const b=document.createElement('button'); b.className='tab'; b.dataset.page=id; b.textContent=title; nav.appendChild(b);
 const s=document.createElement('section'); s.id=id; s.className='panel';
 s.innerHTML='<div class="panel-head"><div><span class="eyebrow">'+eyebrow+'</span><h3>'+title+'</h3></div><span class="pill">نسخه ۱۴۰۵</span></div>';
 document.querySelector('main').insertBefore(s,document.querySelector('.disclaimer'));
});
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.tab,.panel').forEach(x=>x.classList.remove('active'));
 b.classList.add('active'); $(b.dataset.page).classList.add('active');
}));
function field(label,id,placeholder='',type='number'){
 const inputType = type === 'number' ? 'text' : type;
 return '<label>'+label+'<input id="'+id+'" type="'+inputType+'" inputmode="decimal" placeholder="'+placeholder+'"></label>';
}
function selectField(label,id,opts){
 return '<label>'+label+'<select id="'+id+'">'+opts.map(o=>'<option value="'+o[0]+'">'+o[1]+'</option>').join('')+'</select></label>';
}
function toolForm(id,html,button,result){
 $(id).insertAdjacentHTML('beforeend','<div class="grid">'+html+'</div><button class="primary" id="'+button+'">محاسبه</button><div class="result" id="'+result+'" aria-live="polite">نتیجه محاسبه اینجا نمایش داده می‌شود.</div>');
}
toolForm('diya',
 field('مبلغ دیه کامل سال ۱۴۰۵ (ریال)','dyFull','۲۱۰۰۰۰۰۰۰۰۰')+
 selectField('سهم دیه','dyFraction',[['1','دیه کامل'],['0.5','نصف دیه'],['0.3333333333','یک‌سوم دیه'],['0.25','یک‌چهارم دیه'],['0.1666666667','یک‌ششم دیه'],['0.125','یک‌هشتم دیه'],['0.1','یک‌دهم دیه'],['0.05','یک‌بیستم دیه'],['0.01','یک‌صدم دیه']])+
 selectField('نوع محاسبه','dyType',[['body','آسیب بدنی / عضو'],['death','دیه نفس (فوت)']])+
 selectField('ماه وقوع جنایت','dyMonth',[['normal','ماه عادی'],['sacred','ماه حرام']]),
 'calcDiya','diyaResult');
$('calcDiya').onclick=()=>{
 const full=num('dyFull'), fraction=Number($('dyFraction').value), sacred=$('dyMonth').value==='sacred', death=$('dyType').value==='death';
 if(!(full>0)){show('diyaResult','مبلغ دیه کامل را وارد کنید.');return;}
 const base=full*fraction, enhancement=(sacred&&death)?base/3:0;
 show('diyaResult','دیه پایه: <span class="big">'+money(base)+'</span>'+(enhancement?('تغلیظ یک‌سوم ماه حرام: <strong>'+money(enhancement)+'</strong><br>جمع: <span class="big">'+money(base+enhancement)+'</span>'):'جمع قابل محاسبه: <span class="big">'+money(base)+'</span>')+'<small>مبنای سال ۱۴۰۵: دیه کامل در ماه‌های غیرحرام ۲۱ میلیارد ریال. تغلیظ یک‌سوم فقط در دیه نفس و با تحقق شرایط قانونی ماه حرام اعمال می‌شود، نه در جراحات و صدمات اعضا. انتخاب سهم‌های کسری صرفاً ابزار محاسبه است؛ تعیین ارش، دیه مقدر و تداخل صدمات نیازمند تطبیق با قانون مجازات اسلامی و نظریه پزشکی قانونی است.</small>');
};

// Official annual CBI index table: values 1361-1401, base 1395=100.
// Source: CBI letter 02/10899 dated 1402/01/22, published with official annual table.
const annualIndexRows = [
[1361,.278],[1362,.319],[1363,.355],[1364,.379],[1365,.468],[1366,.597],[1367,.770],[1368,.903],[1369,.984],
[1370,1.189],[1371,1.480],[1372,1.814],[1373,2.456],[1374,3.665],[1375,4.520],[1376,5.298],[1377,6.358],[1378,7.516],[1379,8.463],
[1380,9.427],[1381,10.915],[1382,12.624],[1383,14.544],[1384,16.048],[1385,17.955],[1386,21.265],[1387,26.660],[1388,29.527],
[1389,33.188],[1390,40.321],[1391,52.635],[1392,70.916],[1393,81.948],[1394,91.714],[1395,100.000],[1396,109.650],
[1397,143.842],[1398,203.150],[1399,298.858],[1400,437.042],[1401,640.225]
];
toolForm('mehrieh',
 selectField('سال عقد','mhYear',annualIndexRows.map(r=>[String(r[0]),String(r[0])]))+
 selectField('سال پرداخت / مطالبه','mhPayYear',Array.from({length:44},(_,i)=>[String(1362+i),String(1362+i)]))+
 field('مبلغ مهریه مندرج در عقدنامه (ریال)','mhAmount','مثلاً ۵۰۰۰۰۰۰۰۰'),
 'calcMehrieh','mehriehResult');
$('calcMehrieh').onclick=()=>{
 const a=num('mhAmount'), marriage=Number($('mhYear').value), payment=Number($('mhPayYear').value);
 const then=annualIndexRows.find(r=>r[0]===marriage), now=annualIndexRows.find(r=>r[0]===payment-1);
 if(!(a>0)||!then||!now){show('mehriehResult','شاخص رسمی سال عقد یا شاخص سال قبل از پرداخت در بانک داخلی موجود نیست. برای جلوگیری از برآورد، نتیجه محاسبه نمی‌شود.');return;}
 const result=a*now[1]/then[1];
 show('mehriehResult','مهریه به نرخ روز: <span class="big">'+money(result)+'</span><small>شاخص سال عقد '+fmt(marriage)+': '+fmt(then[1])+'<br>شاخص سال قبل از پرداخت ('+fmt(payment-1)+'): '+fmt(now[1])+'<br>فرمول ماده ۱۰۸۲ قانون مدنی و ماده ۲ آیین‌نامه اجرایی: مبلغ مهریه × شاخص سال قبل از تأدیه ÷ شاخص سال وقوع عقد. منبع: نامه بانک مرکزی شماره ۰۲/۱۰۸۹۹ مورخ ۱۴۰۲/۰۱/۲۲، پایه ۱۳۹۵=۱۰۰. برای سال‌های ۱۴۰۲ تا ۱۴۰۵ شاخص رسمی سالانه در بانک داخلی موجود نیست و عمداً عددسازی نشده است.</small>');
};

// Arbitration tariff: agreement prevails; otherwise Article 2 of 1401 regulation.
toolForm('arbitration',
 field('میزان خواسته مالی (ریال)','arAmount','مبلغ خواسته')+
 selectField('نوع خواسته','arType',[['financial','مالی'],['nonfinancial','غیرمالی / غیرقابل تقویم']])+
 field('تعداد داور','arCount','۱'),
 'calcArbitration','arbitrationResult');
$('calcArbitration').onclick=()=>{
 const type=$('arType').value, x=num('arAmount'), count=Math.max(1,Math.floor(num('arCount')||1));
 if(type==='nonfinancial'){show('arbitrationResult','حق‌الزحمه پایه برای هر داور: <strong>۵٬۰۰۰٬۰۰۰ تا ۳۰٬۰۰۰٬۰۰۰ ریال</strong><br>برای '+fmt(count)+' داور: <strong>۵٬۰۰۰٬۰۰۰ تا '+fmt(30000000*count)+' ریال</strong><small>مبلغ در این بازه با توجه به پیچیدگی و میزان کار تعیین می‌شود؛ در موارد خاص با نظر مرجع صالح.</small>');return;}
 if(!(x>0)){show('arbitrationResult','میزان خواسته را وارد کنید.');return;}
 let left=x, fee=0; const bands=[[10000000000,.02],[40000000000,.01],[50000000000,.005],[Infinity,.0025]];
 for(const [cap,rate] of bands){const part=Math.min(left,cap);if(part>0)fee+=part*rate;left-=part;if(left<=0)break;}
 fee=Math.min(fee,1500000000);
 show('arbitrationResult','حق‌الزحمه کل تعرفه‌ای: <span class="big">'+money(fee)+'</span><small>مطابق ماده ۲ آیین‌نامه حق‌الزحمه داوری مصوب ۱۴۰۱: ۲٪ تا ۱۰ میلیارد ریال، ۱٪ مازاد تا ۵۰ میلیارد، نیم‌درصد مازاد تا ۱۰۰ میلیارد و ۰٫۲۵٪ مازاد؛ سقف کل ۱٫۵ میلیارد ریال. توافق معتبر طرفین/نهاد داوری بر تعرفه مقدم است. تعداد داوران لزوماً موجب ضرب تعرفه در تعداد نمی‌شود؛ تعرفه برای دعواست.</small>');
};

// Official appraisal valuation tariff (Article 11, 1402 amendment); expert/authority may set a different amount.
toolForm('expert',
 field('ارزش موضوع ارزیابی (ریال)','exAmount','مبلغ ارزیابی')+
 selectField('تعداد کارشناسان','exCount',[['1','یک کارشناس'],['2','دو کارشناس از یک رشته'],['3','سه کارشناس از یک رشته']])+
 selectField('نوع کار','exKind',[['normal','ارزیابی عادی'],['damage','تعیین علت یا میزان خسارت (+۵۰٪)'],['used','کالا و قطعات مستعمل (+۵۰٪)']]),
 'calcExpert','expertResult');
$('calcExpert').onclick=()=>{
 const x=num('exAmount'), count=Number($('exCount').value), kind=$('exKind').value;
 if(!(x>0)){show('expertResult','ارزش موضوع کارشناسی را وارد کنید.');return;}
 const bands=[[250000000,0],[750000000,.0045],[4000000000,.003],[25000000000,.0015],[120000000000,.0009],[350000000000,.0007],[500000000000,.0003],[1000000000000,.00022],[2000000000000,.00018],[Infinity,.00012]];
 let left=x, fee=6000000;
 left=Math.max(0,left-250000000);
 for(const [cap,rate] of bands){const p=Math.min(left,cap);if(p>0)fee+=p*rate;left-=p;if(left<=0)break;}
 if(count>1)fee*=1-(.30*(count-1));
 if(kind!=='normal')fee*=1.5;
 fee=Math.min(fee,1180000000);
 show('expertResult','دستمزد برآوردی هر کارشناس: <span class="big">'+money(fee)+'</span><small>محاسبه بر پایه ماده ۱۱ تعرفه دستمزد کارشناسان رسمی با اصلاحیه ۱۴۰۲/۰۸/۲۰ برای «ارزیابی» است. سقف ماده ۱۱ برای هر کارشناس ۱٬۱۸۰٬۰۰۰٬۰۰۰ ریال است. این فرمول برای تمام رشته‌ها/موضوعات قابل تعمیم نیست؛ تعرفه اختصاصی رشته، حداقل‌ها، تبصره‌ها و نظر مقام ارجاع‌کننده ممکن است متفاوت باشد. در هیئت هم‌رشته‌ای، کسر ۳۰٪ برای هر کارشناس اضافی به‌صورت تقریبی اعمال شده و باید با متن ارجاع تطبیق شود.</small>');
};

// Civil enforcement execution fee.
toolForm('execution',
 selectField('نوع اجرا','enType',[['financial','محکوم‌به مالی'],['eviction','تخلیه عین مستأجره'],['nonfinancial','اجرای حکم غیرمالی']])+
 field('مبلغ محکوم‌به یا اجاره ماهانه (ریال)','enAmount','مبلغ مبنا'),
 'calcExecution','executionResult');
$('calcExecution').onclick=()=>{
 const x=num('enAmount'), type=$('enType').value;
 if(!(x>0)){show('executionResult','مبلغ مبنا را وارد کنید.');return;}
 if(type==='nonfinancial'){show('executionResult','تعرفه اجرای حکم غیرمالی در سال ۱۴۰۵: از ۴۰۰٬۰۰۰ تا ۱٬۸۰۰٬۰۰۰ ریال؛ مبلغ دقیق تابع نوع حکم و بخشنامه مربوط است.');return;}
 const fee=type==='financial'?x*.05:x*.3;
 show('executionResult','حق اجرا / هزینه برآوردی: <span class="big">'+money(fee)+'</span><small>'+(type==='financial'?'ماده ۱۵۸ قانون اجرای احکام مدنی: حق اجرا معادل ۵٪ محکوم‌به است؛ هزینه‌های ضروری اجرای حکم جداگانه اضافه می‌شوند.':'ماده ۱۵۹ قانون اجرای احکام مدنی: در تخلیه مورد اجاره غیرمنقول، حق اجرا معادل ۱۰٪ اجاره‌بهای سه ماه (۳۰٪ اجاره یک ماه) است.')+' این ابزار اجرای احکام دادگستری را محاسبه می‌کند، نه اجرای اسناد رسمی اداره ثبت. مبنای نهایی را واحد اجرا تعیین می‌کند.</small>');
};

// Simplified inheritance distribution for direct descendants with surviving spouse and/or parents.
toolForm('inheritance',
 field('ترکه خالص پس از دیون و وصیت (ریال)','inEstate','مبلغ خالص')+
 selectField('همسر باقی‌مانده','inSpouse',[['none','ندارد'],['wife','زوجه'],['husband','زوج']])+
 selectField('پدر متوفی زنده است؟','inFather',[['no','خیر'],['yes','بله']])+
 selectField('مادر متوفی زنده است؟','inMother',[['no','خیر'],['yes','بله']])+
 field('تعداد پسران','inSons','۰')+field('تعداد دختران','inDaughters','۰'),
 'calcInheritance','inheritanceResult');
$('calcInheritance').onclick=()=>{
 const estate=num('inEstate'), sons=Math.max(0,Math.floor(num('inSons'))), daughters=Math.max(0,Math.floor(num('inDaughters')));
 const spouse=$('inSpouse').value, father=$('inFather').value==='yes', mother=$('inMother').value==='yes', kids=sons+daughters>0;
 if(!(estate>0)){show('inheritanceResult','ترکه خالص را وارد کنید.');return;}
 if(!kids){show('inheritanceResult','این نسخه فقط سناریوی دارای فرزند را پشتیبانی می‌کند. برای نبود فرزند، وجود اجداد، خواهر/برادر، وصیت و موانع ارث، باید سناریوی کامل‌تری بررسی شود.');return;}
 let parts=[];
 let wifeShare=spouse==='wife'?1/8:0, husbandShare=spouse==='husband'?1/4:0;
 let motherShare=mother?1/6:0, fatherShare=father?1/6:0;
 let remain=1-wifeShare-husbandShare-motherShare-fatherShare;
 if(remain<0){show('inheritanceResult','ترکیب انتخاب‌شده نیازمند بررسی قواعد عَول و فروض است؛ نتیجه خودکار ارائه نمی‌شود.');return;}
 if(wifeShare)parts.push('سهم زوجه (۱/۸): '+money(estate*wifeShare));
 if(husbandShare)parts.push('سهم زوج (۱/۴): '+money(estate*husbandShare));
 if(motherShare)parts.push('سهم مادر (۱/۶): '+money(estate*motherShare));
 if(fatherShare)parts.push('سهم پدر (۱/۶): '+money(estate*fatherShare));
 const units=sons*2+daughters, per=units?estate*remain/units:0;
 if(sons)parts.push('سهم هر پسر (دو برابر دختر): '+money(per*2)+'؛ تعداد: '+fmt(sons));
 if(daughters)parts.push('سهم هر دختر: '+money(per)+'؛ تعداد: '+fmt(daughters));
 show('inheritanceResult',parts.join('<br>')+'<hr>باقی‌مانده برای فرزندان: <strong>'+money(estate*remain)+'</strong><small>محاسبه فقط برای فرض وجود فرزند و با فرض نبود وارث/مانع مؤثر دیگر است. سهم پدر و مادر در حضور فرزند، در حالت عادی هر یک ۱/۶؛ سهم زوجه با وجود فرزند ۱/۸ و سهم زوج ۱/۴ است. دیون، هزینه کفن، حقوق متعلق به اعیان، وصیت تا ثلث، حمل، حجب، تعدد زوجات، ارث اقلیت‌های دینی و موانع ارث در این فرم کامل پوشش داده نشده‌اند؛ خروجی را تقسیم‌نامه قطعی تلقی نکنید.</small>');
};

// Index archive, table and Android-native PDF print.
const indexPanel=$('indices');
indexPanel.insertAdjacentHTML('beforeend',
 '<p class="hint">داده‌های قابل نمایش فعلی از فایل شاخص ماهانه داخل برنامه خوانده می‌شود. سری ماهانه و سالانه و پایه‌های آماری جدا نگه داشته می‌شوند؛ هیچ مقدار مفقودی در این صفحه تخمین زده نمی‌شود.</p>'+
 '<div class="grid">'+selectField('نوع جدول','ixType',[['monthly','ماهانه'],['annual','سالانه']])+selectField('سال','ixYear',[['all','همه سال‌ها'],...Array.from({length:45},(_,i)=>[String(1361+i),String(1361+i)])])+'</div>'+
 '<div class="row-actions"><button class="primary" id="showIndex">نمایش جدول</button><button class="primary" id="printIndex">دریافت PDF جدول شاخص‌ها</button></div>'+
 '<div id="indexPrint" class="result index-print" aria-live="polite"></div>'+
 '<p class="fine">توجه: تا زمان بارگذاری و تطبیق مجموعه رسمی کامل، این صفحه فقط رکوردهای موجود در برنامه را نشان می‌دهد. برای مهریه، شاخص سالانه رسمی سال قبل از پرداخت لازم است. برای تأخیر تأدیه، از شاخص‌های ماهانه اعلامی بانک مرکزی و تفسیر رأی وحدت رویه ۸۵۰ استفاده می‌شود.</p>');
function renderIndex(){
 const type=$('ixType').value, year=$('ixYear').value;
 let rows=[];
 if(type==='monthly') rows=indexRows.filter(r=>year==='all'||r[0].startsWith(year+'-')).map(r=>({period:r[1],value:r[2],base:'پایه ۱۳۹۵=۱۰۰؛ داده ماهانه فعلی برنامه'}));
 else rows=annualIndexRows.filter(r=>year==='all'||String(r[0])===year).map(r=>({period:String(r[0]),value:r[1],base:'۱۳۹۵=۱۰۰؛ نامه رسمی بانک مرکزی ۰۲/۱۰۸۹۹'}));
 const title=type==='monthly'?'جدول شاخص ماهانه':'جدول شاخص سالانه';
 const head='<h3>'+title+'</h3><p>منبع: '+(type==='annual'?'نامه رسمی بانک مرکزی شماره ۰۲/۱۰۸۹۹ مورخ ۱۴۰۲/۰۱/۲۲، سال‌های ۱۳۶۱ تا ۱۴۰۱':'جدول شاخص ماهانه بانک مرکزی، بازنشرشده در PDF تاریخ ۱۷ آذر ۱۴۰۵')+'؛ پایه: '+(rows[0]?.base||'داده رسمی در این بازه بارگذاری نشده')+'</p>';
 const table=rows.length?'<table class="index-table"><thead><tr><th>دوره</th><th>عدد شاخص</th><th>وضعیت</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+escapeHtml(r.period)+'</td><td>'+fmt(r.value)+'</td><td>ثبت‌شده در داده داخلی</td></tr>').join('')+'</tbody></table>':'<p>برای این سال داده رسمی در بانک داخلی برنامه بارگذاری نشده است. جدول فقط رکوردهای رسمی تأییدشده را نشان می‌دهد و عدد مفقود تخمین زده نمی‌شود.</p>';
 $('indexPrint').innerHTML=head+table+'<p class="fine">تاریخ تهیه خروجی: '+new Date().toLocaleDateString('fa-IR')+' — اعداد منتشرنشده حدس زده نشده‌اند.</p>';
}
$('showIndex').onclick=renderIndex;
$('printIndex').onclick=()=>{
 renderIndex();
 if(window.Android&&typeof window.Android.printPdf==='function') window.Android.printPdf('جدول-شاخص-های-حقوقی');
 else window.print();
};
