package com.pacocacheda.juego;

import android.app.Activity;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.os.Handler;
import android.util.Log;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.IOException;
import java.io.InputStream;

public class Principal extends Activity {
    private Servidor servidor; private WebView web; private final Handler reloj = new Handler();

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        web.setBackgroundColor(0xFF0E3B34);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setAllowFileAccess(false); s.setUseWideViewPort(true); s.setMediaPlaybackRequiresUserGesture(false);
        web.setWebViewClient(new WebViewClient());
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        setContentView(web);
    }

    // El servidor solo existe mientras el juego esta en pantalla.
    @Override protected void onStart() {
        super.onStart();
        servidor = new Servidor(getPackageName().substring(getPackageName().lastIndexOf('.') + 1), new Servidor.Recursos() {
            public InputStream abrir(String n) throws IOException { return getAssets().open(n); }
        }, new Servidor.Registro() { public void linea(String l) { Log.i("Juego", l); } }, new Servidor.Almacen() {
            // Nombres, ajustes y palabras de la familia: se quedan en este aparato.
            private final SharedPreferences p = getSharedPreferences("juego", MODE_PRIVATE);
            public String leer() { return p.getString("ajustes", null); }
            public void guardar(String d) { p.edit().putString("ajustes", d).apply(); }
        }, new Servidor.Salida() {
            public void cerrar() { runOnUiThread(new Runnable() { public void run() { finishAndRemoveTask(); } }); }
        }, getExternalFilesDir("borrones"));
        abrir(0);
    }
    /** El juego que estaba abierto suelta el puerto unos segundos despues de salir. Se espera sin bloquear la pantalla, porque si no Android no lo cierra. */
    private void abrir(final int vez) {
        try {
            int p = servidor.arrancar(8080, vez >= 40);
            Log.i("Juego", "servidor en " + Servidor.ip() + ":" + p + " | " + web.getSettings().getUserAgentString());
            web.loadUrl("http://127.0.0.1:" + p + "/tele");
        } catch (IOException e) {
            if (vez < 40) { reloj.postDelayed(new Runnable() { public void run() { abrir(vez + 1); } }, 300); return; }
            Log.e("Juego", "no arranca", e);
            web.loadData("<body style='background:#0E3B34;color:#fff;font:32px sans-serif;padding:60px'>No se ha podido abrir el puerto del juego.", "text/html", "utf-8");
        }
    }
    @Override protected void onStop() { reloj.removeCallbacksAndMessages(null); servidor.parar(); web.loadUrl("about:blank"); super.onStop(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
