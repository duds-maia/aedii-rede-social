# Relatório da atividade final de AED II

**Aluno** — Eduardo Maia

A implementação em Python cobre os itens obrigatórios 3.1 a 3.6.

## Como executar

É necessário ter o Python 3. Os comandos usam a biblioteca padrão do Python e os dados fornecidos com o trabalho.

Abra o terminal na raiz do projeto, a pasta que contém `py/`, `usuarios.csv`, `seguidores.csv` e `posts.csv`. Para conferir se os dados estão acessíveis, execute o programa sem argumentos.

```shell
python py/main.py
```

A saída deve indicar 2.000 usuários, 15.000 conexões e 20.000 posts carregados. A partir da mesma pasta, execute uma consulta por vez.

```shell
python py/main.py buscar "@henrique_nascimento"
python py/main.py sugerir "@henrique_nascimento" 5
python py/main.py comunidades
python py/main.py posts-entre 2026-09-23 2026-09-24
python py/main.py top-seguidos 3
python py/main.py top-curtidos 3
python py/main.py ranking
```

Se o executável estiver disponível como `python3`, use esse nome nos comandos. No PowerShell, mantenha as aspas em torno do `@usuario`. Se o terminal já estiver dentro da pasta `py/`, use `python main.py comunidades`, por exemplo.

## 3.1 BUSCAR

A busca recebe um `@usuario` e exibe o nome, a data de cadastro, o total de pessoas que ele segue, o total de seguidores e a quantidade de posts publicados. Quando a chave está ausente, o programa informa que o usuário não foi encontrado.

### Organização do código

- [`py/aedlib.py`](py/aedlib.py) lê os três CSVs fornecidos.
- [`py/usuarios.py`](py/usuarios.py) monta o índice de usuários e calcula as contagens a partir de `seguidores.csv` e `posts.csv`.
- [`py/tabela_hash.py`](py/tabela_hash.py) implementa a tabela hash, a inserção e a busca.
- [`py/busca_social.py`](py/busca_social.py) consulta o índice pelo `@usuario` e exibe o resultado no terminal.
- [`py/main.py`](py/main.py) valida os argumentos e chama o comando correspondente.

### Escolha do algoritmo

A busca usa **hash polinomial na base 31**, com **encadeamento separado**. A função começa com `h = 0` e, para cada caractere da chave, calcula `h = (31 * h + ord(caractere)) % capacidade`. A multiplicação por 31 dá peso à posição de cada caractere. Quando duas chaves chegam ao mesmo índice, os pares de chave e valor ficam na lista daquela posição. Na consulta, a tabela percorre essa lista e compara o `@usuario` completo.

Cada tabela tem `2 * U + 1` posições para `U` usuários. Com os 2.000 usuários fornecidos, são 4.001 posições por tabela, o que mantém a razão entre registros e posições abaixo de 0,5. Durante a carga, o índice por ID permite localizar os registros referenciados nos CSVs de seguidores e posts. Depois de calcular as contagens, o programa indexa esses mesmos registros por `@usuario` para responder à consulta.

### Complexidade

- **Preparação dos índices** — O custo esperado é `O(U + C + P)` para chaves de tamanho limitado e boa dispersão. O programa insere os `U` usuários e percorre uma vez as `C` conexões e os `P` posts. A leitura dos CSVs também custa tempo proporcional ao volume dos arquivos.
- **Busca com o índice pronto** — O hash percorre os caracteres do `@usuario` e a busca examina apenas a lista na posição calculada. Para chaves de tamanho limitado, o custo esperado é `O(1)` com boa dispersão. O pior caso é `O(U)` se todos os usuários caírem na mesma posição. Cada execução pelo terminal inclui a etapa de preparação.

### Testes

Usuário existente, com código de saída `0`.

```powershell
python py/main.py buscar "@henrique_nascimento"
```

```text
Usuário: @henrique_nascimento
Nome: Henrique Nascimento
Data de cadastro: 2022-10-26
Segue: 10
Seguidores: 12
Posts publicados: 8
```

Usuário inexistente, com código de saída `1`.

```powershell
python py/main.py buscar "@usuario_inexistente_999"
```

```text
Usuário @usuario_inexistente_999 não encontrado.
```

Também foi testada uma tabela com uma única posição para forçar colisões. As buscas recuperaram os valores corretos para chaves distintas, mesmo após a atualização de uma delas. As contagens dos 2.000 usuários foram conferidas diretamente contra os CSVs.

## 3.2 SUGERIR

O comando recebe um `@usuario` e um limite `k`. Exibe até `k` pessoas, em ordem decrescente de conexões em comum. A própria pessoa e quem ela já segue ficam fora das sugestões. Em caso de empate, a ordem é alfabética pelo `@usuario`. Um limite zero retorna uma lista vazia.

