
# scripts/generar_hashes_usuarios.py
from conexion.conexionBD import connectionBD
from werkzeug.security import generate_password_hash

def es_hash(valor):
    if not valor:
        return False
    return valor.startswith("$") or valor.startswith("pbkdf2")

def main():
    conn = connectionBD()
    cursor = conn.cursor(dictionary=True)

    # Obtener usuarios que no tengan hash real (se asume que hashes empiezan con $ o 'pbkdf2')
    cursor.execute("SELECT id_usuario, cedula, contrasena_hash FROM usuarios")
    rows = cursor.fetchall()

    updates = []
    for r in rows:
        cur_val = r.get('contrasena_hash') or ''
        if not es_hash(cur_val):
            # generar hash nuevo (usa pbkdf2:sha256 por defecto)
            nuevo_hash = generate_password_hash(cur_val) if cur_val else generate_password_hash(r['cedula'])
            updates.append((nuevo_hash, r['id_usuario'], r['cedula']))

    if not updates:
        print("No se encontraron contraseñas a actualizar (todos parecen ser hashes).")
        cursor.close()
        conn.close()
        return

    # Mostrar resumen
    print("Se actualizarán las siguientes filas (id_usuario, cedula):")
    for u in updates:
        print(" -", u[1], u[2])

    confirm = input("¿Deseas continuar y actualizar estas contraseñas en la BD? (s/N): ").lower()
    if confirm != 's':
        print("Operación cancelada.")
        cursor.close()
        conn.close()
        return

    # Hacer updates
    for nuevo_hash, id_user, cedula in updates:
        cursor.execute("UPDATE usuarios SET contrasena_hash=%s WHERE id_usuario=%s", (nuevo_hash, id_user))
    conn.commit()
    print(f"Actualizadas {len(updates)} contraseñas.")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
