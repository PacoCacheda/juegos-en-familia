package com.pacocacheda.trivial;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.view.WindowManager;
import android.webkit.*;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import java.util.Locale;
import java.io.*;
import java.security.KeyStore;
import javax.net.ssl.*;

public class Principal extends Activity {
    private Servidor servidor; private WebView web; private TextToSpeech habla; private volatile boolean vozLista; private final android.os.Handler reloj = new android.os.Handler();

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this); web.setBackgroundColor(0xFF0E3B34);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setAllowFileAccess(false); s.setUseWideViewPort(true); s.setMediaPlaybackRequiresUserGesture(false); s.setDomStorageEnabled(true);
        web.setWebViewClient(new WebViewClient()); setContentView(web);
        // La tele puede cerrarse sola cuando se lo piden desde el iPad (vuelve al menú de juegos o al inicio)
        // La tele lee las preguntas en voz alta con la voz del sistema (Google), en español de España
        habla = new TextToSpeech(this, new TextToSpeech.OnInitListener() { public void onInit(int st) {
            if (st != TextToSpeech.SUCCESS) return; int r = habla.setLanguage(new Locale("es", "ES")); vozLista = r != TextToSpeech.LANG_MISSING_DATA && r != TextToSpeech.LANG_NOT_SUPPORTED; habla.setSpeechRate(1.0f);
            habla.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                public void onStart(String id) { }
                public void onDone(final String id) { avisa(id); }
                public void onError(String id) { avisa(id); }
            });
        } });
        web.addJavascriptInterface(new Object() {
            @JavascriptInterface public void cerrar() { runOnUiThread(new Runnable() { public void run() { finish(); } }); }
            @JavascriptInterface public boolean voz() { return vozLista; }
            @JavascriptInterface public void di(String texto, String id) { if (vozLista) habla.speak(texto, TextToSpeech.QUEUE_FLUSH, null, id); }
            @JavascriptInterface public void calla() { if (vozLista) habla.stop(); }
        }, "Tele");
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override protected void onStart() { super.onStart(); arrancar(); }
    @Override protected void onStop() { if (habla != null && vozLista) habla.stop(); reloj.removeCallbacksAndMessages(null); if (servidor != null) servidor.parar(); servidor = null; web.loadUrl("about:blank"); super.onStop(); }
    private void avisa(final String id) { runOnUiThread(new Runnable() { public void run() { web.evaluateJavascript("window.leido && leido(" + org.json.JSONObject.quote(id) + ")", null); } }); }
    @Override protected void onDestroy() { if (habla != null) habla.shutdown(); web.destroy(); super.onDestroy(); }

    private void arrancar() {
        // Las preguntas de la familia se guardan en la tele.
        servidor = new Servidor(new File(getFilesDir(), "datos"), new Servidor.Recursos() { public InputStream abrir(String n) throws IOException { return getAssets().open(n); } }, new Servidor.Registro() { public void linea(String l) { Log.i("QuienSabe", l); } });
        abrir(0);
    }
    /** La página segura del iPad (el micrófono solo funciona con https). */
    private SSLServerSocketFactory seguro() {
        try (InputStream i = getAssets().open("servidor.p12")) {
            KeyStore k = KeyStore.getInstance("PKCS12"); k.load(i, "musica".toCharArray());
            KeyManagerFactory m = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()); m.init(k, "musica".toCharArray());
            SSLContext c = SSLContext.getInstance("TLS"); c.init(m.getKeyManagers(), null, null); return c.getServerSocketFactory();
        } catch (Exception e) { Log.e("QuienSabe", "sin página segura", e); return null; }
    }
    /** Si otra app acaba de soltar el puerto, se espera sin bloquear la pantalla. */
    private void abrir(final int vez) {
        try { servidor.arrancar(8083, 8444, seguro()); Log.i("QuienSabe", "servidor en " + Servidor.ip() + ":8083"); web.loadUrl("http://127.0.0.1:8083/tele"); }
        catch (IOException e) { if (vez < 40) { reloj.postDelayed(new Runnable() { public void run() { abrir(vez + 1); } }, 300); return; } Log.e("QuienSabe", "no arranca", e); web.loadData("<body style='background:#0E3B34;color:#fff;font:32px sans-serif;padding:60px'>No se ha podido abrir el puerto del juego.", "text/html; charset=utf-8", null); }
    }
}
