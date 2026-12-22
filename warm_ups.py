from typing import Annotated, Literal

from fastapi import Body, Depends, FastAPI, Form, HTTPException, Path, Query, status
from pydantic import BaseModel, Field

app = FastAPI()


Styles = Literal["salsa", "rumba", "bachata"]


class DancerBase(BaseModel):
    name: str = Field(min_length=2)
    style: Styles
    city: str


class DancerWithId(DancerBase):
    id: int


class DancerOut(DancerBase):
    pass


class DanceClassIn(BaseModel):
    name: str = Field(min_length=2)
    style: Styles


class DanceClassOut(DanceClassIn):
    id: int
    teacher: DancerWithId


dancers_db = [
    {"id": 1, "name": "Darek", "style": "salsa", "city": "Oslo"},
    {"id": 2, "name": "Jessica", "style": "rumba", "city": "Oslo"},
    {"id": 3, "name": "Liv", "style": "salsa", "city": "Bergen"},
    {"id": 4, "name": "Marco", "style": "bachata", "city": "Oslo"},
    {"id": 5, "name": "Ana", "style": "salsa", "city": "Oslo"},
    {"id": 6, "name": "Yaimara", "style": "rumba", "city": "Bergen"},
    {"id": 7, "name": "Ingrid", "style": "bachata", "city": "Trondheim"},
    {"id": 8, "name": "Carlos", "style": "salsa", "city": "Trondheim"},
    {"id": 9, "name": "Sofia", "style": "bachata", "city": "Stavanger"},
    {"id": 10, "name": "Ole", "style": "salsa", "city": "Mo i Rana"},
    {"id": 11, "name": "Yuniel", "style": "rumba", "city": "Oslo"},
    {"id": 12, "name": "Kari", "style": "salsa", "city": "Stavanger"},
    {"id": 13, "name": "Mariana", "style": "bachata", "city": "Oslo"},
    {"id": 14, "name": "Henrik", "style": "rumba", "city": "Trondheim"},
    {"id": 15, "name": "Lucia", "style": "salsa", "city": "Bergen"},
    {"id": 16, "name": "Pedro", "style": "bachata", "city": "Mo i Rana"},
    {"id": 17, "name": "Nora", "style": "salsa", "city": "Oslo"},
    {"id": 18, "name": "Osmany", "style": "rumba", "city": "Stavanger"},
    {"id": 19, "name": "Emma", "style": "bachata", "city": "Bergen"},
    {"id": 20, "name": "Rafael", "style": "salsa", "city": "Trondheim"},
]

classes_db = []

bookings = ["Darek", "Ana", "Darek", "Liv", "Ana", "Darek"]


async def get_dancer_or_404(dancer_id: Annotated[int, Path()]):
    for person in dancers_db:
        if person["id"] != dancer_id:
            continue
        return person
    raise HTTPException(
        status_code=404, detail=f"Dancer with ID {dancer_id} not found in DB."
    )


async def pagination(
    skip: Annotated[int, Query(ge=0)] = 0, limit: Annotated[int, Query(gt=1)] = 5
):
    return {"skip": skip, "limit": limit}


async def get_oslo_teacher(
    teacher: Annotated[dict, Depends(get_dancer_or_404)],
):
    if teacher["city"].lower() == "oslo":
        return teacher
    raise HTTPException(
        status_code=400, detail=f"{teacher['name']} doesn't live in Oslo."
    )


def new_id_creator() -> int:
    if classes_db:
        return classes_db[-1]["id"] + 1
    return 1


@app.post("/dancers/{dancer_id}/classes", tags=["classes"], status_code=201)
async def create_dance_class(
    approved_teacher: Annotated[dict, Depends(get_oslo_teacher)],
    class_details: Annotated[DanceClassIn, Body()],
    new_id: Annotated[int, Depends(new_id_creator)],
) -> DanceClassOut:

    if approved_teacher["style"] == class_details.style:
        new_class = DanceClassOut(
            **class_details.model_dump(),
            id=new_id,
            teacher=DancerWithId(**approved_teacher),
        )
        classes_db.append(new_class.model_dump())
        return new_class
    raise HTTPException(
        status_code=400,
        detail=f"{approved_teacher['name']} doesn't teach {class_details.style}.",
    )


