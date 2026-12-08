"""Ranking de engajamento com Merge Sort próprio.

O Merge Sort garante O(U log U) para U usuários em qualquer ordem de entrada.
A intercalação aplica a pontuação decrescente e o desempate pela arroba.
"""

from usuarios import calcular_totais_por_usuario


def _vem_antes_no_ranking(item, outro):
    """Compara pares de arroba e engajamento na ordem pedida para o ranking."""
    arroba, engajamento = item
    outra_arroba, outro_engajamento = outro
    if engajamento != outro_engajamento:
        return engajamento > outro_engajamento
    return arroba <= outra_arroba


def _intercalar_metades(ranking, auxiliar, inicio, meio, fim):
    """Combina as duas metades ordenadas de ranking[inicio:fim] em tempo linear."""
    esquerda = inicio
    direita = meio
    for posicao in range(inicio, fim):
        # Se a metade direita acabar, basta copiar o próximo item da esquerda.
        if direita == fim or (
            esquerda < meio and _vem_antes_no_ranking(ranking[esquerda], ranking[direita])
        ):
            auxiliar[posicao] = ranking[esquerda]
            esquerda += 1
        else:
            auxiliar[posicao] = ranking[direita]
            direita += 1

    for posicao in range(inicio, fim):
        ranking[posicao] = auxiliar[posicao]


def _merge_sort(ranking, auxiliar, inicio, fim):
    """Ordena o trecho de início inclusivo e fim exclusivo por Merge Sort."""
    if fim - inicio < 2:
        return

    meio = (inicio + fim) // 2
    _merge_sort(ranking, auxiliar, inicio, meio)
    _merge_sort(ranking, auxiliar, meio, fim)
    _intercalar_metades(ranking, auxiliar, inicio, meio, fim)


def gerar_ranking(usuarios, seguidores, posts):
    """Devolve todos os pares de arroba e engajamento em ordem de classificação.

    O engajamento é o dobro dos seguidores mais as curtidas dos posts. O
    Merge Sort ordena os U registros em O(U log U) tempo e O(U) espaço auxiliar.
    """
    registros = calcular_totais_por_usuario(usuarios, seguidores, posts)
    ranking = []
    for usuario in registros:
        engajamento = 2 * usuario.total_seguidores + usuario.total_curtidas
        ranking.append([usuario.arroba, engajamento])

    auxiliar = [None] * len(ranking)
    _merge_sort(ranking, auxiliar, 0, len(ranking))
    return ranking
