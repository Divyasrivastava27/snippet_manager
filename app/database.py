# STEP 1 Importing helpers create_engine(helps connect Python with the database)declarative_base(helps create tables in the database using Python classes)sessionmaker(helps you talk to the database (to add, read, or delete data))
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# STEP 2 "Hey Python, the database I want to use is named snippet_manager.db and it’s saved in this same folder."

SQLALCHEMY_DATABASE_URL = "sqlite:///./snippet_manager.db"

# file named snippet_manager.db will be created automatically when you run your app

# Step 3 — Connect to that database

# Think of engine like a plug that connects your Python app to the database.
# create_engine() makes that connection.
# check_same_thread=False — this is only needed for SQLite (it just makes sure the app doesn’t crash if multiple parts try to use the same database file).

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

#Step , Make a session,Whenever I want to talk to the database, I’ll use this session.
SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Step 5 — Create a base for your database tables,Let’s make a base design so I can create tables later.
Base=declarative_base()

# Example (you’ll do this later):

# class User(Base):
#     __tablename__ = "users"
#     id = Column(Integer, primary_key=True)
#     name = Column(String)


# Step 6 — Function to open and close database connection
# You take it (yield db)
# Read it
# Then return it when done (db.close())
def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()

