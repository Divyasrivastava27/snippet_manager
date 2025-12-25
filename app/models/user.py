# # STEP 5 This file defines what a User looks like inside your database — think of it like a blueprint or class that tells your database
# # SQLAlchemy → a Python library to talk to databases.colum:deifne a column in table &String, DateTime, Boolean :define datatype
# from sqlalchemy import Column ,String,DateTime,Boolean
# # relationship → connects this table to another (like user → snippets).
# from sqlalchemy.orm import  Relationship
# # datetime → used to store the date/time a user was created.
# from datetime import datetime
# # uuid → used to create unique IDs for each user.
# import uuid
# # Base → comes from app.database — it tells SQLAlchemy that this class is a database table.
# from app.database import Base

# # Function to Generate a Unique ID
# # uuid.uuid4() generates a random unique ID.We convert it to a string because the database column type is String.
# def generate_uuid():
#     return str(uuid.uuid4())

# # Defining the User TableUser is the class name.Base tells SQLAlchemy this is a database model.

# class User(Base):
#     __tablename__="users" # Name of the table in the database

# # Columns (Fields) ,These lines define what data we want to store about a user in our database.
# # It’s stored as a string (text).this column uniquely identifies each user.If you don’t type an ID, Python automatically creates one using the
# id=Column(String,primary_key=True,default=generate_uuid)
# # User’s email — it must be unique (no duplicates).
# email=Column(String,unique=True,nullable=False,index=True)
# # A unique name for the user.
# username=Column(String,unique=True,nullable=False,index=True)
# # Stores the password, but encrypted (not plain text).
# hashed_password=Column(String,nullable=False)
# # A flag to mark if the user account is active.
# is_active=Column(Boolean,default=True)
# # Automatically stores the time when the user is created.Stores the encrypted password (not plain text).
# # "Hashed" means it’s converted into a secret code (for security).ex-Instead of saving mypassword123, it saves something like $2b$12$abcd..
# created_at = Column(DateTime, default=datetime.utcnow)

from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# : Each user can now have multiple snippets (one-to-many relationship)
    snippets = relationship("Snippet", back_populates="owner")