### Organização do código

- [`py/main.py`](py/main.py) valida os argumentos, carrega `usuarios.csv` e `seguidores.csv` pela `aedlib` e exibe as sugestões.
- [`py/grafo.py`](py/grafo.py) monta as listas de adjacência e usa a tabela hash própria para mapear IDs a posições no grafo.
- [`py/sugestoes.py`](py/sugestoes.py) indexa as arrobas por posição, percorre as conexões e entrega os candidatos à heap.
- [`py/heap.py`](py/heap.py) monta a heap de máximo de baixo para cima e remove a raiz a cada extração.

### Escolha do algoritmo

Cada posição nas listas corresponde a um usuário. Para calcular as sugestões, primeiro marco o usuário de origem e seus seguidos diretos como excluídos. Em seguida, para cada seguido direto, percorro a lista de pessoas que ele segue e somo um ponto para cada candidato elegível. Um marcador registra qual intermediário foi contado por último para cada candidato, de modo que linhas repetidas no CSV rendam um único ponto por intermediário.

As listas de adjacência permitem percorrer somente as conexões de saída alcançadas em até dois passos. Usei uma heap de máximo porque a raiz dá acesso ao próximo candidato com a maior pontuação. A heap compara primeiro a contagem e, em caso de empate, dá prioridade à menor arroba em ordem alfabética. O comando extrai apenas a quantidade solicitada ou os candidatos disponíveis, o que for menor.

### Complexidade

Considere `U` usuários, `C` conexões, `A` entradas de adjacência examinadas nos dois passos, `M` candidatos distintos e `T = min(k, M)` resultados.

- **Montagem do grafo** — `O(U + C)` esperado para chaves de tamanho limitado e boa dispersão, com uma passagem pelos usuários e outra pelas conexões.
- **Seleção com o grafo pronto** — `O(U + A + M + T log(M + 1))` para arrobas de tamanho limitado. São `O(U)` para iniciar as listas de marcação e contagem, `O(A)` para percorrer as adjacências, `O(M)` para montar a heap e até `O(log(M + 1))` por extração. Com `k = 0`, a etapa de seleção retorna imediatamente.

### Testes

Consulta com cinco sugestões empatadas, em ordem alfabética, e código de saída `0`.

```powershell
python py/main.py sugerir "@henrique_nascimento" 5
```

```text
Sugestões para @henrique_nascimento
@andre_martins2 | Conexões em comum: 2
@beatriz_moreira3 | Conexões em comum: 2
@eduarda_rocha5 | Conexões em comum: 2
@mateus_pereira2 | Conexões em comum: 2
@sofia_freitas | Conexões em comum: 2
```

Limite maior que a quantidade de candidatos, com código de saída `0`.

```powershell
python py/main.py sugerir "@carla_costa" 10
```

```text
Sugestões para @carla_costa
@renata_carvalho2 | Conexões em comum: 2
```

| Entrada após `python py/main.py` | Saída observada | Código de saída |
|---|---|---|
| `sugerir "@henrique_nascimento" 0` | Nenhuma sugestão para @henrique_nascimento. | `0` |
| `sugerir "@usuario_inexistente_999" 3` | Usuário @usuario_inexistente_999 não encontrado. | `1` |
| `sugerir "@henrique_nascimento" abc` | Informe um número inteiro não negativo para k. | `1` |

Também testei um grafo pequeno com usuário isolado, conexões repetidas, laço para si próprio e caminhos que voltam a quem a origem já segue. Nenhum desses casos gerou candidatos indevidos. As listas completas de sugestões para os 2.000 usuários dos CSVs foram comparadas com uma contagem independente.

## 3.3 COMUNIDADES

O comando mostra o total de comunidades, os tamanhos de todas elas em ordem decrescente e o número de usuários isolados. Um usuário sem conexões conta como uma comunidade de tamanho 1 e também entra no total de isolados.

### Organização e escolha do algoritmo

[`py/grafo.py`](py/grafo.py) reaproveita as listas de adjacência do `SUGERIR`. Para este comando, cada ligação é inserida nos dois sentidos para que uma conexão existente em qualquer direção una os usuários. [`py/comunidades.py`](py/comunidades.py) identifica os componentes por **busca em largura (BFS)**. [`py/main.py`](py/main.py) lê os CSVs e imprime o resultado.

A BFS começa em cada posição ainda sem visita. A fila é uma lista com um índice de leitura que avança a cada usuário processado. Um vizinho é marcado ao entrar na fila, de modo que ciclos ou ligações repetidas não façam o usuário entrar novamente. O tamanho do componente é o total de usuários que entraram naquela fila. Uma lista de adjacência vazia identifica um usuário isolado.

