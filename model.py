from pydantic import BaseModel
from typing import Any

class DevResponse(BaseModel):
    message:str
    sql:str
    params:list[Any]

class Country_base(BaseModel):
    name:str
    population:int

class Character_base(BaseModel):
    name: str
    race: str
    level: int
    country_id : int


class CharacterReadResponse_client(BaseModel):
    id: int
    name:str
    country:str
    race:str
    level:int
class CharacterReadResponse_admin(CharacterReadResponse_client):
    real_country:str
class CountryReadResponse(BaseModel):
    id:int
    name:str
    population:int

class CharacterCreate(Character_base):
    real_country_id: int
class CharacterCreateResponse(CharacterCreate):
    id:int
class CountryCreate(Country_base):
    pass
class CountryCreateResponse(CountryCreate):
    message:str
    id:int

class CharacterPut(Character_base):
    real_country_id : int
class CharacterPutResponse(CharacterPut):
    message:str
    id:int
class CountryPut(Country_base):
    pass
class CountryPutResponse(CountryPut):
    message:str
    id:int


class CharacterPatch(BaseModel):
    name: str | None = None
    race: str | None = None
    level: int | None = None
    country_id: int | None = None
    real_country_id: int | None = None
class CharacterPatchResponse(CharacterPatch):
    message:str
class CountryPatch(BaseModel):
    name: str | None = None
    population : int | None = None
class CountryPatchResponse(CountryPatch):
    message:str
