package com.pacocacheda.musica;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.regex.*;
import javax.net.ServerSocketFactory;

/** Servidor de «¿Qué suena?», sin librerías. La tele lleva el juego; los móviles y el iPad mandan lo que pasa (pulsar, lo que se ha oído).
 *  Lo único que sale a internet es la descarga de cada trocito de canción y su carátula, una sola vez: después se guardan en la tele. */
public class Servidor {
    /** Cambia cada vez que arranca la app: si los móviles traen una página de antes (p. ej. tras actualizarla), se recargan. */
    static final String ARRANQUE = Long.toString(System.currentTimeMillis(), 36);
    public interface Recursos { InputStream abrir(String nombre) throws IOException; }
    public interface Registro { void linea(String l); }
    private static final Pattern ID = Pattern.compile("[0-9]{3,12}");
    private final Recursos recursos; private final Registro registro; private final File cache;
    private final ExecutorService hilos = Executors.newCachedThreadPool(), descargas = Executors.newFixedThreadPool(3);
    private final List<ServerSocket> puertas = new ArrayList<>();
    private String estado = "{}"; private long version = 1; private final List<String> acciones = new ArrayList<>(); private long base = 0;
    private final Set<String> fallidas = Collections.synchronizedSet(new HashSet<String>());
    private int http, https;

    public Servidor(File cache, Recursos r, Registro g) { this.cache = cache; cache.mkdirs(); recursos = r; registro = g; }

    /** seguro: fábrica TLS para el iPad (el micrófono solo funciona en páginas https); puede ser null. */
    public void arrancar(int puertoHttp, int puertoHttps, ServerSocketFactory seguro) throws IOException {
        abrir(ServerSocketFactory.getDefault(), puertoHttp); http = puertoHttp;
        if (seguro != null) try { abrir(seguro, puertoHttps); https = puertoHttps; } catch (IOException e) { registro.linea("sin https: " + e); }
    }
    private void abrir(ServerSocketFactory f, int puerto) throws IOException {
        final ServerSocket p = f.createServerSocket(); p.setReuseAddress(true);
        for (int k = 0; ; k++) try { p.bind(new InetSocketAddress(puerto)); break; } catch (BindException e) { if (k > 2) { p.close(); throw e; } try { Thread.sleep(60); } catch (InterruptedException x) { throw e; } }
        puertas.add(p);
        hilos.execute(new Runnable() { public void run() {
            while (!p.isClosed()) try { final Socket s = p.accept(); hilos.execute(new Runnable() { public void run() { atender(s); } }); } catch (IOException e) { if (p.isClosed()) return; } catch (RejectedExecutionException e) { return; }
        } });
    }
    public void parar() { for (ServerSocket p : puertas) try { p.close(); } catch (IOException ignorada) { } hilos.shutdownNow(); descargas.shutdownNow(); synchronized (this) { notifyAll(); } }

    private void atender(Socket s) {
        try (Socket c = s) {
            c.setSoTimeout(30000); c.setTcpNoDelay(true); InputStream in = new BufferedInputStream(c.getInputStream(), 16384);
            String[] p = linea(in).split(" "); if (p.length < 2) return;
            Map<String, String> h = new HashMap<>(); for (String l; !(l = linea(in)).isEmpty(); ) { int k = l.indexOf(':'); if (k > 0 && h.size() < 60) h.put(l.substring(0, k).trim().toLowerCase(Locale.ROOT), l.substring(k + 1).trim()); }
            int q = p[1].indexOf('?'); String ruta = URLDecoder.decode(q < 0 ? p[1] : p[1].substring(0, q), "UTF-8"); Map<String, String> a = new HashMap<>();
            if (q >= 0) for (String x : p[1].substring(q + 1).split("&")) { int k = x.indexOf('='); if (k > 0) a.put(x.substring(0, k), URLDecoder.decode(x.substring(k + 1), "UTF-8")); }
            OutputStream out = c.getOutputStream(); boolean tele = c.getInetAddress().isLoopbackAddress();
            if (p[0].equals("POST")) {
                // Solo acepta envíos de sus propias páginas, no de otra web abierta en el mismo móvil.
                String o = h.get("origin"); if (o != null && !o.equals("http://" + h.get("host")) && !o.equals("https://" + h.get("host"))) { responder(out, "403 Forbidden", "text/plain", "no".getBytes()); return; }
                int n; try { n = Integer.parseInt(h.containsKey("content-length") ? h.get("content-length") : "0"); } catch (NumberFormatException e) { n = -1; }
                if (n < 0 || n > 200000) { responder(out, "413 Payload Too Large", "text/plain", "grande".getBytes()); return; }
                byte[] b = new byte[n]; new DataInputStream(in).readFully(b); envio(ruta, new String(b, StandardCharsets.UTF_8), tele, out);
            } else if (p[0].equals("GET") || p[0].equals("HEAD")) pagina(ruta, a, h, tele, out);
        } catch (IOException | RuntimeException e) { if (!(e instanceof SocketException) && !(e instanceof SocketTimeoutException) && !(e instanceof EOFException) && !(e instanceof javax.net.ssl.SSLException)) registro.linea("peticion " + e); }
    }

