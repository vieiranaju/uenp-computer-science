import java.rmi.Remote;
import java.rmi.RemoteException;

public interface OrdenacaoRemote extends Remote {
    int[] bubbleSort(int[] vetor) throws RemoteException;
}
