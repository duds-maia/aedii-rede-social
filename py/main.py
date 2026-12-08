"""Interface de terminal para consultar os dados da rede social.

Valida argumentos e apresenta os resultados das consultas. As estruturas e
os algoritmos ficam nos módulos importados para facilitar seu reaproveitamento.
"""

import sys
from datetime import date

import aedlib
from avl import ArvoreAVL
from busca_social import buscar_usuario
from comunidades import encontrar_comunidades
from ranking import gerar_ranking
from sugestoes import sugerir_usuarios
from top import top_curtidos, top_seguidos


def exibir_sugestoes(arroba, limite):
    """Lê os CSVs da rede, exibe as sugestões e devolve o código de saída."""
    usuarios = aedlib.social_ler_csv("usuarios.csv")
    seguidores = aedlib.social_ler_csv("seguidores.csv")
    sugestoes = sugerir_usuarios(usuarios, seguidores, arroba, limite)
    if sugestoes is None:
        print(f"Usuário {arroba} não encontrado.", file=sys.stderr)
        return 1
    if not sugestoes:
        print(f"Nenhuma sugestão para {arroba}.")
        return 0

    print(f"Sugestões para {arroba}")
    for arroba_sugerida, conexoes in sugestoes:
        print(f"{arroba_sugerida} | Conexões em comum: {conexoes}")
    return 0


def exibir_comunidades():
    """Lê a rede e exibe as quantidades de comunidades, tamanhos e isolados."""
    usuarios = aedlib.social_ler_csv("usuarios.csv")
    seguidores = aedlib.social_ler_csv("seguidores.csv")
    tamanhos, isolados = encontrar_comunidades(usuarios, seguidores)
    print(f"Comunidades encontradas: {len(tamanhos)}")
    print(f"Tamanhos: {', '.join(str(tamanho) for tamanho in tamanhos)}")
    print(f"Usuários isolados: {isolados}")
    return 0


def exibir_posts_entre(inicio, fim):
    """Valida as datas e exibe os posts do intervalo ou uma mensagem de erro."""
    try:
        datas_validas = date.fromisoformat(inicio).isoformat() == inicio and (
            date.fromisoformat(fim).isoformat() == fim
        )
    except ValueError:
        datas_validas = False

    if not datas_validas:
        print("Informe datas válidas no formato AAAA-MM-DD.", file=sys.stderr)
        return 1
    if inicio > fim:
        print("A data inicial deve ser anterior ou igual à data final.", file=sys.stderr)
        return 1

    arvore = ArvoreAVL()
    for post in aedlib.social_ler_csv("posts.csv"):
        arvore.inserir(post[2], post)

    posts = arvore.buscar_intervalo(inicio, fim)
    for id_post, autor, data, curtidas, texto in posts:
        print(f"{data} | Post {id_post} | Autor {autor} | Curtidas: {curtidas} | {texto}")
    print(f"Posts encontrados: {len(posts)}")
    return 0


def exibir_top_seguidos(limite):
    """Carrega usuários e conexões e mostra até limite usuários por seguidores."""
    usuarios = aedlib.social_ler_csv("usuarios.csv")
    seguidores = aedlib.social_ler_csv("seguidores.csv")
    resultados = top_seguidos(usuarios, seguidores, limite)
    for posicao, usuario in enumerate(resultados, 1):
        print(f"{posicao}. {usuario.arroba} | Seguidores: {usuario.total_seguidores}")
    print(f"Usuários exibidos: {len(resultados)}")
    return 0


def exibir_top_curtidos(limite):
    """Carrega usuários e posts e mostra até limite posts por curtidas."""
    usuarios = aedlib.social_ler_csv("usuarios.csv")
    posts = aedlib.social_ler_csv("posts.csv")
    resultados = top_curtidos(usuarios, posts, limite)
    for posicao, post in enumerate(resultados, 1):
        print(
            f"{posicao}. Post {post.id} | Autor: {post.autor} | Data: {post.data} | "
            f"Curtidas: {post.curtidas} | {post.texto}"
        )
    print(f"Posts exibidos: {len(resultados)}")
    return 0


def exibir_ranking():
    """Classifica todos os usuários e mostra os 20 primeiros no terminal."""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    ranking = gerar_ranking(usuarios, seguidores, posts)
    for posicao, (arroba, engajamento) in enumerate(ranking[:20], 1):
        print(f"{posicao}. {arroba} | Engajamento: {engajamento}")
    print(f"Usuários classificados: {len(ranking)}")
    return 0


def ler_limite(texto):
    """Converte o argumento k em um inteiro não negativo ou informa o erro."""
    try:
        limite = int(texto)
    except ValueError:
        limite = -1
    if limite < 0:
        print("Informe um número inteiro não negativo para k.", file=sys.stderr)
        return None
    return limite


def main(argumentos):
    """Executa o comando recebido e devolve o código de saída."""
    if not argumentos:
        usuarios, seguidores, posts = aedlib.social_carregar_dados()
        print(f"Usuários carregados:  {len(usuarios)}")
        print(f"Conexões carregadas:  {len(seguidores)}")
        print(f"Posts carregados:     {len(posts)}")
        return 0

    comando = argumentos[0].lower().replace("_", "-")
    if comando == "comunidades" and len(argumentos) == 1:
        return exibir_comunidades()
    if comando == "posts-entre" and len(argumentos) == 3:
        return exibir_posts_entre(argumentos[1], argumentos[2])
    if comando == "ranking" and len(argumentos) == 1:
        return exibir_ranking()
    if comando in ["top-seguidos", "top-curtidos"] and len(argumentos) == 2:
        limite = ler_limite(argumentos[1])
        if limite is None:
            return 1
        if comando == "top-seguidos":
            return exibir_top_seguidos(limite)
        return exibir_top_curtidos(limite)

    total_esperado = 2 if comando == "buscar" else 3
    if comando not in ["buscar", "sugerir"] or len(argumentos) != total_esperado:
        print('Uso: python py/main.py buscar "@usuario"', file=sys.stderr)
        print('     python py/main.py sugerir "@usuario" k', file=sys.stderr)
        print("     python py/main.py comunidades", file=sys.stderr)
        print("     python py/main.py posts-entre AAAA-MM-DD AAAA-MM-DD", file=sys.stderr)
        print("     python py/main.py top-seguidos k", file=sys.stderr)
        print("     python py/main.py top-curtidos k", file=sys.stderr)
        print("     python py/main.py ranking", file=sys.stderr)
        return 1

    arroba = argumentos[1]
    if len(arroba) < 2 or not arroba.startswith("@"):
        print("Informe o usuário no formato @usuario.", file=sys.stderr)
        return 1
    if comando == "buscar":
        return buscar_usuario(arroba)

    limite = ler_limite(argumentos[2])
    if limite is None:
        return 1
    return exibir_sugestoes(arroba, limite)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
