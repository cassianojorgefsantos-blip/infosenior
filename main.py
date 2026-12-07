import hashlib
import os
import secrets
from datetime import date, datetime, timedelta, timezone

from flask import Flask, render_template, request, redirect, url_for, abort, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_wtf.csrf import CSRFProtect, CSRFError

from conteudo import SECOES
from db import db
from models import Usuario, TentativaLogin

EM_PRODUCAO = bool(os.environ.get('VERCEL')) or os.environ.get('FLASK_ENV') == 'production'


def montar_url_banco():
    url = os.environ.get('DATABASE_URL', '').strip()
    if not url:
        if EM_PRODUCAO:
            raise RuntimeError('Defina DATABASE_URL (string de conexão da Neon) nas variáveis de ambiente.')
        pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
        os.makedirs(pasta, exist_ok=True)
        return 'sqlite:///' + os.path.join(pasta, 'database.db')
    # A Neon entrega postgresql://...; o driver instalado é o psycopg 3.
    if url.startswith('postgres://'):
        url = 'postgresql://' + url[len('postgres://'):]
    if url.startswith('postgresql://'):
        url = 'postgresql+psycopg://' + url[len('postgresql://'):]
    return url


def montar_chave():
    chave = os.environ.get('SECRET_KEY', '').strip()
    if chave:
        return chave
    if EM_PRODUCAO:
        raise RuntimeError('Defina SECRET_KEY nas variáveis de ambiente.')
    return secrets.token_hex(32)  # só no desenvolvimento: sessões caem ao reiniciar


app = Flask(__name__, static_folder='public/static', static_url_path='/static')
app.config.update(
    SECRET_KEY=montar_chave(),
    SQLALCHEMY_DATABASE_URI=montar_url_banco(),
    SQLALCHEMY_ENGINE_OPTIONS={'pool_pre_ping': True},
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=EM_PRODUCAO,
    REMEMBER_COOKIE_HTTPONLY=True,
    REMEMBER_COOKIE_SAMESITE='Lax',
    REMEMBER_COOKIE_SECURE=EM_PRODUCAO,
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    MAX_CONTENT_LENGTH=64 * 1024,
    WTF_CSRF_TIME_LIMIT=None,  # o token vale enquanto a sessão valer
)

db.init_app(app)
csrf = CSRFProtect(app)

lm = LoginManager(app)
lm.login_view = 'login'
lm.login_message = 'Entre na sua conta para ler as notícias.'
lm.login_message_category = 'info'
lm.session_protection = 'strong'


_tabelas_prontas = False


@app.before_request
def garantir_tabelas():
    """Cria as tabelas que faltam na primeira visita (seguro: só cria o que não existe).
    Em serverless não há passo de instalação, então isso evita rodar um script à mão."""
    global _tabelas_prontas
    if _tabelas_prontas:
        return
    try:
        db.create_all()
        _tabelas_prontas = True
    except Exception:  # outra instância pode ter criado ao mesmo tempo; tenta de novo no próximo pedido
        db.session.rollback()
        app.logger.exception('Falha ao criar as tabelas')


@lm.user_loader
def user_loader(id):
    return db.session.get(Usuario, int(id)) if str(id).isdigit() else None


CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; "
       "img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; "
       "base-uri 'self'; form-action 'self'; frame-ancestors 'none'")


@app.after_request
def cabecalhos(resp):
    resp.headers['Content-Security-Policy'] = CSP
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    resp.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=(), payment=()'
    if EM_PRODUCAO:
        resp.headers['Strict-Transport-Security'] = 'max-age=63072000; includeSubDomains; preload'
    if request.endpoint != 'static':
        resp.headers['Cache-Control'] = 'no-store' if current_user.is_authenticated else 'no-cache'
    return resp


DIAS = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
SENHA_MIN = 8


@app.context_processor
def dados_globais():
    hoje = date.today()
    return {
        'hoje': f'{DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month - 1]}',
        'secoes': SECOES,
        'senha_min': SENHA_MIN,
    }


# ---------- limite de tentativas de login (5 falhas em 15 min por IP + usuário) ----------
LIMITE, JANELA = 5, timedelta(minutes=15)


def _chave_tentativa(nome):
    ip = (request.headers.get('x-forwarded-for', request.remote_addr or '').split(',')[0]).strip()
    return hashlib.sha256(f'{ip}|{nome.lower()}'.encode()).hexdigest()


def _agora():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def bloqueado(chave):
    desde = _agora() - JANELA
    n = db.session.query(TentativaLogin).filter(TentativaLogin.chave == chave, TentativaLogin.quando >= desde).count()
    return n >= LIMITE


def registrar_falha(chave):
    agora = _agora()
    db.session.query(TentativaLogin).filter(TentativaLogin.quando < agora - JANELA).delete()
    db.session.add(TentativaLogin(chave=chave, quando=agora))
    db.session.commit()


def limpar_falhas(chave):
    db.session.query(TentativaLogin).filter(TentativaLogin.chave == chave).delete()
    db.session.commit()


# ---------- páginas ----------
@app.route('/')
def home():
    return render_template('indexcassiano.html')


@app.route('/secao/<slug>')
def secao(slug):
    if slug not in SECOES:
        abort(404)
    return render_template('secao.html', slug=slug, secao=SECOES[slug])


