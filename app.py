from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import json
import os

app = Flask(__name__, static_folder='.')
CORS(app)

NEWS_FILE = 'news.json'


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)


@app.route('/api/news', methods=['GET'])
def get_news():
    """API для получения всех новостей"""
    try:
        if os.path.exists(NEWS_FILE):
            with open(NEWS_FILE, 'r', encoding='utf-8') as f:
                news = json.load(f)
                return jsonify(news)
        else:
            return jsonify([])
    except Exception as e:
        print(f"Ошибка при загрузке новостей: {e}")
        return jsonify([]), 500


@app.route('/api/article/<int:article_id>', methods=['GET'])
def get_article(article_id):
    """API для получения полной статьи по ID"""
    try:
        if os.path.exists(NEWS_FILE):
            with open(NEWS_FILE, 'r', encoding='utf-8') as f:
                news = json.load(f)
                for article in news:
                    if article.get('id') == article_id:
                        return jsonify(article)
                return jsonify({'error': 'Статья не найдена'}), 404
        else:
            return jsonify({'error': 'База данных не найдена'}), 404
    except Exception as e:
        print(f"Ошибка при загрузке статьи: {e}")
        return jsonify({'error': 'Ошибка сервера'}), 500


if __name__ == '__main__':
    if not os.path.exists(NEWS_FILE):
        with open(NEWS_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False, indent=4)

    print("🌐 Сервер запущен на http://localhost:5000")
    app.run(debug=True, use_reloader=False)