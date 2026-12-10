from Pratiche.database.DAO import DAO

lista_fasi = DAO.getAllFasi()

for fase in lista_fasi:
    print(fase)
print(len(lista_fasi))

lista_tuple_archi = DAO.getArchi()
for arco in lista_tuple_archi:
    print(arco)