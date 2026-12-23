package com.pacocacheda.musica;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.content.Intent;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import java.util.ArrayList;
import org.json.JSONArray;
import org.json.JSONObject;
import android.view.WindowManager;
import android.webkit.*;
import java.io.*;
import java.security.KeyStore;
import javax.net.ssl.*;

public class Principal extends Activity {
    private Servidor servidor; private WebView web; private final android.os.Handler reloj = new android.os.Handler();
    // Micrófono del mando: solo se abre si se pulsa un botón en el propio mando, así que el juego «arma» el OK
    // cuando alguien ha pulsado «¡La sé!» y, al pulsar OK, la tele escucha y le pasa a la página lo que ha entendido.
    private SpeechRecognizer rec; private volatile int armado = 0;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this); web.setBackgroundColor(0xFF0E3B34);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setAllowFileAccess(false); s.setUseWideViewPort(true); s.setMediaPlaybackRequiresUserGesture(false); s.setDomStorageEnabled(true);
        web.setWebViewClient(new WebViewClient()); setContentView(web);
        // La tele puede cerrarse sola cuando se lo piden desde el iPad (vuelve al menú de juegos o al inicio)
        web.addJavascriptInterface(new Object() {
            @JavascriptInterface public void cerrar() { runOnUiThread(new Runnable() { public void run() { finish(); } }); }
            @JavascriptInterface public boolean oir() { return SpeechRecognizer.isRecognitionAvailable(Principal.this); }
            @JavascriptInterface public void arma(int turno) { armado = turno; if (turno == 0) runOnUiThread(new Runnable() { public void run() { if (rec != null) rec.cancel(); } }); }
        }, "Tele");
        if (android.os.Build.VERSION.SDK_INT >= 23 && checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) != 0) requestPermissions(new String[] { android.Manifest.permission.RECORD_AUDIO }, 1);
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    private void js(String f, Object... a) { StringBuilder b = new StringBuilder("window." + f + " && " + f + "("); for (int i = 0; i < a.length; i++) b.append(i > 0 ? "," : "").append(a[i] instanceof String ? JSONObject.quote((String) a[i]) : String.valueOf(a[i])); final String c = b.append(")").toString(); runOnUiThread(new Runnable() { public void run() { web.evaluateJavascript(c, null); } }); }

    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        int k = e.getKeyCode();
        if (armado > 0 && (k == KeyEvent.KEYCODE_DPAD_CENTER || k == KeyEvent.KEYCODE_ENTER || k == KeyEvent.KEYCODE_NUMPAD_ENTER)) {
            if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) escucha(armado);
            return true;
        }
        return super.dispatchKeyEvent(e);
    }
    private void escucha(final int turno) {
        armado = 0; if (rec != null) rec.destroy();
        rec = SpeechRecognizer.createSpeechRecognizer(this); final ArrayList<String> parciales = new ArrayList<>();
        rec.setRecognitionListener(new RecognitionListener() {
            boolean fin = false;
            void acaba(ArrayList<String> l, String error) { if (fin) return; fin = true; JSONArray a = new JSONArray(); if (l != null) for (String x : l) if (x != null && !x.trim().isEmpty()) a.put(x); if (a.length() == 0) for (String x : parciales) a.put(x); Log.i("QueSuena", "mando oye " + a + " " + error); js("mandoOido", turno, a.toString(), error); }
            public void onReadyForSpeech(Bundle p) { js("mandoEscucha", turno); }
            public void onBeginningOfSpeech() { }
            public void onRmsChanged(float r) { }
            public void onBufferReceived(byte[] x) { }
            public void onEndOfSpeech() { }
            public void onError(int er) { acaba(null, er == SpeechRecognizer.ERROR_NO_MATCH || er == SpeechRecognizer.ERROR_SPEECH_TIMEOUT ? "" : "error " + er); }
            public void onResults(Bundle r) { acaba(r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION), ""); }
            public void onPartialResults(Bundle r) { ArrayList<String> l = r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION); if (l != null && !l.isEmpty() && !l.get(0).trim().isEmpty()) { parciales.clear(); parciales.add(l.get(0)); js("mandoParcial", turno, l.get(0)); } }
            public void onEvent(int a, Bundle b) { }
        });
        Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM); i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "es-ES");
        i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true); i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5);
        rec.startListening(i);
    }

    @Override protected void onStart() { super.onStart(); arrancar(); }
    @Override protected void onStop() { armado = 0; if (rec != null) rec.cancel(); reloj.removeCallbacksAndMessages(null); if (servidor != null) servidor.parar(); servidor = null; web.loadUrl("about:blank"); super.onStop(); }
    @Override protected void onDestroy() { if (rec != null) rec.destroy(); web.destroy(); super.onDestroy(); }

    private void arrancar() {
        // Las canciones se guardan en la tele: la segunda vez ya no hace falta internet.
        servidor = new Servidor(new File(getFilesDir(), "canciones"), new Servidor.Recursos() { public InputStream abrir(String n) throws IOException { return getAssets().open(n); } }, new Servidor.Registro() { public void linea(String l) { Log.i("QueSuena", l); } });
        abrir(0);
    }
    /** La página segura del iPad (el micrófono solo funciona con https). */
    private SSLServerSocketFactory seguro() {
        try (InputStream i = getAssets().open("servidor.p12")) {
            KeyStore k = KeyStore.getInstance("PKCS12"); k.load(i, "musica".toCharArray());
            KeyManagerFactory m = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()); m.init(k, "musica".toCharArray());
            SSLContext c = SSLContext.getInstance("TLS"); c.init(m.getKeyManagers(), null, null); return c.getServerSocketFactory();
        } catch (Exception e) { Log.e("QueSuena", "sin página segura", e); return null; }
    }
    /** Si otra app acaba de soltar el puerto, se espera sin bloquear la pantalla. */
    private void abrir(final int vez) {
        try { servidor.arrancar(8082, 8443, seguro()); Log.i("QueSuena", "servidor en " + Servidor.ip() + ":8082"); web.loadUrl("http://127.0.0.1:8082/tele"); }
        catch (IOException e) { if (vez < 40) { reloj.postDelayed(new Runnable() { public void run() { abrir(vez + 1); } }, 300); return; } Log.e("QueSuena", "no arranca", e); web.loadData("<body style='background:#0E3B34;color:#fff;font:32px sans-serif;padding:60px'>No se ha podido abrir el puerto del juego.", "text/html; charset=utf-8", null); }
    }
}
