"""Tabela com hash polinomial na base 31 e encadeamento separado.

A função polinomial leva em conta a posição de cada caractere. Quando chaves
distintas caem no mesmo índice, a lista daquela posição guarda todas elas e
a busca usa a chave completa para distinguir os registros.
"""


class TabelaHash:
    """Tabela hash com encadeamento separado para tratar colisões."""

    def __init__(self, capacidade):
        """Inicializa uma lista vazia em cada posição da tabela, em O(capacidade)."""
        if capacidade <= 0:
            raise ValueError("A capacidade da tabela hash deve ser positiva.")

        self._baldes = [[] for _ in range(capacidade)]

    def _calcular_indice(self, chave):
        """Calcula o índice da chave com hash polinomial na base 31.

        A chave pode ser um ID numérico ou um @usuario. O custo é linear no
        tamanho da sua representação textual.
        """
        capacidade = len(self._baldes)
        indice = 0
        for caractere in str(chave):
            indice = (indice * 31 + ord(caractere)) % capacidade
        return indice

    def inserir(self, chave, valor):
        """Associa um valor à chave, substituindo o valor se ela já existir.

        O custo esperado é O(1) com chaves curtas, boa dispersão e carga baixa.
        """
        balde = self._baldes[self._calcular_indice(chave)]
        for entrada in balde:
            if entrada[0] == chave:
                entrada[1] = valor
                return
        balde.append([chave, valor])

    def buscar(self, chave):
        """Devolve o valor da chave após examinar seu balde, ou None se ausente.

        Para chaves de tamanho limitado, o custo esperado é O(1) com boa
        dispersão, e o pior caso é O(n) quando as n chaves caem no mesmo balde.
        """
        balde = self._baldes[self._calcular_indice(chave)]
        for chave_armazenada, valor in balde:
            if chave_armazenada == chave:
                return valor
        return None
