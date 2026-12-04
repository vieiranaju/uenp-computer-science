#include <stdio.h>
#include <string.h>

int naive_string_match(char *texto, char *padrao) {
  int n = strlen(texto);
  int m = strlen(padrao);
  long long comparacoes = 0; // contador

  for (int i = 0; i <= n - m; i++) {
    int j;
    for (j = 0; j < m; j++) {
      comparacoes++; // conta cada comparação de caractere
      if (texto[i + j] != padrao[j]) {
        break;
      }
    }
    if (j == m) {
      printf("Comparacoes feitas: %lld\n", comparacoes);
      return i;
    }
  }

  printf("Comparacoes feitas: %lld\n", comparacoes);
  return -1;
}

int main() {
  // Melhor caso: primeiro char do padrão nunca bate
  printf("Melhor caso: ");
  naive_string_match("BBBBBBBBB", "A");
  // Esperado: n - m + 1 = 9 comparacoes

  // Pior caso: padrão quase bate em toda posição
  printf("Pior caso: ");
  naive_string_match("AAAAAAAAAB", "AAAB");
  // Esperado: (n - m + 1) * m = 7 * 4 = 28 comparacoes

  // Caso medio: padrão encontrado no meio
  printf("Caso medio: ");
  naive_string_match("ABCABDABC", "ABD");
  // Esperado: bem menos que o pior caso

  return 0;
}