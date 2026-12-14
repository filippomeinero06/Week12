from Pratiche.database.DAO import DAO
import networkx as nx
import copy

class Model:
    def __init__(self):
        self._lista_fasi = []
        self._dizionario_fasi = {}
        self._grafo = None

        self._fase_partenza = None
        self._fase_arrivo = None
        self._percorso_massimo = []
        self._peso_massimo = -1


    def creaGrafo(self, x):

        if len(self._lista_fasi)==0:
            self._lista_fasi = DAO.getAllFasi()
            for fase in self._lista_fasi:
                self._dizionario_fasi[fase.id_fase] = fase

        self._grafo = nx.DiGraph()

        lista_nodi = DAO.getNodi(x, self._dizionario_fasi)

        self._grafo.add_nodes_from(lista_nodi)

        lista_archi = DAO.getArchi()
        for arco in lista_archi:
            id_u = arco[0]
            u = self._dizionario_fasi[id_u]
            id_v = arco[1]
            v = self._dizionario_fasi[id_v]
            weight = arco[2]
            if u in self._grafo and v in self._grafo:
                self._grafo.add_edge(u, v, weight=weight)

        return self._grafo



    def cerca_percorso_massimo(self, t):

        self._percorso_massimo = []
        self._peso_massimo = -1

        parziale = [self._fase_partenza]
        self.ricorsione(parziale, t)

        return self._percorso_massimo, self._peso_massimo


    def ricorsione(self, parziale, t):
        # Caso base: il percorso ha raggiunto la fase di destinazione
        if parziale[-1] == self._fase_arrivo:
            peso = self.calcola_peso_percorso(parziale)
            if not self._percorso_massimo or peso > self._peso_massimo:
                self._peso_massimo = peso
                self._percorso_massimo = copy.deepcopy(parziale)
            return

        # t conta gli archi, quindi t passaggi corrispondono a t+1 fasi
        if len(parziale) == t + 1:
            return

        # Esploro soltanto gli archi uscenti (visto che è un arco orientato), senza rivisitare una fase
        for vicino in self._grafo.successors(parziale[-1]):
            if vicino not in parziale:
                parziale.append(vicino)
                self.ricorsione(parziale, t)
                parziale.pop()


    def calcola_peso_percorso(self, percorso):
        peso_totale = 0
        for i in range(len(percorso) - 1):
            origine = percorso[i]
            destinazione = percorso[i + 1]
            peso_totale += self._grafo[origine][destinazione]["weight"]
        return peso_totale