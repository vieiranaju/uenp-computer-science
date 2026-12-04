import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

public class Servidor {
    public static void main(String[] args) {
        try {
            OrdenacaoImpl obj = new OrdenacaoImpl();

            Registry registry = LocateRegistry.createRegistry(1099);
            registry.rebind("OrdenacaoService", obj);

            System.out.println("Servidor RMI pronto...");
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
