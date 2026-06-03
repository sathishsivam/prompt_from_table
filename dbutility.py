from dbmanager import get_connection
from columnfrmtable import get_clean_schema
from generatePrompt import build_prompt
import streamlit as st


db=get_connection(user="APZBANKING_CUB",password="APZBANKING_CUB!",host="192.168.1.52",port=1521,service_name="orcl19c")
columnsfrmtbl,mapping=get_clean_schema(db[0]._engine,db[0].get_usable_table_names())
# print(columnsfrmtbl)
prompt=build_prompt(columnsfrmtbl,mapping,user_query="what is the service id")
print(prompt)

st.write(prompt)
