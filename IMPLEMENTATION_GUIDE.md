# User Model Implementation Guide

A complete guide explaining how we built a User model with username and email fields in FastAPI with Prisma ORM.

---

## 🎯 High-Level Overview

### What We Built
A REST API that allows you to:
- Create users with a username and email
- Retrieve all users from the database
- Store data in a PostgreSQL database

### The Technology Stack
1. **FastAPI** - A modern Python web framework for building APIs
2. **Prisma** - A database toolkit that makes it easy to work with databases
3. **PostgreSQL** - A powerful database to store our user data
4. **Pydantic** - For data validation (comes with FastAPI)

### The Big Picture Flow
```
User sends request → FastAPI receives it → Prisma talks to database → Database stores/retrieves data → Response sent back to user
```

---

## 📋 Low-Level Implementation Details

### File Structure
```
fastapi_project/
├── prisma/
│   ├── schema.prisma              # Database blueprint
│   └── migrations/                # Database change history
│       └── 20251126183202_change_name_to_username/
│           └── migration.sql      # SQL commands that changed the database
├── my_back_end.py                 # Main API code
├── main.py                        # Simple starter file
└── .env                           # Database connection settings (hidden)
```

---

## 📁 File-by-File Breakdown

### 1. `prisma/schema.prisma` - The Database Blueprint

**What it does:** Defines what our database tables look like. Think of it as a blueprint for building a house.

**Code:**
```prisma
// prisma/schema.prisma

generator client {
  provider = "prisma-client-py"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

model User {
  id       Int    @id @default(autoincrement())
  username String
  email    String @unique
}
```

**Explanation in simple terms:**

- **`generator client`**: This tells Prisma to create Python code that we can use to talk to the database
  - `provider = "prisma-client-py"` means "make it work with Python"

- **`datasource db`**: This is where our data lives
  - `provider = "postgresql"` means we're using PostgreSQL database
  - `url = env("DATABASE_URL")` means "get the database address from the .env file"

- **`model User`**: This is like creating a table in the database called "User"
  - `id Int @id @default(autoincrement())` - Every user gets a unique number (1, 2, 3...) automatically
  - `username String` - A text field to store the username
  - `email String @unique` - A text field for email, and `@unique` means no two users can have the same email

---

### 2. `my_back_end.py` - The Main API Code

**What it does:** This is the brain of our application. It receives requests from users and responds with data.

**Full Code:**
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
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

@app.post("/users")
async def create_user(user: UserCreate):
    new_user = await prisma.user.create(
        data={
            "username": user.username,
            "email": user.email,
        }
    )
    return new_user

@app.get("/users")
async def get_users():
    users = await prisma.user.find_many()
    return users
```

**Breaking it down piece by piece:**

#### Imports (Lines 1-4)
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from prisma import Prisma
from pydantic import BaseModel
```
- **What it does:** Brings in tools we need
- **Simple explanation:** Like getting ingredients before cooking
  - `FastAPI` - The web framework
  - `Prisma` - Database tool
  - `BaseModel` - For validating data
  - `asynccontextmanager` - Helps manage database connections

#### Data Validation Model (Lines 6-8)
```python
class UserCreate(BaseModel):
    username: str
    email: str
```
- **What it does:** Defines what data we expect when someone creates a user
- **Simple explanation:** Like a form that says "you must fill in username and email"
- `str` means the data must be text (string)

#### Prisma Instance (Line 10)
```python
prisma = Prisma()
```
- **What it does:** Creates a connection object to talk to the database
- **Simple explanation:** Like creating a phone to call the database

#### Lifespan Manager (Lines 12-16)
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    await prisma.connect()
    yield
    await prisma.disconnect()
