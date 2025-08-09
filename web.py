from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from database import get_session, HeadlineDB
from sqlalchemy import desc
from typing import List
import os

app = FastAPI(title="Headlines Viewer", description="View scraped headlines")

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_headlines(request: Request):
    session = get_session()
    try:
        headlines = session.query(HeadlineDB).order_by(desc(HeadlineDB.first_recorded)).all()
        return templates.TemplateResponse(
            "headlines.html", 
            {"request": request, "headlines": headlines}
        )
    finally:
        session.close()

@app.get("/api/headlines")
async def get_headlines_api():
    session = get_session()
    try:
        headlines = session.query(HeadlineDB).order_by(desc(HeadlineDB.first_recorded)).all()
        return [
            {
                "id": headline.id,
                "title": headline.title,
                "url": headline.url,
                "source": headline.source,
                "first_recorded": headline.first_recorded.isoformat()
            }
            for headline in headlines
        ]
    finally:
        session.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("web:app", host="0.0.0.0", port=8000, reload=True)