import os
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from analyzer import analyze_drawing_bytes

app = FastAPI(title="Проверка чертежей по нормам РК")


def get_api_key() -> str | None:
  key = os.getenv("GEMINI_API_KEY")
  if key:
    return key
  try:
    from google.colab import userdata

    return userdata.get("GEMINI_API_KEY")
  except Exception:
    return None


@app.get("/", response_class=HTMLResponse)
def show_page():
  with open("index.html", "r", encoding="utf-8") as f:
    return f.read()


@app.post("/api/check")
async def check_drawing(file: UploadFile = File(...), notes: str = Form("")):
  api_key = get_api_key()
  if not api_key:
    return JSONResponse(
        status_code=500,
        content={"error": "Не задан GEMINI_API_KEY в переменных окружения."},
    )

  image_bytes = await file.read()
  if not image_bytes:
    return JSONResponse(
        status_code=400,
        content={"error": "Файл чертежа пустой или не передан."},
    )

  result = analyze_drawing_bytes(image_bytes, api_key=api_key, notes=notes)
  return result
