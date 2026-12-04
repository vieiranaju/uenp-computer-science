#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

#define MAX_V 10
#define INF 99999
#define NIL -1

/* -----------------------------------------------------------
 * Representacao: Lista de Adjacencias  O(V + E) espaco
 *                Matriz de Adjacencias O(V^2)   espaco
 * ----------------------------------------------------------- */

typedef struct No {
  int v;
  struct No *prox;
} No;
typedef struct {
  No *cab[MAX_V];
  int V;
} Grafo;

Grafo *criarGrafo(int V) {
  Grafo *G = malloc(sizeof(Grafo));
  G->V = V;
  for (int i = 0; i < V; i++)
    G->cab[i] = NULL;
  return G;
}

// Aresta nao-dirigida
void addAresta(Grafo *G, int u, int v) {
  No *n = malloc(sizeof(No));
  n->v = v;
  n->prox = G->cab[u];
  G->cab[u] = n;
  n = malloc(sizeof(No));
  n->v = u;
  n->prox = G->cab[v];
  G->cab[v] = n;
}

// Aresta dirigida
void addArestaDir(Grafo *G, int u, int v) {
  No *n = malloc(sizeof(No));
  n->v = v;
  n->prox = G->cab[u];
  G->cab[u] = n;
}

/* -----------------------------------------------------------
 * BFS - Busca em Largura  (CLRS Cap. 22.2)
 * Tempo: O(V + E)   Espaco: O(V)
 * ----------------------------------------------------------- */
bool visitado[MAX_V];
int dist[MAX_V], pai[MAX_V];

void BFS(Grafo *G, int s) {
  for (int u = 0; u < G->V; u++) {
    visitado[u] = false;
    dist[u] = INF;
    pai[u] = NIL;
  }
  visitado[s] = true;
  dist[s] = 0;

  int fila[MAX_V], ini = 0, fim = 0;
  fila[fim++] = s;

  while (ini < fim) {
    int u = fila[ini++];
    for (No *adj = G->cab[u]; adj; adj = adj->prox) {
      int v = adj->v;
      if (!visitado[v]) {
        visitado[v] = true;
        dist[v] = dist[u] + 1;
        pai[v] = u;
        fila[fim++] = v;
      }
    }
  }
}

/* -----------------------------------------------------------
 * DFS - Busca em Profundidade  (CLRS Cap. 22.3)
 * Tempo: O(V + E)   Espaco: O(V)
 * ----------------------------------------------------------- */
#define BRANCO 0
#define CINZENTO 1
#define PRETO 2

int cor[MAX_V], desc[MAX_V], term[MAX_V], predDFS[MAX_V];
int tempo;

void DFS_visita(Grafo *G, int u) {
  cor[u] = CINZENTO;
  desc[u] = ++tempo;
  for (No *adj = G->cab[u]; adj; adj = adj->prox) {
    int v = adj->v;
    if (cor[v] == BRANCO) {
      predDFS[v] = u;
      DFS_visita(G, v);
    }
  }
  cor[u] = PRETO;
  term[u] = ++tempo;
}

void DFS(Grafo *G) {
  for (int u = 0; u < G->V; u++) {
    cor[u] = BRANCO;
    predDFS[u] = NIL;
  }
  tempo = 0;
  for (int u = 0; u < G->V; u++)
    if (cor[u] == BRANCO)
      DFS_visita(G, u);
}

/* -----------------------------------------------------------
 * COMPONENTES CONEXOS - via BFS
 * Tempo: O(V + E)   Espaco: O(V)
 * ----------------------------------------------------------- */
void componentesConexos(Grafo *G) {
  bool vis[MAX_V];
  for (int u = 0; u < G->V; u++)
    vis[u] = false;
  int fila[MAX_V], comp = 0;

  for (int s = 0; s < G->V; s++) {
    if (vis[s])
      continue;
    printf("Componente %d:", ++comp);
    int ini = 0, fim = 0;
    vis[s] = true;
    fila[fim++] = s;
    while (ini < fim) {
      int u = fila[ini++];
      printf(" %d", u);
      for (No *adj = G->cab[u]; adj; adj = adj->prox) {
        int v = adj->v;
        if (!vis[v]) {
          vis[v] = true;
          fila[fim++] = v;
        }
      }
    }
    printf("\n");
  }
}

/* -----------------------------------------------------------
 * DETECCAO DE CICLOS - grafo nao-dirigido, via DFS
 * Tempo: O(V + E)   Espaco: O(V)
 * Aresta de retorno para vizinho visitado != pai -> ciclo.
 * ----------------------------------------------------------- */
bool tem_ciclo;

void DFS_ciclo(Grafo *G, int u, int p) {
  cor[u] = CINZENTO;
  for (No *adj = G->cab[u]; adj; adj = adj->prox) {
    int v = adj->v;
    if (cor[v] == BRANCO)
      DFS_ciclo(G, v, u);
    else if (cor[v] == CINZENTO && v != p)
      tem_ciclo = true;
  }
  cor[u] = PRETO;
}

