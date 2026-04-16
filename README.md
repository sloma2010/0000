# 0000 API

A simple REST API built with Flask. Full CRUD operations with optional API Key authentication.

**واجهة برمجة تطبيقات بسيطة مبنية بـ Flask. عمليات CRUD كاملة مع مصادقة اختيارية بـ API Key.**

---

## Quick Start | البداية السريعة

### 1. Install Dependencies | تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### 2. Configure (Optional) | الإعدادات (اختياري)

```bash
cp .env.example .env
# Edit .env to set your API_KEY (leave empty to disable auth)
```

### 3. Run the Server | تشغيل السيرفر

```bash
python app.py
```

The API will start at `http://localhost:5000`

---

## API Endpoints | نقاط الوصول

| Method   | Endpoint           | Description                     |
|----------|--------------------|---------------------------------|
| `GET`    | `/`                | Health check                    |
| `GET`    | `/api`             | API documentation (interactive) |
| `GET`    | `/api/items`       | Get all items                   |
| `GET`    | `/api/items/<id>`  | Get item by ID                  |
| `POST`   | `/api/items`       | Create new item                 |
| `PUT`    | `/api/items/<id>`  | Update item                     |
| `DELETE` | `/api/items/<id>`  | Delete item                     |

---

## Usage Examples | أمثلة الاستخدام

### Without API Key (default) | بدون مفتاح API

```bash
# Get all items | جيب كل العناصر
curl http://localhost:5000/api/items

# Get item by ID | جيب عنصر بالـ ID
curl http://localhost:5000/api/items/1

# Create item | أضف عنصر جديد
curl -X POST http://localhost:5000/api/items \
  -H "Content-Type: application/json" \
  -d '{"name": "My Item", "description": "A test item", "price": 25.0}'

# Update item | عدّل عنصر
curl -X PUT http://localhost:5000/api/items/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Updated Name", "price": 99.0}'

# Delete item | احذف عنصر
curl -X DELETE http://localhost:5000/api/items/1
```

### With API Key | مع مفتاح API

If you set `API_KEY` in `.env`, include it in requests:

```bash
# Via header (recommended)
curl -H "X-API-Key: your-secret-key" http://localhost:5000/api/items

# Via query parameter
curl "http://localhost:5000/api/items?api_key=your-secret-key"
```

### Using JavaScript (fetch) | استخدام JavaScript

```javascript
// Get all items
const response = await fetch('http://localhost:5000/api/items', {
  headers: {
    'X-API-Key': 'your-api-key'  // only if API_KEY is set
  }
});
const data = await response.json();
console.log(data);

// Create item
const newItem = await fetch('http://localhost:5000/api/items', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': 'your-api-key'  // only if API_KEY is set
  },
  body: JSON.stringify({
    name: 'New Item',
    description: 'Created via JS',
    price: 15.0
  })
});
console.log(await newItem.json());
```

### Using Python (requests) | استخدام Python

```python
import requests

BASE_URL = "http://localhost:5000"
HEADERS = {
    "X-API-Key": "your-api-key",  # only if API_KEY is set
    "Content-Type": "application/json"
}

# Get all items
response = requests.get(f"{BASE_URL}/api/items", headers=HEADERS)
print(response.json())

# Create item
response = requests.post(f"{BASE_URL}/api/items", headers=HEADERS, json={
    "name": "New Item",
    "price": 25.0
})
print(response.json())
```

---

## Common Errors & Solutions | الأخطاء الشائعة وحلولها

### 401 - Missing API Key | مفتاح API مفقود
```json
{"error": "Missing API key"}
```
**Solution:** Add `X-API-Key` header or `?api_key=` query parameter.

**الحل:** أضف الـ API Key في الـ header أو كـ query parameter.

### 403 - Invalid API Key | مفتاح API خاطئ
```json
{"error": "Invalid API key"}
```
**Solution:** Check that your API key matches the one in `.env`.

**الحل:** تأكد إن الـ API Key بتاعك هو نفسه اللي في ملف `.env`.

### 400 - Bad Request | طلب غلط
```json
{"error": "Bad Request", "message": "لازم تبعت البيانات كـ JSON"}
```
**Solution:** Make sure you include `Content-Type: application/json` header and send valid JSON.

**الحل:** تأكد إنك بتبعت `Content-Type: application/json` في الـ header والبيانات JSON صحيح.

### 404 - Not Found | مش موجود
```json
{"error": "Not Found"}
```
**Solution:** Check the URL path. Visit `/api` for available endpoints.

**الحل:** تأكد من الـ URL. زور `/api` لرؤية الـ endpoints المتاحة.

---

## Disable Authentication | إلغاء المصادقة

To run the API **without** authentication, simply don't set `API_KEY` in your `.env` file (or remove it). The API will work without any keys.

لتشغيل الـ API **بدون** مصادقة، بس متحطش `API_KEY` في ملف `.env` أو امسحها. الـ API هيشتغل من غير أي مفاتيح.

---

## Production Deployment | النشر على الإنتاج

```bash
pip install gunicorn
gunicorn app:app --bind 0.0.0.0:5000 --workers 4
```
