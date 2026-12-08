"""Representação do grafo de usuários por listas de adjacência.

As listas ocupam espaço proporcional ao número de usuários e conexões e
permitem percorrer diretamente os vizinhos do vértice consultado.
"""

from tabela_hash import TabelaHash


class GrafoDirecionado:
    """Grafo de usuários com uma lista de adjacência de saída por vértice."""

    def __init__(self, total_usuarios):
        """Cria uma lista vazia de seguidos para cada posição de usuário."""
        self._seguidos = [[] for _ in range(total_usuarios)]

    def adicionar_conexao(self, seguidor, seguido):
        """Registra uma conexão dirigida entre as posições dos dois usuários."""
        self._seguidos[seguidor].append(seguido)

    def seguidos_de(self, usuario):
        """Devolve a lista de seguidos da posição informada para consulta."""
        return self._seguidos[usuario]


def montar_grafo(usuarios, seguidores, ignorar_direcao=False):
    """Monta as adjacências dos CSVs, usando duas direções se solicitado.

    Uma tabela hash auxiliar converte IDs nas posições dos usuários. Com chaves
    curtas e boa dispersão, o custo esperado é O(usuários + conexões).
    """
    grafo = GrafoDirecionado(len(usuarios))
    por_id = TabelaHash(2 * len(usuarios) + 1)
    for posicao, (id_usuario, _, _, _) in enumerate(usuarios):
        por_id.inserir(int(id_usuario), posicao)

    for id_seguidor, id_seguido in seguidores:
        seguidor = por_id.buscar(int(id_seguidor))
        seguido = por_id.buscar(int(id_seguido))
        grafo.adicionar_conexao(seguidor, seguido)
        if ignorar_direcao:
            grafo.adicionar_conexao(seguido, seguidor)

    return grafo
