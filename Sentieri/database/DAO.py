from Sentieri.database.DB_connect import DBConnect
from Sentieri.model.luogo import Luogo
from Sentieri.model.sentiero import Sentiero

class DAO:

    # Mantenute solo le funzioni che effettuano le query SQL utilizzate nel model
    @staticmethod
    def read_all_luoghi():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, nome, tipo, quota_m FROM luogo ORDER BY id")
                result = []
                for row in cursor:
                    luogo = Luogo(row["id"], row["nome"], row["tipo"], row["quota_m"])
                    result.append(luogo)
                    #result.append(row)
                return result
            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def read_all_sentieri():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                query = """SELECT id, id_luogo_1, id_luogo_2, nome, lunghezza_km, difficolta 
                           FROM sentiero"""
                cursor.execute(query)
                result = []
                for row in cursor:
                    sentiero = Sentiero(**row)
                    result.append(sentiero)
                return result
            finally:
                cursor.close()
        finally:
            conn.close()

