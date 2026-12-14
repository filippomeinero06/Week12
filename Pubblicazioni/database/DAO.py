from Pubblicazioni.database.DB_connect import DBConnect
from Pubblicazioni.model.author import Author
from Pubblicazioni.model.collaboration import Collaboration


class DAO:

    @staticmethod
    def read_all_authors():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """SELECT * FROM authors""" #ORDER BY author_id
        cursor.execute(query)

        result = []
        for row in cursor:
            a = Author(**row)  #Author(row["author_id"], row["name"])
            result.append(a)

        return result



    @staticmethod
    def read_all_collaborations(dizionario_autori):
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query =  """SELECT a1.author_id AS id1, a2.author_id AS id2, COUNT(*) AS p
                    FROM authorship a1, authorship a2
                    WHERE a1.publication_id = a2.publication_id 
                    AND a1.author_id < a2.author_id
                    GROUP BY a1.author_id, a2.author_id """
        cursor.execute(query)

        result = []
        for row in cursor:
            autore1 = dizionario_autori[row["id1"]]
            autore2 = dizionario_autori[row["id2"]]
            c = Collaboration(autore1, autore2, row["p"])
            result.append(c)

        return result



    @staticmethod
    def read_all_authorships():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """SELECT publication_id, author_id FROM authorship"""
        cursor.execute(query)

        result = []
        for row in cursor:
            result.append(row)

        return result



    # Funzione aggiunta per gestire le verifiche richieste nella ricerca del cammino massimo
    @staticmethod
    def read_all_author_countries():
        conn = DBConnect.get_connection()
        cursor = conn.cursor()

        cursor.execute("""SELECT DISTINCT ai.author_id, i.country_code
                FROM authorship_institutions AS ai, institutions AS i
                WHERE i.institution_id = ai.institution_id """)

        paesi_per_autore = {}

        for author_id, country_code in cursor:
            if author_id not in paesi_per_autore:
                paesi_per_autore[author_id] = set()

            paesi_per_autore[author_id].add(country_code)

        cursor.close()
        conn.close()

        return paesi_per_autore