import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
BASE_DATOS = "deportes.db"

conexion = sqlite3.connect(BASE_DATOS)
cursor = conexion.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS horarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        deporte TEXT,
        dias TEXT,
        hora TEXT
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS torneos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        deporte TEXT,
        fecha TEXT,
        descripcion TEXT
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        edad TEXT,
        telefono TEXT,
        deporte TEXT,
        certificado TEXT
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS opiniones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        comentario TEXT
    )
    """
)

conexion.commit()
cursor.close()
conexion.close()


# --- PÁGINAS PÚBLICAS ---

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/ubicacion", methods=["GET"])
def ubicacion():
    return render_template("ubicacion.html")


@app.route("/salud", methods=["GET"])
def salud():
    return render_template("salud.html")


@app.route("/dis_tall", methods=["GET"])
def dis_tall():
    return render_template("dis_tall.html")


@app.route("/horarios", methods=["GET"])
def horarios():
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM horarios ORDER BY id DESC")
    lista_horarios = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("horarios.html", horarios=lista_horarios)


@app.route("/torn_comp", methods=["GET"])
@app.route("/torneos", methods=["GET"])
def torneos():
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM torneos ORDER BY id DESC")
    lista_torneos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("torn_comp.html", torneos=lista_torneos)


# --- INSCRIPCIONES ---

@app.route("/inscribir", methods=["GET"])
@app.route("/inscripcion", methods=["GET"])
def mostrar_inscripcion():
    mensaje = request.args.get("mensaje", "")
    return render_template("inscripcion.html", mensaje=mensaje)


@app.route("/inscribir", methods=["POST"])
@app.route("/inscripcion", methods=["POST"])
def guardar_inscripcion():
    nombre = request.form.get("nombre")
    edad = request.form.get("edad")
    telefono = request.form.get("telefono")
    deporte = request.form.get("deporte")

    archivo = request.files.get("certificado")
    nombre_archivo = ""
    if archivo and archivo.filename != "":
        nombre_archivo = archivo.filename
        archivo.save("static/certificados/" + nombre_archivo)

    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute(
        """
        INSERT INTO inscripciones (nombre, edad, telefono, deporte, certificado)
        VALUES (?, ?, ?, ?, ?)
        """,
        (nombre, edad, telefono, deporte, nombre_archivo),
    )
    conexion.commit()
    cursor.close()
    conexion.close()

    return redirect(url_for("mostrar_inscripcion", mensaje="Inscripción guardada correctamente."))


# --- OPINIONES ---

@app.route("/opinion", methods=["GET"])
def mostrar_opinion():
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM opiniones ORDER BY id DESC")
    opiniones_guardadas = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("opinion.html", opiniones=opiniones_guardadas)


@app.route("/opinion", methods=["POST"])
@app.route("/enviar_opinion", methods=["POST"])
def guardar_opinion():
    nombre = request.form.get("nombre") or "Anónimo"
    comentario = request.form.get("comentario")

    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO opiniones (nombre, comentario) VALUES (?, ?)",
        (nombre, comentario),
    )
    conexion.commit()
    cursor.close()
    conexion.close()

    return redirect(url_for("mostrar_opinion"))


# --- INICIO Y CIERRE DE SESIÓN ---

@app.route("/login", methods=["POST"])
def login():
    usuario = request.form.get("usuario")
    password = request.form.get("password")

    if usuario == "admin" and password == "1234":
        return redirect(url_for("admin"))

    return redirect(url_for("index"))


@app.route("/logout", methods=["GET"])
def logout():
    return redirect(url_for("index"))


# --- PANEL DE ADMINISTRADOR ---

@app.route("/admin", methods=["GET"])
def admin():
    conexion = sqlite3.connect(BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM horarios ORDER BY id DESC")
    horarios = cursor.fetchall()

    cursor.execute("SELECT * FROM torneos ORDER BY id DESC")
    torneos = cursor.fetchall()

    cursor.execute("SELECT * FROM inscripciones ORDER BY id DESC")
    inscripciones = cursor.fetchall()

    cursor.execute("SELECT * FROM opiniones ORDER BY id DESC")
    opiniones = cursor.fetchall()

    cursor.close()
    conexion.close()

    return render_template(
        "admin.html",
        horarios=horarios,
        torneos=torneos,
        inscripciones=inscripciones,
        opiniones=opiniones,
    )


@app.route("/agregar_horario", methods=["POST"])
def agregar_horario():
    deporte = request.form.get("deporte")
    dias = request.form.get("dias")
    hora = request.form.get("hora")

    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO horarios (deporte, dias, hora) VALUES (?, ?, ?)",
        (deporte, dias, hora),
    )
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))


@app.route("/eliminar_horario/<int:id>", methods=["GET", "POST"])
def eliminar_horario(id):
    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM horarios WHERE id = ?", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))


@app.route("/agregar_torneo", methods=["POST"])
def agregar_torneo():
    nombre = request.form.get("nombre")
    deporte = request.form.get("deporte")
    fecha = request.form.get("fecha")
    descripcion = request.form.get("descripcion")

    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO torneos (nombre, deporte, fecha, descripcion) VALUES (?, ?, ?, ?)",
        (nombre, deporte, fecha, descripcion),
    )
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))


@app.route("/eliminar_torneo/<int:id>", methods=["GET", "POST"])
def eliminar_torneo(id):
    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM torneos WHERE id = ?", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))

 
@app.route("/eliminar_inscripcion/<int:id>", methods=["GET", "POST"])
def eliminar_inscripcion(id):
    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM inscripciones WHERE id = ?", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))


@app.route("/eliminar_opinion/<int:id>", methods=["GET", "POST"])
def eliminar_opinion(id):
    conexion = sqlite3.connect(BASE_DATOS)
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM opiniones WHERE id = ?", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    return redirect(url_for("admin"))

# ejecutar aplicacion
if __name__ == "__main__":

    app.run(debug=True)