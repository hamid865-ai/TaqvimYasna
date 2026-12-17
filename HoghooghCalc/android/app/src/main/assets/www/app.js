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
 return '<label>'+label+'<input id="'+id+'" type="'+type+'" inputmode="decimal" placeholder="'+placeholder+'"></label>';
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

// Annual index based mahrieh. Official annual values are not hard-coded until a complete verified dataset is added.
toolForm('mehrieh',
 field('مبلغ مهریه مندرج در عقدنامه (ریال)','mhAmount','مثلاً ۵۰۰۰۰۰۰۰۰')+
 field('شاخص سالانه سال قبل از پرداخت','mhCurrent','عدد رسمی شاخص')+
 field('شاخص سال عقد','mhMarriage','عدد رسمی شاخص')+
 field('سال عقد','mhYear','مثلاً ۱۳۸۰'),
 'calcMehrieh','mehriehResult');
$('calcMehrieh').onclick=()=>{
 const a=num('mhAmount'), now=num('mhCurrent'), then=num('mhMarriage');
 if(!(a>0&&now>0&&then>0)){show('mehriehResult','برای محاسبه دقیق، مبلغ مهریه و هر دو عدد شاخص سالانه رسمی با پایه یکسان را وارد کنید.');return;}
 const result=a*now/then;
 show('mehriehResult','مهریه به نرخ روز: <span class="big">'+money(result)+'</span><small>فرمول ماده ۱۰۸۲ قانون مدنی و آیین‌نامه اجرایی: مبلغ مهریه × شاخص سالانه سال قبل از پرداخت ÷ شاخص سال وقوع عقد. شاخص‌های واردشده باید از یک جدول رسمی و با سال پایه یکسان باشند. بانک شاخص سالانه کامل ۱۳۶۱ تا ۱۴۰۵ هنوز در این نسخه بارگذاری نشده؛ هیچ عددی حدس زده نمی‌شود.</small>');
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
 if(type==='monthly') rows=indexRows.filter(r=>year==='all'||r[0].startsWith(year+'-')).map(r=>({period:r[1],value:r[2],base:'۱۳۹۵=۱۰۰ (طبق داده فعلی فایل برنامه)'}));
 else rows=[];
 const title=type==='monthly'?'جدول شاخص ماهانه':'جدول شاخص سالانه';
 const head='<h3>'+title+'</h3><p>منبع ثبت‌شده در نسخه فعلی: جدول شاخص داخلی برنامه؛ پایه: '+(rows[0]?.base||'داده سالانه بارگذاری نشده')+'</p>';
 const table=rows.length?'<table class="index-table"><thead><tr><th>دوره</th><th>عدد شاخص</th><th>وضعیت</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+escapeHtml(r.period)+'</td><td>'+fmt(r.value)+'</td><td>ثبت‌شده در داده داخلی</td></tr>').join('')+'</tbody></table>':'<p>در حال حاضر رکورد سالانه رسمی در بانک داخلی برنامه بارگذاری نشده است. برای جلوگیری از عددسازی، جدول خالی نمایش داده می‌شود.</p>';
 $('indexPrint').innerHTML=head+table+'<p class="fine">تاریخ تهیه خروجی: '+new Date().toLocaleDateString('fa-IR')+' — اعداد منتشرنشده حدس زده نشده‌اند.</p>';
}
$('showIndex').onclick=renderIndex;
$('printIndex').onclick=()=>{
 renderIndex();
 if(window.Android&&typeof window.Android.printPdf==='function') window.Android.printPdf('جدول-شاخص-های-حقوقی');
 else window.print();
};
