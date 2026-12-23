package com.pacocacheda.juegos;

import android.app.Activity;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import java.util.List;

/** Todos los juegos en grande. Se mueve con las flechas, OK abre y Atras vuelve al inicio. */
public class Principal extends Activity {
    private static final int PINO = 0xFF0E3B34, AMARILLO = 0xFFFFC94A;
    private float u; private Typeface titulo, texto;
    private int px(float v) { return Math.round(v * u); } // medidas pensadas para 1280 x 720

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); titulo = Typeface.createFromAsset(getAssets(), "titulo.ttf"); texto = Typeface.createFromAsset(getAssets(), "texto.ttf");
    }

    @Override protected void onStart() {
        super.onStart(); u = getResources().getDisplayMetrics().widthPixels / 1280f;
        new Thread(new Runnable() { public void run() { Juegos.publicar(getApplicationContext()); } }).start();
        pintar(Juegos.lista(this));
    }

    private TextView linea(String t, Typeface f, float tam, int color) {
        TextView v = new TextView(this); v.setText(t); v.setTypeface(f); v.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX, px(tam)); v.setTextColor(color); v.setIncludeFontPadding(false); return v;
    }

    /** Rejilla de 3 columnas: cabe todo en una pantalla; la descripción del juego elegido sale abajo, junto al sello. */
    private void pintar(List<Juegos.Juego> l) {
        FrameLayout fondo = new FrameLayout(this); fondo.setBackgroundColor(PINO); fondo.setClipChildren(false);
        TextView h = linea("Juegos en familia", titulo, 62, Color.WHITE); FrameLayout.LayoutParams ph = new FrameLayout.LayoutParams(-2, -2); ph.setMargins(px(64), px(34), 0, 0); fondo.addView(h, ph);
        ImageView marca = new ImageView(this); marca.setImageResource(getResources().getIdentifier("sello", "drawable", getPackageName())); marca.setContentDescription("KCHDA");
        FrameLayout.LayoutParams q = new FrameLayout.LayoutParams(px(117), px(28), Gravity.BOTTOM | Gravity.START); q.setMargins(px(64), 0, 0, px(36)); fondo.addView(marca, q);
        if (l.isEmpty()) { TextView v = linea("Todavía no hay juegos instalados.", texto, 32, Color.WHITE); FrameLayout.LayoutParams pv = new FrameLayout.LayoutParams(-2, -2); pv.setMargins(px(64), px(140), 0, 0); fondo.addView(v, pv); setContentView(fondo); return; }
        final TextView desc = linea("", texto, 24, Color.WHITE); desc.setSingleLine(true); desc.setEllipsize(android.text.TextUtils.TruncateAt.END);
        FrameLayout.LayoutParams pd = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM | Gravity.START); pd.setMargins(px(220), 0, px(64), px(38)); fondo.addView(desc, pd);
        LinearLayout rejilla = new LinearLayout(this); rejilla.setOrientation(LinearLayout.VERTICAL); rejilla.setClipChildren(false);
        ScrollView sube = new ScrollView(this); sube.setVerticalScrollBarEnabled(false); sube.setClipChildren(false); sube.setClipToPadding(false); sube.addView(rejilla);
        FrameLayout.LayoutParams pr = new FrameLayout.LayoutParams(-1, px(500)); pr.setMargins(px(57), px(112), 0, 0); fondo.addView(sube, pr);
        View primero = null; LinearLayout fila = null; int k = 0;
        for (final Juegos.Juego j : l) {
            if (k++ % 3 == 0) { fila = new LinearLayout(this); fila.setClipChildren(false); LinearLayout.LayoutParams pf = new LinearLayout.LayoutParams(-2, -2); pf.bottomMargin = px(12); rejilla.addView(fila, pf); }
            LinearLayout c = new LinearLayout(this); c.setOrientation(LinearLayout.VERTICAL); c.setFocusable(true); c.setClickable(true); c.setClipChildren(false);
            c.setContentDescription(j.nombre + ". " + j.descripcion); if (android.os.Build.VERSION.SDK_INT >= 26) c.setDefaultFocusHighlightEnabled(false);
            final GradientDrawable marco = new GradientDrawable(); marco.setCornerRadius(px(30));
            FrameLayout caja = new FrameLayout(this); caja.setBackground(marco); caja.setPadding(px(7), px(7), px(7), px(7));
            ImageView im = new ImageView(this); im.setScaleType(ImageView.ScaleType.CENTER_CROP); if (j.portada != null) im.setImageURI(j.portada);
            GradientDrawable forma = new GradientDrawable(); forma.setCornerRadius(px(24)); forma.setColor(0xFF17503F); im.setBackground(forma); im.setClipToOutline(true);
            caja.addView(im, new FrameLayout.LayoutParams(px(320), px(180))); c.addView(caja);
            final TextView n = linea(j.nombre, titulo, 32, Color.WHITE); n.setPadding(px(9), px(8), 0, 0); n.setSingleLine(true); c.addView(n);
            c.setOnFocusChangeListener(new View.OnFocusChangeListener() { public void onFocusChange(View v, boolean si) { marco.setColor(si ? Color.WHITE : Color.TRANSPARENT); n.setTextColor(si ? AMARILLO : Color.WHITE); if (si) desc.setText(j.descripcion); } });
            c.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { Juegos.abrir(Principal.this, j.paquete); } });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(px(334), -2); p.rightMargin = px(56); fila.addView(c, p); if (primero == null) primero = c;
        }
        setContentView(fondo); primero.requestFocus();
    }
}