```
- **What it does:** Connects to database when app starts, disconnects when app stops
- **Simple explanation:** Like turning on the lights when you enter a room and turning them off when you leave
  - `await prisma.connect()` - Open the connection
  - `yield` - Keep it open while the app runs
  - `await prisma.disconnect()` - Close it when done

#### FastAPI App (Line 18)
```python
app = FastAPI(lifespan=lifespan)
```
- **What it does:** Creates the actual web application
- **Simple explanation:** This is your restaurant that will serve requests

#### Root Endpoint (Lines 20-22)
```python
@app.get("/")
def root():
    return {"message": "FastAPI connected to PostgreSQL successfully with Prisma!"}
```
- **What it does:** When someone visits `http://localhost:8000/`, they get a welcome message
- **Simple explanation:** Like a welcome sign at the entrance
- `@app.get("/")` means "when someone visits the homepage"

#### Create User Endpoint (Lines 24-32)
```python
@app.post("/users")
async def create_user(user: UserCreate):
    new_user = await prisma.user.create(
        data={
            "username": user.username,
            "email": user.email,
        }
    )
    return new_user
```
- **What it does:** Creates a new user in the database
- **Simple explanation:** Like filling out a registration form
  - `@app.post("/users")` - Listen for POST requests at `/users`
  - `user: UserCreate` - Expect data matching our UserCreate model
  - `prisma.user.create(...)` - Save the user to database
  - `return new_user` - Send back the created user (with their ID)

#### Get All Users Endpoint (Lines 34-37)
```python
@app.get("/users")
async def get_users():
    users = await prisma.user.find_many()
    return users
```
- **What it does:** Gets all users from the database
- **Simple explanation:** Like asking "show me everyone who registered"
  - `@app.get("/users")` - Listen for GET requests at `/users`
  - `prisma.user.find_many()` - Get all users from database
  - `return users` - Send them back as a list

---

### 3. `prisma/migrations/.../migration.sql` - The Database Change Script

**What it does:** The actual SQL commands that created the User table in PostgreSQL.

**Code:**
```sql
-- CreateTable
CREATE TABLE "User" (
    "id" SERIAL NOT NULL,
    "username" TEXT NOT NULL,
    "email" TEXT NOT NULL,

    CONSTRAINT "User_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "User_email_key" ON "User"("email");
```

**Explanation in simple terms:**

- **`CREATE TABLE "User"`**: Make a new table called "User"
  - `"id" SERIAL NOT NULL` - Auto-incrementing number, required
  - `"username" TEXT NOT NULL` - Text field, required
  - `"email" TEXT NOT NULL` - Text field, required
  - `CONSTRAINT "User_pkey" PRIMARY KEY ("id")` - The id is the unique identifier

- **`CREATE UNIQUE INDEX`**: Make sure no two users can have the same email
  - This is like saying "check the email list before adding a new one"

---

## 🔄 The Migration Process

### What is a Migration?
A migration is like a recipe for changing your database. It records every change so you can:
- Apply the same changes to different databases
- Undo changes if needed
- Keep a history of all database changes

### Commands We Ran

#### 1. Generate Prisma Client
```bash
npx prisma generate
```
- **What it does:** Creates Python code based on your schema
- **Simple explanation:** Translates the schema.prisma file into Python functions you can use

#### 2. Create and Run Migration
```bash
npx prisma migrate dev --name change_name_to_username
```
- **What it does:** 
  1. Looks at your schema
  2. Compares it to the database
  3. Creates SQL commands to make them match
  4. Runs those commands
  5. Saves the SQL file for future reference

- **Simple explanation:** Like updating a building blueprint and then actually making the changes to the building

---

## 🧪 How It All Works Together

### Creating a User - Step by Step

1. **User sends a request:**
   ```
   POST http://localhost:8000/users
   Body: {"username": "john", "email": "john@example.com"}
   ```

2. **FastAPI receives it:**
   - Checks if the data matches `UserCreate` model
   - If valid, calls `create_user()` function

3. **Pydantic validates:**
   - Makes sure username is a string ✓
   - Makes sure email is a string ✓

4. **Prisma creates the user:**
   - Converts Python code to SQL
   - Sends to PostgreSQL: `INSERT INTO "User" (username, email) VALUES ('john', 'john@example.com')`

