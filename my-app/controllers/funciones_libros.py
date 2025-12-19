
# controllers/funciones_libros.py
from conexion.conexionBD import connectionBD

def lista_librosBD():
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT
                        id_libro,
                        titulo,
                        autor,
                        categoria,
                        editorial,
                        stock
                    FROM libros
                    ORDER BY id_libro DESC
                """)
                libros = cursor.fetchall()

                # convertir categorias de string → lista
                for libro in libros:
                    if libro['categoria']:
                        libro['categoria'] = libro['categoria'].split(',')
                    else:
                        libro['categoria'] = []

                return libros
    except Exception as e:
        print(f"error lista_librosBD: {e}")
        return []



def obtener_libroBD(id_libro):
    try:
        with connectionBD() as conexion:
            with conexion.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT * FROM libros WHERE id_libro=%s", (id_libro,))
                return cursor.fetchone()
    except Exception as e:
        print(f"error obtener_libroBD: {e}")
        return None

def obtener_librosBD():
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            id_libro,
            titulo,
            autor,
            categoria,
            editorial,
            stock
        FROM libros
        ORDER BY id_libro DESC
    """)

    libros = cursor.fetchall()
    conn.close()
    return libros



def actualizar_libroBD(id_libro, titulo, autor, categoria, editorial, stock):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = """
                    UPDATE libros
                    SET titulo=%s,
                        autor=%s,
                        categoria=%s,
                        editorial=%s,
                        stock=%s
                    WHERE id_libro=%s
                """
                cursor.execute(sql, (
                    titulo,
                    autor,
                    categoria,
                    editorial,
                    stock,
                    id_libro
                ))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print(f"error actualizar_libroBD: {e}")
        return None




def eliminar_libroBD(id_libro):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("DELETE FROM libros WHERE id_libro=%s", (id_libro,))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print(f"error eliminar_libroBD: {e}")
        return None

def crear_libroBD(titulo, autor, categoria, editorial, stock):
    try:
        with connectionBD() as conexion:
            with conexion.cursor() as cursor:
                sql = """
                    INSERT INTO libros
                    (titulo, autor, categoria, editorial, stock)
                    VALUES (%s,%s,%s,%s,%s)
                """
                cursor.execute(sql, (
                    titulo,
                    autor,
                    categoria,  # ← YA ES STRING
                    editorial if editorial else None,
                    stock
                ))
                conexion.commit()
                return cursor.rowcount
    except Exception as e:
        print(f"error crear_libroBD: {e}")
        return None


