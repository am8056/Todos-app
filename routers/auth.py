from typing import Annotated
from fastapi import APIRouter, status,Depends
from pydantic import BaseModel
from requests import Session
from db import SessionLocal
from models import Users
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter()

def authenticate_user(username: str, password: str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bycryptContext.verify(password, user.hashed_password):
        return False
    return True


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

bycryptContext = CryptContext(schemes = ['bcrypt'] , deprecated = 'auto')

class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str

@router.post("/auth", status_code=status.HTTP_201_CREATED)
async def create_user(db:db_dependency,create_user_request: CreateUserRequest):
    user_model = Users(
        username = create_user_request.username,
        email = create_user_request.email,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        hashed_password = bycryptContext.hash(create_user_request.password),
        role = create_user_request.role,
        is_active = True
    )
    db.add(user_model)
    db.commit()
    
@router.post("/token")
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm , Depends()] , 
                                 db: db_dependency):
    user = authenticate_user(form_data.username, form_data.password, db)
    if  not user:
        return "Invalid username or password" 
    return {f"{form_data.username} logged in successfully"}
    