5. **PostgreSQL responds:**
   - Saves the data
   - Returns the new user with ID: `{id: 1, username: "john", email: "john@example.com"}`

6. **FastAPI sends response:**
   - Returns the user data as JSON to the client

### Getting All Users - Step by Step

1. **User sends a request:**
   ```
   GET http://localhost:8000/users
   ```

2. **FastAPI receives it:**
   - Calls `get_users()` function

3. **Prisma queries database:**
   - Converts to SQL: `SELECT * FROM "User"`

4. **PostgreSQL responds:**
   - Returns all users

5. **FastAPI sends response:**
   - Returns array of users as JSON

---

## 🎓 Key Concepts Explained

### What is an ORM (Prisma)?
- **Traditional way:** Write SQL commands manually
  ```sql
  INSERT INTO User (username, email) VALUES ('john', 'john@example.com');
  ```
- **With Prisma:** Write Python code
  ```python
  prisma.user.create(data={"username": "john", "email": "john@example.com"})
  ```
- **Benefit:** Easier, safer, and less error-prone

### What is async/await?
- **`async def`**: This function can wait for things (like database responses) without blocking
- **`await`**: Wait for this operation to complete
- **Benefit:** Your app can handle multiple requests at once

### What is a REST API?
- **GET /users** - Read data (get all users)
- **POST /users** - Create data (add a new user)
- **PUT /users/:id** - Update data (not implemented yet)
- **DELETE /users/:id** - Delete data (not implemented yet)

---

## 📊 Data Flow Diagram

```
┌─────────────┐
│   Client    │ (Browser, Postman, curl)
└──────┬──────┘
       │ HTTP Request
       ▼
┌─────────────────────────────────┐
│         FastAPI App             │
│  ┌─────────────────────────┐   │
│  │  Route Handler          │   │
│  │  (@app.post("/users"))  │   │
│  └───────────┬─────────────┘   │
│              │                  │
│  ┌───────────▼─────────────┐   │
│  │  Pydantic Validation    │   │
│  │  (UserCreate model)     │   │
│  └───────────┬─────────────┘   │
│              │                  │
│  ┌───────────▼─────────────┐   │
│  │  Prisma Client          │   │
│  │  (prisma.user.create)   │   │
│  └───────────┬─────────────┘   │
└──────────────┼─────────────────┘
               │ SQL Query
               ▼
┌─────────────────────────────────┐
│      PostgreSQL Database        │
│  ┌─────────────────────────┐   │
│  │    User Table           │   │
│  │  ┌────┬──────┬────────┐ │   │
│  │  │ id │ user │ email  │ │   │
│  │  │    │ name │        │ │   │
│  │  ├────┼──────┼────────┤ │   │
│  │  │ 1  │ john │ j@e.c  │ │   │
│  │  └────┴──────┴────────┘ │   │
│  └─────────────────────────┘   │
└─────────────────────────────────┘
```

---

## 🚀 Running the Application

### Start the Server
```bash
cd c:\Users\DELL\Desktop\fastapi_project
uvicorn my_back_end:app --reload
```

### Test the API

**Using Browser:**
- Visit: `http://localhost:8000/docs`
- Interactive API documentation

**Using PowerShell:**
```powershell
# Get all users
(Invoke-WebRequest -Uri "http://localhost:8000/users").Content

# Create a user
Invoke-WebRequest -Uri "http://localhost:8000/users" -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"username":"alice","email":"alice@example.com"}'
```

---

## ✅ Summary

We built a complete user management system with:
- ✅ Database schema definition (Prisma)
- ✅ Database migration (SQL)
- ✅ API endpoints (FastAPI)
- ✅ Data validation (Pydantic)
- ✅ Database operations (Prisma ORM)

**The beauty of this setup:**
- Type-safe (Python knows what data to expect)
- Auto-generated database code
- Easy to test and maintain
- Production-ready architecture
