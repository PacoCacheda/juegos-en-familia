package com.pacocacheda.juego;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Sirve las pantallas del juego y une el iPad con la tele. Sin dependencias: corre en Android y en un PC.
 * No conoce las reglas: guarda el ultimo estado para que cualquiera de los dos pueda reconectarse a media partida.
 * Mensajes: p trazo, b borrar, a confirmacion, e estado publico, k estado completo (solo iPad), g ajustes, v latido,
 * d dibujo terminado para el album, r vaciar el album, c ver otra vez los dibujos, q cerrar la app.
 */
public class Servidor {
    public interface Recursos { InputStream abrir(String nombre) throws IOException; }
    public interface Registro { void linea(String s); }
    public interface Salida { void cerrar(); }
    public interface Almacen { String leer(); void guardar(String s); }

    private static final String GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
    private static final java.util.regex.Pattern DIBUJO = java.util.regex.Pattern.compile("\\{\"t\":\"d\",\"n\":(\\d{1,3}),");
    private static final int MAX_MENSAJE = 64 * 1024, MAX_CLIENTES = 12, MAX_HISTORIA = 20000, MAX_ALBUM = 60;

    private final Recursos recursos; private final Registro registro; private final Almacen almacen; private final Salida salida; private final File imagenes; private final String juego;
    private final List<Cliente> clientes = new CopyOnWriteArrayList<>();
    private final List<String> historia = new ArrayList<>();
    private final Map<Integer, String> album = new TreeMap<>();           // un dibujo por turno
    private String publico, completo, ajustes; private long cuando;
    private ServerSocket ss; private volatile boolean activo;

    /** juego: cual de los juegos es esta app (garabatos, borrones...). Las pantallas lo leen en /este.js. */
    public Servidor(String cual, Recursos r, Registro g, Almacen a, Salida q, File carpetaDeImagenes) { juego = cual; salida = q; imagenes = carpetaDeImagenes; recursos = r; registro = g; almacen = a; ajustes = a.leer(); }

    public int arrancar(int desde) throws IOException { return arrancar(desde, true); }
    /** Sin «otro» solo vale ese puerto: si cambia, el iPad ya abierto no encontraria la tele. El siguiente (8081) es del Fotomaton y no se toca. */
    public int arrancar(int desde, boolean otro) throws IOException {
        IOException ultimo = null;
        for (int i = 0; i < (otro ? 10 : 1); i++) {
            int p = i == 0 ? desde : desde + 1 + i;
            ServerSocket s = new ServerSocket();
            try { s.setReuseAddress(true); s.bind(new InetSocketAddress(p)); ss = s; break; }
            catch (IOException e) { ultimo = e; s.close(); }
        }
        if (ss == null) throw ultimo;
        activo = true;
        final ServerSocket escucha = ss;
        hilo(new Runnable() { public void run() {
            while (activo) {
                try { final Socket c = escucha.accept();
                    hilo(new Runnable() { public void run() { atender(c); } });
                } catch (IOException e) { if (!activo) return; }
            }
        }});
        return ss.getLocalPort();
    }

    public void parar() {
        activo = false;
        try { if (ss != null) ss.close(); } catch (IOException ignored) { }
        for (Cliente c : clientes) c.cerrar();
    }

    private static void hilo(Runnable r) { Thread t = new Thread(r); t.setDaemon(true); t.start(); }

