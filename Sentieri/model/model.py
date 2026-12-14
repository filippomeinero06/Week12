import copy

import networkx as nx

from Sentieri.database.DAO import DAO
from networkx.exception import NetworkXNoPath


class Model:
    def __init__(self):
        self.lista_luoghi = None
        self.dizionario_luoghi = {}
        self.lista_sentieri = None
        self.dizionario_sentieri = {}
        self.grafo = None

    def get_luoghi(self):
        # Leggo i luoghi dal DAO, se non già letti
        if self.lista_luoghi is None:
            self.lista_luoghi = DAO.read_all_luoghi()
        # Mi costruisco il dizionario
        for luogo in self.lista_luoghi:
            self.dizionario_luoghi[luogo.id] = luogo
        return self.lista_luoghi


    def get_sentieri(self):
        # Leggo i sentieri dal DAO, se non già letti
        if self.lista_sentieri is None:
            self.lista_sentieri = DAO.read_all_sentieri()
        for sentiero in self.lista_sentieri:
            self.dizionario_sentieri[sentiero.id] = sentiero
        return self.lista_sentieri

    # Costruzione di un multi-grafo in cui il peso degli archi è la lunghezza in
    # chilometri moltiplicata per un fattore di difficoltà (1 per T, 1,5 per E)

    def crea_grafo(self):
        if self.grafo is None:
            #self.grafo = nx.MultiGraph() # Ammette più archi tra due nodi
            self.grafo = nx.Graph()
        if self.grafo.number_of_nodes()>0:
            return

        nodi = self.get_luoghi()
        self.grafo.add_nodes_from(nodi)

        # Mantenuta solo la modalità aggiunta degli archi che utilizza la funzione del DAO
        # con la query SQL per la lettura di tutti i sentieri in un colpo solo

        sentieri = self.get_sentieri()
        for sentiero in sentieri:
            u = self.dizionario_luoghi[sentiero.id_luogo_1]
            v = self.dizionario_luoghi[sentiero.id_luogo_2]
            if sentiero.difficolta == "T":
                peso_calcolato = float(sentiero.lunghezza_km)
            else:
                peso_calcolato = float(sentiero.lunghezza_km)*1.5

            if self.grafo.has_edge(u, v):
                peso_precedente = self.grafo[u][v]["peso"]
                if peso_calcolato < peso_precedente:
                    self.grafo[u][v]["peso"] = peso_calcolato
            else:
                self.grafo.add_edge(u, v, peso = peso_calcolato) # Multigrafo con archi multipli tra due nodi, pesati


    # Calcolo del cammino minimo con la funzione single_source_dijkstra() di NetworkX
    def calcola_cammino_minimo_con_networkx(self):

        source = self._luogo_partenza
        target = self._luogo_arrivo

        try:
            peso, percorso = nx.single_source_dijkstra(self.grafo, source, target, weight ="peso")
            return peso, percorso

        except NetworkXNoPath:
            print("Nessun percorso")
            return float("inf"), None



    # Mia versione ricorsiva del calcolo del cammino minimo (per verificare il
    # funzionamento senza altre ottimizzazioni scegliere nodi in componenti
    # connesse di dimensini ridotte, es. da "Ingresso Sud" a "Sella delle Nuvole"
    def calcola_cammino_minimo(self):

        # Qui memorizzo, ed aggiorno di volta in volta, peso minimo e percorso minimo
        self._peso_minimo = float("inf")
        self._percorso_minimo = None

        # Soluzione parziale
        parziale = [self._luogo_partenza]

        # Avvio la ricorsione
        self.ricorsione(parziale)

        return self._peso_minimo, self._percorso_minimo


    def ricorsione(self, parziale):
        # Se ho finito (ovvero la soluzione è arrivata al nodo destinazione)
        if parziale[-1] == self._luogo_arrivo:
            peso_cammino_corrente = self.calcola_peso_cammino(parziale)
            # Se il peso del cammino corrente è minore del minimo trovato finora, aggiorno
            if peso_cammino_corrente < self._peso_minimo:
                self._peso_minimo = peso_cammino_corrente
                self._percorso_minimo = copy.deepcopy(parziale)
            return

        #Altrimenti, se non ho finito
        for vicino in self.grafo.neighbors(parziale[-1]):
            if vicino not in parziale:
                parziale.append(vicino)
                self.ricorsione(parziale)
                parziale.pop()


    # Funzione per calcolare il peso del cammino (della soluzione) una volta trovata
    def calcola_peso_cammino(self, cammino):
        peso = 0
        for i in range(len(cammino)-1):
            a = cammino[i]
            b = cammino[i+1]
            peso += self.grafo[a][b]["peso"]

        return peso
