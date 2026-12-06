"""Cria as tabelas no banco apontado por DATABASE_URL (ou no SQLite local, se vazio).

Uso (Neon):
    export DATABASE_URL='postgresql://usuario:senha@host/neondb?sslmode=require'
    python scripts/criar_tabelas.py
É seguro rodar de novo: só cria o que ainda não existe.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app  # noqa: E402
from db import db  # noqa: E402

with app.app_context():
    db.create_all()
    print('Tabelas prontas:', ', '.join(sorted(db.metadata.tables)))
