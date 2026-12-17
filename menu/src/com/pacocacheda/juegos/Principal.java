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

    private void pintar(List<Juegos.Juego> l) {
        LinearLayout todo = new LinearLayout(this); todo.setOrientation(LinearLayout.VERTICAL); todo.setBackgroundColor(PINO); todo.setPadding(0, px(46), 0, 0); todo.setClipChildren(false);
        TextView h = linea("Juegos en familia", titulo, 80, Color.WHITE); h.setPadding(px(64), 0, 0, 0); todo.addView(h);
        if (l.isEmpty()) { TextView v = linea("Todavía no hay juegos instalados.", texto, 32, Color.WHITE); v.setPadding(px(64), px(60), 0, 0); todo.addView(v); setContentView(todo); return; }
        HorizontalScrollView tira = new HorizontalScrollView(this); tira.setHorizontalScrollBarEnabled(false); tira.setClipChildren(false); tira.setClipToPadding(false);
        LinearLayout fila = new LinearLayout(this); fila.setClipChildren(false); fila.setPadding(px(57), px(12), px(64), px(12)); tira.addView(fila);
        View primero = null;
        for (final Juegos.Juego j : l) {
            LinearLayout c = new LinearLayout(this); c.setOrientation(LinearLayout.VERTICAL); c.setFocusable(true); c.setClickable(true); c.setClipChildren(false);
            c.setContentDescription(j.nombre + ". " + j.descripcion); if (android.os.Build.VERSION.SDK_INT >= 26) c.setDefaultFocusHighlightEnabled(false);
            final GradientDrawable marco = new GradientDrawable(); marco.setCornerRadius(px(32));
            FrameLayout caja = new FrameLayout(this); caja.setBackground(marco); caja.setPadding(px(7), px(7), px(7), px(7));
            ImageView im = new ImageView(this); im.setScaleType(ImageView.ScaleType.CENTER_CROP); if (j.portada != null) im.setImageURI(j.portada);
            GradientDrawable forma = new GradientDrawable(); forma.setCornerRadius(px(26)); forma.setColor(0xFF17503F); im.setBackground(forma); im.setClipToOutline(true);
            caja.addView(im, new FrameLayout.LayoutParams(px(350), px(197))); c.addView(caja);
            final TextView n = linea(j.nombre, titulo, 46, Color.WHITE); n.setPadding(px(7), px(14), 0, px(6)); c.addView(n);
            TextView d = linea(j.descripcion, texto, 21, Color.WHITE); d.setPadding(px(7), 0, px(7), 0); d.setLineSpacing(0, 1.2f); c.addView(d, new LinearLayout.LayoutParams(px(364), -2));
            c.setOnFocusChangeListener(new View.OnFocusChangeListener() { public void onFocusChange(View v, boolean si) { marco.setColor(si ? Color.WHITE : Color.TRANSPARENT); n.setTextColor(si ? AMARILLO : Color.WHITE); } });
            c.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { Juegos.abrir(Principal.this, j.paquete); } });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-2, -2); p.rightMargin = px(28); fila.addView(c, p); if (primero == null) primero = c;
        }
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2); p.topMargin = px(44); // debajo queda libre el pie, con el sello
        todo.addView(tira, p);
        FrameLayout fondo = new FrameLayout(this); fondo.setClipChildren(false); fondo.addView(todo, new FrameLayout.LayoutParams(-1, -1));
        ImageView marca = new ImageView(this); marca.setImageResource(getResources().getIdentifier("sello", "drawable", getPackageName())); marca.setContentDescription("KCHDA"); FrameLayout.LayoutParams q = new FrameLayout.LayoutParams(px(117), px(28), Gravity.BOTTOM | Gravity.START); q.setMargins(px(64), 0, 0, px(36)); fondo.addView(marca, q); setContentView(fondo); primero.requestFocus();
    }
}
