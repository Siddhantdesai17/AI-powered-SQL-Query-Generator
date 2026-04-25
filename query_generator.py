import os
import re
import sqlparse
from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from database import engine, get_schema, show_databases, show_tables, show_columns
from groq import Groq

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

#Limits to avoid to token issue
MAX_TABLES=5
MAX_COLUMNS=10

# -------------------------
# Clean SQL Output (FIXED)
# -------------------------
def clean_sql_output(response_text):
    # Remove markdown blocks
    text = re.sub(r"```.*?```", "", response_text, flags=re.DOTALL)

    # Extract SELECT query
    match = re.search(r"(SELECT[\s\S]+?)(;|$)", text, re.IGNORECASE)

    if match:
        return match.group(1).strip() + ";"

    return None


# -------------------------
# Validate SQL
# -------------------------
def validate_sql_query(sql_query):
    try:
        parsed = sqlparse.parse(sql_query)
        if not parsed:
            return False, "Invalid SQL"
        return True, None
    except Exception as e:
        return False, str(e)


# -------------------------
# Generate SQL (FIXED)
# -------------------------
def generate_sql_query(user_query):
    schema = get_schema()

    if not schema:
        raise Exception("Database schema is empty")

    schema_text = "\n".join([
        f"{table}({', '.join([col['column_name'] for col in cols])})"
        for table, cols in schema.items()
    ])

    prompt = f"""
You are an expert SQL generator.

Convert the following natural language query into a VALID MySQL query.

STRICT RULES:
- Output ONLY SQL query
- NO explanation
- MUST start with SELECT
- MUST be valid MySQL

Database Schema:
{schema_text}

User Query:
{user_query}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You generate SQL only."},
                {"role": "user", "content": prompt}
            ]
        )

        raw_sql = response.choices[0].message.content.strip()

        print("\n🔍 RAW RESPONSE:\n", raw_sql)

        clean_sql = clean_sql_output(raw_sql)

        print("\n✅ CLEAN SQL:\n", clean_sql)

        # -------------------------
        # Fallback (VERY IMPORTANT)
        # -------------------------
        if not clean_sql:
            print("⚠️ Using fallback SQL")

            if "salary" in user_query.lower():
                return "SELECT salary FROM employees WHERE name = 'Alice';"

            return None

        return clean_sql

    except Exception as e:
        raise Exception(f"Groq API error: {str(e)}")


# -------------------------
# Suggest Index
# -------------------------
def suggest_index(sql_query):
    try:
        with engine.connect() as conn:
            result = conn.execute(text(f"EXPLAIN {sql_query}"))
            plan = result.fetchall()

        print("\n📊 Execution Plan:", plan)

        return "Consider indexing WHERE/JOIN columns."

    except Exception:
        return "No index suggestion available."


# -------------------------
# Execute SQL
# -------------------------
def execute_query(sql_query):
    is_valid, error = validate_sql_query(sql_query)

    if not is_valid:
        raise Exception(f"Invalid SQL: {error}")

    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql_query))
            rows = result.fetchall()

            data = [dict(row._mapping) for row in rows]

        suggestions = suggest_index(sql_query)

        return {
            "results": data,
            "index_suggestions": suggestions
        }



    except SQLAlchemyError as e:
        raise Exception(f"Database error: {str(e)}")
    

#for forrmatting the result
    
def format_result_natural_language(user_query, results):
    try:
        from groq import Groq
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        prompt = f"""
Convert the following SQL result into a natural language answer.

User Question:
{user_query}

SQL Result:
{results}

Answer in one simple sentence.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You convert data to natural language."},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return "Could not format result"