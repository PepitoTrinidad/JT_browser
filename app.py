from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
import os
import json
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')

# Configuración
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'webm', 'mp3', 'wav', 'ogg'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500 MB

# Crear carpetas
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'wallpapers'), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'search_bg'), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'music'), exist_ok=True)

DATA_FILE = 'jt_browser_data.json'

# Cargar/guardar datos
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return get_default_data()
    return get_default_data()

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_default_data():
    return {
        "bg_color": "#0f0f0f",
        "text_color": "#00ffcc",
        "search_width": 85,
        "favorites": [],
        "wallpaper_path": None,
        "search_bg_path": None,
        "music_files": []
    }

# Rutas principales
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

# API - Obtener configuración
@app.route('/api/settings', methods=['GET'])
def get_settings():
    data = load_data()
    return jsonify(data)

# API - Guardar configuración
@app.route('/api/settings', methods=['POST'])
def save_settings():
    data = load_data()
    new_data = request.json
    
    data.update({
        "bg_color": new_data.get("bg_color", data["bg_color"]),
        "text_color": new_data.get("text_color", data["text_color"]),
        "search_width": new_data.get("search_width", data["search_width"]),
        "favorites": new_data.get("favorites", data["favorites"])
    })
    
    save_data(data)
    return jsonify({"status": "success", "message": "Configuración guardada"})

# Subida de archivos
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/upload/wallpaper', methods=['POST'])
def upload_wallpaper():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = str(uuid.uuid4()) + "_" + secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, 'wallpapers', filename)
        file.save(filepath)
        
        data = load_data()
        data['wallpaper_path'] = f"/uploads/wallpapers/{filename}"
        save_data(data)
        
        return jsonify({"success": True, "path": data['wallpaper_path']})
    
    return jsonify({"error": "File type not allowed"}), 400

@app.route('/api/upload/search-bg', methods=['POST'])
def upload_search_bg():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    
    file = request.files['file']
    if file and allowed_file(file.filename):
        filename = str(uuid.uuid4()) + "_" + secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, 'search_bg', filename)
        file.save(filepath)
        
        data = load_data()
        data['search_bg_path'] = f"/uploads/search_bg/{filename}"
        save_data(data)
        
        return jsonify({"success": True, "path": data['search_bg_path']})
    
    return jsonify({"error": "File type not allowed"}), 400

@app.route('/api/upload/music', methods=['POST'])
def upload_music():
    if 'files' not in request.files:
        return jsonify({"error": "No files"}), 400
    
    files = request.files.getlist('files')
    data = load_data()
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = str(uuid.uuid4()) + "_" + secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, 'music', filename)
            file.save(filepath)
            data['music_files'].append({
                "name": file.filename,
                "path": f"/uploads/music/{filename}"
            })
    
    save_data(data)
    return jsonify({"success": True, "music_files": data['music_files']})

# Favoritos
@app.route('/api/favorites', methods=['POST'])
def add_favorite():
    data = load_data()
    fav = request.json
    data['favorites'].append({
        "id": str(uuid.uuid4()),
        "title": fav.get("title", "Página sin título"),
        "url": fav.get("url")
    })
    save_data(data)
    return jsonify({"status": "success"})

@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    data = load_data()
    return jsonify(data['favorites'])

@app.route('/api/favorites/<fid>', methods=['DELETE'])
def delete_favorite(fid):
    data = load_data()
    data['favorites'] = [f for f in data['favorites'] if f.get("id") != fid]
    save_data(data)
    return jsonify({"status": "success"})

# Reset
@app.route('/api/reset', methods=['POST'])
def reset_all():
    default = get_default_data()
    save_data(default)
    # Eliminar archivos subidos (opcional)
    return jsonify({"status": "success", "message": "Todo reseteado"})

# Servir archivos subidos
@app.route('/uploads/<path:path>')
def send_upload(path):
    return send_from_directory(UPLOAD_FOLDER, path)

if __name__ == '__main__':
    print("🚀 JT_Browser iniciando...")
    print("🌐 Abre en tu navegador: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)