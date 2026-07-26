import sqlite3
from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def root():
    return {"message": "hello"}

#read功能 get表查看
@app.get("/characters")
def read_characters():
    conn = sqlite3.connect("character.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, race, level, country_id
        FROM characters
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows

#按数字查下一级
@app.get("/characters/{character_id}")
def read_character(character_id: int):
    conn = sqlite3.connect("character.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, name, race, level
        FROM characters
        WHERE id = ?
        """,
        (character_id,)
    )

    row = cursor.fetchone()
    conn.close()

    return row

#请求新增 post表新增
class CharacterCreate(BaseModel):
    name: str
    race: str
    level: int
    country_id : int
@app.post("/characters", status_code=201)
def create_character(character: CharacterCreate):
    conn = sqlite3.connect("character.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO characters(name, race, level,country_id)
        VALUES (?, ?, ?,?)
        """,
        (character.name, character.race, character.level,character.country_id)
    )

    conn.commit()

    character_id = cursor.lastrowid

    conn.close()

    return {
        "id": character_id,
        "name": character.name,
        "race": character.race,
        "level": character.level
    }

#请求修改 put表整体替换，patch表一两个值修改
class CharacterUpdate(BaseModel):
    name: str
    race: str
    level: int
    country_id : int
@app.put("/characters/{character_id}")
def update_character(character_id: int, character: CharacterUpdate):
    conn = sqlite3.connect("character.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE characters
        SET name = ?, race = ?, level = ?,country_id = ?
        WHERE id = ?
        """,
        (
            character.name,
            character.race,
            character.level,
            character.country_id,
            character_id
        )
    )

    conn.commit()

    changed_rows = cursor.rowcount
    conn.close()

    if changed_rows == 0:
        return {"message": "character not found"}

    return {
        "id": character_id,
        "name": character.name,
        "race": character.race,
        "level": character.level,
        "country_id":character.country_id
    }

#请求删除
@app.delete("/characters/{character_id}")
def delete_character(character_id: int):
    conn = sqlite3.connect("character.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM characters
        WHERE id = ?
        """,
        (character_id,)
    )

    conn.commit()
    changed_rows = cursor.rowcount
    conn.close()

    if changed_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="character not found"
        )

    return {
        "message": "character deleted",
        "id": character_id
    }