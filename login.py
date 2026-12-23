from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from config import settings
from db import dancers_db
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from schemas import DancerInDB, Token

router = APIRouter()

password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)


def get_user(db, username: str) -> DancerInDB | None:
    for user in db:
        if user["name"].lower() != username.lower():
            continue
        return DancerInDB(**user)
    return None


## It's only endpoints returning errors and deciding which, rest of fn return false, None etc.


def authenticate_user(db, username: str, password: str) -> DancerInDB | None:
    user = get_user(db, username)
    if not user:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    data_to_encode = data.copy()
    if expires_delta:
        expires = datetime.now(UTC) + expires_delta
    expires = datetime.now(UTC) + timedelta(minutes=15)
    data_to_encode.update({"exp": expires})
    encoded_jwt = jwt.encode(data_to_encode, settings.secret_key, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> DancerInDB:
    credentials_error = HTTPException(
        status_code=401,
        detail="Could not find validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise credentials_error
        user = get_user(dancers_db, username)
        if not user:
            raise credentials_error
        return user
    except InvalidTokenError:
        raise credentials_error


@router.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = authenticate_user(dancers_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token({"sub": user.name}, access_token_expires)
    return Token(access_token=access_token, token_type="bearer")
