from dotenv import load_dotenv
load_dotenv()

import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


from routes import root, tournament  # <-- Додали tournament сюди

app = FastAPI()
app.include_router(root.router)
app.include_router(tournament.router)  # <-- Підключили твої шляхи сюди

@app.get("/ping", response_class = PlainTextResponse)
async def ping():
    return "Hello world!"


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=False     # Set True only during local development
    )