Usei **ordenação por contagem** para os tamanhos. Como todo tamanho está entre 1 e `U`, para `U` usuários, cada tamanho pode ser usado como índice em uma lista de frequências. Ler essa lista de trás para frente produz os tamanhos na ordem pedida.

### Complexidade

Para `U` usuários e `C` conexões, a construção do grafo custa `O(U + C)` esperado com a tabela hash bem distribuída e chaves de tamanho limitado. A BFS custa `O(U + C)` e a ordenação por contagem custa `O(U)`, pois há no máximo `U` comunidades. A memória usada pelas adjacências, fila e listas auxiliares é `O(U + C)`.

### Testes

```powershell
python py/main.py comunidades
```

O comando retornou **76 comunidades e 58 usuários isolados**, com código de saída `0`. Os seis primeiros tamanhos exibidos foram `930, 620, 310, 8, 8, 8`. Os 76 tamanhos somaram 2.000 usuários.

Em um grafo de teste com IDs não consecutivos e ligações dirigidas, repetidas e em ciclo, os tamanhos foram `[3, 2, 2, 1]`, com um isolado. Sem ligações, os oito usuários desse grafo apareceram como comunidades de tamanho 1. O resultado dos CSVs também foi conferido com uma implementação independente de conjuntos disjuntos.

## 3.4 POSTS_ENTRE

O comando recebe duas datas em `AAAA-MM-DD`, inclui as duas pontas do intervalo e mostra cada post em ordem cronológica, seguido do total encontrado. Posts do mesmo dia aparecem na ordem em que foram lidos do CSV.

### Organização e escolha do algoritmo

[`py/avl.py`](py/avl.py) implementa a **árvore AVL**, as rotações e a consulta por intervalo. [`py/main.py`](py/main.py) valida as datas de calendário, lê `posts.csv` pela `aedlib`, insere os posts na árvore e exibe os resultados. Datas no mesmo formato `AAAA-MM-DD` podem ser comparadas diretamente como strings.

Cada nó guarda uma data e a lista de posts daquele dia. Na inserção de uma data nova, são atualizadas as alturas e aplicadas rotações simples ou duplas quando as alturas dos filhos diferem em mais de um. A AVL garante altura logarítmica mesmo quando as datas são inseridas em ordem.

A consulta faz **percurso em ordem com poda**. Só visita o filho esquerdo se a data inicial for menor que a data do nó e só visita o direito se a data final for maior. Os posts do nó são incluídos quando sua data está entre os limites, inclusive. Assim, o resultado já sai em ordem cronológica.

### Complexidade

- **Montagem do índice** — Para `P` posts e `D` datas distintas, a construção custa `O(P log(D + 1))`, considerando o custo amortizado de acrescentar posts à lista de cada dia. O índice ocupa `O(P + D)` de memória.
- **Consulta com o índice pronto** — Custa `O(log(D + 1) + R)` em uma árvore com posts, sendo `R` o número de posts retornados. A poda percorre os caminhos até as bordas do intervalo e os nós com datas dentro dele. Cada execução pelo terminal também faz a leitura do CSV e a montagem do índice.

### Testes

| Entrada após `python py/main.py` | Saída observada | Código de saída |
|---|---|---|
| `posts-entre 2026-09-23 2026-09-24` | 42 posts em ordem cronológica, com registros dos dois dias. | `0` |
| `POSTS_ENTRE 2026-09-23 2026-09-23` | 15 posts do mesmo dia. | `0` |
| `posts-entre 2027-01-01 2027-01-02` | `Posts encontrados: 0` | `0` |
| `posts-entre 2026-09-24 2026-09-23` | A data inicial deve ser anterior ou igual à data final. | `1` |
| `posts-entre 2026-02-30 2026-03-02` | Informe datas válidas no formato AAAA-MM-DD. | `1` |

Foram testados os quatro casos de rotação e comparados 160 intervalos com os registros do CSV filtrados e ordenados separadamente. A árvore dos 20.000 posts ficou com 669 nós de data e altura 11. Em uma consulta apenas para `2025-09-01`, a poda visitou 2 dos 669 nós.

## 3.5 TOP_SEGUIDOS e TOP_CURTIDOS

`TOP_SEGUIDOS k` mostra até `k` usuários com mais seguidores. `TOP_CURTIDOS k` mostra até `k` posts com mais curtidas, incluindo ID do post, arroba do autor, data e texto. Em caso de empate, os usuários seguem a ordem alfabética da arroba e os posts seguem a ordem crescente do ID numérico.

