import copy
from Pubblicazioni.database.DAO import DAO
import networkx as nx

class Model:
    def __init__(self):
        self._lista_autori = []
        self._dizionario_autori = {}
        self._grafo = None

        self._percorso_massimo = []
        self._peso_massimo = -1

        # Aggiunta per gestire le verifiche richieste nella ricerca del cammino massimo
        self._paesi_autore = None


    # Costruzione del grafo con la query SQL più complessa per gli archi
    # che usa JOIN, GROUP BY e COUNT(*), e poi semplicemente add_edge()
    # sugli oggetti di tipo Collaboration ottenuti dal database
    def createGraph(self):
        if len(self._lista_autori) != 0:
            pass
        else: # Autori non ancora letti
            self._lista_autori = DAO.read_all_authors() # Li leggo dal database
            for a in self._lista_autori: # Dalla lista costruisco anche il dizionario
                self._dizionario_autori[a.author_id] = a

        # Posso restituire il grafo, se già costruito
        if self._grafo is not None:
            return self._grafo
        # Oppure costruirlo se non già fatto
        self._grafo = nx.Graph()

        # Aggiungo i nodi
        self._grafo.add_nodes_from(self._lista_autori)

        # Aggiungo gli archi, leggendoli direttamente dal database (collaborazioni)
        collaborations = DAO.read_all_collaborations(self._dizionario_autori)
        for c in collaborations:
            self._grafo.add_edge(c.a1, c.a2, p = c.p) # Il peso è già stato estratto dalla query

        return self._grafo


    # Resituisce 20 collaborazioni in ordine di peso decrescente
    def getTopCollaborations(self):
        # Recupero le collaborazioni, avrei potuto usare anche gli archi del grafo per evitare di ripetere la query
        collabs = DAO.read_all_collaborations(self._dizionario_autori)

        # Le ordino
        sorted_collabs = sorted(collabs, key = lambda c: c.p, reverse = True)

        # Poi prendo le top 20
        top_collabs = []
        for i in range(0, 20):
            top_collabs.append(sorted_collabs[i])

        return top_collabs


    # Modo alternativo di costruire il grafo con una query molto più semplice (banale)
    # per gli archi, che estrae tutte le authorship (pubblicazione, autore) dal database
    # e poi costruisce le informazioni sulle collaborazioni in Python
    def createGraphWithSimpleSQL(self):
        if len(self._lista_autori) != 0:
            pass
        else:
            self._lista_autori = DAO.read_all_authors()
            for a in self._lista_autori:
                self._dizionario_autori[a.author_id] = a

        if self._grafo is not None:
            return self._grafo
        self._grafo = nx.Graph()

        self._grafo.add_nodes_from(self._lista_autori)

        # Aggiungo gli archi, leggendo le authorship e poi costruendo le collaborazioni in Python
        authorships = DAO.read_all_authorships()

        # Creo il dizionario authors_by_publication, dove ogni chiave è l'id pubblicazione,
        # e per ogni pubblicazione memorizzo una lista di oggetti di tipo autore
        authors_by_publication = {}
        for row in authorships:
            publication_id = row['publication_id']
            author_id = row['author_id']
            if publication_id not in authors_by_publication: # Se la lista di autori per quella pubblicazione non c'è ancora
                authors_by_publication[publication_id] = [] # La creo, vuota
            # Poi aggiungo l'autore a quella pubblicazione (per ogni autore)
            authors_by_publication[publication_id].append(self._dizionario_autori[author_id]) # Popolo

        # Ora costruisco le collaborazioni
        for coauthors in authors_by_publication.values(): # Per lista di autori associata a ciascuna pubblicazione
            for i in range(0, len(coauthors)): # Provo a combinare ogni autore in quella lista ...
                for j in range(i+1, len(coauthors)): # ... con ogni autore in quella lista (evitando di combinare lo stesso autore e facendolo in un solo verso)
                    a1 = coauthors[i]
                    a2 = coauthors[j]
                    if self._grafo.has_edge(a1, a2): # Se c'era già un arco (collaborazione) tra quei due autori, incremento il peso
                        self._grafo[a1][a2]['p'] += 1
                    else:
                        self._grafo.add_edge(a1, a2,p = 1) # Altrimenti la creo con peso 1

        return self._grafo


    # Approccio per calcolare la componente connessa usando l'implementazione
    # della visita in profondità fornita da NetworkX, dfs_tree()
    def calcolaComponenteConnessa(self, nodo_sorgente):

        albero = nx.dfs_tree(self._grafo, nodo_sorgente)
        return albero


    # Approccio basato su una implementazione della visita in profondità
    # seguendo lo pseudocodice mostrato, con soluzione ricorsiva
    def visita_in_profondita_ricorsiva(self, nodo_sorgente):

        visitati = set() # Insieme che uso per tener traccia dei nodi già visitati
        elenco_nodi = [] # Lista che terrà in ordine i nodi dell'albero di visita

        # Funzione ricorsiva
        def ricorsione(nodo):

            visitati.add(nodo)
            elenco_nodi.append(nodo)
            for vicino in self._grafo.neighbors(nodo):
                if vicino not in visitati:
                    ricorsione(vicino)

        # Faccio partire la ricorsione sul nodo sorgente
        ricorsione(nodo_sorgente)

        return elenco_nodi


    def calcola_percorso_massimo(self, lunghezza):
        print(lunghezza)
        print(self._nodo_sorgente)
        parziale = [self._nodo_sorgente]

        self._percorso_massimo = []
        self._peso_massimo = -1

        # Aggiunta per gestire le verifiche richieste nella ricerca del cammino massimo
        if self._paesi_autore is None:
            self._paesi_autore = DAO.read_all_author_countries()

        self.ricorsione(lunghezza, parziale)
        print(self._peso_massimo)
        print(self._percorso_massimo)
        return self._percorso_massimo, self._peso_massimo

    def ricorsione(self, lunghezza, parziale):
        # Finito ?
        if len(parziale) == lunghezza:
            peso = self.calcola_peso_percorso(parziale)

            if peso > self._peso_massimo:
                self._peso_massimo = peso
                self._percorso_massimo = copy.deepcopy(parziale)
            return

        # Non finito
        for vicino in self._grafo.neighbors(parziale[-1]):
            if vicino not in parziale:
                parziale.append(vicino)

                # Istruzione aggiunta per garantire che l'autore verso cui cerco di spostarmi sia dello stesso paese
                if self.hannoPaeseComune(parziale):
                    self.ricorsione(lunghezza, parziale)

                parziale.pop()


    # Funzione che si occupa della verifica
    def hannoPaeseComune(self, autori):
        paesi_comuni = self._paesi_autore.get(
            autori[0].author_id, set()
        ).copy()

        for autore in autori[1:]:
            paesi_comuni.intersection_update(
                self._paesi_autore.get(autore.author_id, set())
            )

            if not paesi_comuni:
                return False

        return bool(paesi_comuni)


    def calcola_peso_percorso(self, percorso):
        peso_totale = 0
        for i in range(len(percorso)-1):
            u = percorso[i]
            v = percorso[i+1]
            peso_totale += self._grafo[u][v]['p']
        return peso_totale
