import os
from pymongo import MongoClient

client = None
db = None

def get_database():

    global client, db

    if db is None:

        mongo_uri = os.getenv(
            "MONGO_URI",
            "mongodb://localhost:27017/"
        )

        db_name = os.getenv(
            "DB_NAME",
            "quantum_exam"
        )

        client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=3000
        )

        client.admin.command("ping")

        db = client[db_name]

        db.students.create_index(
            "email",
            unique=True
        )

        db.students.create_index(
            "roll_number",
            unique=True
        )

    return db


def get_students_collection():

    database = get_database()

    return database["students"]