import flet as ft
import mysql.connector

class Controller:
    def __init__(self, view, model):
        self._view = view
        self._model = model

    def handle_analizzaProcesso(self, e):
        try:
            x = int(self._view.txtNumUfficiMinimo.value)
        except ValueError:
            self._view.create_alert("Inserisci un numero di uffici intero!")
            return

        if x<=0:
            self._view.create_alert("Inserisci un numero di uffici positivo!")

        grafo = self._model.creaGrafo(int(x))

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text(f"Grafo: {grafo.number_of_nodes()} nodi, {grafo.number_of_edges()} archi")
        )

        # Popolo le dropdown con i nodi del grafo (che possono essere un sottoinsieme di tutte le fasi)
        self.popola_dropdown(self._view.ddFasePartenza, self._model._grafo.nodes)
        self._view.ddFasePartenza.disabled = False
        self.popola_dropdown(self._view.ddFaseArrivo, self._model._grafo.nodes)
        self._view.ddFaseArrivo.disabled = False

        self._view.btnFasiSuccessive.disabled = False
        self._view.btnCercaIter.disabled = False

        self._view.txtNumPassaggiMassimo.disabled = False

        self._view.update_page()



    def popola_dropdown(self, dd, lista):
        # Svuoto la dropdown
        dd.options.clear()
        # Ordino la lista
        lista_ordinata = sorted(lista, key=lambda f: f.nome)

        for el in lista_ordinata:
            option = ft.dropdown.Option(key = el.id_fase, text = str(el))
            dd.options.append(option)



    def handle_fasiSuccessive(self, e):

        id_fase_partenza = self._view.ddFasePartenza.value
        if id_fase_partenza is None:
            self._view.create_alert("Seleziona la fase di partenza!")
            return

        self._model._fase_partenza = self._model._dizionario_fasi[int(id_fase_partenza)]

        successori = [] # Utilizzo successors al posto di neighbors per prendere solo archi uscenti (grafo orientato)
        for vicino in self._model._grafo.successors(self._model._fase_partenza):
            successori.append((vicino, self._model._grafo[self._model._fase_partenza][vicino]["weight"]))
        successori.sort(key=lambda elemento: elemento[1], reverse=True)

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(ft.Text(f"Fasi successive a {self._model._fase_partenza}:"))
        if not successori:
            self._view.txt_result.controls.append(ft.Text("Nessuna fase successiva!"))
        for destinazione, ore in successori:
            self._view.txt_result.controls.append(ft.Text(f"{destinazione} ({ore} ore)"))
        self._view.update_page()



    def handle_cercaIter(self, e):

        id_fase_partenza = self._view.ddFasePartenza.value
        id_fase_arrivo = self._view.ddFaseArrivo.value

        if id_fase_partenza is None or id_fase_arrivo is None:
            self._view.create_alert("Seleziona la fase di partenza e quella di destinazione!")
            return

        self._model._fase_partenza = self._model._dizionario_fasi[int(id_fase_partenza)]
        self._model._fase_arrivo = self._model._dizionario_fasi[int(id_fase_arrivo)]

        if self._model._fase_partenza == self._model._fase_arrivo:
            self._view.create_alert("La destinazione deve essere diversa dalla partenza!")
            return

        try:
            t = int(self._view.txtNumPassaggiMassimo.value)
        except:
            self._view.create_alert("Inserisci un numero massimo di passaggi intero!")
            return

        if t <= 0:
            self._view.create_alert("Inserisci un numero massimo di passaggi positivo!")
            return

        percorso_massimo, peso_massimo = self._model.cerca_percorso_massimo(t)
        self._view.txt_result.controls.clear()
        if not percorso_massimo:
            self._view.txt_result.controls.append(
                ft.Text(f"Non esiste un iter da {self._model._fase_partenza} a {self._model._fase_arrivo} con al massimo {t} passaggi.")
            )
        else:
            self._view.txt_result.controls.append(ft.Text("Iter di durata massima:"))
            self._view.txt_result.controls.append(ft.Text(str(percorso_massimo[0])))
            for i in range(1, len(percorso_massimo)):
                prima = percorso_massimo[i - 1]
                dopo = percorso_massimo[i]
                ore = self._model._grafo[prima][dopo]["weight"]
                self._view.txt_result.controls.append(ft.Text(f"  {dopo} ({ore} ore)"))
            self._view.txt_result.controls.append(
                ft.Text(f"Passaggi: {len(percorso_massimo) - 1}; durata totale: {peso_massimo} ore")
            )
        self._view.update_page()



