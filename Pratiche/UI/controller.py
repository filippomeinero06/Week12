import flet as ft
import mysql.connector

class Controller:
    def __init__(self, view, model):
        self._view = view
        self._model = model

    def handle_analizzaProcesso(self, e):
        x = self._view.txtNumUfficiMinimo.value
        grafo = self._model.creaGrafo(int(x))

        # Popolare le dropdown
        self.popola_dropdown(self._view.ddFasePartenza, self._model._lista_fasi)
        self.popola_dropdown(self._view.ddFaseArrivo, self._model._lista_fasi)

        self._view.ddFasePartenza.disabled = False
        self._view.ddFaseArrivo.disabled = False
        self._view.btnFasiSuccessive.disabled = False
        self._view.btnCercaIter.disabled = False
        self._view.txtNumPassaggiMassimo.disabled = False

        self._view.update_page()

    def popola_dropdown(self, dd, lista_elementi):
        for fase in lista_elementi:
            option = ft.dropdown.Option(key=fase.id_fase, text=fase)
            dd.options.append(option)

    def handle_fasiSuccessive(self, e):
        id_fase_partenza = self._view.ddFasePartenza.value
        fase_partenza = self._model._dizionario_fasi[int(id_fase_partenza)]

        vicini = self._model._grafo.neighbors(fase_partenza)
        for vicino in vicini:
            print(vicino)

    def handle_cercaIter(self, e):
        # Leggere t dalla GUI
        # Salvo fase di partenza e di arrivo come variabili di istanza del model
        self._model.cerca_percorso_massimo()