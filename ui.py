import streamlit as st
import requests

st.set_page_config(page_title="SQL AI Assistant", layout="centered")

st.title("🤖 AI-Powered SQL Generator")

API_URL = "http://127.0.0.1:8000"

# ⭐ NEW: Chat history initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

# ⭐ NEW: Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 🔁 MODIFIED: Replace text_input + button with chat_input
user_input = st.chat_input("Ask your database anything...")

if user_input:
    # ⭐ NEW: Save user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Generating SQL..."):
            try:
                # 🔁 SAME API CALL (no change)
                response = requests.post(
                    f"{API_URL}/generate_query/",
                    json={"query": user_input}
                )

                if response.status_code == 200:
                    data = response.json()
                    sql_query = data.get("sql_query")

                    if sql_query:
                        st.markdown("### 🧾 Generated SQL")
                        st.code(sql_query, language="sql")

                        # ⭐ NEW: Auto execute (no button needed)
                        exec_response = requests.post(
                            f"{API_URL}/execute_query/",
                            json={"query": sql_query}
                        )

                        if exec_response.status_code == 200:
                            exec_data = exec_response.json()

                            results = exec_data.get("results", [])
                            suggestions = exec_data.get("index_suggestions", "")
                            answer = exec_data.get("natural_answer")

                            # -------------------------
                            # Natural Answer
                            # -------------------------
                            if answer:
                                st.markdown("### 💡 Answer")
                                st.success(answer)

                            # -------------------------
                            # Results Table
                            # -------------------------
                            if results:
                                st.markdown("### 📊 Query Results")
                                st.dataframe(results, use_container_width=True)
                            else:
                                st.warning("No results found")

                            # -------------------------
                            # Optimization
                            # -------------------------
                            if suggestions:
                                st.markdown("### ⚙️ Optimization Suggestions")
                                st.info(suggestions)

                            # ⭐ NEW: Save assistant response
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": answer if answer else "Query executed successfully."
                            })

                        else:
                            st.error("Execution failed")

                    else:
                        st.error("No SQL generated")

                else:
                    st.error("API Error")
                    st.code(response.text)

            except Exception as e:
                st.error(f"Error: {str(e)}")


# =========================
# 🔽 SIDEBAR (UNCHANGED LOGIC)
# =========================

st.sidebar.title("📂 Database Info")

# Show databases
if st.sidebar.button("🔍 Show Databases"):
    response = requests.get(f"{API_URL}/list_databases/")
    if response.status_code == 200:
        databases = response.json().get("databases", [])
        st.sidebar.write("### Available Databases")
        st.sidebar.write(databases)
    else:
        st.sidebar.error("Failed to fetch databases")

# Select database
selected_db = st.sidebar.text_input("Enter database name:")

if selected_db:
    response = requests.get(f"{API_URL}/list_tables/{selected_db}")
    if response.status_code == 200:
        tables = response.json().get("tables", [])
        st.sidebar.write(f"### Tables in {selected_db}")
        st.sidebar.write(tables)
    else:
        st.sidebar.error("Failed to fetch tables")

# Select table
selected_table = st.sidebar.text_input("Enter table name:")

if selected_table and selected_db:
    response = requests.get(f"{API_URL}/list_columns/{selected_db}/{selected_table}")
    if response.status_code == 200:
        columns = response.json().get("columns", [])
        st.sidebar.write(f"### Columns in {selected_table}")
        st.sidebar.write(columns)
    else:
        st.sidebar.error("Failed to fetch columns")