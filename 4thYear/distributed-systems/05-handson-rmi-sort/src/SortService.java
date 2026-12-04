import java.rmi.Remote;
import java.rmi.RemoteException;

/**
 * Interface remota que define os serviços de ordenação disponíveis.
 * Todo método que pode ser chamado remotamente deve:
 *  - estar declarado aqui
 *  - lançar RemoteException
 */
public interface SortService extends Remote {

    /**
     * Ordena um vetor de inteiros usando Bubble Sort e retorna o resultado.
     * @param vetor array de inteiros desordenado
     * @return array de inteiros ordenado em ordem crescente
     */
    int[] ordenarBubbleSort(int[] vetor) throws RemoteException;

    /**
     * Ordena um vetor de inteiros usando Quick Sort e retorna o resultado.
     * @param vetor array de inteiros desordenado
     * @return array de inteiros ordenado em ordem crescente
     */
    int[] ordenarQuickSort(int[] vetor) throws RemoteException;

    /**
     * Retorna o endereço IP do servidor (útil para diagnóstico).
     */
    String getServerInfo() throws RemoteException;
}
