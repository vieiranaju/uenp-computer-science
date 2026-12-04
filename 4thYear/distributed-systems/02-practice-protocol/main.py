"""Cliente minerador: distribui a busca de nonces entre processos."""

import argparse
import json
import multiprocessing
import os
import random
import signal
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from protocolo import preparar_hash
from multiprocessing.connection import wait


TAMANHO_LOTE = 20_000
encerrando = None


def iniciar_worker(evento):
    global encerrando
    encerrando = evento
    # O processo principal trata Ctrl+C e sinaliza os trabalhadores.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    if os.name == "nt":
        import ctypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong)
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x00004000)
    elif hasattr(os, "nice"):
        os.nice(5)


def minerar_lote(trabalho, nome, inicio, pausa):
    """Busca um intervalo exclusivo; somente o processo principal acessa a rede."""
    prefixo = "0" * trabalho["dificuldade"]
    calcular_hash = preparar_hash(trabalho, nome)
    for tentativa in range(TAMANHO_LOTE):
        if tentativa % 256 == 0 and encerrando is not None and encerrando.is_set():
            return tentativa, None, None
        nonce = (inicio + tentativa) % 2**64
        digest = calcular_hash(nonce)
        if digest.startswith(prefixo):
            return tentativa + 1, nonce, digest
        if pausa and (tentativa + 1) % 500 == 0:
            if encerrando is None:
                time.sleep(pausa)
            elif encerrando.wait(pausa):
                return tentativa + 1, None, None
    return TAMANHO_LOTE, None, None


def executar_worker(canal, evento):
    iniciar_worker(evento)
    try:
        while not evento.is_set():
            tarefa = canal.recv()
            if tarefa is None:
                break
            try:
                canal.send((True, minerar_lote(*tarefa)))
            except Exception as erro:
                canal.send((False, repr(erro)))
    except (EOFError, BrokenPipeError):
        pass
    finally:
        canal.close()


def requisicao(servidor, rota, dados=None):
    corpo = None if dados is None else json.dumps(dados).encode()
    req = Request(
        servidor + rota,
        data=corpo,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(req, timeout=5) as resposta:
            return resposta.status, json.load(resposta)
    except HTTPError as erro:
        return erro.code, json.load(erro)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--servidor", required=True, help="Ex.: http://172.16.3.30:8001"
    )
    parser.add_argument(
        "--nome", required=True, help="Nome único do aluno ou da máquina"
    )
    parser.add_argument(
        "--pausa", type=float, default=0,
        help="Descanso a cada 500 hashes por processo, em segundos (padrão: 0)",
    )
    parser.add_argument(
        "--processos", type=int, default=os.process_cpu_count() or 1,
        help="Quantidade de processos (padrão: processadores lógicos disponíveis)",
    )
    args = parser.parse_args()
    if not args.nome.strip() or len(args.nome) > 60 or not 0 <= args.pausa <= 60:
        parser.error("Use nome de 1 a 60 caracteres e pausa entre 0 e 60 segundos.")
    if args.processos < 1:
        parser.error("Use pelo menos 1 processo.")

    servidor = args.servidor.rstrip("/")
    trabalho = None
    rodada = None
    nonce = random.randrange(2**63)
    tentativas = 0
    ultima_consulta = ultimo_relatorio = ultima_presenca = 0
    inicio = time.monotonic()
    contexto = multiprocessing.get_context("spawn")
    evento_encerrar = contexto.Event()
    trabalhadores = []
    try:
        for _ in range(args.processos):
            principal, filho = contexto.Pipe()
            processo = contexto.Process(target=executar_worker, args=(filho, evento_encerrar))
            processo.start()
            filho.close()
            trabalhadores.append({"processo": processo, "canal": principal, "rodada": None})
        print(f"Minerador iniciado com {args.processos} processos. Ctrl+C para encerrar.")
        print("Conectando ao servidor...")
        while True:
            agora = time.monotonic()
            try:
                if agora - ultima_presenca >= 5:
                    requisicao(servidor, "/presenca", {"minerador": args.nome})
                    ultima_presenca = agora

                if agora - ultima_consulta >= 0.5:
                    codigo, estado = requisicao(servidor, "/estado")
                    if codigo != 200:
                        raise ValueError(f"Resposta do servidor: {estado}")
                    trabalho = estado["trabalho"]
                    ultima_consulta = agora
                    if trabalho and trabalho["id"] != rodada:
                        rodada = trabalho["id"]
                        tentativas = 0
                        inicio = agora
                        print(
                            f"Minerando bloco {trabalho['altura']} | "
                            f"dificuldade {trabalho['dificuldade']} | "
                            f"dados: {trabalho['dados']}"
                        )

                for worker in trabalhadores:
                    canal = worker["canal"]
                    if not worker["processo"].is_alive():
                        raise RuntimeError(f"Processo minerador encerrou: {worker['processo'].exitcode}")
                    if worker["rodada"] is None or not canal.poll():
                        continue
                    id_trabalho = worker["rodada"]
                    worker["rodada"] = None
                    sucesso, resultado_lote = canal.recv()
                    if not sucesso:
                        raise RuntimeError(f"Falha no minerador: {resultado_lote}")
                    quantidade, encontrado, digest = resultado_lote
                    if trabalho is None or id_trabalho != trabalho["id"]:
                        continue
                    tentativas += quantidade
                    if encontrado is not None:
                        codigo, resultado = requisicao(
                            servidor, "/solucao",
                            {"id": trabalho["id"], "minerador": args.nome,
                             "nonce": encontrado},
                        )
                        print(f"Prova encontrada: {digest}")
                        print("Bloco aceito!" if codigo == 201 else f"Recusado: {resultado}")
                        trabalho = None
                        ultima_consulta = 0

                if trabalho is not None:
                    for worker in trabalhadores:
                        if worker["rodada"] is None:
                            worker["canal"].send((trabalho, args.nome, nonce, args.pausa))
                            worker["rodada"] = trabalho["id"]
                            nonce = (nonce + TAMANHO_LOTE) % 2**64

                if agora - ultimo_relatorio >= 3 and trabalho is None:
                    print("Aguardando trabalho do servidor...")
                    ultimo_relatorio = agora
                if agora - ultimo_relatorio >= 3 and trabalho:
                    segundos = max(time.monotonic() - inicio, 0.001)
                    print(
                        f"{tentativas:,} tentativas concluídas | "
                        f"{tentativas / segundos:,.0f} hashes/s"
                    )
                    ultimo_relatorio = agora
                canais_ocupados = [
                    worker["canal"] for worker in trabalhadores
                    if worker["rodada"] is not None
                ]
                if canais_ocupados:
                    wait(canais_ocupados, timeout=0.05)
                else:
                    time.sleep(0.05 if trabalho else 0.2)
            except (URLError, OSError, ValueError) as erro:
                print(f"Conexão indisponível: {erro}. Nova tentativa em 2 segundos.")
                trabalho = None
                ultima_consulta = ultima_presenca = 0
                time.sleep(2)
    except KeyboardInterrupt:
        print("\nMinerador encerrado.")
    finally:
        evento_encerrar.set()
        for worker in trabalhadores:
            try:
                worker["canal"].send(None)
            except (OSError, EOFError):
                pass
        limite = time.monotonic() + 3
        for worker in trabalhadores:
            processo = worker["processo"]
            processo.join(timeout=max(0, limite - time.monotonic()))
            if processo.is_alive():
                processo.terminate()
                processo.join(timeout=1)
            worker["canal"].close()


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
