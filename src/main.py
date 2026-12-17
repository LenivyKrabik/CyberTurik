from dotenv import load_dotenv
load_dotenv()

import uvicorn
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


from routes import root, tournament, games, teams, player, matches, sponsor

app = FastAPI()
app.include_router(root.router)
app.include_router(tournament.router)  
app.include_router(games.router)
app.include_router(teams.router)
app.include_router(player.router)
app.include_router(sponsor.router)
app.include_router(analitics.router)
app.include_router(matches.router)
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
