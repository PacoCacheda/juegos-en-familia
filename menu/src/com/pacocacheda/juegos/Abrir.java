package com.pacocacheda.juegos;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;

/** Abre el juego elegido en los destacados. Si ya no esta instalado, ensena todos. */
public class Abrir extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); Uri u = getIntent().getData();
        if (u == null || !Juegos.abrir(this, u.getHost())) startActivity(new Intent(this, Principal.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        finish();
    }
}
