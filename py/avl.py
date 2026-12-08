"""Índice de posts por data em uma árvore AVL.

As rotações mantêm a altura logarítmica mesmo com datas em ordem de entrada.
O percurso em ordem com poda devolve os posts em ordem cronológica e percorre
somente os ramos que podem conter datas do intervalo.
"""


class NoAVL:
    """Nó com uma data, seus posts, a altura e os filhos na árvore."""

    def __init__(self, data, post):
        """Cria uma folha de altura 1 com o primeiro post da data."""
        self.data = data
        self.posts = [post]
        self.altura = 1
        self.esquerda = None
        self.direita = None


class ArvoreAVL:
    """Árvore AVL indexada por data, com uma lista de posts por nó."""

    def __init__(self):
        """Inicia o índice sem posts."""
        self._raiz = None

    @staticmethod
    def _altura_do_no(no):
        """Devolve a altura do nó informado ou zero para uma subárvore vazia."""
        return no.altura if no is not None else 0

    def _atualizar_altura(self, no):
        """Recalcula a altura do nó a partir das alturas dos filhos."""
        no.altura = 1 + max(self._altura_do_no(no.esquerda), self._altura_do_no(no.direita))

    def _fator_balanceamento(self, no):
        """Devolve a altura da esquerda menos a altura da direita."""
        return self._altura_do_no(no.esquerda) - self._altura_do_no(no.direita)

    def _rotacao_esquerda(self, no):
        """Promove o filho direito e devolve a nova raiz da subárvore."""
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda
        nova_raiz.esquerda = no
        # A altura da raiz nova depende da altura atualizada do nó rebaixado.
        self._atualizar_altura(no)
        self._atualizar_altura(nova_raiz)
        return nova_raiz

    def _rotacao_direita(self, no):
        """Promove o filho esquerdo e devolve a nova raiz da subárvore."""
        nova_raiz = no.esquerda
        no.esquerda = nova_raiz.direita
        nova_raiz.direita = no
        self._atualizar_altura(no)
        self._atualizar_altura(nova_raiz)
        return nova_raiz

    def _rebalancear(self, no):
        """Atualiza a altura e aplica rotações simples ou duplas conforme o desbalanceamento."""
        self._atualizar_altura(no)
        fator = self._fator_balanceamento(no)
        if fator > 1:
            # Se o peso estiver no ramo interno, gire o filho antes de girar o nó.
            if self._fator_balanceamento(no.esquerda) < 0:
                no.esquerda = self._rotacao_esquerda(no.esquerda)
            return self._rotacao_direita(no)
        if fator < -1:
            if self._fator_balanceamento(no.direita) > 0:
                no.direita = self._rotacao_direita(no.direita)
            return self._rotacao_esquerda(no)
        return no

    def inserir(self, data, post):
        """Adiciona um post à data AAAA-MM-DD em O(log(D + 1)), com D datas distintas."""
        self._raiz = self._inserir_na_subarvore(self._raiz, data, post)

    def _inserir_na_subarvore(self, no, data, post):
        """Insere na subárvore informada e devolve sua raiz após o rebalanceamento."""
        if no is None:
            return NoAVL(data, post)
        if data < no.data:
            no.esquerda = self._inserir_na_subarvore(no.esquerda, data, post)
        elif data > no.data:
            no.direita = self._inserir_na_subarvore(no.direita, data, post)
        else:
            no.posts.append(post)
            return no
        return self._rebalancear(no)

    def buscar_intervalo(self, inicio, fim):
        """Devolve posts em ordem cronológica no intervalo fechado entre inicio e fim.

        O percurso em ordem com poda custa O(log(D + 1) + R) para D datas
        distintas e R posts retornados, numa árvore com ao menos uma data.
        """
        resultado = []
        if inicio <= fim:
            self._coletar_posts_no_intervalo(self._raiz, inicio, fim, resultado)
        return resultado

    def _coletar_posts_no_intervalo(self, no, inicio, fim, resultado):
        """Acrescenta os posts da subárvore em ordem, podando ramos fora do intervalo."""
        if no is None:
            return
        if inicio < no.data:
            self._coletar_posts_no_intervalo(no.esquerda, inicio, fim, resultado)
        if inicio <= no.data <= fim:
            for post in no.posts:
                resultado.append(post)
        if fim > no.data:
            self._coletar_posts_no_intervalo(no.direita, inicio, fim, resultado)
