import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;
import java.net.InetAddress;
import java.util.Arrays;

/**
 * Implementação concreta dos serviços de ordenação.
 * Estende UnicastRemoteObject para ser exportada pelo RMI.
 *
 * Esta classe roda na máquina SERVIDORA.
 */
public class SortServiceImpl extends UnicastRemoteObject implements SortService {

    public SortServiceImpl() throws RemoteException {
        super();
    }

    // ---------------------------------------------------------------
    // Bubble Sort
    // ---------------------------------------------------------------
    @Override
    public int[] ordenarBubbleSort(int[] vetor) throws RemoteException {
        System.out.println("[SERVIDOR] Requisição Bubble Sort recebida. Tamanho: " + vetor.length);
        System.out.println("[SERVIDOR] Vetor recebido: " + Arrays.toString(vetor));

        int[] resultado = Arrays.copyOf(vetor, vetor.length);
        long inicio = System.currentTimeMillis();

        // Algoritmo Bubble Sort
        for (int i = 0; i < resultado.length - 1; i++) {
            for (int j = 0; j < resultado.length - i - 1; j++) {
                if (resultado[j] > resultado[j + 1]) {
                    int temp = resultado[j];
                    resultado[j] = resultado[j + 1];
                    resultado[j + 1] = temp;
                }
            }
        }

        long duracao = System.currentTimeMillis() - inicio;
        System.out.println("[SERVIDOR] Vetor ordenado (Bubble): " + Arrays.toString(resultado));
        System.out.println("[SERVIDOR] Tempo de ordenação: " + duracao + "ms\n");

        return resultado;
    }

    // ---------------------------------------------------------------
    // Quick Sort
    // ---------------------------------------------------------------
    @Override
    public int[] ordenarQuickSort(int[] vetor) throws RemoteException {
        System.out.println("[SERVIDOR] Requisição Quick Sort recebida. Tamanho: " + vetor.length);
        System.out.println("[SERVIDOR] Vetor recebido: " + Arrays.toString(vetor));

        int[] resultado = Arrays.copyOf(vetor, vetor.length);
        long inicio = System.currentTimeMillis();

        quickSort(resultado, 0, resultado.length - 1);

        long duracao = System.currentTimeMillis() - inicio;
        System.out.println("[SERVIDOR] Vetor ordenado (Quick): " + Arrays.toString(resultado));
        System.out.println("[SERVIDOR] Tempo de ordenação: " + duracao + "ms\n");

        return resultado;
    }

    private void quickSort(int[] arr, int baixo, int alto) {
        if (baixo < alto) {
            int pi = particionar(arr, baixo, alto);
            quickSort(arr, baixo, pi - 1);
            quickSort(arr, pi + 1, alto);
        }
    }

    private int particionar(int[] arr, int baixo, int alto) {
        int pivo = arr[alto];
        int i = baixo - 1;
        for (int j = baixo; j < alto; j++) {
            if (arr[j] <= pivo) {
                i++;
                int temp = arr[i];
                arr[i] = arr[j];
                arr[j] = temp;
            }
        }
        int temp = arr[i + 1];
        arr[i + 1] = arr[alto];
        arr[alto] = temp;
        return i + 1;
    }

    // ---------------------------------------------------------------
    // Info do servidor
    // ---------------------------------------------------------------
    @Override
    public String getServerInfo() throws RemoteException {
        try {
            String ip = InetAddress.getLocalHost().getHostAddress();
            String host = InetAddress.getLocalHost().getHostName();
            return "Servidor RMI | Host: " + host + " | IP: " + ip;
        } catch (Exception e) {
            return "Servidor RMI | IP desconhecido";
        }
    }
}
