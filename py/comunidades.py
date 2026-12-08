"""Componentes conexos por busca em largura (BFS) e ordenação por contagem.

A BFS reúne todos os usuários alcançáveis no grafo tratado como não dirigido.
Os tamanhos são inteiros limitados pelo total de usuários, então uma lista de
frequências permite exibi-los em ordem decrescente em tempo linear.
"""

from grafo import montar_grafo


def _contar_usuarios_do_componente(grafo, origem, visitados):
    """Conta os vértices alcançáveis a partir da origem por busca em largura (BFS)."""
    fila = [origem]
    visitados[origem] = True
    proximo = 0
    while proximo < len(fila):
        usuario = fila[proximo]
        proximo += 1
        for vizinho in grafo.seguidos_de(usuario):
            if not visitados[vizinho]:
                # Marcar na entrada da fila impede repetir vértices em ciclos.
                visitados[vizinho] = True
                fila.append(vizinho)

    return len(fila)


def encontrar_comunidades(usuarios, seguidores):
    """Recebe as linhas dos CSVs e devolve os tamanhos decrescentes e o total de isolados.

    A BFS examina cada usuário e cada ligação. A ordenação por contagem usa
    os tamanhos como índices, pois eles variam de 1 ao total de usuários.
    """
    grafo = montar_grafo(usuarios, seguidores, ignorar_direcao=True)
    total_usuarios = len(usuarios)
    visitados = [False] * total_usuarios
    frequencias = [0] * (total_usuarios + 1)
    isolados = 0

    for origem in range(total_usuarios):
        if visitados[origem]:
            continue
        if not grafo.seguidos_de(origem):
            isolados += 1
        tamanho = _contar_usuarios_do_componente(grafo, origem, visitados)
        frequencias[tamanho] += 1

    tamanhos = []
    for tamanho in range(total_usuarios, 0, -1):
        for _ in range(frequencias[tamanho]):
            tamanhos.append(tamanho)
    return tamanhos, isolados
