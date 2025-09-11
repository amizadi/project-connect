# routes/setup.py
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
import json
import os
import psycopg2
from psycopg2 import OperationalError

router = APIRouter()

CONFIG_FILE = "config/database.json"

# 📌 مطمئن شدن از وجود پوشه config
os.makedirs("config", exist_ok=True)

@router.get("/setup-database", response_class=HTMLResponse)
async def get_db_form():
    return """
    <html>
      <head>
        <title>Database Setup</title>
        <style>
            body {
                font-family: Tahoma, sans-serif;
                background: #f3f4f6;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
            }
            form {
                background: white;
                padding: 25px 30px;
                border-radius: 15px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                width: 320px;
            }
            input {
                display: block;
                width: 100%;
                padding: 10px;
                margin-bottom: 12px;
                border-radius: 8px;
                border: 1px solid #ccc;
                font-size: 14px;
            }
            button {
                width: 100%;
                background: #2563eb;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 10px;
                font-size: 16px;
                cursor: pointer;
                transition: 0.3s;
            }
            button:hover { background: #1d4ed8; }
            h2 { text-align: center; margin-bottom: 20px; color: #1e293b; }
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

@router.post("/setup-database", response_class=HTMLResponse)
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

    # تست اتصال دیتابیس
    step1 = "❌"
    step2 = "❌"
    step3 = "❌"

    # مرحله 1: اطلاعات دریافت شد
    step1 = "✅"

    try:
        conn = psycopg2.connect(
            host=host, port=port, user=user, password=password, dbname=database,
            connect_timeout=5
        )
        conn.close()
        step2 = "✅"
        step3 = "✅"
    except OperationalError as e:
        step2 = f"❌ اتصال ناموفق: {str(e)}"
    except Exception as e:
        step2 = f"❌ خطای غیرمنتظره: {str(e)}"

    # پاسخ HTML با تیک‌های مرحله‌ای
    return HTMLResponse(f"""
    <html>
      <head>
        <title>Database Setup Result</title>
        <style>
            body {{
                font-family: Tahoma, sans-serif;
                background: #f3f4f6;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
            }}
            .card {{
                background: white;
                padding: 25px 30px;
                border-radius: 15px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                width: 360px;
                text-align: center;
            }}
            ul {{ list-style: none; padding: 0; }}
            li {{ font-size: 16px; margin: 10px 0; }}
            .success {{ color: green; }}
            .fail {{ color: red; }}
            a {{
                display: inline-block;
                margin-top: 15px;
                text-decoration: none;
                color: white;
                background: #2563eb;
                padding: 10px 20px;
                border-radius: 8px;
                transition: 0.3s;
            }}
            a:hover {{ background: #1d4ed8; }}
        </style>
      </head>
      <body>
        <div class="card">
          <h2>نتیجه:</h2>
          <ul>
            <li class="{ 'success' if step1 == '✅' else 'fail' }">اطلاعات دریافت شد: {step1}</li>
            <li class="{ 'success' if step2 == '✅' else 'fail' }">اتصال به دیتابیس: {step2}</li>
            <li class="{ 'success' if step3 == '✅' else 'fail' }">نرم‌افزار آماده است: {step3}</li>
          </ul>
          <a href="/">بازگشت به صفحه اصلی</a>
        </div>
      </body>
    </html>
    """)
