#include <stdbool.h>
#include <stdio.h>

bool tem_duplicata(int arr[], int n) {
  long long comparacoes = 0; // contador

  for (int i = 0; i < n; i++) {
    for (int j = i + 1; j < n; j++) {
      comparacoes++; // conta cada comparação feita
      if (arr[i] == arr[j]) {
        printf("Comparacoes feitas: %lld\n", comparacoes);
        return true;
      }
    }
  }

  printf("Comparacoes feitas: %lld\n", comparacoes);
  return false;
}

int main() {
  // Pior caso: sem duplicatas, varre tudo
  int arr1[] = {1, 2, 3, 4, 5};
  int n1 = sizeof(arr1) / sizeof(arr1[0]);
  printf("Pior caso (sem duplicata): ");
  tem_duplicata(arr1, n1);
  // Esperado: n(n-1)/2 = 10 comparacoes

  // Melhor caso: duplicata nos dois primeiros
  int arr2[] = {1, 1, 3, 4, 5};
  int n2 = sizeof(arr2) / sizeof(arr2[0]);
  printf("Melhor caso (duplicata no inicio): ");
  tem_duplicata(arr2, n2);
  // Esperado: 1 comparacao

  // Caso medio: duplicata no meio
  int arr3[] = {1, 2, 3, 1, 5};
  int n3 = sizeof(arr3) / sizeof(arr3[0]);
  printf("Caso medio (duplicata no meio): ");
  tem_duplicata(arr3, n3);
  // Esperado: ~n(n-1)/4 comparacoes

  return 0;
}
