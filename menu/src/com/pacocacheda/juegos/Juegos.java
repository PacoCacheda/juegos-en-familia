package com.pacocacheda.juegos;

import android.content.*;
import android.content.pm.*;
import android.content.res.Resources;
import android.database.Cursor;
import android.media.tv.TvContract;
import android.net.Uri;
import android.os.Build;
import android.util.Log;
import java.util.*;

/** Los juegos instalados: cualquier app con la accion JUEGO. Los publica como destacados para la pantalla de inicio. */
final class Juegos {
    static final String JUEGO = "com.pacocacheda.juegos.JUEGO", CANAL = "Para jugar hoy";

    static final class Juego { String paquete, nombre, descripcion; Uri portada; long desde; }

    static List<Juego> lista(Context c) {
        PackageManager pm = c.getPackageManager(); List<Juego> l = new ArrayList<>();
        for (ResolveInfo r : pm.queryIntentActivities(new Intent(JUEGO), 0)) try {
            Juego j = new Juego(); j.paquete = r.activityInfo.packageName; j.nombre = r.loadLabel(pm).toString();
            // Solo los juegos firmados con la misma clave que esta app.
            if (pm.checkSignatures(c.getPackageName(), j.paquete) != PackageManager.SIGNATURE_MATCH) continue;
            Resources s = pm.getResourcesForApplication(j.paquete); int d = s.getIdentifier("descripcion", "string", j.paquete), p = s.getIdentifier("portada", "drawable", j.paquete);
            j.descripcion = d == 0 ? "" : s.getString(d); j.portada = p == 0 ? null : Uri.parse("android.resource://" + j.paquete + "/drawable/portada");
            j.desde = pm.getPackageInfo(j.paquete, 0).firstInstallTime; l.add(j);
        } catch (PackageManager.NameNotFoundException ignorada) { }
        Collections.sort(l, new Comparator<Juego>() { public int compare(Juego a, Juego b) { return Long.compare(a.desde, b.desde); } });
        return l;
    }

    static boolean abrir(Context c, String paquete) {
        for (Juego j : lista(c)) if (j.paquete.equals(paquete)) {
            c.startActivity(new Intent(JUEGO).setPackage(paquete).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true;
        }
        return false;
    }

    /** Rehace la lista de destacados. Android solo deja tocar los de esta app. */
    static void publicar(Context c) {
        if (Build.VERSION.SDK_INT < 26) return;
        try {
            ContentResolver r = c.getContentResolver(); long canal = -1;
            try (Cursor q = r.query(TvContract.Channels.CONTENT_URI, new String[]{TvContract.Channels._ID, TvContract.Channels.COLUMN_PACKAGE_NAME}, null, null, null)) {
                while (q != null && q.moveToNext()) if (c.getPackageName().equals(q.getString(1))) canal = q.getLong(0);
            }
            ContentValues v = new ContentValues();
            if (canal < 0) {
                v.put(TvContract.Channels.COLUMN_TYPE, TvContract.Channels.TYPE_PREVIEW); v.put(TvContract.Channels.COLUMN_DISPLAY_NAME, CANAL);
                v.put(TvContract.Channels.COLUMN_APP_LINK_INTENT_URI, new Intent(c, Principal.class).toUri(Intent.URI_INTENT_SCHEME));
                canal = ContentUris.parseId(r.insert(TvContract.Channels.CONTENT_URI, v));
            }
            r.delete(TvContract.buildPreviewProgramsUriForChannel(canal), null, null);
            List<Juego> l = lista(c); int peso = l.size();
            for (Juego j : l) {
                v = new ContentValues(); v.put(TvContract.PreviewPrograms.COLUMN_CHANNEL_ID, canal); v.put(TvContract.PreviewPrograms.COLUMN_TYPE, TvContract.PreviewPrograms.TYPE_CLIP);
                v.put(TvContract.PreviewPrograms.COLUMN_TITLE, j.nombre); v.put(TvContract.PreviewPrograms.COLUMN_SHORT_DESCRIPTION, j.descripcion); v.put(TvContract.PreviewPrograms.COLUMN_WEIGHT, peso--);
                if (j.portada != null) v.put(TvContract.PreviewPrograms.COLUMN_POSTER_ART_URI, j.portada.toString());
                v.put(TvContract.PreviewPrograms.COLUMN_INTENT_URI, new Intent("com.pacocacheda.juegos.ABRIR", Uri.parse("juego://" + j.paquete)).toUri(Intent.URI_INTENT_SCHEME));
                r.insert(TvContract.PreviewPrograms.CONTENT_URI, v);
            }
            Log.i("Juegos", "publicados " + l.size());
        } catch (RuntimeException e) { Log.e("Juegos", "no se han podido publicar", e); }
    }
}
