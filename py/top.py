"""Seleção de usuários por seguidores e posts por curtidas com heap de máximo.

A raiz fornece o próximo resultado em cada extração. Os dois comandos usam
a mesma heap e extraem somente a quantidade pedida ou a disponível.
"""

from heap import HeapMaxima
from usuarios import calcular_totais_por_usuario, criar_registros_de_usuarios


class Post:
    """Registro de um post com o nome de usuário do autor e as curtidas."""

    def __init__(self, id_post, autor, data, curtidas, texto):
        """Guarda o conteúdo e converte o ID e as curtidas em números."""
        self.id = int(id_post)
        self.autor = autor
        self.data = data
        self.curtidas = int(curtidas)
        self.texto = texto


def _priorizar_por_seguidores(usuario, outro):
    """Dá prioridade a mais seguidores e desempata pela arroba."""
    if usuario.total_seguidores != outro.total_seguidores:
        return usuario.total_seguidores > outro.total_seguidores
    return usuario.arroba < outro.arroba


def _priorizar_por_curtidas(post, outro):
    """Dá prioridade a mais curtidas e desempata pelo menor ID numérico."""
    if post.curtidas != outro.curtidas:
        return post.curtidas > outro.curtidas
    return post.id < outro.id


def _selecionar_com_heap(itens, limite, tem_prioridade):
    """Devolve até limite itens, na ordem de prioridade da heap de máximo."""
    if limite == 0:
        return []

    heap = HeapMaxima(itens, tem_prioridade)
    return [heap.extrair_maximo() for _ in range(min(limite, len(itens)))]


def top_seguidos(usuarios, seguidores, limite):
    """Devolve até limite registros de usuários, pelos maiores totais de seguidores."""
    registros = calcular_totais_por_usuario(usuarios, seguidores, [])
    return _selecionar_com_heap(registros, limite, _priorizar_por_seguidores)


def top_curtidos(usuarios, posts, limite):
    """Devolve até limite posts por curtidas, com a arroba de cada autor."""
    _, por_id = criar_registros_de_usuarios(usuarios)
    registros = []
    for id_post, id_autor, data, curtidas, texto in posts:
        autor = por_id.buscar(int(id_autor))
        registros.append(Post(id_post, autor.arroba, data, curtidas, texto))
    return _selecionar_com_heap(registros, limite, _priorizar_por_curtidas)
