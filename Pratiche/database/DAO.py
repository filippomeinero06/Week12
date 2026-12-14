from Pratiche.database.DB_connect import DBConnect
from Pratiche.model.fase import Fase


class DAO:
    @staticmethod
    def getAllFasi():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id_fase, nome FROM fasi ORDER BY nome")
            result = []
            for row in cursor:
                fase = Fase(**row)
                result.append(Fase(**row))
            return result
        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def getNodi(num_minimo_uffici, dizionario_fasi):
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Si potrebbe utilizzare una query più semplice e spostare la complessità in Python
            query = """SELECT f.id_fase, COUNT(DISTINCT t.id_ufficio) AS num
                        FROM fasi f, transizioni t
                        WHERE f.id_fase = t.id_fase_origine 
                           OR f.id_fase = t.id_fase_destinazione 
                        GROUP BY f.id_fase
                        HAVING num >= %s """
            cursor.execute(query, (num_minimo_uffici, ))
            result = []
            for row in cursor:
                fase = dizionario_fasi[row["id_fase"]]
                result.append(fase)

            return result
        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def getArchi():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            query = """SELECT id_fase_origine, id_fase_destinazione, MAX(tempo_ore) AS tempo_max
                       FROM transizioni
                       GROUP BY id_fase_origine, id_fase_destinazione"""
            cursor.execute(query)
            result = []
            for row in cursor: # Potrei costruore oggetti di tipo Transizione (ORM), ma non è necessario
                tupla = (row["id_fase_origine"], row["id_fase_destinazione"], row["tempo_max"])
                result.append(tupla)

            return result
        finally:
            cursor.close()
            conn.close()