import com.pacocacheda.fotomaton.Servidor;
import java.io.*;
public class LocalFotos { public static void main(String[] a) throws Exception {
    new Servidor(new File(a[0]), new File(a[0]), n -> new FileInputStream("fotomaton/assets/" + n), l -> System.out.println(l)).arrancar(8081); Thread.currentThread().join(); } }
