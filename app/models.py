from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class User(BaseModel):
    email: str
    fam: str
    name: str
    otc: Optional[str] = ""
    phone: str

class Coords(BaseModel):
    latitude: str
    longitude: str
    height: str

class Level(BaseModel):
    winter: Optional[str] = ""
    summer: Optional[str] = ""
    autumn: Optional[str] = ""
    spring: Optional[str] = ""

class Image(BaseModel):
    data: Optional[str] = ""
    title: Optional[str] = ""

class PerevalData(BaseModel):
    beauty_title: str
    title: str
    other_titles: Optional[str] = ""
    connect: Optional[str] = ""
    add_time: str
    user: User
    coords: Coords
    level: Level
    images: Optional[List[Image]] = []

class SubmitResponse(BaseModel):
    status: int
    message: Optional[str] = None
    id: Optional[int] = None

class UpdateResponse(BaseModel):
    state: int
    message: Optional[str] = None

class PerevalListResponse(BaseModel):
    id: int
    date_added: str
    status: str
    beauty_title: str
    title: str
    email: str
    fam: str
    name: str
    otc: Optional[str] = ""