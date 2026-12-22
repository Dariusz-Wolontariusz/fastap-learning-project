from typing import Annotated, Any, Literal

from db import dancers_db
from fastapi import (
    Body,
    Depends,
    FastAPI,
    File,
    Form,
    Header,
    HTTPException,
    Path,
    Query,
    UploadFile,
    status,
)
from login import router as login_router
from schemas import (
    DanceClassIn,
    DanceClassOut,
    DanceFilters,
    DancerBase,
    DancerCreate,
    DancerOut,
    DancerUpdate,
    Tags,
)

app = FastAPI()

app.include_router(login_router)


async def get_fake_session():
    print("open session")

    try:
        yield dancers_db
    finally:
        print("close session")


async def get_dancer_or_404(
    dancer_id: Annotated[int, Path()],
    database: Annotated[list[dict], Depends(get_fake_session)],
):
    for person in database:
        if person["id"] != dancer_id:
            continue
        return person
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Couldn't find a dancer with id {dancer_id}",
    )


async def verify_admin_key(x_admin_key: Annotated[str, Header()]):
    if x_admin_key != "salsa123":
        raise HTTPException(status_code=403, detail="You're not allowed")


# fake security Ultimate version


# def verify_password(plain_password, hashed_password):
#     return password_hash.verify(plain_password, hashed_password)


# def get_password_hash(password):
#     return password_hash.hash(password)


# def fake_hashed_password(password: str):
#     return "fakehashed" + password


# async def get_current_dancer(token: Annotated[str, Depends(oauth2_scheme)]):
#     for person in dancers_db:
#         if person["name"].lower() != token.lower():
#             continue
#         return person
#     raise HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Not authenticated",
#         headers={"WWW-Authenticate": "Bearer"},
#     )


"""ENDPOINTS"""


# @app.post("/token", tags=[Tags.auth])
# async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
#     for person in dancers_db:
#         if person["name"].lower() != form_data.username.lower():
#             continue
#         hashed_password = fake_hashed_password(form_data.password)
#         if person["hashed_password"] == hashed_password:
#             return {"access_token": person["name"], "token_type": "bearer"}
#     raise HTTPException(
#         status_code=status.HTTP_400_BAD_REQUEST, detail="Wrong username or password."
#     )


# @app.get("/dancers/me", tags=[Tags.auth], response_model=DancerOut)
# async def get_me(
#     current_dancer: Annotated[dict, Depends(get_current_dancer)],
# ):

#     return current_dancer


@app.get("/dancers", tags=[Tags.dancers])
async def get_dancers(filter_query: Annotated[DanceFilters, Query()]):
    result = []
    style = filter_query.style
    city = filter_query.city
    skip = filter_query.skip
    limit = filter_query.limit

    for dancer in dancers_db:
        if style and dancer["style"].lower() != style.lower():
            continue
        if city and dancer["city"].lower() != city.lower():
            continue
        result.append(dancer)
    return result[skip : skip + limit]


@app.get(
    "/dancers/{dancer_id}",
    response_model=DancerOut,
    tags=[Tags.dancers],
)
async def get_dancer(commons: Annotated[dict, Depends(get_dancer_or_404)]):
    return commons


@app.get("/dancers-name", tags=[Tags.dancers])
async def search_name(
    search_name: Annotated[
        str | None, Query(alias="search-name", min_length=2, max_length=10)
    ] = None,
):
    result = []
    for person in dancers_db:
        if search_name and search_name.lower() not in person["name"].lower():
            continue
        result.append(person)
    return result


@app.post(
    "/dancers",
    response_model=DancerOut,
    status_code=status.HTTP_201_CREATED,
    tags=[Tags.dancers],
    summary="Creates new dancer",
    response_description="Dancer created",
)
async def create_dancer(dancer: Annotated[DancerCreate, Body()]):
    """
    Creates new dancer with all the information:
    - **name**: each dancer must have a name
    - **style**: each dancer must have a defined style: rumba, salsa or bachata
    - **city**: each dancer must have a defined city
    """
    for person in dancers_db:
        if person["name"] == dancer.name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dancer {person['name']} already exists in DB.",
            )

    new_id = dancers_db[-1]["id"] + 1
    new_dancer = DancerOut(**dancer.model_dump(), id=new_id)
    dancers_db.append(new_dancer.model_dump())
    return new_dancer


@app.get("/styles/count", tags=[Tags.dancers])
async def count_styles(city: Annotated[str | None, Query(min_length=3)] = None):

    style_count = {"salsa": 0, "rumba": 0, "bachata": 0}
    for dancer in dancers_db:
        style = dancer["style"]

        if city and city.lower() != dancer["city"].lower():
            continue
        style_count[style] += 1

    return style_count


@app.post(
    "/pairs",
    tags=[Tags.classes],
    summary="Creates a couples",
    response_description="Couple created",
)
async def create_pair(
    leader: Annotated[
        DancerBase,
        Body(),
    ],
    follower: Annotated[DancerBase, Body()],
    song: Annotated[str, Body()],
):
    result = {"leader": leader, "follower": follower, "song": song}
    return result


@app.post(
    "/classes",
    tags=[Tags.classes],
    summary="Creates a dance class",
    response_description="Class created",
)
async def create_class(
    dance_class: Annotated[
        DanceClassIn,
        Body(
            description="Create a new class with teacher, students and time of the class."
        ),
    ],
) -> DanceClassOut:
    ends_at = dance_class.starts_at + dance_class.duration
    return DanceClassOut(**dance_class.model_dump(), ends_at=ends_at)


# @app.post(
#     "/login",
#     tags=[Tags.auth],
#     summary="Authorises an user",
#     response_description="Authorisation successful.",
# )
# async def login_user(login: Annotated[LoginForm, Form()]) -> str:

#     return login.username


@app.post(
    "/dancers/{dancer_id}/photo",
    tags=[Tags.dancers],
    summary="Uploads a dancer photo with description",
    response_description="Photo uploaded successfully.",
)
async def upload_photo(
    dancer_id: Annotated[int, Path()],
    file: Annotated[UploadFile, File(description="Upload photo that is max 5MB big.")],
    caption: Annotated[str, Form()],
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Images only allowed.",
        )
    # data = await file.read() older way to check file size

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "file_size": file.size,
        "caption": caption,
    }


@app.patch(
    "/dancers/{dancer_id}",
    tags=[Tags.dancers],
    dependencies=[Depends(verify_admin_key)],
)
async def update_dancer(
    dancer_id: Annotated[int, Path()], dancer: Annotated[DancerUpdate, Body()]
) -> DancerOut:
    updates = dancer.model_dump(exclude_unset=True)

    for person in dancers_db:
        if person["id"] != dancer_id:
            continue

        person.update(updates)  # it modifies the original and returns None
        updated_dancer = DancerOut(**person)
        return updated_dancer

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Dancer with id {dancer_id} not found in the DB.",
    )


# async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 10):
#     return {"q": q, "skip": skip, "limit": limit}


# @app.get("/items/")
# async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
#     return commons


# @app.get("/users/")
# async def read_users(commons: Annotated[dict, Depends(common_parameters)]):
#     return commons
