from fastapi import FastAPI
from routers import todos, auth
import models
from db import engine



app = FastAPI()

models.Base.metadata.create_all(bind = engine)

app.include_router(auth.router)
app.include_router(todos.router)
# Code With Aarohi Hindi