    private void envio(String ruta, String cuerpo, boolean tele, OutputStream out) throws IOException {
        if (ruta.equals("/estado") && tele) { synchronized (this) { estado = cuerpo; version++; notifyAll(); } json(out, "{\"ok\":true}"); }
        else if (ruta.equals("/accion") && cuerpo.startsWith("{") && cuerpo.length() < 4000) { if (cuerpo.matches("(?s).*\"tipo\":\"(diag|pulsar|escucho|oido)\".*")) registro.linea("ipad " + cuerpo); long n; synchronized (this) { acciones.add(cuerpo); n = base + acciones.size(); if (acciones.size() > 500) { acciones.subList(0, 250).clear(); base += 250; } notifyAll(); } json(out, "{\"ok\":true,\"n\":" + n + "}"); }
        else if (ruta.equals("/preparar") && tele) { for (String id : cuerpo.split(",")) if (ID.matcher(id).matches()) { final String i = id; descargas.execute(new Runnable() { public void run() { try { bajar(i); } catch (IOException e) { registro.linea("no baja " + i + ": " + e); } } }); } json(out, "{\"ok\":true}"); }
        else if (ruta.equals("/wifi") && cuerpo.length() < 400) { // la wifi de invitados para el QR de la sala; vacío = quitarla
            String[] d = cuerpo.split("\n", 2); String r = d[0].trim(), k = d.length > 1 ? d[1] : ""; File w = new File(cache, "wifi");
            if (cuerpo.isEmpty()) w.delete();
            else if (r.isEmpty() || r.getBytes(StandardCharsets.UTF_8).length > 32 || !k.isEmpty() && !k.matches("[^\\p{Cntrl}]{8,63}")) { responder(out, "400 Bad Request", "text/plain", "no".getBytes()); return; }
            else synchronized (this) { guardar((r + "\n" + k).getBytes(StandardCharsets.UTF_8), w); }
            json(out, "{\"ok\":true}"); }
        else responder(out, "404 Not Found", "text/plain", "no".getBytes());
    }

