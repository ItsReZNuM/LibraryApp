from fastapi import FastAPI

from .database import Base, engine
from .routers import users, books, borrows

# ایجاد جدول‌ها
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library API", version="1.0")

# اضافه‌کردن روترها
app.include_router(users.router)
app.include_router(books.router)
app.include_router(borrows.router)


@app.get("/")
def root():
    return {"message": "Library API is running..."}
