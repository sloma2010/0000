import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

API_KEY = os.getenv("API_KEY")

items_db = [
    {"id": 1, "name": "Item 1", "description": "First item", "price": 10.0},
    {"id": 2, "name": "Item 2", "description": "Second item", "price": 20.0},
    {"id": 3, "name": "Item 3", "description": "Third item", "price": 30.0},
]
_next_id = 4


def require_api_key(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if not API_KEY:
            return f(*args, **kwargs)

        key = request.headers.get("X-API-Key") or request.args.get("api_key")
        if not key:
            return jsonify({
                "error": "Missing API key",
                "message": "أضف الـ API Key في الـ header باسم X-API-Key أو كـ query parameter باسم api_key",
                "example": "curl -H 'X-API-Key: your-key' http://localhost:5000/api/items",
            }), 401
        if key != API_KEY:
            return jsonify({
                "error": "Invalid API key",
                "message": "الـ API Key غلط، تأكد إنك بتستخدم المفتاح الصح",
            }), 403
        return f(*args, **kwargs)

    return decorated


@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "Not Found",
        "message": "الـ endpoint ده مش موجود. استخدم GET /api لرؤية كل الـ endpoints المتاحة",
        "available_endpoints": "GET /api",
    }), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({
        "error": "Method Not Allowed",
        "message": "الـ HTTP method ده مش مسموح بيه على الـ endpoint ده",
    }), 405


@app.errorhandler(500)
def internal_error(e):
    return jsonify({
        "error": "Internal Server Error",
        "message": "حصل خطأ في السيرفر، حاول تاني",
    }), 500


# ── Health Check ──────────────────────────────────────────────

@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "API is running! Visit /api for docs.",
    })


# ── API Documentation ────────────────────────────────────────

@app.route("/api", methods=["GET"])
def api_docs():
    base = request.host_url.rstrip("/")
    return jsonify({
        "message": "مرحبا! دي الـ endpoints المتاحة 👋",
        "endpoints": [
            {
                "method": "GET",
                "path": "/api/items",
                "description": "Get all items – جيب كل العناصر",
                "auth": "API Key required" if API_KEY else "No auth needed",
                "example": f"curl {base}/api/items",
            },
            {
                "method": "GET",
                "path": "/api/items/<id>",
                "description": "Get item by ID – جيب عنصر بالـ ID",
                "auth": "API Key required" if API_KEY else "No auth needed",
                "example": f"curl {base}/api/items/1",
            },
            {
                "method": "POST",
                "path": "/api/items",
                "description": "Create a new item – أضف عنصر جديد",
                "auth": "API Key required" if API_KEY else "No auth needed",
                "body": {"name": "string (required)", "description": "string", "price": "number"},
                "example": f'curl -X POST {base}/api/items -H "Content-Type: application/json" -d \'{{"name":"New Item","price":15}}\'',
            },
            {
                "method": "PUT",
                "path": "/api/items/<id>",
                "description": "Update an item – عدّل عنصر",
                "auth": "API Key required" if API_KEY else "No auth needed",
                "body": {"name": "string", "description": "string", "price": "number"},
                "example": f'curl -X PUT {base}/api/items/1 -H "Content-Type: application/json" -d \'{{"name":"Updated"}}\'',
            },
            {
                "method": "DELETE",
                "path": "/api/items/<id>",
                "description": "Delete an item – احذف عنصر",
                "auth": "API Key required" if API_KEY else "No auth needed",
                "example": f"curl -X DELETE {base}/api/items/1",
            },
        ],
        "authentication": {
            "header": "X-API-Key: your-api-key",
            "query_param": "?api_key=your-api-key",
            "note": "Set API_KEY in .env to enable authentication" if not API_KEY else "API Key authentication is enabled",
        },
        "common_errors": {
            "401": "Missing API Key – لازم تبعت الـ API Key",
            "403": "Invalid API Key – الـ API Key غلط",
            "404": "Resource not found – المورد مش موجود",
            "400": "Bad request / invalid data – البيانات غلط",
        },
    })


# ── CRUD Endpoints ────────────────────────────────────────────

@app.route("/api/items", methods=["GET"])
@require_api_key
def get_items():
    return jsonify({"data": items_db, "count": len(items_db)})


@app.route("/api/items/<int:item_id>", methods=["GET"])
@require_api_key
def get_item(item_id):
    item = next((i for i in items_db if i["id"] == item_id), None)
    if not item:
        return jsonify({
            "error": "Not Found",
            "message": f"العنصر بـ ID {item_id} مش موجود",
        }), 404
    return jsonify({"data": item})


@app.route("/api/items", methods=["POST"])
@require_api_key
def create_item():
    global _next_id

    if not request.is_json:
        return jsonify({
            "error": "Bad Request",
            "message": "لازم تبعت البيانات كـ JSON. أضف header: Content-Type: application/json",
            "example": 'curl -X POST /api/items -H "Content-Type: application/json" -d \'{"name":"Test"}\'',
        }), 400

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({
            "error": "Bad Request",
            "message": "الـ JSON مش صحيح. تأكد إن الفورمات سليم",
        }), 400

    if "name" not in data or not data["name"]:
        return jsonify({
            "error": "Validation Error",
            "message": "الحقل 'name' مطلوب ومش ممكن يكون فاضي",
            "required_fields": ["name"],
            "optional_fields": ["description", "price"],
        }), 400

    new_item = {
        "id": _next_id,
        "name": data["name"],
        "description": data.get("description", ""),
        "price": float(data["price"]) if "price" in data else 0.0,
    }

    try:
        if "price" in data:
            new_item["price"] = float(data["price"])
    except (ValueError, TypeError):
        return jsonify({
            "error": "Validation Error",
            "message": "الـ price لازم يكون رقم",
        }), 400

    _next_id += 1
    items_db.append(new_item)
    return jsonify({"data": new_item, "message": "تم إنشاء العنصر بنجاح"}), 201


@app.route("/api/items/<int:item_id>", methods=["PUT"])
@require_api_key
def update_item(item_id):
    item = next((i for i in items_db if i["id"] == item_id), None)
    if not item:
        return jsonify({
            "error": "Not Found",
            "message": f"العنصر بـ ID {item_id} مش موجود",
        }), 404

    if not request.is_json:
        return jsonify({
            "error": "Bad Request",
            "message": "لازم تبعت البيانات كـ JSON",
        }), 400

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({
            "error": "Bad Request",
            "message": "الـ JSON مش صحيح",
        }), 400

    if "price" in data:
        try:
            data["price"] = float(data["price"])
        except (ValueError, TypeError):
            return jsonify({
                "error": "Validation Error",
                "message": "الـ price لازم يكون رقم",
            }), 400

    if "name" in data:
        item["name"] = data["name"]
    if "description" in data:
        item["description"] = data["description"]
    if "price" in data:
        item["price"] = data["price"]

    return jsonify({"data": item, "message": "تم تعديل العنصر بنجاح"})


@app.route("/api/items/<int:item_id>", methods=["DELETE"])
@require_api_key
def delete_item(item_id):
    global items_db
    item = next((i for i in items_db if i["id"] == item_id), None)
    if not item:
        return jsonify({
            "error": "Not Found",
            "message": f"العنصر بـ ID {item_id} مش موجود",
        }), 404

    items_db = [i for i in items_db if i["id"] != item_id]
    return jsonify({"message": f"تم حذف العنصر بـ ID {item_id} بنجاح"})


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "true").lower() == "true"
    print(f"\n🚀 API running at http://{host}:{port}")
    print(f"📖 API docs at http://{host}:{port}/api\n")
    app.run(host=host, port=port, debug=debug)