    private void pagina(String ruta, Map<String, String> a, Map<String, String> h, boolean tele, OutputStream out) throws IOException {
        if (ruta.equals("/estado")) { // espera un poco a que cambie: así los móviles se enteran enseguida sin preguntar sin parar
            long v = num(a.get("v")); String r; synchronized (this) { long fin = System.currentTimeMillis() + 8000; while (v == version && System.currentTimeMillis() < fin && !puertas.get(0).isClosed()) try { wait(Math.max(1, fin - System.currentTimeMillis())); } catch (InterruptedException e) { break; } r = "{\"v\":" + version + ",\"e\":" + estado + "}"; }
            json(out, r); return;
        }
        if (ruta.equals("/acciones") && tele) {
            long d = num(a.get("desde")); StringBuilder b = new StringBuilder("{\"hasta\":"); synchronized (this) { long fin = System.currentTimeMillis() + 8000; while (base + acciones.size() <= d && System.currentTimeMillis() < fin && !puertas.get(0).isClosed()) try { wait(Math.max(1, fin - System.currentTimeMillis())); } catch (InterruptedException e) { break; }
                long hasta = base + acciones.size(); b.append(hasta).append(",\"l\":["); for (long k = Math.max(d, base); k < hasta; k++) b.append(k > Math.max(d, base) ? "," : "").append(acciones.get((int) (k - base))); }
            json(out, b.append("]}").toString()); return;
        }
        if (ruta.equals("/listas")) { // cuáles de estas canciones ya están en la tele
            StringBuilder b = new StringBuilder("{\"listas\":["), f = new StringBuilder("],\"fallos\":["); int k = 0, j = 0;
            for (String id : (a.containsKey("ids") ? a.get("ids") : "").split(",")) { if (!ID.matcher(id).matches()) continue; if (new File(cache, id + ".m4a").isFile()) b.append(k++ > 0 ? "," : "").append(id); else if (fallidas.contains(id)) f.append(j++ > 0 ? "," : "").append(id); }
            json(out, b.append(f).append("]}").toString()); return;
        }
        Matcher m = Pattern.compile("/(cancion|caratula)/([0-9]{3,12})\\.(m4a|jpg)").matcher(ruta);
        if (m.matches()) {
            File f = new File(cache, m.group(2) + (m.group(1).equals("cancion") ? ".m4a" : ".jpg"));
            if (!f.isFile()) try { bajar(m.group(2)); } catch (IOException e) { registro.linea("no baja " + m.group(2) + ": " + e); }
            if (!f.isFile()) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
            servir(f, m.group(1).equals("cancion") ? "audio/mp4" : "image/jpeg", h.get("range"), out); return;
        }
        if (ruta.equals("/certificado")) { byte[] b; try (InputStream r = recursos.abrir("ca.crt")) { b = todo(r); } catch (IOException e) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
            cabeza(out, "200 OK", "application/x-x509-ca-cert", b.length, "Content-Disposition: attachment; filename=\"Que suena.crt\"\r\n"); out.write(b); out.flush(); return; }
        if (ruta.equals("/wifi")) { // el nombre lo ve cualquiera; la clave, solo la propia tele (para pintar el QR)
            String[] d = "".split("x"); File w = new File(cache, "wifi"); if (w.isFile()) try (InputStream i = new FileInputStream(w)) { d = new String(todo(i), StandardCharsets.UTF_8).split("\n", 2); }
            String r = d.length > 0 ? d[0] : "", k = d.length > 1 ? d[1] : "";
            json(out, "{\"red\":" + cita(r) + (tele ? ",\"clave\":" + cita(k) : "") + "}"); return; }
        if (ruta.equals("/hola")) { responder(out, "200 OK", "text/plain", "hola".getBytes(), "Access-Control-Allow-Origin: *\r\n"); return; }
        if (ruta.equals("/este.js")) { String ip = ip(); responder(out, "200 OK", "text/javascript; charset=utf-8", ("var URL_MOVIL='http://" + ip + ":" + http + "/',URL_IPAD='" + (https > 0 ? "https://" + ip + ":" + https + "/ipad" : "") + "',URL_IPAD_HTTP='http://" + ip + ":" + http + "/ipad';ARRANQUE='" + ARRANQUE + "';").getBytes(StandardCharsets.UTF_8)); return; }
        String f = ruta.equals("/") ? "movil.html" : ruta.equals("/tele") ? "tele.html" : ruta.equals("/ipad") ? "ipad.html" : ruta.substring(1);
        if (!f.matches("[a-z0-9-]+\\.(html|js|css|png|svg|woff2|json)")) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
        byte[] b; try (InputStream r = recursos.abrir(f)) { b = todo(r); } catch (IOException e) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
        responder(out, "200 OK", f.endsWith("html") ? "text/html; charset=utf-8" : f.endsWith("js") ? "text/javascript; charset=utf-8" : f.endsWith("css") ? "text/css; charset=utf-8" : f.endsWith("json") ? "application/json; charset=utf-8" : f.endsWith("png") ? "image/png" : f.endsWith("svg") ? "image/svg+xml" : "font/woff2", b);
    }

