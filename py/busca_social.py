"""Busca de usuário por arroba em uma tabela hash com encadeamento separado.

A tabela hash dá acesso direto à posição calculada para a chave. A consulta
examina somente as entradas daquela posição e exibe as contagens já calculadas.
"""

import sys

import aedlib
from usuarios import indexar_usuarios_por_arroba


def buscar_usuario(arroba):
    """Exibe os dados do @usuario e devolve 0 se encontrado ou 1 se ausente."""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    indice = indexar_usuarios_por_arroba(usuarios, seguidores, posts)
    usuario = indice.buscar(arroba)
    if usuario is None:
        print(f"Usuário {arroba} não encontrado.", file=sys.stderr)
        return 1

    print(f"Usuário: {usuario.arroba}")
    print(f"Nome: {usuario.nome}")
    print(f"Data de cadastro: {usuario.data_cadastro}")
    print(f"Segue: {usuario.total_seguidos}")
    print(f"Seguidores: {usuario.total_seguidores}")
    print(f"Posts publicados: {usuario.total_posts}")
    return 0
