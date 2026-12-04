import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.util.Arrays;
import java.util.Random;
import java.util.Scanner;

/**
 * Ponto de entrada do CLIENTE RMI.
 *
 * O que esta máquina faz:
 *  1. Conecta ao servidor via IP (passado como argumento ou digitado)
 *  2. Obtém a referência remota do SortService
 *  3. Envia vetores para serem ordenados REMOTAMENTE
 *  4. Recebe os vetores já ordenados de volta
 *
 * A ordenação ocorre NO SERVIDOR — o cliente apenas envia e recebe dados.
 *
 * USO: java Client <IP_DO_SERVIDOR> [porta]
 *      Porta padrão: 1099
 */
public class Client {

    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        String host;
        int porta = 1099;

        // Obter IP do servidor
        if (args.length >= 1) {
            host = args[0];
        } else {
            System.out.print("Digite o IP do servidor: ");
            host = scanner.nextLine().trim();
        }

        if (args.length >= 2) {
            try {
                porta = Integer.parseInt(args[1]);
            } catch (NumberFormatException e) {
                System.out.println("[AVISO] Porta inválida, usando padrão: " + porta);
            }
        }

        try {
            System.out.println("\nConectando ao servidor " + host + ":" + porta + "...");

            // Localiza o registro RMI no servidor remoto
            Registry registry = LocateRegistry.getRegistry(host, porta);

            // Obtém a referência do objeto remoto pelo nome
            SortService sortService = (SortService) registry.lookup("SortService");

            System.out.println("✓ Conectado com sucesso!");
            System.out.println("✓ " + sortService.getServerInfo());
            System.out.println();

            // Menu interativo
            boolean continuar = true;
            while (continuar) {
                System.out.println("══════════════════════════════════════");
                System.out.println("          MENU - SORT REMOTO          ");
                System.out.println("══════════════════════════════════════");
                System.out.println("  1. Digitar vetor manualmente");
                System.out.println("  2. Gerar vetor aleatório");
                System.out.println("  3. Benchmark (vetores grandes)");
                System.out.println("  0. Sair");
                System.out.println("══════════════════════════════════════");
                System.out.print("Escolha: ");

                String opcao = scanner.nextLine().trim();

                switch (opcao) {
                    case "1" -> ordenarManual(scanner, sortService);
                    case "2" -> ordenarAleatorio(scanner, sortService);
                    case "3" -> benchmark(sortService);
                    case "0" -> {
                        continuar = false;
                        System.out.println("Encerrando cliente...");
                    }
                    default -> System.out.println("[AVISO] Opção inválida.");
                }
            }

        } catch (java.rmi.ConnectException e) {
            System.err.println("[ERRO] Não foi possível conectar ao servidor em " + host + ":" + porta);
            System.err.println("       Verifique se o servidor está rodando e se o IP está correto.");
        } catch (Exception e) {
            System.err.println("[ERRO] " + e.getMessage());
            e.printStackTrace();
        } finally {
            scanner.close();
        }
    }

    // ------------------------------------------------------------------
    // Opção 1: vetor digitado pelo usuário
    // ------------------------------------------------------------------
    private static void ordenarManual(Scanner scanner, SortService service) throws Exception {
        System.out.print("Digite os números separados por espaço: ");
        String linha = scanner.nextLine().trim();

        String[] partes = linha.split("\\s+");
        int[] vetor = new int[partes.length];
        for (int i = 0; i < partes.length; i++) {
            vetor[i] = Integer.parseInt(partes[i]);
        }

        escolherAlgoritmoEOrdenar(scanner, service, vetor);
    }

    // ------------------------------------------------------------------
    // Opção 2: vetor gerado aleatoriamente
    // ------------------------------------------------------------------
    private static void ordenarAleatorio(Scanner scanner, SortService service) throws Exception {
        System.out.print("Quantidade de elementos: ");
        int tamanho = Integer.parseInt(scanner.nextLine().trim());

        System.out.print("Valor máximo: ");
        int max = Integer.parseInt(scanner.nextLine().trim());

        Random rand = new Random();
        int[] vetor = new int[tamanho];
        for (int i = 0; i < tamanho; i++) {
            vetor[i] = rand.nextInt(max + 1);
        }

        System.out.println("Vetor gerado: " + Arrays.toString(vetor));
        escolherAlgoritmoEOrdenar(scanner, service, vetor);
    }

    // ------------------------------------------------------------------
    // Opção 3: benchmark para comparar Bubble vs Quick em vetores grandes
    // ------------------------------------------------------------------
    private static void benchmark(SortService service) throws Exception {
        int[] tamanhos = {100, 1000, 5000};
        Random rand = new Random();

        System.out.println("\n--- BENCHMARK: Bubble Sort vs Quick Sort ---");
        System.out.printf("%-10s %-15s %-15s%n", "Tamanho", "Bubble Sort", "Quick Sort");
        System.out.println("-".repeat(42));

        for (int tam : tamanhos) {
            int[] vetor = new int[tam];
            for (int i = 0; i < tam; i++) vetor[i] = rand.nextInt(10000);

            // Bubble Sort
            long t1 = System.currentTimeMillis();
            service.ordenarBubbleSort(vetor);
            long bubbleTempo = System.currentTimeMillis() - t1;

            // Quick Sort
            long t2 = System.currentTimeMillis();
            service.ordenarQuickSort(vetor);
            long quickTempo = System.currentTimeMillis() - t2;

            System.out.printf("%-10d %-15s %-15s%n",
                tam,
                bubbleTempo + "ms",
                quickTempo + "ms");
        }
        System.out.println();
    }

    // ------------------------------------------------------------------
    // Helper: escolhe algoritmo e invoca remotamente
    // ------------------------------------------------------------------
    private static void escolherAlgoritmoEOrdenar(Scanner scanner, SortService service, int[] vetor) throws Exception {
        System.out.println("\nAlgoritmo:");
        System.out.println("  1. Bubble Sort");
        System.out.println("  2. Quick Sort");
        System.out.print("Escolha: ");
        String alg = scanner.nextLine().trim();

        long inicio = System.currentTimeMillis();
        int[] resultado;

        if (alg.equals("2")) {
            System.out.println("→ Enviando para ordenação REMOTA com Quick Sort...");
            resultado = service.ordenarQuickSort(vetor);
        } else {
            System.out.println("→ Enviando para ordenação REMOTA com Bubble Sort...");
            resultado = service.ordenarBubbleSort(vetor);
        }

        long total = System.currentTimeMillis() - inicio;

        System.out.println("✓ Resultado recebido do servidor!");
        System.out.println("  Vetor ordenado: " + Arrays.toString(resultado));
        System.out.println("  Tempo total (rede + processamento): " + total + "ms\n");
    }
}
