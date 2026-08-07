import model
from fastapi import Depends,APIRouter,HTTPException
from database import get_db

router = APIRouter()
