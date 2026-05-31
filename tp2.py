# TP2 
# Jose Augusto Nascimento


class TrieNode:
    def __init__(self):
        self.filhos = {}
        self.fim_palavra = False


class Trie:
    def __init__(self):
        self.raiz = TrieNode()

    def inserir(self, palavra):
        no = self.raiz
        for c in palavra:
            if c not in no.filhos:
                no.filhos[c] = TrieNode()
            no = no.filhos[c]
        no.fim_palavra = True

    def buscar(self, palavra):
        if palavra == "":
            return False  # palavra vazia nao e palavra completa
        no = self.raiz
        for c in palavra:
            if c not in no.filhos:
                return False
            no = no.filhos[c]
        return no.fim_palavra

    def comeca_com(self, prefixo):
        return self._no_do_prefixo(prefixo) is not None

    def _no_do_prefixo(self, prefixo):
        no = self.raiz
        for c in prefixo:
            if c not in no.filhos:
                return None
            no = no.filhos[c]
        return no

    def _coletar_palavras(self, no, prefixo):
        palavras = []
        if no.fim_palavra:
            palavras.append(prefixo)
        for c in sorted(no.filhos):
            palavras += self._coletar_palavras(no.filhos[c], prefixo + c)
        return palavras

    def todas_palavras(self):
        return self._coletar_palavras(self.raiz, "")

    def palavras_do_prefixo(self, prefixo):
        no = self._no_do_prefixo(prefixo)
        if no is None:
            return []
        return self._coletar_palavras(no, prefixo)

    def autocomplete(self, prefixo, k):
        palavras = self.palavras_do_prefixo(prefixo)
        palavras.sort()
        return palavras[:k]

    def autocorrigir(self, palavra):
        if self.buscar(palavra):
            return palavra

        melhor = ""
        melhor_tam = -1

        for p in self.todas_palavras():
            tam = 0
            for a, b in zip(palavra, p):
                if a != b:
                    break
                tam += 1
            if tam > melhor_tam or (tam == melhor_tam and p < melhor):
                melhor_tam = tam
                melhor = p

        return melhor


# ========== GRAFO LISTA ==========

class GraphAdjList:
    def __init__(self):
        self.adj = {}

    def add_vertex(self, v):
        if v not in self.adj:
            self.adj[v] = set()

    def add_edge(self, u, v, directed=False):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].add(v)
        if not directed:
            self.adj[v].add(u)

    def has_edge(self, u, v):
        return u in self.adj and v in self.adj[u]

    def to_mermaid(self, directed=False):
        linhas = ["graph LR" if not directed else "graph TD"]
        visto = set()
        for u in sorted(self.adj):
            for v in sorted(self.adj[u]):
                chave = (u, v) if directed else tuple(sorted([u, v]))
                if chave in visto:
                    continue
                visto.add(chave)
                seta = "-->" if directed else "---"
                linhas.append(f'  {u} {seta} {v}')
        return "\n".join(linhas)



class GraphAdjMatrix:
    def __init__(self):
        self.indice = {}
        self.mat = []

    def add_vertex(self, v):
        if v not in self.indice:
            n = len(self.mat)
            self.indice[v] = n
            self.mat.append([0] * n)
            for linha in self.mat:
                linha.append(0)

    def add_edge(self, u, v, directed=False):
        self.add_vertex(u)
        self.add_vertex(v)
        i, j = self.indice[u], self.indice[v]
        self.mat[i][j] = 1
        if not directed:
            self.mat[j][i] = 1

    def has_edge(self, u, v):
        if u not in self.indice or v not in self.indice:
            return False
        return self.mat[self.indice[u]][self.indice[v]] == 1


# ========== INTEGRACAO ==========

def buscar_vertices_por_prefixo(prefixo, k, trie, grafo):
    candidatos = trie.autocomplete(prefixo, k * 2)
    return [v for v in candidatos if v in grafo.adj][:k]


def criar_grafo_teste():
    g = GraphAdjList()
    arestas = [
        ("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"),
        ("C", "E"), ("D", "F"), ("E", "F"), ("E", "G"),
        ("F", "H"), ("G", "H"), ("G", "I"), ("H", "J"),
    ]
    for u, v in arestas:
        g.add_edge(u, v)
    return g


def criar_grafo_matriz_teste():
    g = GraphAdjMatrix()
    for u, v in [
        ("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"),
        ("C", "E"), ("D", "F"), ("E", "F"), ("E", "G"),
        ("F", "H"), ("G", "H"), ("G", "I"), ("H", "J"),
    ]:
        g.add_edge(u, v)
    return g


def testar():
    # Ex 1 - inserir
    t = Trie()
    for p in ["car", "cart", "carro", "casa"]:
        t.inserir(p)
    t.inserir("car")  # repetida
    assert t.buscar("car")
    assert t.buscar("cart")
    assert t.comeca_com("car")

    # Ex 2 - buscar
    assert t.buscar("carro")
    assert not t.buscar("ca")       # prefixo, nao palavra
    assert not t.buscar("caminhao") # inexistente
    assert not t.buscar("")         # vazia

    # Ex 3 - comeca_com
    assert t.comeca_com("car")
    assert t.comeca_com("cas")
    assert not t.comeca_com("cam")
    assert t.comeca_com("casa")
    assert t.comeca_com("c")

    # Ex 4 - coletar palavras
    todas = sorted(t.todas_palavras())
    assert todas == ["car", "carro", "cart", "casa"]
    assert sorted(t.palavras_do_prefixo("car")) == ["car", "carro", "cart"]

    # Ex 5 - autocomplete
    assert t.autocomplete("car", 2) == ["car", "carro"]
    assert t.autocomplete("car", 10) == ["car", "carro", "cart"]
    assert t.autocomplete("cam", 5) == []

    # Ex 6 - autocorrigir
    t2 = Trie()
    for p in ["casa", "carro", "carta", "caminho"]:
        t2.inserir(p)
    assert t2.autocorrigir("carro") == "carro"
    assert t2.autocorrigir("carros") == "carro"
    assert t2.autocorrigir("camino") == "caminho"
    assert t2.autocorrigir("xyz") in ["caminho", "carta", "carro", "casa"]

    # Ex 7 - lista adj
    g = criar_grafo_teste()
    assert len(g.adj) == 10
    assert g.has_edge("A", "B")
    assert not g.has_edge("A", "J")

    # Ex 8 - matriz adj
    gm = criar_grafo_matriz_teste()
    assert gm.has_edge("A", "B")
    assert not gm.has_edge("A", "J")

    # Ex 10 - mermaid
    m = g.to_mermaid()
    assert "A --- B" in m
    assert m.count("A --- B") == 1

    # Ex 11 - integracao
    nomes = ["servico_a", "servico_b", "servico_c", "usuario_x", "usuario_y"]
    trie = Trie()
    grafo = GraphAdjList()
    for n in nomes:
        trie.inserir(n)
        grafo.add_vertex(n)
    grafo.add_edge("servico_a", "servico_b")
    grafo.add_edge("usuario_x", "usuario_y")
    r = buscar_vertices_por_prefixo("serv", 3, trie, grafo)
    assert r == ["servico_a", "servico_b", "servico_c"]


if __name__ == "__main__":
    testar()
