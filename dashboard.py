import streamlit as st
import os
from datetime import datetime
import pandas as pd

from dbmanager import get_connection
from columnfrmtable import get_clean_schema
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool
from langchain_community.utilities import SQLDatabase
from generatePrompt import build_prompt,build_abstract_prompt
from langchain.agents import create_agent
from langchain_core.messages import ToolMessage
from langchain_ollama import ChatOllama


# ----------------------------
# SESSION STATE INIT
# ----------------------------
if "db" not in st.session_state:
    st.session_state.db = None

if "db_uri" not in st.session_state:
    st.session_state.db_uri = None

if "tables" not in st.session_state:
    st.session_state.tables = []

if "schema" not in st.session_state:
    st.session_state.schema = ""

if "selected_tables" not in st.session_state:
    st.session_state.selected_tables = []

# ----------------------------
# UI
# ----------------------------
st.image("/Users/iexceed/development/AI/Promptfrmtable/images/iexceed.png",width=150)
st.title("AI Agent - Prompt Engineering")

# ----------------------------
# DB SIDEBAR
# ----------------------------
st.sidebar.image("/Users/iexceed/development/AI/Promptfrmtable/images/iexceed.png",width=150)
st.sidebar.header("Database Connection")

db_type = st.sidebar.selectbox("DB Type", ["MySQL", "Oracle"])

user = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")
host = st.sidebar.text_input("Host", "localhost")

port = st.sidebar.text_input(
    "Port",
    "1521" if db_type == "Oracle" else "3306"
)

service_name = st.sidebar.text_input("Service Name (Oracle only)")
db_name = st.sidebar.text_input("Database Name (MySQL only)")

use_thick = st.sidebar.checkbox("Force Oracle Thick Mode")
instant_client_path = st.sidebar.text_input("Instant Client Path")

# ----------------------------
# CONNECT DB
# ----------------------------
if st.sidebar.button("Connect Database"):
    print(db_name,user,password,host)
    try:
        if db_type == "MySQL":
            db, uri, mode = get_connection(
                "MySQL",
                user=user,
                password=password,
                host=host,
                port=port,
                db_name=db_name
            )
        else:
            db, uri, mode = get_connection(
                user=user,
                password=password,
                host=host,
                port=port,
                service_name=service_name,
                use_thick=use_thick,
                instant_client_path=instant_client_path
            )

        st.session_state.db = db
        st.session_state.db_uri = uri
        st.session_state.tables = db.get_usable_table_names()

        st.success(f"Connected Successfully 🚀 ({mode})")

    except Exception as e:
        st.error(f"Connection failed: {e}")

# ----------------------------
# TABLE SELECTION
# ----------------------------


if st.session_state.db:

    
    user_input=st.text_area("Enter your query")
      
    st.subheader("📂 Select Tables")

    selected_tables = st.multiselect(
        "Available Tables",
        st.session_state.tables
    )

    if st.button("Lookout the table relevant to query"):
      get_relevant_table=build_abstract_prompt(user_input,selected_tables)
      table_model=ChatOllama(model="qwen3:4b",temperature=0)
      res=table_model.invoke(input=get_relevant_table)
      print(res)
     

    if st.button("Generate Prompt"):

        if not selected_tables:
            st.error("Select at least one table")
            st.stop()

        db = SQLDatabase.from_uri(
            st.session_state.db_uri,
            include_tables=selected_tables
        )

        schema_colunm,mapping = get_clean_schema(db._engine, selected_tables)

        st.session_state.db = db
        st.session_state.schema = schema_colunm
        st.session_state.mapping=mapping
        st.session_state.selected_tables = selected_tables
        prompt=build_prompt(schema_colunm,mapping)
        print(prompt)
        st.session_state.prompt=prompt
        text=st.text_area("📌 System Prompt", prompt, height=450)
        if text:
            st.download_button(
                             label="Download Text",
                             data=text,
                             file_name="output.txt",
                             mime="text/plain"
                            )