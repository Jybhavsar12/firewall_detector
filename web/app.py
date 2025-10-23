#!/usr/bin/env python3
"""Flask web application"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'firewall-detector-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    target = request.json.get('target')
    return jsonify({"status": "started", "target": target})

if __name__ == '__main__':
    socketio.run(app, debug=True)
