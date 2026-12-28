from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Travel Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Request schema
class TravelCreate(BaseModel):
    name: str = Field(min_length=1)
    country: str = Field(min_length=1)
    price: float = Field(gt=0)
    rating: float = Field(ge=0, le=5)
    available: bool = True


# Response schema
class Travel(TravelCreate):
    id: int


# In-memory database
travels = [
    {
        "id": 1,
        "name": "Goa",
        "country": "India",
        "price": 15000,
        "rating": 4.5,
        "available": True
    }
]

next_id = 2


# READ all destinations
@app.get("/travels", response_model=list[Travel])
def get_travels():
    return travels


# READ a specific destination
@app.get("/travels/{travel_id}", response_model=Travel)
def get_travel(travel_id: int):
    for travel in travels:
        if travel["id"] == travel_id:
            return travel

    raise HTTPException(
        status_code=404,
        detail="Destination not found"
    )


# CREATE destination
@app.post("/travels", response_model=Travel, status_code=201)
def create_travel(travel: TravelCreate):
    global next_id

    new_travel = {
        "id": next_id,
        **travel.model_dump()
    }

    next_id += 1
    travels.append(new_travel)

    return new_travel


# UPDATE destination
@app.put("/travels/{travel_id}", response_model=Travel)
def update_travel(travel_id: int, travel: TravelCreate):
    for index, existing_travel in enumerate(travels):
        if existing_travel["id"] == travel_id:
            updated_travel = {
                "id": travel_id,
                **travel.model_dump()
            }

            travels[index] = updated_travel
            return updated_travel

    raise HTTPException(
        status_code=404,
        detail="Destination not found"
    )


# DELETE destination
@app.delete("/travels/{travel_id}", status_code=204)
def delete_travel(travel_id: int):
    for index, travel in enumerate(travels):
        if travel["id"] == travel_id:
            travels.pop(index)
            return

    raise HTTPException(
        status_code=404,
        detail="Destination not found"
    )