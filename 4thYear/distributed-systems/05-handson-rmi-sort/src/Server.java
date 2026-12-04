import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.net.InetAddress;

/**
 * Ponto de entrada do SERVIDOR RMI.
 *
 * O que esta máquina faz:
 *  1. Cria o objeto que implementa a ordenação (SortServiceImpl)
 *  2. Inicia o registro RMI na porta 1099
 *  3. Registra o objeto com o nome "SortService"
 *  4. Fica aguardando conexões de clientes na LAN
 *
 * USO: java Server [porta]
 *      Porta padrão: 1099
 */
public class Server {

    public static void main(String[] args) {
        int porta = 1099; // porta padrão RMI

        if (args.length > 0) {
            try {
                porta = Integer.parseInt(args[0]);
            } catch (NumberFormatException e) {
                System.out.println("[AVISO] Porta inválida, usando padrão: " + porta);
            }
        }

        try {
            // Obtém o IP local para exibir ao usuário
            String ipLocal = InetAddress.getLocalHost().getHostAddress();

            // Propriedade necessária para que o RMI use o IP correto na LAN
            System.setProperty("java.rmi.server.hostname", ipLocal);

            // Cria a implementação do serviço
            SortServiceImpl servico = new SortServiceImpl();

            // Cria (ou obtém) o registro RMI na porta especificada
            Registry registry = LocateRegistry.createRegistry(porta);

            // Associa o nome "SortService" ao objeto remoto
            registry.rebind("SortService", servico);

            System.out.println("╔════════════════════════════════════════════╗");
            System.out.println("║         SERVIDOR RMI - SORT SERVICE        ║");
            System.out.println("╠════════════════════════════════════════════╣");
            System.out.println("║  Status   : ATIVO                          ║");
            System.out.printf ("║  IP Local : %-30s ║%n", ipLocal);
            System.out.printf ("║  Porta    : %-30d ║%n", porta);
            System.out.println("║  Serviço  : SortService                    ║");
            System.out.println("╠════════════════════════════════════════════╣");
            System.out.println("║  Aguardando conexões de clientes na LAN... ║");
            System.out.println("╚════════════════════════════════════════════╝");
            System.out.println();
            System.out.println("Para conectar de outro PC, use o IP: " + ipLocal + ":" + porta);

        } catch (Exception e) {
            System.err.println("[ERRO] Falha ao iniciar o servidor: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