@app.get("/classes")
async def get_classes(
    commons: Annotated[dict, Depends(pagination)],
) -> list[DanceClassOut]:
    modelled_classes = []
    skip = commons["skip"]
    limit = commons["limit"]

    for dance_class in classes_db:
        modelled_classes.append(DanceClassOut(**dance_class))
        # print(type(modelled_classes))

    return modelled_classes[skip : skip + limit]




# 1.BEFORE: write a dependency fn
# 2. fn takes dependencies and query cities
# 3.empty list
# 4. INSIDE : map and filter with the city
# 5. Add to a list,
# 6. AFTER: return only names and ids


# async def pagination(
#     skip: Annotated[int, Query(ge=0)] = 0,
#     limit: Annotated[int, Query(gt=0)] = 5,
# ):
#     return {"skip": skip, "limit": limit}


# @app.get("/dancers", tags=["dancers"])
# async def get_dancers(
#     common: Annotated[dict, Depends(pagination)],
#     style: Annotated[Styles | None, Query()] = None,
# ) -> list[DancerWithId]:
#     list_dancers = []

#     for dancer in dancers_db:
#         if dancer and dancer["style"] != style:
#             continue
#         list_dancers.append(DancerWithId(**dancer))

#     skip = common["skip"]
#     limit = common["limit"]

#     return list_dancers[skip : skip + limit]


# 1. BEFORE: start {}
# 2. INSIDE: loop with guard for city
# 3. if doesnt exist add style if exists add 1
# 4. If no city raise 404 with detail
# 5. return {} with style count


# @app.get("/cities/{city}/stats", tags=["dancers"], response_model=dict[Styles, int])
# async def dancer_counter(city: Annotated[str, Path()]):
#     dance_styles = {}
#     for dancer in dancers_db:
#         style = dancer["style"]
#         if dancer["city"].lower() != city.lower():
#             continue
#         if style not in dance_styles:
#             dance_styles[style] = 1
#         else:
#             dance_styles[style] += 1
#     if len(dance_styles) == 0:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND, detail=f"No dancers in {city}"
#         )
#     return dance_styles


# 1 BEFORE: in DancerBase model
# 2 INSIDE: unpack model to dict and spread
# add id + 1
# append to DB
# 3 AFTER: return the model with id


# @app.post("/dancers", response_model=DancerWithId, status_code=status.HTTP_201_CREATED)
# async def create_dancer(dancer: Annotated[DancerBase, Body()]):
#     id_new = dancers_db[-1]["id"] + 1
#     new_dancer = DancerWithId(**dancer.model_dump(), id=id_new)
#     dancers_db.append(new_dancer.model_dump())

#     return new_dancer


# """
# Make GET /dancers/{dancer_id}
# Find the dancer with that id in your 20 dancers and return them
# New topic 1, response model: use -> Dancer as the return type, so id is not in the response
# New topic 2, status codes: if no dancer has that id, raise a 404 with the detail "Dancer not found", using a name from status, not the number
# """

# 1 BEFORE: takes path dancer id and status error
# write dander DancerBase, DancerIn with and DancerOut model without id
# 2 INSIDE: map DB and find a dancer
# id not error 404
# After: return dict with dancer


# @app.get("/dancers/{dancer_id}", response_model=DancerOut | None, status_code=200)
# async def find_user(dancer_id: Annotated[int, Path()]):

#     for person in dancers_db:
#         if person["id"] != dancer_id:
#             continue
#         return DancerOut(**person)

#     return None


# 1 Before: start an empty dict
# 2 Inside: map through dancers
# if not exist -> add
# if exists -> add count
# After: return a dict


# @app.get("/styles/count")
# async def count_styles() -> dict[str, int]:
#     styles_number = {}
#     for dancer in dancers_db:
#         style = dancer["style"]
#         if style not in styles_number:
#             styles_number[style] = 1
#             continue
#         styles_number[style] += 1

#     return styles_number


# Task

# Make GET /styles/count with your 20 dancers
# Start with an empty dict. Don't write the style names in yourself like on Friday.

# Expected result

# {"salsa": 9, "rumba": 5, "bachata": 6}


