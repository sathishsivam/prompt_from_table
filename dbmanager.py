from langchain_community.utilities import SQLDatabase

try:
    import oracledb
except ImportError:
    oracledb = None


def connect_oracle(user, password, host, port, service_name, use_thick=False, instant_client_path=None):

    uri = f"oracle+oracledb://{user}:{password}@{host}:{port}/?service_name={service_name}"

    # thin mode first
    try:
        db = SQLDatabase.from_uri(uri)
        # db = SQLDatabase.from_uri(uri,include_tables=["tb_abtf_transfer_master"])
      
        return db, uri, "thin"
    except Exception:
        pass

    # thick mode fallback
    if use_thick and oracledb and instant_client_path:
        oracledb.init_oracle_client(lib_dir=instant_client_path)
        db = SQLDatabase.from_uri(uri)
        return db, uri, "thick"

    raise Exception("Oracle connection failed (thin + thick both failed)")


def get_connection(**kwargs):

    return connect_oracle(
        kwargs["user"],
        kwargs["password"],
        kwargs["host"],
        kwargs["port"],
        kwargs["service_name"],
        kwargs.get("use_thick", False),
        kwargs.get("instant_client_path")
    )

