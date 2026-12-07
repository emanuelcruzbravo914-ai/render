import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'clave_secreta_chimal'

UPLOAD_FOLDER = os.path.join('static', 'certificados')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def init_db():
    conn = sqlite3.connect('deportes.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS horarios (id INTEGER PRIMARY KEY AUTOINCREMENT, deporte TEXT, dias TEXT, hora TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS torneos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, deporte TEXT, fecha TEXT, descripcion TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS inscripciones (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, edad TEXT, telefono TEXT, deporte TEXT, certificado TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS opiniones (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, comentario TEXT)')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ubicacion')
def ubicacion():
    return render_template('ubicacion.html')

@app.route('/horarios')
def horarios():
    conn = sqlite3.connect('deportes.db')
    conn.row_factory = sqlite3.Row
    datos = conn.execute('SELECT * FROM horarios').fetchall()
    conn.close()
    return render_template('horarios.html', horarios=datos)

@app.route('/dis_tall')
def dis_tall():
    return render_template('dis_tall.html')

@app.route('/torn_comp')
def torn_comp():
    conn = sqlite3.connect('deportes.db')
    conn.row_factory = sqlite3.Row
    datos = conn.execute('SELECT * FROM torneos').fetchall()
    conn.close()
    return render_template('torn_comp.html', torneos=datos)

@app.route('/inscripcion')
def inscripcion():
    return render_template('inscripcion.html')

@app.route('/inscribir', methods=['POST'])
def inscribir():
    nombre = request.form['nombre']
    edad = request.form['edad']
    telefono = request.form['telefono']
    deporte = request.form['deporte']
    archivo = request.files['certificado']
    nombre_archivo = ''
    if archivo and archivo.filename != '':
        nombre_archivo = secure_filename(archivo.filename)
        archivo.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_archivo))
    conn = sqlite3.connect('deportes.db')
    conn.execute('INSERT INTO inscripciones (nombre, edad, telefono, deporte, certificado) VALUES (?, ?, ?, ?, ?)',
                 (nombre, edad, telefono, deporte, nombre_archivo))
    conn.commit()
    conn.close()
    return render_template('inscripcion.html', exito=True)

@app.route('/opinion', methods=['GET', 'POST'])
def opinion():
    if request.method == 'POST':
        nombre = request.form['nombre']
        comentario = request.form['comentario']
        conn = sqlite3.connect('deportes.db')
        conn.execute('INSERT INTO opiniones (nombre, comentario) VALUES (?, ?)', (nombre, comentario))
        conn.commit()
        conn.close()
        return render_template('opinion.html', exito=True)
    return render_template('opinion.html')

@app.route('/login', methods=['POST'])
def login():
    if request.form['usuario'] == 'admin' and request.form['password'] == 'admin1234':
        session['admin'] = True
        return redirect(url_for('admin'))
    return render_template('index.html', error=True)

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.row_factory = sqlite3.Row
    horarios = conn.execute('SELECT * FROM horarios').fetchall()
    torneos = conn.execute('SELECT * FROM torneos').fetchall()
    inscripciones = conn.execute('SELECT * FROM inscripciones').fetchall()
    opiniones = conn.execute('SELECT * FROM opiniones').fetchall()
    conn.close()
    return render_template('admin.html', horarios=horarios, torneos=torneos, inscripciones=inscripciones, opiniones=opiniones)

@app.route('/agregar_horario', methods=['POST'])
def agregar_horario():
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('INSERT INTO horarios (deporte, dias, hora) VALUES (?, ?, ?)',
                 (request.form['deporte'], request.form['dias'], request.form['hora']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/eliminar_horario/<int:id>')
def eliminar_horario(id):
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('DELETE FROM horarios WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/agregar_torneo', methods=['POST'])
def agregar_torneo():
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('INSERT INTO torneos (nombre, deporte, fecha, descripcion) VALUES (?, ?, ?, ?)',
                 (request.form['nombre'], request.form['deporte'], request.form['fecha'], request.form['descripcion']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/eliminar_torneo/<int:id>')
def eliminar_torneo(id):
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('DELETE FROM torneos WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/eliminar_inscripcion/<int:id>')
def eliminar_inscripcion(id):
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('DELETE FROM inscripciones WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/eliminar_opinion/<int:id>')
def eliminar_opinion(id):
    if not session.get('admin'):
        return redirect(url_for('index'))
    conn = sqlite3.connect('deportes.db')
    conn.execute('DELETE FROM opiniones WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)