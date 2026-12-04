#########################################################
## Protocolo.py

#########################################################
"""Formato de hash compartilhado pelo servidor e pelos mineradores."""
import hashlib
import json


def hash_bloco(trabalho, minerador, nonce):
    dados = {"trabalho": trabalho, "minerador": minerador, "nonce": nonce}
    serializado = json.dumps(dados, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(hashlib.sha256(serializado).digest()).hexdigest()


def prova_valida(trabalho, minerador, nonce):
    return hash_bloco(trabalho, minerador, nonce).startswith("0" * trabalho["dificuldade"])

def preparar_hash(trabalho, minerador):
    """Prepara a parte fixa do JSON sem alterar o protocolo de hash."""
    opcoes = dict(sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    prefixo = ('{"minerador":' + json.dumps(minerador, **opcoes) + ',"nonce":').encode()
    sufixo = (',"trabalho":' + json.dumps(trabalho, **opcoes) + '}').encode()
    base = hashlib.sha256(prefixo)
    sha256 = hashlib.sha256

    def calcular(nonce):
        parcial = base.copy()
        parcial.update(str(nonce).encode())
        parcial.update(sufixo)
        return sha256(parcial.digest()).hexdigest()

    return calcular
