from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from db import db


class Usuario(UserMixin, db.Model):
    __tablename__ = 'Usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(30), unique=True, nullable=False)
    # Hash da senha (nunca a senha em si). scrypt do werkzeug cabe em ~160 caracteres.
    senha = db.Column(db.String(255), nullable=False)

    def definir_senha(self, senha):
        self.senha = generate_password_hash(senha, method='scrypt')

    def conferir_senha(self, senha):
        return check_password_hash(self.senha, senha)


class TentativaLogin(db.Model):
    """Falhas de login recentes (limite simples; fica no banco porque a Vercel não guarda memória entre requisições)."""
    __tablename__ = 'tentativas_login'

    id = db.Column(db.Integer, primary_key=True)
    chave = db.Column(db.String(128), nullable=False, index=True)  # hash de IP + nome
    quando = db.Column(db.DateTime, nullable=False, index=True)
