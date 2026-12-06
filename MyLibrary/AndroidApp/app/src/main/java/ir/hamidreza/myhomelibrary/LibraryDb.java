package ir.hamidreza.myhomelibrary;

import android.content.Context;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

public class LibraryDb extends SQLiteOpenHelper {
    private static final String DB_NAME = "library.db";
    private static final int DB_VERSION = 1;
    private final Context context;

    public LibraryDb(Context context) {
        super(context, DB_NAME, null, DB_VERSION);
        this.context = context.getApplicationContext();
        prepareDatabase();
    }

    private void prepareDatabase() {
        File dbFile = context.getDatabasePath(DB_NAME);
        if (dbFile.exists()) return;
        dbFile.getParentFile().mkdirs();
        try (InputStream in = context.getAssets().open("library.db");
             FileOutputStream out = new FileOutputStream(dbFile)) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = in.read(buffer)) > 0) out.write(buffer, 0, count);
            out.flush();
        } catch (Exception e) {
            throw new IllegalStateException("امکان آماده‌سازی پایگاه داده وجود ندارد: " + e.getMessage(), e);
        }
    }

    @Override public void onCreate(SQLiteDatabase db) { }
    @Override public void onUpgrade(SQLiteDatabase db, int oldVersion, int newVersion) { }
}
