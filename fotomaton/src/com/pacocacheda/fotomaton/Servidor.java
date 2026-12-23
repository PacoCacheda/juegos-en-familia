package com.pacocacheda.fotomaton;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.CRC32;

/** Servidor del Fotomaton, sin librerias. Los moviles mandan fotos, la tele pregunta que hay de nuevo. Nada sale de la red de casa. */
public class Servidor {
    public interface Recursos { InputStream abrir(String nombre) throws IOException; }
    public interface Registro { void linea(String l); }
    private static final String ID = "[0-9]{8}-[0-9]{6}-[a-z0-9]{4,8}";
    private static final int TOPE = 40 << 20;
    private final Recursos recursos; private final Registro registro; private final File base, con, sin, mini, datos, wifi;
    private final ExecutorService hilos = Executors.newCachedThreadPool();
    private final TreeMap<String, String> fotos = new TreeMap<>(); // id -> forma|marco|reto
    private final List<String> usados = new ArrayList<>();
    private ServerSocket puerta; private int version = 1, giro; private String ultima = "", tirada = null, dueno = "", elReto = ""; private long cuando;

    /** privada: donde nadie mas puede leer; ahi va la clave de la wifi, no junto a las fotos. */
    public Servidor(File carpeta, File privada, Recursos r, Registro g) {
        wifi = new File(privada, "wifi");
        recursos = r; registro = g; base = carpeta; con = new File(base, "Con marco"); sin = new File(base, "Sin marco"); mini = new File(base, ".mini"); datos = new File(base, ".datos");
        for (File f : new File[]{con, sin, mini, datos}) f.mkdirs();
        String[] l = con.list(); if (l != null) for (String n : l) if (n.matches("Fotomaton " + ID + "\\.jpg")) { String i = n.substring(10, n.length() - 4); fotos.put(i, texto(new File(datos, i), "h|ano|")); }
    }

    public int arrancar(int puerto) throws IOException {
        puerta = new ServerSocket(); puerta.setReuseAddress(true);
        for (int k = 0; ; k++) try { puerta.bind(new InetSocketAddress(puerto)); break; } catch (BindException e) { if (k > 2) throw e; try { Thread.sleep(60); } catch (InterruptedException x) { throw e; } }
        hilos.execute(new Runnable() { public void run() {
            while (!puerta.isClosed()) try { final Socket s = puerta.accept(); hilos.execute(new Runnable() { public void run() { atender(s); } }); } catch (IOException e) { if (puerta.isClosed()) return; } catch (RejectedExecutionException e) { return; }
        } });
        return puerto;
    }
    public void parar() { try { puerta.close(); } catch (IOException ignorada) { } hilos.shutdownNow(); }

    private void atender(Socket s) {
        try (Socket c = s) {
            c.setSoTimeout(30000); c.setTcpNoDelay(true); InputStream in = new BufferedInputStream(c.getInputStream(), 65536);
            String[] p = linea(in).split(" "); if (p.length < 2) return;
            Map<String, String> h = new HashMap<>(); for (String l; !(l = linea(in)).isEmpty(); ) { int k = l.indexOf(':'); if (k > 0 && h.size() < 60) h.put(l.substring(0, k).trim().toLowerCase(Locale.ROOT), l.substring(k + 1).trim()); }
            int q = p[1].indexOf('?'); String ruta = URLDecoder.decode(q < 0 ? p[1] : p[1].substring(0, q), "UTF-8"); Map<String, String> a = new HashMap<>();
            if (q >= 0) for (String x : p[1].substring(q + 1).split("&")) { int k = x.indexOf('='); if (k > 0) a.put(x.substring(0, k), URLDecoder.decode(x.substring(k + 1), "UTF-8")); }
            OutputStream out = c.getOutputStream();
            if (p[0].equals("POST")) {
                // Solo acepta envios de su propia pagina, no de otra web abierta en el mismo movil.
                String o = h.get("origin"); if (o != null && !o.equals("http://" + h.get("host"))) { responder(out, "403 Forbidden", "text/plain", "no".getBytes()); return; }
                long n; try { n = Long.parseLong(h.containsKey("content-length") ? h.get("content-length") : "0"); } catch (NumberFormatException e) { n = -1; }
                if (n < 0 || n > TOPE) { responder(out, "413 Payload Too Large", "text/plain", "grande".getBytes()); return; }
                envio(ruta, a, in, n, out);
            } else if (p[0].equals("GET")) pagina(ruta, a, out, c);
        } catch (IOException | RuntimeException e) { if (!(e instanceof SocketException) && !(e instanceof SocketTimeoutException) && !(e instanceof EOFException)) registro.linea("peticion " + e); }
    }

