import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
# from routers import items  Оцю штуку наштампувати для роутерів

app = FastAPI()
# app.include_router(items.router) Цю теж штампувати з усіх сил

@app.get("/ping", response_class = PlainTextResponse)
async def ping():
    return "Hello world!"

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",  # Required for Docker/external access
        port=8080,
        reload=False     # Set True only during local development
    )