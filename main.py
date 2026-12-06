from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

import database
import models
import crud

app = FastAPI(title="Социальная сеть")

database.Base.metadata.create_all(bind=database.engine)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_posts(request: Request, db: Session = Depends(database.get_db)):
    posts = crud.get_posts(db)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"posts": posts}
    )


@app.get("/posts/{post_id}", response_class=HTMLResponse)
async def read_post(
    request: Request,
    post_id: int,
    db: Session = Depends(database.get_db)
):
    post = crud.get_post(db, post_id)
    post.views += 1
    db.commit()
    db.refresh(post)

    comments = crud.get_comments_by_post(db, post_id)

    return templates.TemplateResponse(
    request=request,
    name="post.html",
    context={"post": post, "comments": comments}
)


@app.get("/search", response_class=HTMLResponse)
async def search_posts(
    request: Request,
    s: str = "",
    db: Session = Depends(database.get_db)
):
    posts = crud.search_posts(db, s) if s else []

    return templates.TemplateResponse(
    request=request,
    name="search.html",
    context={"posts": posts, "query": s}
)


@app.get("/users/{username}", response_class=HTMLResponse)
async def user_posts(
    request: Request,
    username: str,
    db: Session = Depends(database.get_db)
):
    posts = crud.get_posts_by_user(db, username)

    return templates.TemplateResponse(
    request=request,
    name="user.html",
    context={"username": username, "posts": posts}
)


@app.get("/api/posts")
async def api_get_posts(db: Session = Depends(database.get_db)):
    posts = crud.get_posts(db)

    return [
        {
            "id": post.id,
            "title": post.title,
            "author": post.author,
            "content": post.content,
            "views": post.views,
            "likes": post.likes
        }
        for post in posts
    ]


@app.get("/api/posts/{post_id}")
async def api_get_post(
    post_id: int,
    db: Session = Depends(database.get_db)
):
    post = crud.get_post(db, post_id)

    return {
        "id": post.id,
        "title": post.title,
        "author": post.author,
        "content": post.content,
        "views": post.views,
        "likes": post.likes
    }


@app.post("/posts/create")
async def create_post(
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(database.get_db)
):
    crud.create_post(db, title, content, author)
    return RedirectResponse("/", status_code=303)


@app.post("/posts/{post_id}/comment")
async def add_comment(
    post_id: int,
    author: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(database.get_db)
):
    crud.add_comment(
        db,
        post_id=post_id,
        content=content,
        author=author
    )

    return RedirectResponse(
        f"/posts/{post_id}",
        status_code=303
    )


@app.post("/posts/{post_id}/delete")
async def delete_post(
    post_id: int,
    db: Session = Depends(database.get_db)
):
    crud.delete_post(db, post_id)
    return RedirectResponse("/", status_code=303)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)