    private void envio(String ruta, Map<String, String> a, InputStream in, long n, OutputStream out) throws IOException {
        if (ruta.matches("/foto/(con|sin|mini)/" + ID)) {
            String que = ruta.substring(6, ruta.lastIndexOf('/')), id = ruta.substring(ruta.lastIndexOf('/') + 1); File f = archivo(que, id), t = new File(f.getPath() + ".tmp" + Thread.currentThread().getId());
            try (OutputStream o = new FileOutputStream(t)) { byte[] b = new byte[65536]; for (long q = n; q > 0; ) { int k = in.read(b, 0, (int) Math.min(b.length, q)); if (k < 0) throw new EOFException(); o.write(b, 0, k); q -= k; } } catch (IOException e) { t.delete(); throw e; }
            if (n < 100 || !esJpg(t)) { t.delete(); responder(out, "400 Bad Request", "text/plain", "no es una foto".getBytes()); return; }
            if (!t.renameTo(f)) { t.delete(); throw new IOException("no se ha podido guardar " + f); }
            if (que.equals("con")) { // es la ultima de las tres: la foto esta completa
                String d = ("v".equals(a.get("v")) ? "v" : "h") + "|" + (a.get("marco") != null && a.get("marco").matches("[a-z]{2,12}") ? a.get("marco") : "ano") + "|" + limpio(a.get("reto"));
                try (Writer w = new OutputStreamWriter(new FileOutputStream(new File(datos, id)), StandardCharsets.UTF_8)) { w.write(d); }
                synchronized (this) { boolean nueva = fotos.put(id, d) == null; if (nueva) { ultima = id; if (!limpio(a.get("reto")).isEmpty() && limpio(a.get("reto")).equals(elReto)) tirada = null; } version++; }
                registro.linea("foto " + id);
            }
            json(out, "{\"ok\":true}");
        } else if (ruta.equals("/ruleta")) { // una ruleta para todos: mientras un movil tiene reto, los demas esperan (poco mas de un minuto)
            String r = null; synchronized (this) { if (tirada == null || limpio(a.get("de")).equals(dueno) || System.currentTimeMillis() - cuando > 75000) { r = girar(); dueno = limpio(a.get("de")); } }
            if (r == null) responder(out, "409 Conflict", "text/plain", "ocupada".getBytes()); else json(out, r);
        }
        else if (ruta.equals("/ruleta/no")) { synchronized (this) { if (limpio(a.get("de")).equals(dueno)) { tirada = null; version++; } } json(out, "{\"ok\":true}"); }
        else if (ruta.equals("/wifi") && n < 400) {
            byte[] b = new byte[(int) n]; new DataInputStream(in).readFully(b); String[] d = new String(b, StandardCharsets.UTF_8).split("\n", 2); String r = d[0].trim(), k = d.length > 1 ? d[1] : "";
            if (n == 0) wifi.delete();
            else if (r.isEmpty() || r.getBytes(StandardCharsets.UTF_8).length > 32 || !k.isEmpty() && !k.matches("[^\\p{Cntrl}]{8,63}")) { responder(out, "400 Bad Request", "text/plain", "no".getBytes()); return; }
            else try (OutputStream o = new FileOutputStream(wifi)) { o.write((r + "\n" + k).getBytes(StandardCharsets.UTF_8)); }
            synchronized (this) { version++; } json(out, "{\"ok\":true}");
        }
        else if (ruta.equals("/borrar") && n < 200000) {
            byte[] b = new byte[(int) n]; new DataInputStream(in).readFully(b); int k = 0;
            synchronized (this) { for (String id : new String(b, StandardCharsets.UTF_8).split(",")) if (fotos.remove(id) != null) { k++; for (String q : new String[]{"con", "sin", "mini"}) archivo(q, id).delete(); new File(datos, id).delete(); } version++; }
            registro.linea("borradas " + k); json(out, "{\"ok\":true}");
        } else responder(out, "404 Not Found", "text/plain", "no".getBytes());
    }

