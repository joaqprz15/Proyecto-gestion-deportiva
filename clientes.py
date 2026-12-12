#!/usr/bin/env python3
"""App simple de gestión de clientes (consola + SQLite)."""
import sqlite3
import sys

DB = "clientes.db"


def conectar():
    con = sqlite3.connect(DB)
    con.execute(
        """CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT,
            telefono TEXT
        )"""
    )
    return con


def agregar(con):
    nombre = input("Nombre: ").strip()
    if not nombre:
        print("El nombre es obligatorio.")
        return
    email = input("Email: ").strip()
    telefono = input("Teléfono: ").strip()
    con.execute(
        "INSERT INTO clientes (nombre, email, telefono) VALUES (?, ?, ?)",
        (nombre, email, telefono),
    )
    con.commit()
    print("Cliente agregado.")


def listar(con, filtro=""):
    filas = con.execute(
        "SELECT id, nombre, email, telefono FROM clientes "
        "WHERE nombre LIKE ? OR email LIKE ? ORDER BY nombre",
        (f"%{filtro}%", f"%{filtro}%"),
    ).fetchall()
    if not filas:
        print("No hay clientes.")
        return
    print(f"{'ID':<4} {'Nombre':<25} {'Email':<28} {'Teléfono'}")
    print("-" * 70)
    for i, n, e, t in filas:
        print(f"{i:<4} {n:<25} {e or '':<28} {t or ''}")


def buscar(con):
    listar(con, input("Buscar (nombre o email): ").strip())


def editar(con):
    try:
        cid = int(input("ID del cliente a editar: "))
    except ValueError:
        print("ID inválido.")
        return
    fila = con.execute(
        "SELECT nombre, email, telefono FROM clientes WHERE id = ?", (cid,)
    ).fetchone()
    if not fila:
        print("No existe ese cliente.")
        return
    print("(Enter para mantener el valor actual)")
    nombre = input(f"Nombre [{fila[0]}]: ").strip() or fila[0]
    email = input(f"Email [{fila[1]}]: ").strip() or fila[1]
    telefono = input(f"Teléfono [{fila[2]}]: ").strip() or fila[2]
    con.execute(
        "UPDATE clientes SET nombre=?, email=?, telefono=? WHERE id=?",
        (nombre, email, telefono, cid),
    )
    con.commit()
    print("Cliente actualizado.")


def eliminar(con):
    try:
        cid = int(input("ID del cliente a eliminar: "))
    except ValueError:
        print("ID inválido.")
        return
    cur = con.execute("DELETE FROM clientes WHERE id = ?", (cid,))
    con.commit()
    print("Cliente eliminado." if cur.rowcount else "No existe ese cliente.")


MENU = """
=== Gestión de Clientes ===
1. Agregar cliente
2. Listar clientes
3. Buscar cliente
4. Editar cliente
5. Eliminar cliente
0. Salir
"""


def main():
    con = conectar()
    acciones = {"1": agregar, "3": buscar, "4": editar, "5": eliminar}
    while True:
        print(MENU)
        op = input("Opción: ").strip()
        if op == "0":
            break
        elif op == "2":
            listar(con)
        elif op in acciones:
            acciones[op](con)
        else:
            print("Opción no válida.")
    con.close()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nHasta luego.")
        sys.exit(0)
