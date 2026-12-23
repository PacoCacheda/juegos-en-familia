import com.pacocacheda.trivial.Servidor;
import java.io.*; import java.security.KeyStore; import javax.net.ssl.*;
/** «¿Quién sabe más?» en un ordenador: tele en http://localhost:8083/tele, móvil en http://localhost:8083/ e iPad en https://localhost:8444/ipad. Uso: java LocalMusica carpeta-cache */
public class LocalTrivial { public static void main(String[] a) throws Exception {
  SSLServerSocketFactory f = null; File p = new File("privado/servidor.p12");
  if (p.isFile()) { KeyStore k = KeyStore.getInstance("PKCS12"); try (InputStream i = new FileInputStream(p)) { k.load(i, "musica".toCharArray()); } KeyManagerFactory m = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()); m.init(k, "musica".toCharArray()); SSLContext c = SSLContext.getInstance("TLS"); c.init(m.getKeyManagers(), null, null); f = c.getServerSocketFactory(); }
  new Servidor(new File(a.length > 0 ? a[0] : "out/trivial-datos"), n -> { File x = new File("trivial/assets/" + n); return x.isFile() ? new FileInputStream(x) : new FileInputStream("privado/" + n); }, System.out::println).arrancar(8083, 8444, f); Thread.currentThread().join(); } }
