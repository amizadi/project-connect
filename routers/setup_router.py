# routes/setup.py
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
import json
import psycopg2

router = APIRouter()

CONFIG_FILE = "config/database.json"

@router.get("/setup-database", response_class=HTMLResponse)
async def get_db_form():
    return """
    <html>
      <head>
        <title>Database Setup</title>
        <style>
            body { font-family: Arial, sans-serif; background: #f9fafb; display: flex; justify-content: center; align-items: center; height: 100vh; }
            form { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            input { display: block; width: 100%; padding: 10px; margin-bottom: 10px; border-radius: 8px; border: 1px solid #ccc; }
            button { background: #2563eb; color: white; border: none; padding: 10px 15px; border-radius: 8px; cursor: pointer; }
            button:hover { background: #1d4ed8; }
        </style>
      </head>
      <body>
        <form method="post">
          <h2>⚙️ تنظیمات دیتابیس</h2>
          <input name="host" placeholder="Host" required />
          <input name="port" placeholder="Port" value="5432" required />
          <input name="user" placeholder="User" required />
          <input name="password" placeholder="Password" type="password" required />
          <input name="database" placeholder="Database Name" required />
          <button type="submit">ثبت و اتصال</button>
        </form>
      </body>
    </html>
    """

@router.post("/setup-database")
async def save_db_form(
    host: str = Form(...),
    port: str = Form(...),
    user: str = Form(...),
    password: str = Form(...),
    database: str = Form(...)
):
    config = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database
    }
    # ذخیره در JSON
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

    # تست اتصال
    try:
        conn = psycopg2.connect(
            host=host, port=port, user=user, password=password, dbname=database
        )
        conn.close()
        status = "✅ اطلاعات دریافت شد<br>✅ اتصال موفق<br>✅ نرم‌افزار آماده است"
    except Exception as e:
        status = f"✅ اطلاعات دریافت شد<br>❌ اتصال ناموفق: {str(e)}"

    return HTMLResponse(f"""
    <html>
      <body style="font-family: Arial; background:#f9fafb; display:flex; justify-content:center; align-items:center; height:100vh;">
        <div style="background:white; padding:20px; border-radius:12px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
          <h2>نتیجه:</h2>
          <p>{status}</p>
          <a href="/">بازگشت به صفحه اصلی</a>
        </div>
      </body>
    </html>
    """)
