import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

public class Cliente {
    public static void main(String[] args) {
        try {
            Registry registry = LocateRegistry.getRegistry("localhost", 1099);

            OrdenacaoRemote stub = (OrdenacaoRemote) registry.lookup("OrdenacaoService");

            int[] dados = {9, 4, 7, 1, 3};

            int[] resultado = stub.bubbleSort(dados);

            System.out.println("Vetor ordenado:");
            for (int num : resultado) {
                System.out.print(num + " ");
            }

        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
