import os
from typing import Any, Dict, List
from urllib.parse import quote_plus
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import logging



load_dotenv()

logging.basicConfig(level=logging.INFO)

MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_USER = os.getenv("MYSQL_USER")    
#MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_PASSWORD = quote_plus(os.getenv("MYSQL_PASSWORD"))
MYSQL_DB = os.getenv("MYSQL_DB")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))

DATABASE_URL = f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

print("DB URL:", DATABASE_URL)  # 👈 DEBUG

try:
    logging.info("Attempting to create database engine...")
    engine = create_engine(DATABASE_URL, echo=True)
    logging.info("Database engine created successfully.")
except Exception as e:
    logging.error(f"Error creating database engine: {e}")
    exit()

#engine = create_engine(DATABASE_URL, echo=True)

def test_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT DATABASE();"))
            print(f"Connected to database: {result.fetchone()[0]}")
    except SQLAlchemyError as e:
        print(f"Error connecting to database: {e}")

def get_schema():
    query = '''
    SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
    '''
    with engine.connect() as connection:
        result = connection.execute(text(query))
        schema_info = result.fetchall()

        schema_dict = {}
        for table_name, column_name, data_type in schema_info:
            if table_name not in schema_dict:
                schema_dict[table_name] = []
            schema_dict[table_name].append({
                "column_name": column_name,
                "data_type": data_type
            })
        return schema_dict
    
def show_databases():
    try:
       with engine.connect() as connection:
           result=connection.execute(text("SHOW DATABASES;"))
           return {"databases":[row[0] for row in result.fetchall()]}
    except Exception as e:
           return {"error": str(e)}
    
def show_tables(database_name):
    try:
        with engine.connect() as connection:
            result=connection.execute(text(f"show tables from {database_name};")).fetchall()
            return{"tables":[row[0] for row in result]}
    except Exception as e:
        return{"error": str(e)}
    
def show_columns(database_name, table_name):
    try:
        with engine.connect() as connection:
            result=connection.execute(text(f"show columns from {database_name}.{table_name};")).fetchall()
            return{"columns":[row[0] for row in result]}
    except Exception as e:
        return{"error": str(e)}


    
#run test connection

if __name__=="__main__":
    test_connection()
   
        