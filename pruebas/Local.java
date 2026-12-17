import com.pacocacheda.juego.Servidor; import java.io.*; import java.nio.file.*;
/** Arranca el juego en un ordenador: tele en http://localhost:8080/tele y mando en http://localhost:8080/ */
public class Local { public static void main(String[] a) throws Exception {
  final Path g = Paths.get("privado/ajustes-local.json");
  Servidor s = new Servidor(a.length > 0 ? a[0] : "garabatos", n -> new FileInputStream("app/assets/" + n), System.out::println, new Servidor.Almacen() {
    public String leer() { try { return new String(Files.readAllBytes(g), "UTF-8"); } catch (IOException e) { return null; } }
    public void guardar(String d) { try { Files.write(g, d.getBytes("UTF-8")); } catch (IOException e) { throw new UncheckedIOException(e); } } }, () -> System.exit(0), new File(a.length > 1 ? a[1] : "out/borrones"));
  System.out.println("puerto " + s.arrancar(8080)); Thread.sleep(Long.MAX_VALUE); } }
