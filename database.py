from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "farol_brr.db"

def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao

def criar_tabela():
    conexao = conectar()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS ativos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            equipamento TEXT NOT NULL,
            subestacao TEXT NOT NULL,
            tensao TEXT,
            potencia TEXT,
            fabricante TEXT,
            situacao TEXT NOT NULL
        )
    """)
    colunas = {
        "tuc": "TEXT",
        "uc": "TEXT",
        "uar": "TEXT",
        "data_incorporacao": "TEXT",
        "valor_bruto": "REAL",
        "depreciacao": "REAL",
        "metodo_valoracao": "TEXT DEFAULT 'NAO_IDENTIFICADO'",
        "status_modulo": "TEXT DEFAULT 'NAO_IDENTIFICADO'",
        "elegibilidade": "TEXT",
        "documento_referencia": "TEXT",
"observacoes": "TEXT"
    }

    existentes = {
        coluna["name"]
        for coluna in conexao.execute(
            "PRAGMA table_info(ativos)"
        ).fetchall()
    }

    for nome, tipo in colunas.items():
        if nome not in existentes:
            conexao.execute(
                f"ALTER TABLE ativos ADD COLUMN {nome} {tipo}"
            )
    conexao.commit()
    conexao.close()