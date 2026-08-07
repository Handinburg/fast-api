import model
from fastapi import Depends,APIRouter,HTTPException
from database import get_db

router = APIRouter()
@router.get("/")
def root():
    return {"message": "学这个的人有病"}

#例：查看全部人物
@router.get("/characters_all",response_model=list[model.CharacterReadResponse_client])
def read_characters_client(conn=Depends(get_db)):
    cursor=conn.cursor()
    cursor.execute(
        '''
        SELECT characters.id, characters.name,countries.name, race, level
        FROM characters join countries 
        ON countries.id = characters.country_id

        ''')
    rows = cursor.fetchall()

    response = []
    for row in rows:
        response.append(
            {
                "id":row[0],
                "name":row[1],
                "country":row[2],
                "race":row[3],
                "level":row[4]
            }
        )
    return response

#作业：查看全部国家
@router.get("/countries_all",response_model=list[model.CountryReadResponse])
def read_countries(conn=Depends(get_db)):
    cursor=conn.cursor()
    cursor.execute(
        '''
        SELECT id,name,population
        FROM countries 
        ''')
    rows = cursor.fetchall()
    response = []
    for row in rows:
        response.append(
            {
                "id":row[0],
                "name":row[1],
                "population":row[2]
            }
        )
    return response

#例：查看单个人物
@router.get("/characters/{character_id}",response_model=model.CharacterReadResponse_client)
def read_character_id(character_id: int,conn=Depends(get_db)):
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT characters.id, characters.name, countries.name,characters.race, characters.level
        FROM characters join countries
        ON countries.id = characters.country_id
        WHERE characters.id = ?
        """,
        (character_id,)
    )
    row = cursor.fetchone()
    response={
        "id":row[0],
        "name":row[1],
        "country":row[2],
        "race":row[3],
        "level":row[4]
    }
    return response

#作业：查看单个国家 错误处理 409重复数据 404查不到 400空请求
@router.get("/countries/{country_id}",response_model=model.CountryReadResponse)
def read_country_id(country_id:int,conn=Depends(get_db)):
    cursor =conn.cursor()
    sql = '''
        SELECT id,name,population
        FROM countries
        WHERE id = ?
    '''
    params = []
    params.append(country_id)
    cursor.execute(sql,params)
    row = cursor.fetchone()
    if not row:
        raise HTTPException(
            status_code=404,
            detail="country not found"
        )
    response = {
        "id":row[0],
        "name":row[1],
        "population":row[2]
    }
    return response

#例：创建人物
@router.post("/characters", status_code=201, response_model= model.CharacterCreateResponse)
def create_character(character: model.CharacterCreate,conn=Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO characters(name, race, level,country_id,real_country_id)
        VALUES (?, ?, ?,?,?)
        """,
        (character.name, character.race, character.level,
         character.country_id,character.real_country_id)
    )

    conn.commit()
    character_id = cursor.lastrowid#重要 一个insert拿一个 

    return {
        "name": character.name,
        "race": character.race,
        "level": character.level,
        "country_id": character.country_id,
        "real_country_id":character.real_country_id,
        "id": character_id
    }

