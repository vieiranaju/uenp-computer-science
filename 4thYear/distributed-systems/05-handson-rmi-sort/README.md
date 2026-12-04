# RMI-Sort — Ordenação Remota de Vetores via Java RMI

Projeto de Sistemas Distribuídos que demonstra **execução de método remoto (RMI)** entre duas máquinas na mesma LAN.

## 📋 Conceito

```
[PC Cliente]  ──── LAN ────  [PC Servidor]
     │                             │
     │  envia int[] desordenado    │
     │ ──────────────────────────► │
     │                             │  executa Bubble Sort
     │                             │  ou Quick Sort localmente
     │  recebe int[] ordenado      │
     │ ◄────────────────────────── │
```

A ordenação acontece **no servidor**. O cliente só envia e recebe o vetor — é como chamar uma função local, mas ela roda em outro PC.

## 🗂️ Estrutura do Projeto

```
RMI-Sort/
├── src/
│   ├── SortService.java      ← Interface remota (contrato)
│   ├── SortServiceImpl.java  ← Implementação (roda no servidor)
│   ├── Server.java           ← Inicia o servidor RMI
│   ├── Client.java           ← Cliente interativo
│   └── compile.bat           ← Script de compilação
├── bin/                      ← .class gerados após compilação
├── start-server.bat          ← Atalho para iniciar servidor
└── start-client.bat          ← Atalho para iniciar cliente
```

## ⚙️ Como Usar

### 1. Compilar (em qualquer máquina)

```bash
cd src
javac -d ../bin SortService.java SortServiceImpl.java Server.java Client.java
```
Ou execute: `src\compile.bat`

### 2. Máquina SERVIDORA

```bash
cd bin
java Server
```
Ou execute: `start-server.bat`

O servidor exibirá seu IP local. **Anote esse IP** para usar no cliente.

### 3. Máquina CLIENTE

```bash
cd bin
java Client 192.168.x.x     # substitua pelo IP do servidor
```
Ou execute: `start-client.bat 192.168.x.x`

### 4. Usando o menu do cliente

```
══════════════════════════════════════
          MENU - SORT REMOTO          
══════════════════════════════════════
  1. Digitar vetor manualmente
  2. Gerar vetor aleatório
  3. Benchmark (vetores grandes)
  0. Sair
```

---

## 🔧 Conceitos de Sistemas Distribuídos Aplicados

| Conceito | Como aparece neste projeto |
|---|---|
| **RPC / RMI** | `ordenarBubbleSort()` / `ordenarQuickSort()` executam remotamente |
| **Interface Remota** | `SortService extends Remote` define o contrato |
| **Serialização** | `int[]` é serializado automaticamente pelo RMI na rede |
| **Registry** | Servidor registra o objeto; cliente faz `lookup` pelo nome |
| **Transparência de localização** | Cliente chama o método como se fosse local |

---

## 🔥 Firewall (Windows)

Se o cliente não conseguir conectar, libere a porta 1099 no servidor:

```
Painel de Controle → Firewall → Regras de Entrada → Nova Regra → Porta 1099 TCP
```

Ou via PowerShell (admin):
```powershell
New-NetFirewallRule -DisplayName "RMI-Sort" -Direction Inbound -Protocol TCP -LocalPort 1099 -Action Allow
```

---

## 📊 Algoritmos Implementados

- **Bubble Sort** — O(n²), ótimo para fins didáticos
- **Quick Sort** — O(n log n) médio, muito mais eficiente em vetores grandes

Use a opção **Benchmark** para comparar o desempenho entre os dois no servidor remoto.