    /** Pide a Apple (catálogo público, sin cuenta) dónde está el trocito de 30 s y la carátula, y los guarda. */
    private void bajar(String id) throws IOException {
        File audio = new File(cache, id + ".m4a"), cara = new File(cache, id + ".jpg");
        synchronized (id.intern()) {
            if (audio.isFile()) return;
            String j = new String(leer("https://itunes.apple.com/lookup?id=" + id + "&country=es&entity=song", 200000), StandardCharsets.UTF_8);
            Matcher p = Pattern.compile("\"previewUrl\":\"(https://[^\"]+)\"").matcher(j), c = Pattern.compile("\"artworkUrl100\":\"(https://[^\"]+)\"").matcher(j);
            if (!p.find()) { fallidas.add(id); throw new IOException("sin trocito"); }
            if (c.find()) try { guardar(leer(c.group(1).replace("100x100bb", "400x400bb"), 3 << 20), cara); } catch (IOException e) { registro.linea("sin caratula " + id); }
            byte[] b; try { b = leer(p.group(1), 8 << 20); } catch (IOException e) { fallidas.add(id); throw e; }
            if (b.length < 20000) { fallidas.add(id); throw new IOException("trocito raro"); }
            guardar(b, audio); fallidas.remove(id); registro.linea("guardada " + id);
        }
    }
    private static byte[] leer(String u, int tope) throws IOException {
        HttpURLConnection k = (HttpURLConnection) new URL(u).openConnection(); k.setConnectTimeout(8000); k.setReadTimeout(15000); k.setInstanceFollowRedirects(true);
        try (InputStream i = k.getInputStream()) { if (k.getResponseCode() != 200) throw new IOException("respuesta " + k.getResponseCode()); ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] q = new byte[16384]; for (int n; (n = i.read(q)) > 0; ) { o.write(q, 0, n); if (o.size() > tope) throw new IOException("demasiado grande"); } return o.toByteArray(); }
        finally { k.disconnect(); }
    }
    private static void guardar(byte[] b, File f) throws IOException { File t = new File(f.getPath() + ".tmp" + Thread.currentThread().getId()); try (OutputStream o = new FileOutputStream(t)) { o.write(b); } if (!t.renameTo(f)) { t.delete(); throw new IOException("no se guarda " + f); } }

    /** Con «Range», para que la tele pueda saltar al principio de la canción sin volver a pedirla entera. */
    private static void servir(File f, String tipo, String rango, OutputStream out) throws IOException {
        long n = f.length(), de = 0, a = n - 1; Matcher m = rango == null ? null : Pattern.compile("bytes=(\\d*)-(\\d*)").matcher(rango);
        if (m != null && m.matches()) { if (!m.group(1).isEmpty()) { de = Long.parseLong(m.group(1)); if (!m.group(2).isEmpty()) a = Math.min(a, Long.parseLong(m.group(2))); } else if (!m.group(2).isEmpty()) de = Math.max(0, n - Long.parseLong(m.group(2))); }
        if (de > a || de >= n) { cabeza(out, "416 Range Not Satisfiable", "text/plain", 0, "Content-Range: bytes */" + n + "\r\n"); out.flush(); return; }
        boolean parte = m != null && m.matches();
        cabeza(out, parte ? "206 Partial Content" : "200 OK", tipo, a - de + 1, "Accept-Ranges: bytes\r\nCache-Control: max-age=86400\r\n" + (parte ? "Content-Range: bytes " + de + "-" + a + "/" + n + "\r\n" : ""));
        try (RandomAccessFile r = new RandomAccessFile(f, "r")) { r.seek(de); byte[] b = new byte[65536]; for (long q = a - de + 1; q > 0; ) { int k = r.read(b, 0, (int) Math.min(b.length, q)); if (k < 0) break; out.write(b, 0, k); q -= k; } }
        out.flush();
    }

    private static long num(String s) { try { return s == null ? -1 : Long.parseLong(s); } catch (NumberFormatException e) { return -1; } }
    private static byte[] todo(InputStream r) throws IOException { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] q = new byte[16384]; for (int n; (n = r.read(q)) > 0; ) b.write(q, 0, n); return b.toByteArray(); }
    private static String cita(String t) { StringBuilder b = new StringBuilder("\""); for (char c : t.toCharArray()) { if (c == '"' || c == '\\') b.append('\\').append(c); else if (c < 32) b.append(String.format("\\u%04x", (int) c)); else b.append(c); } return b.append('"').toString(); }
    private static void json(OutputStream o, String t) throws IOException { responder(o, "200 OK", "application/json; charset=utf-8", t.getBytes(StandardCharsets.UTF_8)); }
    private static void responder(OutputStream o, String e, String t, byte[] b) throws IOException { responder(o, e, t, b, ""); }
    private static void responder(OutputStream o, String e, String t, byte[] b, String mas) throws IOException { cabeza(o, e, t, b.length, "Cache-Control: no-store\r\n" + mas); o.write(b); o.flush(); }
    private static void cabeza(OutputStream o, String e, String t, long n, String mas) throws IOException { o.write(("HTTP/1.1 " + e + "\r\nContent-Type: " + t + "\r\nContent-Length: " + n + "\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n" + mas + "\r\n").getBytes(StandardCharsets.UTF_8)); }
    private static String linea(InputStream in) throws IOException { ByteArrayOutputStream b = new ByteArrayOutputStream(); for (int c; (c = in.read()) != '\n'; ) { if (c < 0) throw new EOFException(); if (c != '\r') b.write(c); if (b.size() > 32768) throw new IOException("linea larga"); } return b.toString("UTF-8"); }
    public static String ip() {
        // Primero el cable: al encenderse, la tele a veces tiene un momento la wifi con otra dirección.
        String otra = null;
        try { for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) if (n.isUp() && !n.isLoopback()) for (InetAddress a : Collections.list(n.getInetAddresses())) if (a instanceof Inet4Address && a.isSiteLocalAddress()) { if (n.getName().startsWith("eth")) return a.getHostAddress(); if (otra == null) otra = a.getHostAddress(); } } catch (SocketException ignorada) { }
        return otra != null ? otra : "127.0.0.1";
    }
}
