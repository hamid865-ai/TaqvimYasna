package ir.yasna.planner;

import android.app.*;
import android.os.*;
import android.content.*;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.*;
import android.widget.*;
import org.json.*;

public class MainActivity extends Activity {
    private final int navy=Color.rgb(20,40,60), gold=Color.rgb(214,181,109);
    private LinearLayout root, list;
    private JSONArray tasks;
    private android.content.SharedPreferences prefs;

    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        getWindow().setStatusBarColor(navy); getWindow().setNavigationBarColor(navy);
        prefs=getSharedPreferences("yasna",0);
        try{tasks=new JSONArray(prefs.getString("tasks","[]"));}catch(Exception e){tasks=new JSONArray();}
        if(Build.VERSION.SDK_INT>=33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=android.content.pm.PackageManager.PERMISSION_GRANTED) requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},7);
        render();
    }
    private TextView label(String s,int size,int color){ TextView t=new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color); t.setPadding(12,10,12,10); return t; }
    private void render(){
        root=new LinearLayout(this); root.setOrientation(1); root.setBackgroundColor(Color.rgb(246,244,237));
        TextView head=label("پلنر یسنا  ✦",25,gold); head.setGravity(Gravity.CENTER); head.setTypeface(null,Typeface.BOLD); head.setBackgroundColor(navy); root.addView(head);
        TextView sub=label("برنامه‌ریزی امروز، آرامش فردا",14,Color.WHITE); sub.setGravity(Gravity.CENTER); sub.setBackgroundColor(navy); root.addView(sub);
        Button add=new Button(this); add.setText("＋ افزودن برنامه و یادآوری"); add.setTextColor(navy); add.setOnClickListener(v->addTask()); root.addView(add);
        ScrollView sc=new ScrollView(this); list=new LinearLayout(this); list.setOrientation(1); sc.addView(list); root.addView(sc,new LinearLayout.LayoutParams(-1,0,1));
        int pending=0,done=0;
        for(int i=0;i<tasks.length();i++){ JSONObject o=tasks.optJSONObject(i); if(o==null)continue; if(o.optBoolean("done"))done++;else pending++; }
        TextView count=label("باقی‌مانده: "+pending+"     انجام‌شده: "+done,15,navy); count.setGravity(Gravity.CENTER); root.addView(count);
        setContentView(root);
        for(int i=0;i<tasks.length();i++){ final JSONObject o=tasks.optJSONObject(i); if(o==null)continue;
            LinearLayout row=new LinearLayout(this); row.setOrientation(0); row.setGravity(Gravity.CENTER_VERTICAL); row.setPadding(8,5,8,5);
            CheckBox cb=new CheckBox(this); cb.setButtonTintList(android.content.res.ColorStateList.valueOf(gold)); cb.setChecked(o.optBoolean("done"));
            TextView title=label(o.optString("title"),16,navy); title.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1));
            if(o.optBoolean("done")) title.setPaintFlags(title.getPaintFlags()|16);
            cb.setOnCheckedChangeListener((v,checked)->{try{o.put("done",checked);}catch(Exception ignored){} if(checked)cancelReminder(o);else schedule(o);save();render();});
            Button del=new Button(this); del.setText("×"); del.setOnClickListener(v->{cancelReminder(o);int idx=tasksIndex(o);JSONArray n=new JSONArray();for(int k=0;k<tasks.length();k++)if(k!=idx)n.put(tasks.opt(k));tasks=n;save();render();});
            row.addView(cb);row.addView(title);row.addView(del);list.addView(row);
            TextView when=label(o.optString("whenText","بدون زمان"),12,Color.DKGRAY);when.setPadding(52,0,8,8);list.addView(when);
            View line=new View(this);line.setBackgroundColor(0xFFE2D9C8);list.addView(line,new LinearLayout.LayoutParams(-1,1));
        }
    }
    private int tasksIndex(JSONObject x){for(int i=0;i<tasks.length();i++)if(tasks.opt(i)==x)return i;return -1;}
    private void save(){prefs.edit().putString("tasks",tasks.toString()).apply();}
    private void addTask(){
        EditText input=new EditText(this);input.setHint("عنوان برنامه را بنویسید");
        new AlertDialog.Builder(this).setTitle("برنامه جدید").setView(input).setNegativeButton("انصراف",null).setPositiveButton("ادامه",(d,w)->{
            String title=input.getText().toString().trim();if(title.isEmpty())return;
            java.util.Calendar c=java.util.Calendar.getInstance();
            new DatePickerDialog(this,(dp,y,m,day)->{
                java.util.Calendar date=java.util.Calendar.getInstance();date.set(y,m,day);
                new TimePickerDialog(this,(tp,h,min)->{
                    date.set(java.util.Calendar.HOUR_OF_DAY,h);date.set(java.util.Calendar.MINUTE,min);date.set(java.util.Calendar.SECOND,0);
                    JSONObject o=new JSONObject();int id=(int)(System.currentTimeMillis()&0x7fffffff);
                    try{o.put("id",id);o.put("title",title);o.put("when",date.getTimeInMillis());o.put("done",false);o.put("whenText",String.format("%02d/%02d/%04d - %02d:%02d",day,m+1,y,h,min));tasks.put(o);}catch(Exception ignored){}
                    schedule(o);save();render();
                },c.get(java.util.Calendar.HOUR_OF_DAY),c.get(java.util.Calendar.MINUTE),true).show();
            },c.get(java.util.Calendar.YEAR),c.get(java.util.Calendar.MONTH),c.get(java.util.Calendar.DAY_OF_MONTH)).show();
        }).show();
    }
    private void schedule(JSONObject o){
        long at=o.optLong("when",0);if(at<=System.currentTimeMillis())return;
        AlarmManager am=(AlarmManager)getSystemService(ALARM_SERVICE);
        Intent i=new Intent(this,ReminderReceiver.class).putExtra("title",o.optString("title"));
        PendingIntent pi=PendingIntent.getBroadcast(this,o.optInt("id"),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        if(Build.VERSION.SDK_INT>=23)am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,at,pi);else am.set(AlarmManager.RTC_WAKEUP,at,pi);
    }
    private void cancelReminder(JSONObject o){
        Intent i=new Intent(this,ReminderReceiver.class);
        PendingIntent pi=PendingIntent.getBroadcast(this,o.optInt("id"),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        ((AlarmManager)getSystemService(ALARM_SERVICE)).cancel(pi);
    }
}