#作业：创建国家
@router.post("/countries",status_code = 201,response_model=model.CountryCreateResponse)
def create_country(country:model.CountryCreate,conn=Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute(
        '''
        INSERT INTO countries(name,population)
        VALUES(?,?)
        ''',
        (country.name,country.population)           
    )

    conn.commit()
    country_id = cursor.lastrowid

    return{
        "name": country.name,
        "population":country.population,
        "message":"CountryCreation compelete",
        "id":country_id,
    }



#例：完整修改人物
@router.put("/characters/{character_id}",response_model=model.CharacterPutResponse)
def update_character(character_id: int, character:model.CharacterPut,conn=Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE characters
        SET name = ?, race = ?, level = ?,country_id = ?,real_country_id = ?
        WHERE id = ?
        """,
        (
            character.name,
            character.race,
            character.level,
            character.country_id,
            character.real_country_id,
            character_id
        )
    )

    conn.commit()
    changed_rows = cursor.rowcount

    if changed_rows == 0:
        return {"message": "character not found"}

    return {
        "name": character.name,
        "race": character.race,
        "level": character.level,
        "country_id":character.country_id,
        "real_country_id":character.real_country_id,
        "message":"character updated successfully",
        "id": character_id
    }

#作业：完整修改国家
@router.put('/countries/{country_id}',response_model=model.CountryPutResponse)
def update_country(country_id:int,new_country:model.CountryPut,conn=Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute(
        '''
        UPDATE countries
        SET name = ?, population = ?
        WHERE id = ?
        ''',
        (
            new_country.name,
            new_country.population,
            country_id
        )
    )
    conn.commit()

    return{
        "name":new_country.name,
        "population":new_country.population,
        "message":"country altered successfully",
        "id":country_id
    }


#例：部分修改人物
@router.patch("/characters/{character_id}",response_model=model.DevResponse)
def patch_character(
    character_id:int,
    character:model.CharacterPatch,
    conn=Depends(get_db)
):
    cursor = conn.cursor()
    data = character.model_dump(exclude_none=True)

    fields=[]
    params=[]
    for key,value in data.items():
        fields.append(f"{key} = ?")
        params.append(value)
    params.append(character_id)
    fields=",".join(fields)

    sql = f"""
    UPDATE characters
    SET {fields}
    WHERE id = ?
    """
    
    cursor.execute(sql,params
) 
    conn.commit()
    return{
        "message":f"character_id{character_id} patched",
        "sql":sql,
        "params":params
    }

#作业：部分修改国家
@router.patch("/countries/{country_id}",response_model=model.DevResponse)
def patch_country(
    country_id:int,
    country_patch:model.CountryPatch,
    conn=Depends(get_db)
    ):
    cursor = conn.cursor()
    data = country_patch.model_dump(exclude_none=True)
    if not data:
        return {
            "message":"nothing to update"
        }

    fields=[]
    params=[]
    for key,value in data.items():
        fields.append(f"{key} = ?")
        params.append(value)
    params.append(country_id)
    fields=",".join(fields)

    sql=f'''
    UPDATE countries
    SET {fields}
    WHERE id =?
    '''

    cursor.execute(sql,params)
    conn.commit()
    return{
        "message":f"country_id{country_id} patched",
        "sql":sql,
        "params":params
    }


#例：删除人物
@router.delete("/characters/{character_id}",response_model=model.DevResponse)
def delete_character(character_id: int,conn=Depends(get_db)):
    cursor = conn.cursor()
    sql= """
        DELETE FROM characters
        WHERE id = ?
        """
    params=(character_id,)
    cursor.execute(
        sql,
        params
    )

    conn.commit()
    changed_rows = cursor.rowcount
    if changed_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="character not found"
        )

    return {
        "message": f"character_id{character_id} deleted",
        "sql": sql,
        "params":params
    }

#作业：删除国家
@router.delete("/countries/{country_id}",response_model=model.DevResponse)
def delete_country(country_id: int,conn=Depends(get_db)):
    cursor= conn.cursor()
    sql = '''
        DELETE FROM countries
        WHERE id =?
    '''
    params = (country_id,)

    cursor.execute(sql,params)
    conn.commit()
    changed_rows = cursor.rowcount

    if changed_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="country not found"
        )
    return{
        "message":f"country_id {country_id} deleted",
        "sql":sql,
        "params":params
    }



#get工程化 筛选、排序、分页 
#动态sql与参数双线组装
#例：查找character
@router.get("/characters",response_model=list[model.CharacterReadResponse_client])
def search_character(
    race: str | None = None,
    min_level: int | None = None,
    conn=Depends(get_db)
):#none = none 表示可有可无
    cursor = conn.cursor()
    
    sql = """
        SELECT characters.id, characters.name, countries.name, race, level
        FROM characters join countries
        on countries.id = characters.country_id
        WHERE 1 = 1
    """
#筛选接口 → 动态 params list。
    params = []

    if race is not None:
        sql += " AND race = ?"
        params.append(race)

    if min_level is not None:
        sql += " AND level >= ?"
        params.append(min_level)

    cursor.execute(sql, params)

#python拿回结果 此处为元组构成的列表 需要转写符合响应模型要求
    rows = cursor.fetchall()
    response =[]
    for row in rows:
        response.append(
            {
                "id":row[0],
                "name":row[1],
                "country":row[2],
                "race":row[3],
                "level":row[4]
            }
        )
    return response

#作业：查找国家

@router.get("/countries",response_model=list[model.CountryReadResponse])
def search_country(
    id:int|None=None,
    name_include:str|None=None,
    min_population:int|None=None,
    max_population:int|None=None,
    sort_by:str|None=None,
    sort_order:str|None=None,
    conn=Depends(get_db)
):
    cursor=conn.cursor()
    sql_select='''
        SELECT id,name,population
    '''
    sql_where="""
        FROM countries
        WHERE 1 = 1
    """
    
    allowed_columns = ["id", "name", "population"]
    allowed_orders = ["ASC", "DESC"]
    if sort_order is not None:
        sort_order= sort_order.upper()
    if sort_by not in allowed_columns:
        sort_by = "id"
    if sort_order not in allowed_orders:
        sort_order = "ASC"
    sql_sort = f"""
        ORDER BY {sort_by} {sort_order}
    """

    sql_limit = '''
    LIMIT 2 OFFSET 0
    '''
    params=[]

    if id is not None:
        sql_where += " AND id = ? "
        params.append(id)
    if name_include is not None:
        sql_where += " AND name LIKE ?"
        params.append(f"%{name_include}%")
    if min_population is not None:
        sql_where += " AND population >= ?"
        params.append(min_population)
    if max_population is not None:
        sql_where += " AND population <= ?"
        params.append(max_population)
    
    sql =  sql_select + sql_where + sql_sort + sql_limit
    cursor.execute(sql,params)

    rows=cursor.fetchall()
    response=[]
    for row in rows:
        response.append(
            {
                "id":row[0],
                "name":row[1],
                "population":row[2]
            }
        )
    return response















#随机生成人物
#随机生成人物 
#暂时先实现根据文化取名
import random
# ================================
# 1. 加载材料库
# ================================

def load_races():

    """
    读取种族文件

    races.txt:

    human
    elf
    beastman

    返回:

    [
        "human",
        "elf",
        "beastman"
    ]
    """

    with open(
        "data/races.txt",
        "r",
        encoding="utf-8"
    ) as f:

        races = f.read().split(",")

    return races
def load_names():
    '''
    读取名字库
    '''


    name_pool = {}
    current_race = None

    with open(
        "data/names.txt",
        "r",
        encoding="utf-8"
    ) as fh:
        content = fh.read().split(",")
        for line in content:
            line = line.strip()
            # 空行跳过
            if not line:
                continue
            # 遇到 [human]
            if line.startswith("["):
                current_race = (
                    line
                    .strip("[]")
                )

                name_pool[current_race] = []
            else:
                # 普通名字
                name_pool[current_race].append(line)

    return name_pool

# 程序启动时加载一次
race_pool = load_races()
name_pool = load_names()

# ================================
# 2. 名字生成
# ================================
def generate_name(race):

    """
    根据种族取名字
    """
    return random.choice(
        name_pool[race]
    )

# ================================
# 3. 查重
# ================================
def check_name_exist(
    conn,
    name
):

    """
    查询数据库
    是否已经存在同名人物
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id
        FROM characters
        WHERE name = ?
        """,
        (name,)
    )
    row = cursor.fetchone()
    return row is not None

# ================================
# 4. 生成人物数据
# ================================

def generate_character():
    """
    只负责生产数据

    不碰数据库
    """
    race = random.choice(
        race_pool
    )


    name = generate_name(
        race
    )


    level = random.randint(
        1,
        100
    )
    return model.CharacterCreateResponse(
        id=0,   # 临时占位
        name=name,
        race=race,
        level=level,
        country_id=1,
        real_country_id=1
    )

# ================================
# 5. API接口
# ================================
@router.post(
    "/characters_random",
    response_model=model.CharacterCreateResponse
)
def create_character_random(
    conn=Depends(get_db)
):
    # ----------------------------
    # 生成 + 查重
    # ----------------------------
    while True:
        character = generate_character()
        if not check_name_exist(
            conn,
            character.name
        ):

            break
    # ----------------------------
    # 写入数据库
    # ----------------------------
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO characters
        (
        name,
        race,
        level,
        country_id,
        real_country_id
        )

        VALUES
        (?,?,?,?,?)

        """,

        (
            character.name,
            character.race,
            character.level,
            character.country_id,
            character.real_country_id
        )
    )
    conn.commit()
    # SQLite 自动生成id
    character_id = cursor.lastrowid
    # ----------------------------
    # 返回
    # ----------------------------

    return {
        "id": character_id,
        **character.model_dump(
            exclude={"id"}
        )
    }




def create_character_chain(chain_target:str,chain_mode:str):
    #check target existence
    #check chaim_mode whitelist
    #if chain_mode==……
    pass

