"""Cadastro e acúmulo de totais por usuário com índices em tabelas hash.

O índice por ID localiza o usuário ao percorrer cada linha dos CSVs de
seguidores e posts. O índice por arroba atende às consultas de cadastro.
"""

from tabela_hash import TabelaHash


class Usuario:
    """Cadastro e totais de conexões, posts e curtidas recebidas por um usuário."""

    def __init__(self, arroba, nome, data_cadastro):
        """Preenche o cadastro e começa com as contagens zeradas."""
        self.arroba = arroba
        self.nome = nome
        self.data_cadastro = data_cadastro
        self.total_seguidos = 0
        self.total_seguidores = 0
        self.total_posts = 0
        self.total_curtidas = 0


def criar_registros_de_usuarios(usuarios):
    """Cria os registros em ordem de entrada e devolve a lista e o índice por ID."""
    registros = []
    por_id = TabelaHash(2 * len(usuarios) + 1)
    for id_usuario, arroba, nome, data_cadastro in usuarios:
        usuario = Usuario(arroba, nome, data_cadastro)
        registros.append(usuario)
        por_id.inserir(int(id_usuario), usuario)
    return registros, por_id


def calcular_totais_por_usuario(usuarios, seguidores, posts):
    """Devolve os registros com as contagens acumuladas a partir dos CSVs.

    Usa o índice por ID para localizar os usuários a cada conexão ou post.
    O custo esperado é O(U + C + P) com chaves curtas e boa dispersão.
    """
    registros, por_id = criar_registros_de_usuarios(usuarios)

    for id_seguidor, id_seguido in seguidores:
        seguidor = por_id.buscar(int(id_seguidor))
        seguido = por_id.buscar(int(id_seguido))
        seguidor.total_seguidos += 1
        seguido.total_seguidores += 1

    for _, id_autor, _, curtidas, _ in posts:
        autor = por_id.buscar(int(id_autor))
        autor.total_posts += 1
        autor.total_curtidas += int(curtidas)

    return registros


def indexar_usuarios_por_arroba(usuarios, seguidores, posts):
    """Devolve a tabela hash dos registros completos, indexados pela arroba."""
    registros = calcular_totais_por_usuario(usuarios, seguidores, posts)
    por_arroba = TabelaHash(2 * len(registros) + 1)
    for usuario in registros:
        por_arroba.inserir(usuario.arroba, usuario)
    return por_arroba
