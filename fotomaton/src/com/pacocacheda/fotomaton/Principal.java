package com.pacocacheda.fotomaton;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.os.Environment;
import android.util.Log;
import android.view.View;
import android.view.WindowManager;
import android.webkit.*;
import java.io.*;

public class Principal extends Activity {
    private Servidor servidor; private WebView web; private boolean visible; private final android.os.Handler reloj = new android.os.Handler();

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this); web.setBackgroundColor(0xFF0E3B34);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setAllowFileAccess(false); s.setUseWideViewPort(true); s.setMediaPlaybackRequiresUserGesture(false);
        web.setWebViewClient(new WebViewClient()); setContentView(web);
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        if (!permiso()) requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, 1);
    }
    private boolean permiso() { return checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) == PackageManager.PERMISSION_GRANTED; }
    @Override public void onRequestPermissionsResult(int q, String[] p, int[] r) { if (visible) { parar(); arrancar(); } }
    @Override protected void onStart() { super.onStart(); visible = true; arrancar(); }
    @Override protected void onStop() { visible = false; parar(); web.loadUrl("about:blank"); super.onStop(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

    private void parar() { reloj.removeCallbacksAndMessages(null); if (servidor != null) servidor.parar(); servidor = null; }
    private void arrancar() {
        // Pictures/Fotomaton no se borra al desinstalar la app. Sin permiso, se usa la carpeta de la app.
        File c = new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES), "Fotomaton");
        if (!permiso() || !(c.isDirectory() || c.mkdirs()) || !c.canWrite()) c = getExternalFilesDir("fotos");
        servidor = new Servidor(c, getFilesDir(), new Servidor.Recursos() { public InputStream abrir(String n) throws IOException { return getAssets().open(n); } }, new Servidor.Registro() { public void linea(String l) { Log.i("Fotomaton", l); } });
        abrir(0);
    }
    /** Si otra app acaba de soltar el puerto, se espera sin bloquear la pantalla. */
    private void abrir(final int vez) {
        try { servidor.arrancar(8081); Log.i("Fotomaton", "servidor en " + Servidor.ip() + ":8081"); web.loadUrl("http://127.0.0.1:8081/tele"); }
        catch (IOException e) { if (vez < 40) { reloj.postDelayed(new Runnable() { public void run() { abrir(vez + 1); } }, 300); return; } Log.e("Fotomaton", "no arranca", e); web.loadData("<body style='background:#0E3B34;color:#fff;font:32px sans-serif;padding:60px'>No se ha podido abrir el puerto del Fotomatón.", "text/html; charset=utf-8", null); }
    }
}