    private void pagina(String ruta, Map<String, String> a, OutputStream out, Socket c) throws IOException {
        if (ruta.equals("/estado")) { String r; synchronized (this) { r = "{\"v\":" + version + ",\"ultima\":\"" + ultima + "\",\"tirada\":" + (tirada == null ? "null" : tirada) + ",\"hace\":" + (System.currentTimeMillis() - cuando) + "}"; } json(out, r); return; }
        if (ruta.equals("/wifi")) { // la clave solo se le da a la propia tele; los moviles ven el nombre
            String[] d = texto(wifi, "").split("\n", 2); json(out, "{\"red\":" + cita(d[0]) + (c.getInetAddress().isLoopbackAddress() ? ",\"clave\":" + cita(d.length > 1 ? d[1] : "") : "") + "}"); return;
        }
        if (ruta.equals("/fotos")) {
            StringBuilder b = new StringBuilder("["); synchronized (this) { for (Map.Entry<String, String> e : fotos.descendingMap().entrySet()) { String[] d = e.getValue().split("\\|", 3); b.append(b.length() > 1 ? "," : "").append("{\"id\":\"").append(e.getKey()).append("\",\"v\":").append(d[0].equals("v")).append(",\"marco\":\"").append(d.length > 1 ? d[1] : "ano").append("\",\"reto\":").append(cita(d.length > 2 ? d[2] : "")).append("}"); } }
            json(out, b.append("]").toString()); return;
        }
        if (ruta.matches("/f/(con|sin|mini)/" + ID + "\\.jpg")) {
            String id = ruta.substring(ruta.lastIndexOf('/') + 1, ruta.length() - 4); File f = archivo(ruta.split("/")[2], id); if (!f.isFile()) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
            cabeza(out, "200 OK", "image/jpeg", f.length(), "Cache-Control: max-age=86400\r\nContent-Disposition: inline; filename=\"" + f.getName() + "\"\r\n"); copia(f, out, null); out.flush(); return;
        }
        if (ruta.equals("/fotomaton.zip")) { c.setSoTimeout(0); comprimir(a, out); return; }
        if (ruta.equals("/este.js")) { responder(out, "200 OK", "text/javascript; charset=utf-8", ("var URL_MOVIL='http://" + ip() + ":" + puerta.getLocalPort() + "/';").getBytes()); return; }
        String f = ruta.equals("/") ? "movil.html" : ruta.equals("/tele") ? "tele.html" : ruta.substring(1);
        if (!f.matches("[a-z0-9-]+\\.(html|js|css|png|woff2)")) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
        byte[] b; try (InputStream r = recursos.abrir(f)) { b = todo(r); } catch (IOException e) { responder(out, "404 Not Found", "text/plain", "no".getBytes()); return; }
        responder(out, "200 OK", f.endsWith("html") ? "text/html; charset=utf-8" : f.endsWith("js") ? "text/javascript; charset=utf-8" : f.endsWith("css") ? "text/css; charset=utf-8" : f.endsWith("png") ? "image/png" : "font/woff2", b);
    }

