from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app import database
from app.generator import generate_all_users, generate_user
from app.models import MarketingMessage, User, UserCreate, UserUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    users = generate_all_users()
    database.init_db(users)
    yield


app = FastAPI(
    title="API",
    description="API REST com dados bancários sintéticos gerados com Faker pt_BR.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}


@app.get("/users", response_model=list[User], tags=["Users"])
def list_users():
    return database.get_all()


@app.get("/users/{user_id}", response_model=User, tags=["Users"])
def get_user(user_id: int):
    user = database.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(payload: UserCreate):
    all_users = database.get_all()
    next_index = len(all_users) + 1
    base = generate_user(next_index)

    merged = User(
        id=next_index,
        name=payload.name if payload.name is not None else base.name,
        account=payload.account if payload.account is not None else base.account,
        card=payload.card if payload.card is not None else base.card,
        features=payload.features if payload.features is not None else base.features,
        news=payload.news if payload.news is not None else base.news,
    )
    return database.create(merged)


@app.put("/users/{user_id}", response_model=User, tags=["Users"])
def update_user(user_id: int, payload: UserUpdate):
    existing = database.get_by_id(user_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    updated = existing.model_copy(update={
        k: v for k, v in payload.model_dump().items() if v is not None
    })
    return database.update(user_id, updated)


@app.patch("/users/{user_id}/marketing-msg", response_model=User, tags=["Users"])
def update_marketing_msg(user_id: int, msg: MarketingMessage):
    existing = database.get_by_id(user_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    updated = existing.model_copy(update={"marketing_msg": msg})
    return database.update(user_id, updated)


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
def delete_user(user_id: int):
    if not database.delete(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
