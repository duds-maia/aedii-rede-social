"""Heap de máximo construída de baixo para cima em tempo linear.

O item de maior prioridade fica na raiz. Ao extrair a raiz e ajustar a heap,
os comandos de top-k podem obter um resultado por vez na ordem pedida.
"""


class HeapMaxima:
    """Heap de máximo em uma lista, ordenada pelo critério informado."""

    def __init__(self, itens, tem_prioridade):
        """Copia os itens e monta a heap de baixo para cima em O(n) comparações."""
        self._itens = itens[:]
        self._tem_prioridade = tem_prioridade
        for indice in range(len(self._itens) // 2 - 1, -1, -1):
            self._descer_elemento(indice)

    def _descer_elemento(self, indice):
        """Restaura a ordem a partir do índice em até O(log n) comparações."""
        itens = self._itens
        tamanho = len(itens)
        while 2 * indice + 1 < tamanho:
            esquerda = 2 * indice + 1
            direita = esquerda + 1
            maior_filho = esquerda
            if direita < tamanho and self._tem_prioridade(itens[direita], itens[esquerda]):
                maior_filho = direita

            # A troca com o filho de maior prioridade mantém o outro abaixo do novo pai.
            if not self._tem_prioridade(itens[maior_filho], itens[indice]):
                return
            itens[indice], itens[maior_filho] = itens[maior_filho], itens[indice]
            indice = maior_filho

    def extrair_maximo(self):
        """Remove e devolve o item de maior prioridade, ou None se a heap está vazia."""
        if not self._itens:
            return None

        maximo = self._itens[0]
        ultimo = self._itens.pop()
        if self._itens:
            self._itens[0] = ultimo
            self._descer_elemento(0)
        return maximo