    /** Elige un reto sin repetir hasta que hayan salido todos. Los de casa (retos.txt junto a las fotos) se suman a los del juego. */
    private synchronized String girar() throws IOException {
        List<String> l = new ArrayList<>(); File propios = new File(base, "retos.txt");
        try (InputStream r = recursos.abrir("retos.txt")) { lineas(new String(todo(r), StandardCharsets.UTF_8), l); }
        if (propios.isFile()) try (InputStream r = new FileInputStream(propios)) { lineas(new String(todo(r), StandardCharsets.UTF_8), l); }
        List<String> q = new ArrayList<>(l); q.removeAll(usados); if (q.isEmpty()) { usados.clear(); q.addAll(l); }
        Random z = new Random(); String g = q.get(z.nextInt(q.size())); usados.add(g); l.remove(g); Collections.shuffle(l, z);
        List<String> o = new ArrayList<>(l.subList(0, Math.min(7, l.size()))); int k = z.nextInt(o.size() + 1); o.add(k, g);
        StringBuilder b = new StringBuilder(); for (String x : o) b.append(b.length() > 0 ? "," : "").append(cita(x.split("\\|")[0].trim()));
        String[] p = g.split("\\|"); elReto = limpio(p[Math.min(1, p.length - 1)]); String m = p.length > 2 && p[2].trim().matches("[a-z]{2,12}") ? p[2].trim() : ""; giro++; cuando = System.currentTimeMillis(); version++;
        return tirada = "{\"id\":" + giro + ",\"gana\":" + k + ",\"reto\":" + cita(elReto) + ",\"marco\":" + cita(m) + ",\"opciones\":[" + b + "]}";
    }
    private static void lineas(String t, List<String> l) { for (String x : t.split("\r?\n")) { x = x.trim().replace("\uFEFF", ""); if (!x.isEmpty() && !x.startsWith("#") && !l.contains(x)) l.add(x); } }

    /** Un zip sin comprimir (las fotos ya lo estan) y con el tamano anunciado, para que el movil ensene cuanto falta. */
    private void comprimir(Map<String, String> a, OutputStream out) throws IOException {
        String que = a.get("que"); List<String> ids; synchronized (this) { ids = new ArrayList<>(fotos.keySet()); } if (a.containsKey("ids")) ids.retainAll(new HashSet<>(Arrays.asList(a.get("ids").split(","))));
        List<File> l = new ArrayList<>(); List<byte[]> nombres = new ArrayList<>(); long total = 22;
        for (File d : new File[]{con, sin}) if (!(d == con ? "sin" : "con").equals(que)) for (String i : ids) {
            File f = new File(d, "Fotomaton " + i + ".jpg"); if (!f.isFile()) continue;
            byte[] n = (d.getName() + "/Fotomaton " + i + (d == con ? " marco" : "") + ".jpg").getBytes(StandardCharsets.UTF_8); l.add(f); nombres.add(n); total += f.length() + 76 + 2 * n.length;
        }
        cabeza(out, "200 OK", "application/zip", total, "Content-Disposition: attachment; filename=\"Fotomaton.zip\"\r\n");
        BufferedOutputStream o = new BufferedOutputStream(out, 65536); ByteArrayOutputStream indice = new ByteArrayOutputStream(); long pos = 0;
        for (int k = 0; k < l.size(); k++) {
            File f = l.get(k); byte[] n = nombres.get(k); CRC32 r = new CRC32(); copia(f, null, r); Calendar t = fecha(f);
            ByteArrayOutputStream m = new ByteArrayOutputStream(); corto(m, 10); corto(m, 0x800); corto(m, 0);
            corto(m, t.get(Calendar.HOUR_OF_DAY) << 11 | t.get(Calendar.MINUTE) << 5 | t.get(Calendar.SECOND) / 2); corto(m, t.get(Calendar.YEAR) - 1980 << 9 | t.get(Calendar.MONTH) + 1 << 5 | t.get(Calendar.DAY_OF_MONTH));
            largo(m, r.getValue()); largo(m, f.length()); largo(m, f.length()); corto(m, n.length); corto(m, 0);
            largo(o, 0x04034b50L); m.writeTo(o); o.write(n); copia(f, o, null);
            largo(indice, 0x02014b50L); corto(indice, 10); m.writeTo(indice); corto(indice, 0); corto(indice, 0); corto(indice, 0); largo(indice, 0); largo(indice, pos); indice.write(n); pos += 30 + n.length + f.length();
        }
        indice.writeTo(o); largo(o, 0x06054b50L); corto(o, 0); corto(o, 0); corto(o, l.size()); corto(o, l.size()); largo(o, indice.size()); largo(o, pos); corto(o, 0); o.flush(); registro.linea("descargadas " + l.size());
    }
    private static Calendar fecha(File f) { // la del momento de la foto, que esta en el nombre
        Calendar c = Calendar.getInstance(); String n = f.getName(); c.set(Integer.parseInt(n.substring(10, 14)), Integer.parseInt(n.substring(14, 16)) - 1, Integer.parseInt(n.substring(16, 18)), Integer.parseInt(n.substring(19, 21)), Integer.parseInt(n.substring(21, 23)), Integer.parseInt(n.substring(23, 25))); return c;
    }
    private static void corto(OutputStream o, int v) throws IOException { o.write(v); o.write(v >> 8); }
    private static void largo(OutputStream o, long v) throws IOException { corto(o, (int) v); corto(o, (int) (v >> 16)); }