# # 1. get endpoint with skip and limit default 0 and 5, no negatives
# # 2. return filtered db


# @app.get("/dancers")
# async def get_dancers(
#     skip: Annotated[int, Query(ge=0)] = 0, limit: Annotated[int, Query(ge=0)] = 5
# ):
#     return dancers_db[skip : skip + limit]


# 1. list with booked classes with student name -> dict 'Student' str : number of classes int
# 2. before start empty dict
# 3. Inside: doesnt exist -> add name and count 1
# exist -> increase count
# 4. show result


# @app.get("/bookings/count")
# async def count_bookings():
#     bookings_number = {}
#     for student in bookings:
#         if student in bookings_number:
#             bookings_number[student] = 1
#         bookings_number[student] += 1
#     print(bookings_number)
#     return bookings_number


# Task

# Make GET /bookings/count
# Return how many classes each person booked
# Start with an empty dict

# Expected result

# {"Darek": 3, "Ana": 2, "Liv": 1}

# Plan format

# python
# # input → output
# # BEFORE:
# # INSIDE:
# # AFTER:


# # 1. Make a path
# # 2. Input skip and limit with defaults
# # 3. make a list only with names
# # 4. Show and apply queries


# @app.get("/dancers/names")
# async def show_dancers_by_name(
#     skip: Annotated[int, Query()] = 0, limit: Annotated[int, Query()] = 10
# ):
#     dancers_name = []
#     for dancer in dancers_db:
#         dancers_name.append(dancer["name"])
#     return dancers_name[skip: skip + limit]


# Task

# Make GET /dancers/names
# Two query parameters:
# skip: default 0
# limit: default 10
# Return only the dancers' names, a page at a time

# Expected results

# /dancers/names                  → ["Darek", "Jessica", "Liv", "Marco", "Ana"]
# /dancers/names?skip=1&limit=2   → ["Jessica", "Liv"]
# /dancers/names?skip=4           → ["Ana"]

# Tip: you did this in the first FastAPI drill. Think about how you picked out one page of items there.


# 1. IMports, init app etc done
# 2. Before start new list, no input needed
# 3. during check if city exist in a list if not create,
# 4. if yes add counter +=
# 5. return list


# @app.get("/cities/count")
# async def count_cities():
#     cities_number = {}
#     for dancer in dancers_db:
#         print("cities", cities_number)
#         if dancer["city"] not in cities_number:
#             cities_number[dancer["city"]] = 1
#             continue
#         cities_number[dancer["city"]] += 1

#     return cities_number


# @app.get("/cities/{city}/names")
# async def get_dancers_by_city(
#     city: Annotated[
#         str, Path(description="Filters dancers by cities and sorts them by name.")
#     ],
# ):
#     result = []
#     for dancer in dancers_db:
#         if city.lower() != dancer["city"].lower():
#             continue
#         result.append(dancer["name"])
#     if not result:
#         return {"message": f"No dancers in {city}"}

#     return sorted(result)


# Make GET /cities/{city}/names
# city comes from the path this time, not the query
# Return a list of dancer names from that city, in alphabetical order

# Expected result

# /cities/Oslo/names    → ["Ana", "Darek", "Jessica", "Marco"]
# /cities/Bergen/names  → ["Liv"]

# Bonus (only if you have energy)

# If nobody lives in that city, return this instead of an empty list:
# /cities/Trondheim/names  → {"message": "No dancers in Trondheim"}


# # 1. Import FastAPI
# # 2. Make dancers_db
# # 3. start app = ...
# # 4. write a path GET /styles/count
# # 6. filter by style
# # 7. count
# # 8. Return dict {'salsa': 3, 'rumba': 1, 'bachata': 1} and check results in docs


# from typing import Annotated

# from fastapi import FastAPI, Query

# app = FastAPI()


# @app.get("/styles/count")
# async def count_styles(city: Annotated[str | None, Query(min_length=3)] = None):

#     style_count = {"salsa": 0, "rumba": 0, "bachata": 0}
#     for dancer in dancers_db:
#         style = dancer["style"]

#         if city and city != dancer["city"]:
#             continue
#         style_count[style] += 1

#     return style_count
