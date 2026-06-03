

prompt = f"""
             You are a database expert.
     
             Available tables:
             {selected_tables}

             User query:
             {user_input}
     
      Return ONLY comma separated relevant table names.
     """