    private File archivo(String que, String id) { return que.equals("mini") ? new File(mini, id + ".jpg") : new File(que.equals("con") ? con : sin, "Fotomaton " + id + ".jpg"); }
    private static boolean esJpg(File f) throws IOException { try (InputStream i = new FileInputStream(f)) { return i.read() == 0xFF && i.read() == 0xD8; } }
    private static void copia(File f, OutputStream o, CRC32 r) throws IOException { try (InputStream i = new FileInputStream(f)) { byte[] b = new byte[65536]; for (int n; (n = i.read(b)) > 0; ) { if (o != null) o.write(b, 0, n); if (r != null) r.update(b, 0, n); } } }
    private static String limpio(String s) { s = s == null ? "" : s.replaceAll("[|\\p{Cntrl}]", " ").trim(); return s.length() > 120 ? s.substring(0, 120) : s; }
    private static String cita(String s) { return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"").replaceAll("\\p{Cntrl}", " ").replace("<", "\\u003c") + "\""; }
    private static String texto(File f, String si) { try (InputStream i = new FileInputStream(f)) { return new String(todo(i), StandardCharsets.UTF_8); } catch (IOException e) { return si; } }
    private static byte[] todo(InputStream r) throws IOException { ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] q = new byte[16384]; for (int n; (n = r.read(q)) > 0; ) b.write(q, 0, n); return b.toByteArray(); }
    private static void json(OutputStream o, String t) throws IOException { responder(o, "200 OK", "application/json; charset=utf-8", t.getBytes(StandardCharsets.UTF_8)); }
    private static void responder(OutputStream o, String e, String t, byte[] b) throws IOException { cabeza(o, e, t, b.length, "Cache-Control: no-store\r\n"); o.write(b); o.flush(); }
    private static void cabeza(OutputStream o, String e, String t, long n, String mas) throws IOException { o.write(("HTTP/1.1 " + e + "\r\nContent-Type: " + t + "\r\nContent-Length: " + n + "\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n" + mas + "\r\n").getBytes(StandardCharsets.UTF_8)); }
    private static String linea(InputStream in) throws IOException { ByteArrayOutputStream b = new ByteArrayOutputStream(); for (int c; (c = in.read()) != '\n'; ) { if (c < 0) throw new EOFException(); if (c != '\r') b.write(c); if (b.size() > 32768) throw new IOException("linea larga"); } return b.toString("UTF-8"); }
    public static String ip() {
        // Primero el cable: al encenderse, la tele a veces tiene un momento la wifi con otra dirección.
        String otra = null;
        try { for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) if (n.isUp() && !n.isLoopback()) for (InetAddress a : Collections.list(n.getInetAddresses())) if (a instanceof Inet4Address && a.isSiteLocalAddress()) { if (n.getName().startsWith("eth")) return a.getHostAddress(); if (otra == null) otra = a.getHostAddress(); } } catch (SocketException ignorada) { }
        if (otra != null) return otra;
        return "127.0.0.1";
    }
}
