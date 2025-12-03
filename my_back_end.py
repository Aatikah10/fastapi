from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from prisma import Prisma
from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    email: str

prisma = Prisma()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await prisma.connect()
    yield
    await prisma.disconnect()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return {"message": "FastAPI connected to PostgreSQL successfully with Prisma!"}

@app.post("/users", status_code=status.HTTP_200_OK)
async def create_user(user: UserCreate):
    try:
        new_user = await prisma.user.create(
            data={
                "username": user.username,
                "email": user.email,
            }
        )
        return {
            "status": "success",
            "message": "User created successfully",
            "data": {
                "id": new_user.id,
                "username": new_user.username,
                "email": new_user.email
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )

@app.get("/users")
async def get_users():
    users = await prisma.user.find_many()
    return users