### Organização e escolha do algoritmo

[`py/top.py`](py/top.py) prepara os candidatos e os critérios de prioridade. [`py/usuarios.py`](py/usuarios.py) calcula as contagens e fornece o índice por ID para encontrar a arroba do autor de cada post. [`py/heap.py`](py/heap.py) é a mesma **heap de máximo** usada em `SUGERIR`. [`py/main.py`](py/main.py) valida `k` e exibe os resultados.

A heap de máximo deixa na raiz o registro de maior prioridade. Ela é montada de baixo para cima e, a cada remoção, o último elemento assume a raiz e desce até restaurar a ordem. Cada comando extrai no máximo `k` itens. Se `k` exceder o total, a extração para ao fim dos candidatos. Se `k` for zero, o resultado é vazio.

### Complexidade

Para `N` candidatos e `T = min(k, N)`, montar a heap custa `O(N)` e extrair os resultados custa `O(T log(N + 1))`. Incluindo a preparação dos dados e supondo chaves de tamanho limitado e boa dispersão na tabela hash, `TOP_SEGUIDOS` tem custo esperado `O(U + C + T log(U + 1))` para `U` usuários e `C` conexões. `TOP_CURTIDOS` custa `O(U + P + T log(P + 1))` para `U` usuários e `P` posts. Cada comando lê os CSVs que usa.

### Testes

| Entrada após `python py/main.py` | Saída observada | Código de saída |
|---|---|---|
| `top-seguidos 3` | `@nicolas_mendes` com 110 seguidores, `@mariana_costa` e `@renata_pinto` com 109 cada. | `0` |
| `top-curtidos 3` | Posts 7571 de `@zeca_pinto`, 17974 de `@ursula_martins` e 11454 de `@renata_souza2`, com 2.988, 1.274 e 789 curtidas, respectivamente. | `0` |
| `top-seguidos 2001` | `Usuários exibidos: 2000` | `0` |
| `top-curtidos 20001` | `Posts exibidos: 20000` | `0` |
| `top-seguidos 0` | `Usuários exibidos: 0` | `0` |
| `top-curtidos 0` | `Posts exibidos: 0` | `0` |
| `top-seguidos -1` ou `top-curtidos abc` | Informe um número inteiro não negativo para k. | `1` |

Comparei toda a ordem dos 2.000 usuários e dos 20.000 posts com uma referência independente. Em um conjunto pequeno, dois posts com 7 curtidas e IDs 2 e 10 foram exibidos nessa ordem, confirmando o desempate numérico.

## 3.6 RANKING

O comando classifica todos os usuários por engajamento decrescente, incluindo contas sem seguidores ou curtidas. A pontuação é `2 × número de seguidores + soma das curtidas dos próprios posts`. Empates são resolvidos pela ordem alfabética do `@usuario`. O terminal mostra os 20 primeiros e o total de usuários classificados.

### Organização e escolha do algoritmo

[`py/usuarios.py`](py/usuarios.py) percorre as conexões e os posts para acumular os totais por ID. [`py/ranking.py`](py/ranking.py) calcula o engajamento e ordena os pares de arroba e pontuação com **Merge Sort próprio**. [`py/main.py`](py/main.py) carrega os CSVs e imprime o início da classificação.

O Merge Sort divide a lista em metades até restarem trechos com no máximo um elemento. Na volta da recursão, intercala os trechos usando a pontuação e a arroba como critérios. Uma única lista auxiliar é reaproveitada em todas as intercalações. Escolhi esse algoritmo porque ele mantém o custo `O(U log U)` mesmo quando a entrada já vem ordenada ou em ordem inversa.

### Complexidade

Para `U` usuários, `C` conexões e `P` posts, o cálculo dos totais custa `O(U + C + P)` esperado, com chaves curtas e boa dispersão da hash. O Merge Sort custa `O(U log U)` e usa `O(U)` de espaço auxiliar. O tempo esperado do comando após a leitura é `O(U + C + P + U log U)`.

### Testes

```powershell
python py/main.py ranking
```

Os três primeiros foram `@zeca_pinto` com 3.012 pontos, `@ursula_martins` com 1.301 e `@renata_souza2` com 939. O terminal exibiu 20 posições e informou `Usuários classificados: 2000`, com código de saída `0`.

Conferi a pontuação e a ordem dos 2.000 usuários com um cálculo independente. Em um conjunto de teste, `@ana` e `@bia` chegaram a 11 pontos por combinações diferentes de seguidores e curtidas. `@ana` veio primeiro pelo desempate alfabético, e a conta sem atividade apareceu no ranking com zero pontos.
