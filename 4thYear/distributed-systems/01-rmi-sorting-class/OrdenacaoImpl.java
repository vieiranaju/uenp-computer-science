import java.rmi.server.UnicastRemoteObject;
import java.rmi.RemoteException;


public class OrdenacaoImpl extends UnicastRemoteObject implements OrdenacaoRemote {

	protected OrdenacaoImpl() throws RemoteException {
        	super();
    	}

    @Override
    public int[] bubbleSort(int[] vetor) throws RemoteException {
        int n = vetor.length;
        int temp;

        for (int i = 0; i < n - 1; i++) {
            for (int j = 0; j < n - 1 - i; j++) {
                if (vetor[j] > vetor[j + 1]) {
                    temp = vetor[j];
                    vetor[j] = vetor[j + 1];
                    vetor[j + 1] = temp;
                }
            }
        }

        return vetor;
    }
}
