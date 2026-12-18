package ir.yasna.planner;

import android.content.*;
import android.app.*;
import android.os.Build;
import org.json.*;

public class BootReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        if (!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction())) return;
        try {
            JSONArray a = new JSONArray(c.getSharedPreferences("yasna",0).getString("tasks","[]"));
            AlarmManager am = (AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
            for(int n=0;n<a.length();n++){
                JSONObject o=a.getJSONObject(n); long at=o.optLong("when",0);
                if(!o.optBoolean("done",false) && at>System.currentTimeMillis()){
                    Intent ri=new Intent(c,ReminderReceiver.class).putExtra("title",o.optString("title"));
                    PendingIntent pi=PendingIntent.getBroadcast(c,o.optInt("id"),ri,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
                    if(Build.VERSION.SDK_INT>=23) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,at,pi); else am.set(AlarmManager.RTC_WAKEUP,at,pi);
                }
            }
        } catch(Exception ignored) {}
    }
}
