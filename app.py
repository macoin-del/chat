import ipaddress
import socket
from urllib.parse import urlparse
import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
TIMEOUT = (10, 55)

def safe_base_url(value):
    value = (value or "").strip().rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Base URL должен начинаться с https://")
    if parsed.hostname == "localhost":
        raise ValueError("Локальные адреса не разрешены.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
        for item in addresses:
            if not ipaddress.ip_address(item[4][0]).is_global:
                raise ValueError("Base URL должен указывать на публичный сервер.")
    except socket.gaierror:
        raise ValueError("Не удалось найти сервер Base URL.")
    return value

def auth_headers(key):
    if not key or not key.strip():
        raise ValueError("Введи API Key в настройках.")
    return {"Authorization": "Bearer " + key.strip(), "Content-Type": "application/json", "Accept": "application/json"}

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"ok": True, "service": "ChatFlowsAI Web"})

@app.post("/api/start")
def start_response():
    data = request.get_json(silent=True) or {}
    try:
        base = safe_base_url(data.get("base_url"))
        headers = auth_headers(data.get("api_key"))
        body = data.get("body") or {}
        if not body.get("model") or not body.get("input"):
            return jsonify({"error": "Нужны model и input."}), 400
        body["background"] = True
        response = requests.post(base + "/responses", headers=headers, json=body, timeout=TIMEOUT)
        return (response.content, response.status_code, {"Content-Type": response.headers.get("Content-Type", "application/json")})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except requests.Timeout:
        return jsonify({"error": "Тайм-аут при создании фоновой задачи. Проверь поддержку background=true у API-шлюза."}), 504
    except requests.RequestException as exc:
        return jsonify({"error": "Не удалось связаться с API: " + str(exc)}), 502

@app.post("/api/poll")
def poll_response():
    data = request.get_json(silent=True) or {}
    response_id = (data.get("response_id") or "").strip()
    if not response_id or len(response_id) > 200 or "/" in response_id:
        return jsonify({"error": "Некорректный ID задачи."}), 400
    try:
        base = safe_base_url(data.get("base_url"))
        headers = auth_headers(data.get("api_key"))
        response = requests.get(base + "/responses/" + response_id, headers=headers, timeout=TIMEOUT)
        return (response.content, response.status_code, {"Content-Type": response.headers.get("Content-Type", "application/json")})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except requests.Timeout:
        return jsonify({"error": "Тайм-аут при проверке задачи. Повтори попытку."}), 504
    except requests.RequestException as exc:
        return jsonify({"error": "Не удалось проверить задачу: " + str(exc)}), 502

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "Запрос слишком большой."}), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
