from prisma import Prisma

db = Prisma()


async def main():
    await db.connect()

    # Create user example
    user = await db.user.create(
        data={
            "name": "Alice",
            "email": "alice@example.com"
        }
    )
    print("Created:", user)

    # Read users
    users = await db.user.find_many()
    print("All users:", users)

    await db.disconnect()


import asyncio
asyncio.run(main())