FOTOS = [
    {'uso': 'Lazer (início e seção Entretenimento)', 'titulo': 'Couple relaxing in park.jpg',
     'pagina': 'https://commons.wikimedia.org/wiki/File:Couple_relaxing_in_park.jpg',
     'autor': 'Rhoda Baer (National Cancer Institute)', 'licenca': 'domínio público', 'alteracao': 'recortada pelo layout, redimensionada e convertida para WebP'},
    {'uso': 'Saúde', 'titulo': 'Elderly Couple Eating.jpg',
     'pagina': 'https://commons.wikimedia.org/wiki/File:Elderly_Couple_Eating.jpg',
     'autor': 'Bill Branson (National Cancer Institute)', 'licenca': 'CC0', 'alteracao': 'redimensionada e convertida para WebP'},
    {'uso': 'Documentos', 'titulo': 'Stapel - Akten.jpg',
     'pagina': 'https://commons.wikimedia.org/wiki/File:Stapel_-_Akten.jpg',
     'autor': 'Pedemann', 'licenca': 'CC BY-SA 3.0', 'alteracao': 'redimensionada e convertida para WebP'},
    {'uso': 'Notícias', 'titulo': 'Elderly Man Reading Newspaper - Dunavska Gradina Park - Silistra - Bulgaria',
     'pagina': 'https://commons.wikimedia.org/wiki/File:Elderly_Man_Reading_Newspaper_-_Dunavska_Gradina_Park_-_Silistra_-_Bulgaria_(43042424712).jpg',
     'autor': 'Adam Jones', 'licenca': 'CC BY-SA 2.0', 'alteracao': 'redimensionada e convertida para WebP'},
]


@app.route('/privacidade')
def privacidade():
    return render_template('privacidade.html')


@app.route('/creditos')
def creditos():
    return render_template('creditos.html', fotos=FOTOS)


@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
    if request.method == 'GET':
        return render_template('registrar.html')

    nome = request.form.get('nomeForm', '').strip()
    senha = request.form.get('senhaForm', '')

    if not nome:
        return render_template('registrar.html', erro='Escreva um nome de usuário.', campo='nome')
    if len(nome) > 30:
        return render_template('registrar.html', erro='O nome pode ter no máximo 30 letras.', campo='nome', nome=nome)
    if len(senha) < SENHA_MIN:
        return render_template('registrar.html', erro=f'A senha precisa ter pelo menos {SENHA_MIN} caracteres.',
                               campo='senha', nome=nome)
    if len(senha) > 128:
        return render_template('registrar.html', erro='A senha pode ter no máximo 128 caracteres.',
                               campo='senha', nome=nome)
    if request.form.get('aceito') != 'on':
        return render_template('registrar.html', erro='Marque que você leu a política de privacidade.',
                               campo='aceito', nome=nome)
    if db.session.query(Usuario).filter(db.func.lower(Usuario.nome) == nome.lower()).first():
        return render_template('registrar.html', erro='Esse nome já está em uso. Tente outro.',
                               campo='nome', nome=nome)

    novo = Usuario(nome=nome)
    novo.definir_senha(senha)
    db.session.add(novo)
    db.session.commit()

    login_user(novo)
    flash(f'Conta criada. Seja bem-vindo, {nome.capitalize()}!')
    return redirect(url_for('home'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    nome = request.form.get('nomeForm', '').strip()
    senha = request.form.get('senhaForm', '')
    chave = _chave_tentativa(nome)

    if bloqueado(chave):
        return render_template('login.html', erro='Muitas tentativas. Espere 15 minutos e tente de novo.',
                               campo='senha', nome=nome), 429

    user = db.session.query(Usuario).filter(db.func.lower(Usuario.nome) == nome.lower()).first()
    if not user or not user.conferir_senha(senha):
        registrar_falha(chave)
        return render_template('login.html', erro='Nome ou senha incorretos. Confira e tente de novo.',
                               campo='senha', nome=nome)

    limpar_falhas(chave)
    login_user(user)
    flash(f'Que bom te ver, {user.nome.capitalize()}!')
    destino = request.args.get('next', '')
    # Só volta para páginas deste site (evita redirecionar para fora).
    if not destino.startswith('/') or destino.startswith('//') or '\\' in destino:
        destino = url_for('home')
    return redirect(destino)


@app.route('/esqueceu')
def esqueceu():
    # O site não guarda e-mail, então não há como confirmar quem pede a troca. A versão antiga deixava
    # QUALQUER pessoa trocar a senha de QUALQUER usuário só sabendo o nome. Foi desligada.
    return render_template('esqueceu.html')


@app.route('/minhaconta')
@login_required
def minhaconta():
    return render_template('minhaconta.html', usuario=current_user)


@app.route('/noticia')
@login_required
def noticia():
    return render_template('noticia.html', usuario=current_user)


@app.route('/excluir_conta')
@login_required
def excluir_conta():
    return render_template('excluir.html', usuario=current_user)


@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    flash('Você saiu da conta. Até logo!')
    return redirect(url_for('home'))


@app.route('/deletar', methods=['POST'])
@login_required
def deletar():
    try:
        usuario = db.session.get(Usuario, current_user.id)
        db.session.delete(usuario)
        db.session.commit()
        logout_user()
        flash('Sua conta foi excluída.')
        return redirect(url_for('home'))
    except Exception:
        db.session.rollback()
        return render_template('excluir.html', usuario=current_user,
                               erro='Ocorreu um erro ao excluir sua conta. Tente novamente.')


@app.errorhandler(CSRFError)
def csrf_erro(e):
    flash('A página ficou aberta por muito tempo. Tente de novo.', 'info')
    return redirect(request.referrer if (request.referrer or '').startswith(request.host_url) else url_for('home'))


@app.errorhandler(404)
def nao_achou(e):
    return render_template('erro.html', titulo='Página não encontrada',
                           texto='Esse endereço não existe. Volte ao início e tente de novo.'), 404


@app.errorhandler(429)
@app.errorhandler(413)
def pedido_ruim(e):
    return render_template('erro.html', titulo='Pedido não aceito', texto='Não foi possível concluir. Tente de novo.'), e.code


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=not EM_PRODUCAO, port=int(os.environ.get('PORT', 5000)))
