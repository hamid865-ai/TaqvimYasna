package ir.hamidreza.myhomelibrary;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import java.io.*;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int EXPORT_DB = 41, IMPORT_DB = 42;
    private static final int NAVY = Color.rgb(20,40,60), NAVY2 = Color.rgb(32,59,84);
    private static final int GOLD = Color.rgb(214,181,109), CREAM = Color.rgb(247,245,239);
    private LibraryDb helper;
    private SQLiteDatabase db;
    private LinearLayout content;
    
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(NAVY);
        getWindow().setNavigationBarColor(NAVY);
        getWindow().getDecorView().setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        helper = new LibraryDb(this);
        db = helper.getWritableDatabase();
        buildShell();
        showDashboard();
    }

    private void buildShell() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(CREAM);
        TextView header = text("کتابخانه شخصی من",23,GOLD,true);
        header.setGravity(Gravity.CENTER);
        header.setBackgroundColor(NAVY);
        header.setPadding(12,22,12,22);
        root.addView(header);
        ScrollView scroll = new ScrollView(this);
        content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(16,14,16,24);
        scroll.addView(content);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout nav = new LinearLayout(this);
        nav.setOrientation(LinearLayout.HORIZONTAL);
        nav.setBackgroundColor(NAVY);
        String[][] items = {{"خانه","dashboard"},{"کتاب‌ها","books"},{"اشخاص","persons"},{"امانت‌ها","loans"},{"ابزارها","tools"}};
        for (String[] item : items) {
            Button b = new Button(this);
            b.setText(item[0]); b.setTextSize(11); b.setTextColor(GOLD);
            b.setAllCaps(false); b.setBackgroundColor(NAVY);
            b.setOnClickListener(v -> openPage(item[1]));
            nav.addView(b,new LinearLayout.LayoutParams(0,-2,1));
        }
        root.addView(nav);
        setContentView(root);
    }

    private TextView text(String value,int size,int color,boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size);
        t.setTextColor(color); if(bold)t.setTypeface(null,Typeface.BOLD);
        t.setGravity(Gravity.RIGHT); t.setPadding(4,8,4,8); return t;
    }
    private Button button(String label,Runnable action) {
        Button b = new Button(this); b.setText(label); b.setTextColor(GOLD);
        b.setAllCaps(false); b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(NAVY2));
        b.setOnClickListener(v -> action.run()); return b;
    }
    private EditText field(String hint) {
        EditText e = new EditText(this); e.setHint(hint); e.setTextSize(15);
        e.setGravity(Gravity.RIGHT); return e;
    }
    private LinearLayout card() {
        LinearLayout l = new LinearLayout(this); l.setOrientation(1);
        l.setPadding(12,8,12,8); l.setBackgroundColor(Color.WHITE);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1,-2);
        p.setMargins(0,8,0,8); l.setLayoutParams(p); return l;
    }
    private String safe(String s) { return s==null||s.trim().isEmpty()?"—":s; }
    private void toast(String s) { Toast.makeText(this,s,Toast.LENGTH_LONG).show(); }
    private String today() { return new SimpleDateFormat("yyyy-MM-dd",Locale.US).format(new Date()); }
    private void clear(String title) { content.removeAllViews(); content.addView(text(title,21,NAVY,true)); }
    private void openPage(String page) {
        if(page.equals("dashboard"))showDashboard();
        else if(page.equals("books"))showBooks("");
        else if(page.equals("persons"))showPersons();
        else if(page.equals("loans"))showLoans();
        else showTools();
    }
    private long count(String table) {
        try(Cursor c=db.rawQuery("SELECT COUNT(*) FROM "+table,null)){return c.moveToFirst()?c.getLong(0):0;}
    }
    private long activeLoans() {
        try(Cursor c=db.rawQuery("SELECT COUNT(*) FROM Loans WHERE ReturnDate IS NULL OR ReturnDate=''",null)){return c.moveToFirst()?c.getLong(0):0;}
    }

    private void showDashboard() {
        clear("داشبورد کتابخانه");
        content.addView(text("به کتابخانه شخصی خودت خوش آمدی",16,NAVY2,false));
        TextView stats=text("📚 کتاب‌ها: "+count("Books")+"     👥 اشخاص: "+count("Persons")+"\n📦 امانت‌های فعال: "+activeLoans(),18,CREAM,true);
        stats.setBackgroundColor(NAVY2); stats.setPadding(18,24,18,24); content.addView(stats);
        content.addView(text("میانبرها",17,NAVY,true));
        content.addView(button("مدیریت کتاب‌ها",()->showBooks("")));
        content.addView(button("مدیریت اشخاص",()->showPersons()));
        content.addView(button("ثبت و بازگشت امانت",()->showLoans()));
        content.addView(button("پشتیبان‌گیری و انتقال دیتابیس",()->showTools()));
        content.addView(text("نسخه اندروید ۱.۰ | آفلاین و مبتنی بر SQLite",12,Color.DKGRAY,false));
    }

    private void showBooks(String query) {
        clear("مدیریت کتاب‌ها");
        EditText search=field("جستجو در عنوان، شابک یا توضیحات");
        search.setSingleLine(true); search.setText(query); content.addView(search);
        content.addView(button("جستجو",()->showBooks(search.getText().toString().trim())));
        content.addView(button("＋ افزودن کتاب",()->bookDialog(null)));
        String sql="SELECT BookID,Title,ISBN,Status FROM Books WHERE Title LIKE ? OR IFNULL(ISBN,'') LIKE ? OR IFNULL(Description,'') LIKE ? ORDER BY BookID DESC";
        try(Cursor c=db.rawQuery(sql,new String[]{"%"+query+"%","%"+query+"%","%"+query+"%"})) {
            while(c.moveToNext()) {
                final long id=c.getLong(0); String title=c.getString(1),isbn=c.getString(2),status=c.getString(3);
                LinearLayout item=card(); item.addView(text(title,17,NAVY,true));
                item.addView(text("شابک: "+safe(isbn)+" | وضعیت: "+safe(status),13,Color.DKGRAY,false));
                item.addView(button("ویرایش",()->bookDialog(id)));
                item.addView(button("حذف",()->confirmDelete("Books","BookID",id,()->showBooks(query))));
                content.addView(item);
            }
        }
    }

    private void bookDialog(Long id) {
        EditText title=field("عنوان کتاب"),isbn=field("شابک"),desc=field("توضیحات");
        if(id!=null)try(Cursor c=db.rawQuery("SELECT Title,ISBN,Description FROM Books WHERE BookID=?",new String[]{String.valueOf(id)})){
            if(c.moveToFirst()){title.setText(c.getString(0));isbn.setText(c.getString(1));desc.setText(c.getString(2));}
        }
        LinearLayout box=new LinearLayout(this);box.setOrientation(1);box.addView(title);box.addView(isbn);box.addView(desc);
        new AlertDialog.Builder(this).setTitle(id==null?"افزودن کتاب":"ویرایش کتاب").setView(box)
        .setNegativeButton("انصراف",null).setPositiveButton("ذخیره",(d,w)->{
            if(title.getText().toString().trim().isEmpty()){toast("عنوان کتاب الزامی است");return;}
            ContentValues v=new ContentValues();v.put("Title",title.getText().toString().trim());
            String code=isbn.getText().toString().trim();if(code.isEmpty())v.putNull("ISBN");else v.put("ISBN",code);v.put("Description",desc.getText().toString().trim());
            v.put("UpdatedAt",new SimpleDateFormat("yyyy-MM-dd HH:mm:ss",Locale.US).format(new Date()));
            if(id==null){v.put("Status","available");db.insert("Books",null,v);}
            else db.update("Books",v,"BookID=?",new String[]{String.valueOf(id)});
            showBooks("");
        }).show();
    }

    private void showPersons() {
        clear("مدیریت اشخاص");
        content.addView(button("＋ افزودن شخص",()->personDialog(null)));
        try(Cursor c=db.rawQuery("SELECT PersonID,FullName,Phone FROM Persons ORDER BY FullName",null)) {
            while(c.moveToNext()) {
                long id=c.getLong(0); LinearLayout item=card();
                item.addView(text(c.getString(1),17,NAVY,true));
                item.addView(text("تلفن: "+safe(c.getString(2)),13,Color.DKGRAY,false));
                item.addView(button("ویرایش",()->personDialog(id)));
                item.addView(button("حذف",()->confirmDelete("Persons","PersonID",id,()->showPersons())));
                content.addView(item);
            }
        }
    }
    private void personDialog(Long id) {
        EditText name=field("نام و نام خانوادگی"),phone=field("تلفن"),email=field("ایمیل");
        if(id!=null)try(Cursor c=db.rawQuery("SELECT FullName,Phone,Email FROM Persons WHERE PersonID=?",new String[]{""+id})){
            if(c.moveToFirst()){name.setText(c.getString(0));phone.setText(c.getString(1));email.setText(c.getString(2));}
        }
        LinearLayout box=new LinearLayout(this);box.setOrientation(1);box.addView(name);box.addView(phone);box.addView(email);
        new AlertDialog.Builder(this).setTitle("اطلاعات شخص").setView(box).setNegativeButton("انصراف",null)
        .setPositiveButton("ذخیره",(d,w)->{
            if(name.getText().toString().trim().isEmpty())return;
            ContentValues v=new ContentValues();v.put("FullName",name.getText().toString().trim());
            v.put("Phone",phone.getText().toString());v.put("Email",email.getText().toString());
            if(id==null)db.insert("Persons",null,v);else db.update("Persons",v,"PersonID=?",new String[]{""+id});
            showPersons();
        }).show();
    }

    private void showLoans() {
        clear("امانت کتاب‌ها"); content.addView(button("＋ ثبت امانت",()->loanDialog()));
        try(Cursor c=db.rawQuery("SELECT L.LoanID,B.Title,P.FullName,L.LoanDate,L.DueDate,L.ReturnDate FROM Loans L JOIN Books B ON B.BookID=L.BookID JOIN Persons P ON P.PersonID=L.PersonID ORDER BY L.LoanID DESC",null)) {
            while(c.moveToNext()) {
                long id=c.getLong(0); String title=c.getString(1),person=c.getString(2),date=c.getString(3),due=c.getString(4),ret=c.getString(5);
                LinearLayout item=card(); item.addView(text(title,16,NAVY,true));
                item.addView(text("امانت‌گیرنده: "+person+"\nامانت: "+date+" | سررسید: "+safe(due)+"\n"+((ret==null||ret.isEmpty())?"وضعیت: امانت فعال":"وضعیت: بازگشته"),13,Color.DKGRAY,false));
                if(ret==null||ret.isEmpty())item.addView(button("ثبت بازگشت کتاب",()->{
                    ContentValues v=new ContentValues();v.put("ReturnDate",today());
                    db.update("Loans",v,"LoanID=?",new String[]{""+id});
                    ContentValues bv=new ContentValues();bv.put("Status","available");
                    db.update("Books",bv,"BookID=(SELECT BookID FROM Loans WHERE LoanID=?)",new String[]{""+id});
                    showLoans();
                }));
                content.addView(item);
            }
        }
    }

    private void loanDialog() {
        Cursor books=db.rawQuery("SELECT BookID,Title FROM Books WHERE Status='available' ORDER BY Title",null);
        Cursor people=db.rawQuery("SELECT PersonID,FullName FROM Persons WHERE IsActive=1 ORDER BY FullName",null);
        if(!books.moveToFirst()||!people.moveToFirst()){books.close();people.close();toast("ابتدا کتاب و شخص را ثبت کن");return;}
        String[] bs=new String[books.getCount()];int i=0;do{bs[i++]=books.getString(1);}while(books.moveToNext());
        String[] ps=new String[people.getCount()];i=0;do{ps[i++]=people.getString(1);}while(people.moveToNext());
        books.moveToFirst();people.moveToFirst();
        Spinner bspin=new Spinner(this),pspin=new Spinner(this);
        bspin.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,bs));
        pspin.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,ps));
        EditText due=field("تاریخ سررسید (YYYY-MM-DD)");
        LinearLayout box=new LinearLayout(this);box.setOrientation(1);
        box.addView(text("کتاب",14,NAVY,true));box.addView(bspin);
        box.addView(text("امانت‌گیرنده",14,NAVY,true));box.addView(pspin);box.addView(due);
        new AlertDialog.Builder(this).setTitle("ثبت امانت").setView(box)
        .setNegativeButton("انصراف",(d,w)->{books.close();people.close();})
        .setPositiveButton("ثبت",(d,w)->{
            long bid=0,pid=0;
            try(Cursor c=db.rawQuery("SELECT BookID FROM Books WHERE Status='available' ORDER BY Title LIMIT 1 OFFSET "+bspin.getSelectedItemPosition(),null)){if(c.moveToFirst())bid=c.getLong(0);}
            try(Cursor c=db.rawQuery("SELECT PersonID FROM Persons WHERE IsActive=1 ORDER BY FullName LIMIT 1 OFFSET "+pspin.getSelectedItemPosition(),null)){if(c.moveToFirst())pid=c.getLong(0);}
            if(bid>0&&pid>0){
                ContentValues v=new ContentValues();v.put("BookID",bid);v.put("PersonID",pid);
                v.put("LoanDate",today());v.put("DueDate",due.getText().toString());db.insert("Loans",null,v);
                ContentValues bv=new ContentValues();bv.put("Status","loaned");db.update("Books",bv,"BookID=?",new String[]{""+bid});
            }
            books.close();people.close();showLoans();
        }).show();
    }

    private void showTools() {
        clear("ابزارها و انتقال اطلاعات");
        content.addView(text("پایگاه داده اندروید با همان ساختار SQLite نسخه ویندوز ساخته شده است.",15,NAVY2,false));
        content.addView(button("خروجی گرفتن از دیتابیس",()->createExport()));
        content.addView(button("وارد کردن دیتابیس ویندوز یا نسخه پشتیبان",()->createImport()));
        content.addView(text("برای انتقال اطلاعات: در ویندوز برنامه را ببند و از فایل data/library.db یک کپی بگیر. در گوشی گزینه وارد کردن را بزن و فایل را انتخاب کن. پیش از جایگزینی، از دیتابیس فعلی گوشی نسخه پشتیبان بگیر.",13,Color.DKGRAY,false));
    }
    private void createExport() {
        Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("application/x-sqlite3");i.putExtra(Intent.EXTRA_TITLE,"library_android_backup.db");
        startActivityForResult(i,EXPORT_DB);
    }
    private void createImport() {
        Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");startActivityForResult(i,IMPORT_DB);
    }
    private void copy(InputStream in,OutputStream out)throws Exception {
        byte[] b=new byte[8192];int n;while((n=in.read(b))>0)out.write(b,0,n);out.flush();
    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(resultCode!=RESULT_OK||data==null)return;
        Uri uri=data.getData();
        try {
            if(requestCode==EXPORT_DB) {
                db.close();
                try(InputStream in=new FileInputStream(getDatabasePath("library.db"));OutputStream out=getContentResolver().openOutputStream(uri)){copy(in,out);}
                db=helper.getWritableDatabase();toast("نسخه پشتیبان ذخیره شد");
            } else if(requestCode==IMPORT_DB) {
                db.close();File tmp=new File(getCacheDir(),"import.db");
                try(InputStream in=getContentResolver().openInputStream(uri);OutputStream out=new FileOutputStream(tmp)){copy(in,out);}
                SQLiteDatabase check=SQLiteDatabase.openDatabase(tmp.getPath(),null,SQLiteDatabase.OPEN_READONLY);
                Cursor verify=check.rawQuery("SELECT name FROM sqlite_master WHERE type='table' AND name='Books'",null);
                boolean valid=verify.moveToFirst();verify.close();check.close();
                if(!valid)throw new Exception("فایل انتخاب‌شده دیتابیس کتابخانه نیست");
                File target=getDatabasePath("library.db");
                if(target.exists())target.delete();
                try(InputStream in=new FileInputStream(tmp);OutputStream out=new FileOutputStream(target)){copy(in,out);}
                db=helper.getWritableDatabase();toast("دیتابیس وارد شد");showDashboard();
            }
        } catch(Exception e) {
            try{db=helper.getWritableDatabase();}catch(Exception ignored){}
            toast("خطا در انتقال دیتابیس: "+e.getMessage());
        }
    }
    private void confirmDelete(String table,String key,long id,Runnable done) {
        new AlertDialog.Builder(this).setMessage("این مورد حذف شود؟").setNegativeButton("خیر",null)
        .setPositiveButton("بله",(d,w)->{db.delete(table,key+"=?",new String[]{""+id});done.run();}).show();
    }
    @Override protected void onDestroy() {
        if(db!=null&&db.isOpen())db.close();if(helper!=null)helper.close();super.onDestroy();
    }
}
