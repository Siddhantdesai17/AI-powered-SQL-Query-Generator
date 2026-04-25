from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from query_generator import generate_sql_query, execute_query, format_result_natural_language
import logging
from database import test_connection, get_schema, show_databases, show_tables, show_columns

logging.basicConfig(level=logging.INFO)

#API for listing database
app = FastAPI()


@app.get("/list_databases/")
def get_databases():
    return show_databases()

#API for listing tables in a database

@app.get("/list_tables/{database_name}")
def get_tables(database_name: str):
    return show_tables(database_name)

#API for listing columns in a table

@app.get("/list_columns/{database_name}/{table_name}")
def get_columns(database_name: str, table_name: str):
    return show_columns(database_name, table_name)


class QueryRequest(BaseModel):
    query: str


@app.post("/generate_query/")
async def generate_query_endpoint(request: QueryRequest):
    try:
        print("👉 Incoming Query:", request.query)

        sql = generate_sql_query(request.query)

        print("👉 Generated SQL:", sql)

        if not sql:
            raise HTTPException(
                status_code=400,
                detail="SQL generation failed (empty result)"
            )

        return {"sql_query": sql}

    except Exception as e:
        print("❌ ERROR:", str(e))
        raise HTTPException(
            status_code=500,
            detail=f"SQL generation error: {str(e)}"
        )


@app.post("/execute_query/")
# async def execute_query_endpoint(request: QueryRequest):
#     try:
#         print("👉 Executing SQL:", request.query)

#         result = execute_query(request.query)

#         return result

#     except Exception as e:
#         print("❌ EXECUTION ERROR:", str(e))
#         raise HTTPException(
#             status_code=500,
#             detail=f"Execution error: {str(e)}"
#         )
@app.post("/execute_query/")
async def execute_query_endpoint(request: QueryRequest):
    try:
        result = execute_query(request.query)

        natural_answer = format_result_natural_language(
            request.query,
            result["results"]
        )

        return {
            "results": result["results"],
            "index_suggestions": result["index_suggestions"],
            "natural_answer": natural_answer
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)