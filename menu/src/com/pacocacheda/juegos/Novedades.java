package com.pacocacheda.juegos;

import android.content.*;

/** Se ha instalado o quitado una app, o se ha encendido la tele: se rehacen los destacados. */
public class Novedades extends BroadcastReceiver {
    @Override public void onReceive(final Context c, Intent i) {
        final PendingResult p = goAsync();
        new Thread(new Runnable() { public void run() { try { Juegos.publicar(c.getApplicationContext()); } finally { p.finish(); } } }).start();
    }
}
