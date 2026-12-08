"""Sugestões por percurso de dois passos em um grafo e heap de máximo.

Os dois passos alcançam as pessoas seguidas por quem o usuário já segue.
A heap extrai até k candidatos, começando por quem tem mais conexões em comum.
"""

from grafo import montar_grafo
from heap import HeapMaxima
from tabela_hash import TabelaHash


def _montar_grafo_e_indices(usuarios, seguidores):
    """Monta o grafo e os índices entre posições e arrobas a partir dos CSVs."""
    grafo = montar_grafo(usuarios, seguidores)
    por_arroba = TabelaHash(2 * len(usuarios) + 1)
    arrobas = []

    for posicao, (_, arroba, _, _) in enumerate(usuarios):
        por_arroba.inserir(arroba, posicao)
        arrobas.append(arroba)

    return grafo, por_arroba, arrobas


def _sugestao_vem_antes(sugestao, outra):
    """Compara duas sugestões por conexões em comum e desempata pela arroba."""
    arroba, conexoes = sugestao
    outra_arroba, outras_conexoes = outra
    if conexoes != outras_conexoes:
        return conexoes > outras_conexoes
    return arroba < outra_arroba


def _selecionar_sugestoes(grafo, arrobas, origem, limite):
    """Percorre dois passos no grafo dirigido e extrai até limite sugestões da heap."""
    if limite == 0:
        return []

    excluidos = [False] * len(arrobas)
    excluidos[origem] = True
    intermediarios = []
    for seguido in grafo.seguidos_de(origem):
        if not excluidos[seguido]:
            excluidos[seguido] = True
            intermediarios.append(seguido)

    contagem = [0] * len(arrobas)
    ultimo_intermediario = [-1] * len(arrobas)
    candidatos = []
    for intermediario in intermediarios:
        for candidato in grafo.seguidos_de(intermediario):
            # Uma conexão repetida no CSV rende um único voto por intermediário.
            if excluidos[candidato] or ultimo_intermediario[candidato] == intermediario:
                continue
            ultimo_intermediario[candidato] = intermediario
            if contagem[candidato] == 0:
                candidatos.append(candidato)
            contagem[candidato] += 1

    itens = [[arrobas[candidato], contagem[candidato]] for candidato in candidatos]
    heap = HeapMaxima(itens, _sugestao_vem_antes)
    return [heap.extrair_maximo() for _ in range(min(limite, len(candidatos)))]


def sugerir_usuarios(usuarios, seguidores, arroba, limite):
    """Devolve pares de arroba e pontuação, ou None quando a origem não existe.

    Recebe as linhas dos CSVs de usuários e seguidores e um limite não negativo.
    Com chaves curtas e boa dispersão, montar a rede custa O(U + C) em média
    para U usuários e C conexões. A seleção percorre as adjacências até dois
    passos e usa uma heap de máximo para ordenar apenas as sugestões extraídas.
    """
    grafo, por_arroba, arrobas = _montar_grafo_e_indices(usuarios, seguidores)
    origem = por_arroba.buscar(arroba)
    if origem is None:
        return None
    return _selecionar_sugestoes(grafo, arrobas, origem, limite)
