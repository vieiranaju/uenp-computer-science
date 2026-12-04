#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>


void swap(int *a, int *b) {
  int temp = *a;
  *a = *b;
  *b = temp;
}

bool is_sorted(int arr[], int n) {
  for (int i = 0; i < n - 1; i++) {
    if (arr[i] > arr[i + 1]) {
      return false;
    }
  }
  return true;
}

void drunkards_bogo_sort(int arr[], int n) {
  long long trocas = 0;
  long long verificacoes = 0; // conta cada chamada de is_sorted

  while (!is_sorted(arr, n)) {
    verificacoes++; // conta cada verificação feita
    int i = rand() % n;
    int j = rand() % n;
    swap(&arr[i], &arr[j]);
    trocas++;
  }
  verificacoes++; // conta a última verificação que retornou true

  printf("Trocas aleatorias feitas: %lld\n", trocas);
  printf("Verificacoes is_sorted feitas: %lld\n", verificacoes);
}

void print_array(int arr[], int n) {
  for (int i = 0; i < n; i++) {
    printf("%d ", arr[i]);
  }
  printf("\n");
}

int main() {
  srand(time(NULL));

  // Melhor caso: array já ordenado, não entra no while
  printf("=== Melhor caso (ja ordenado) ===\n");
  int arr1[] = {1, 2, 3, 4, 5};
  int n1 = sizeof(arr1) / sizeof(arr1[0]);
  drunkards_bogo_sort(arr1, n1);
  // Esperado: 0 trocas, 1 verificacao

  // Caso comum: array desordenado
  printf("\n=== Caso comum (desordenado) ===\n");
  int arr2[] = {5, 2, 4, 1, 3};
  int n2 = sizeof(arr2) / sizeof(arr2[0]);
  drunkards_bogo_sort(arr2, n2);
  // Esperado: resultado aleatorio, pode variar muito

  return 0;
}