void detectarCiclo(Grafo *G) {
  for (int u = 0; u < G->V; u++)
    cor[u] = BRANCO;
  tem_ciclo = false;
  for (int u = 0; u < G->V; u++)
    if (cor[u] == BRANCO)
      DFS_ciclo(G, u, NIL);
  printf("Ciclo: %s\n", tem_ciclo ? "SIM" : "NAO");
}

/* -----------------------------------------------------------
 * PONTOS DE ARTICULACAO - Componentes Biconexos  (CLRS Cap. 22.5)
 * Tempo: O(V + E)   Espaco: O(V)
 * low[u] = menor desc alcancavel via arestas de retorno.
 * ----------------------------------------------------------- */
int low[MAX_V];
bool articulacao[MAX_V];

void DFS_biconexo(Grafo *G, int u, int pred) {
  cor[u] = CINZENTO;
  desc[u] = low[u] = ++tempo;
  int filhos = 0;
  for (No *adj = G->cab[u]; adj; adj = adj->prox) {
    int v = adj->v;
    if (cor[v] == BRANCO) {
      filhos++;
      DFS_biconexo(G, v, u);
      if (low[v] < low[u])
        low[u] = low[v];
      if (pred == NIL && filhos > 1)
        articulacao[u] = true;
      if (pred != NIL && low[v] >= desc[u])
        articulacao[u] = true;
    } else if (v != pred) {
      if (desc[v] < low[u])
        low[u] = desc[v];
    }
  }
  cor[u] = PRETO;
}

void encontrarArticulacoes(Grafo *G) {
  for (int u = 0; u < G->V; u++) {
    cor[u] = BRANCO;
    articulacao[u] = false;
  }
  tempo = 0;
  for (int u = 0; u < G->V; u++)
    if (cor[u] == BRANCO)
      DFS_biconexo(G, u, NIL);
  for (int u = 0; u < G->V; u++)
    if (articulacao[u])
      printf("Articulacao: %d\n", u);
}

/* -----------------------------------------------------------
 * ORDENACAO TOPOLOGICA - via DFS  (CLRS Cap. 22.4)
 * So aplicavel a DAGs.
 * Tempo: O(V + E)   Espaco: O(V)
 * ----------------------------------------------------------- */
typedef struct Item {
  int v;
  struct Item *prox;
} Item;
Item *ordem = NULL;

void DFS_topo(Grafo *G, int u) {
  cor[u] = CINZENTO;
  for (No *adj = G->cab[u]; adj; adj = adj->prox)
    if (cor[adj->v] == BRANCO)
      DFS_topo(G, adj->v);
  cor[u] = PRETO;
  Item *novo = malloc(sizeof(Item));
  novo->v = u;
  novo->prox = ordem;
  ordem = novo;
}

void ordenacaoTopologica(Grafo *G) {
  ordem = NULL;
  for (int u = 0; u < G->V; u++)
    cor[u] = BRANCO;
  for (int u = 0; u < G->V; u++)
    if (cor[u] == BRANCO)
      DFS_topo(G, u);
  printf("Topologica:");
  for (Item *p = ordem; p; p = p->prox)
    printf(" %d", p->v);
  printf("\n");
}

/* -----------------------------------------------------------
 * MAIN
 * ----------------------------------------------------------- */
int main(void) {
  // Grafo: 0--1--3, 0--2, 1--4
  Grafo *G = criarGrafo(5);
  addAresta(G, 0, 1);
  addAresta(G, 0, 2);
  addAresta(G, 1, 3);
  addAresta(G, 1, 4);
  //addAresta(G, 3, 4);

  printf("=== BFS (fonte=0) ===\n");
  BFS(G, 0);
  for (int u = 0; u < G->V; u++)
    printf("  v%d  dist=%d  pai=%d\n", u, dist[u], pai[u]);

  printf("=== DFS ===\n");
  DFS(G);
  for (int u = 0; u < G->V; u++)
    printf("  v%d  desc=%d  term=%d\n", u, desc[u], term[u]);

  printf("=== Componentes Conexos ===\n");
  componentesConexos(G);

  printf("=== Deteccao de Ciclo ===\n");
  detectarCiclo(G);

  printf("=== Pontos de Articulacao ===\n");
  encontrarArticulacoes(G);

  // DAG: 0->1->3, 0->2->3
  Grafo *DAG = criarGrafo(4);
  addArestaDir(DAG, 0, 1);
  addArestaDir(DAG, 0, 2);
  addArestaDir(DAG, 1, 3);
  addArestaDir(DAG, 2, 3);
  addArestaDir(DAG, 4, 3);

  printf("=== Ordenacao Topologica ===\n");
  ordenacaoTopologica(DAG);

  return 0;
}