    static String ip() {
        String otra = null;
        try {
            for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!n.isUp() || n.isLoopback()) continue;
                for (InetAddress a : Collections.list(n.getInetAddresses()))
                    if (a instanceof Inet4Address && a.isSiteLocalAddress()) {
                        // Primero el cable: al encenderse, la tele a veces tiene un momento la wifi con otra dirección.
                        if (n.getName().startsWith("eth")) return a.getHostAddress();
                        if (otra == null || n.getName().startsWith("wlan")) otra = a.getHostAddress();
                    }
            }
        } catch (SocketException ignored) { }
        return otra;
    }

    private void atender(Socket s) {
        try {
            s.setTcpNoDelay(true); s.setSoTimeout(15000);
            InputStream in = new BufferedInputStream(s.getInputStream());
            String primera = linea(in); Map<String, String> cab = new HashMap<>();
            for (String l; !(l = linea(in)).isEmpty() && cab.size() < 60; ) {
                int i = l.indexOf(':');
                if (i > 0) cab.put(l.substring(0, i).trim().toLowerCase(Locale.ROOT), l.substring(i + 1).trim());
            }
            String[] p = primera.split(" ");
            if (p.length < 2 || !p[0].equals("GET")) { responder(s, "405 Method Not Allowed", "text/plain", new byte[0]); return; }
            String ruta = p[1].split("\\?")[0];
            String clave = cab.get("sec-websocket-key");
            if (clave != null && (ruta.equals("/ws/tele") || ruta.equals("/ws/ipad"))) { socket(s, in, clave, ruta.equals("/ws/tele")); return; }
            if (ruta.equals("/info")) {
                String ip = ip();
                responder(s, "200 OK", "application/json", ("{\"url\":" + (ip == null ? "null" : "\"http://" + ip + ":" + s.getLocalPort() + "/\"") + "}").getBytes(StandardCharsets.UTF_8));
                return;
            }
            if (ruta.equals("/este.js")) { responder(s, "200 OK", "text/javascript; charset=utf-8", ("var ESTE='" + juego + "';").getBytes(StandardCharsets.UTF_8)); return; }
            // Imagenes de Borrones: estan en el aparato, no dentro de la app. Solo se sirven nombres sencillos de esa carpeta.
            if (ruta.equals("/imagenes.json") || ruta.matches("/img/[a-z0-9]{1,40}\\.jpg")) {
                File g = imagenes == null ? null : new File(imagenes, ruta.equals("/imagenes.json") ? "indice.json" : ruta.substring(5));
                if (g == null || !g.isFile()) { responder(s, ruta.startsWith("/img") ? "404 Not Found" : "200 OK", "application/json", "[]".getBytes()); return; }
                try (InputStream r = new FileInputStream(g)) { responder(s, "200 OK", ruta.startsWith("/img") ? "image/jpeg" : "application/json; charset=utf-8", todo(r)); }
                return;
            }
            String f = ruta.equals("/") ? "ipad.html" : ruta.equals("/tele") ? "tele.html" : ruta.substring(1);
            if (!f.matches("[a-z0-9-]+\\.(html|js|css|woff2)")) { responder(s, "404 Not Found", "text/plain", new byte[0]); return; }
            try (InputStream r = recursos.abrir(f)) {
                byte[] b = todo(r);
                responder(s, "200 OK", f.endsWith(".js") ? "text/javascript; charset=utf-8" : f.endsWith(".css") ? "text/css; charset=utf-8"
                        : f.endsWith(".woff2") ? "font/woff2" : "text/html; charset=utf-8", b);
            } catch (FileNotFoundException e) { responder(s, "404 Not Found", "text/plain", new byte[0]); }
        } catch (Exception e) { /* cliente que se va a medias */ }
        finally { try { s.close(); } catch (IOException ignored) { } }
    }

    private static byte[] todo(InputStream r) throws IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384];
        for (int n; (n = r.read(buf)) > 0; ) b.write(buf, 0, n);
        return b.toByteArray();
    }

    private static String linea(InputStream in) throws IOException {
        StringBuilder b = new StringBuilder();
        for (int c; (c = in.read()) != '\n'; ) {
            if (c < 0) throw new EOFException();
            if (c != '\r') b.append((char) c);
            if (b.length() > 8192) throw new IOException("cabecera demasiado larga");
        }
        return b.toString();
    }

    private static void responder(Socket s, String estado, String tipo, byte[] cuerpo) throws IOException {
        OutputStream o = s.getOutputStream();
        o.write(("HTTP/1.1 " + estado + "\r\nContent-Type: " + tipo + "\r\nContent-Length: " + cuerpo.length
                + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
        o.write(cuerpo); o.flush();
    }

    private void socket(Socket s, InputStream in, String clave, boolean tele) throws Exception {
        if (clientes.size() >= MAX_CLIENTES) { responder(s, "503 Service Unavailable", "text/plain", new byte[0]); return; }
        byte[] h = MessageDigest.getInstance("SHA-1").digest((clave + GUID).getBytes(StandardCharsets.US_ASCII));
        OutputStream o = s.getOutputStream();
        o.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: "
                + b64(h) + "\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
        o.flush(); s.setSoTimeout(30000);
        Cliente c = new Cliente(s, tele);
        synchronized (historia) {
            c.enviar("{\"t\":\"hola\",\"juego\":\"" + juego + "\"}");
            if (tele) { if (publico != null) c.enviar(conEdad("e", publico)); }
            else {
                // Manda el ultimo iPad o movil que se conecta: el anterior se retira.
                for (Cliente v : clientes) if (!v.tele) { clientes.remove(v); v.enviar("{\"t\":\"x\"}"); v.cerrar(); }
                if (ajustes != null) c.enviar("{\"t\":\"g\",\"d\":" + ajustes + "}");
                if (completo != null) c.enviar(conEdad("k", completo));
            }
            for (String m : historia) c.enviar(m);
            for (String m : album.values()) c.enviar(m);
            c.enviar("{\"t\":\"fin\"}");
            clientes.add(c);
        }
        presencia(); registro.linea("conectado " + (tele ? "tele" : "ipad"));
        try {
            ByteArrayOutputStream parte = new ByteArrayOutputStream();
            DataInputStream d = new DataInputStream(in);
            while (activo) {
                int b0 = d.readUnsignedByte(), b1 = d.readUnsignedByte(), op = b0 & 15; long n = b1 & 127;
                if (n == 126) n = d.readUnsignedShort(); else if (n == 127) n = d.readLong();
                if ((b1 & 128) == 0 || n < 0 || n + parte.size() > MAX_MENSAJE) break;
                byte[] k = new byte[4]; d.readFully(k);
                byte[] v = new byte[(int) n]; d.readFully(v);
                for (int i = 0; i < v.length; i++) v[i] ^= k[i & 3];
                if (op == 8) break;
                if (op == 9) { c.trama(10, v); continue; }
                if (op == 10) continue;
                parte.write(v);
                if ((b0 & 128) != 0) { recibir(c, new String(parte.toByteArray(), StandardCharsets.UTF_8)); parte.reset(); }
            }
        } catch (IOException ignored) { }
        finally { clientes.remove(c); c.cerrar(); presencia(); registro.linea("desconectado " + (tele ? "tele" : "ipad")); }
    }

    private void recibir(Cliente de, String m) {
        String tipo = m.length() > 7 && m.startsWith("{\"t\":\"") && m.charAt(7) == '"' ? m.substring(6, 7) : "";
        if (tipo.equals("v")) { de.enviar("{\"t\":\"v\"}"); return; }
        if (tipo.equals("m")) { registro.linea("medida " + m); return; }
        synchronized (historia) {
            if (!clientes.contains(de)) return;                         // un iPad ya retirado no manda
            if (de.tele) { if (tipo.equals("a")) reenviar(false, m); return; }
            switch (tipo) {
                case "e": case "k": case "g":
                    int i = m.indexOf("\"d\":"); if (i < 0 || !m.endsWith("}")) return;
                    String d = m.substring(i + 4, m.length() - 1);
                    if (tipo.equals("g")) { ajustes = d; almacen.guardar(d); return; }
                    cuando = System.nanoTime();
                    if (tipo.equals("k")) { completo = d; return; }
                    publico = d; reenviar(true, conEdad("e", d)); return;
                case "d":
                    java.util.regex.Matcher x = DIBUJO.matcher(m);
                    if (x.lookingAt() && (album.size() < MAX_ALBUM || album.containsKey(Integer.valueOf(x.group(1))))) { album.put(Integer.valueOf(x.group(1)), m); reenviar(true, m); }
                    return;
                case "r": album.clear(); reenviar(true, m); return;
                case "c": reenviar(true, m); return;
                case "q": registro.linea("cerrar desde el ipad"); salida.cerrar(); return;
                case "b": historia.clear(); reenviar(true, m); return;
                case "p": if (historia.size() < MAX_HISTORIA) historia.add(m); reenviar(true, m); return;
                default:
            }
        }
    }

    /** Anade cuanto hace que se guardo, para que la cuenta atras siga bien al reconectar. */
    private String conEdad(String t, String d) { return "{\"t\":\"" + t + "\",\"hace\":" + (System.nanoTime() - cuando) / 1000000 + ",\"d\":" + d + "}"; }
    private void reenviar(boolean aTele, String m) { for (Cliente c : clientes) if (c.tele == aTele) c.enviar(m); }

    /** Contar y avisar van juntos: si dos se conectan a la vez, el ultimo aviso tiene que ser el bueno. */
    private void presencia() {
        synchronized (historia) {
            int t = 0, i = 0;
            for (Cliente c : clientes) if (c.tele) t++; else i++;
            for (Cliente c : clientes) c.enviar("{\"t\":\"n\",\"tele\":" + t + ",\"ipad\":" + i + "}");
        }
    }

    private static final char[] B = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".toCharArray();
    private static String b64(byte[] a) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < a.length; i += 3) {
            int v = (a[i] & 255) << 16 | (i + 1 < a.length ? (a[i + 1] & 255) << 8 : 0) | (i + 2 < a.length ? a[i + 2] & 255 : 0);
            s.append(B[v >> 18]).append(B[v >> 12 & 63]).append(i + 1 < a.length ? B[v >> 6 & 63] : '=').append(i + 2 < a.length ? B[v & 63] : '=');
        }
        return s.toString();
    }

    private static class Cliente {
        final Socket s; final boolean tele; final OutputStream o;
        Cliente(Socket s, boolean tele) throws IOException { this.s = s; this.tele = tele; o = new BufferedOutputStream(s.getOutputStream(), 16384); }
        void enviar(String m) { trama(1, m.getBytes(StandardCharsets.UTF_8)); }
        synchronized void trama(int op, byte[] v) {
            try {
                o.write(128 | op);
                if (v.length < 126) o.write(v.length);
                else if (v.length < 65536) { o.write(126); o.write(v.length >> 8); o.write(v.length); }
                else throw new IOException("mensaje demasiado largo");
                o.write(v); o.flush();
            } catch (IOException e) { cerrar(); }
        }
        void cerrar() { try { s.close(); } catch (IOException ignored) { } }
    }
}
