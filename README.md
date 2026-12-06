# InfoSênior

Portal para idosos (notícias, documentos, entretenimento e saúde) com cadastro, login e "Minha conta". Projeto criado em equipe no bootcamp da CESAR School; versão publicada por Cassiano Jorge. Flask + Jinja, HTML/CSS/JS puros.

Endereço de produção: https://infosenior.cassianjo.com.br

## Rodar no computador (SQLite)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # opcional; sem SECRET_KEY o app gera uma chave temporária
PORT=5305 .venv/bin/python main.py
```
Abra http://localhost:5305. Sem `DATABASE_URL`, o banco é `instance/database.db` (criado sozinho; a pasta está no `.gitignore`).

## Variáveis de ambiente

| Variável | Para quê |
|---|---|
| `SECRET_KEY` | Assina a sessão e o CSRF. **Obrigatória em produção.** Gere com `python -c "import secrets; print(secrets.token_hex(32))"` |
| `DATABASE_URL` | String de conexão do Postgres (Neon). Vazia = SQLite local. **Obrigatória em produção.** |

Nunca coloque valores reais no código nem no Git.

## Banco na Neon

1. Em https://neon.tech crie um projeto (região mais próxima, ex.: São Paulo) e copie a *connection string* (`postgresql://...?sslmode=require`).
2. Crie as tabelas, uma vez, do seu computador:
   ```bash
   export DATABASE_URL='postgresql://usuario:senha@host/neondb?sslmode=require'
   .venv/bin/python scripts/criar_tabelas.py
   ```
   (Seguro rodar de novo: só cria o que falta.)

## Deploy na Vercel

1. Suba o código para um repositório do GitHub e importe em https://vercel.com/new (preset detectado: Flask; o ponto de entrada é `main.py`, variável `app`). Os arquivos estáticos ficam em `public/static`.
2. Em *Settings > Environment Variables* cadastre `SECRET_KEY` e `DATABASE_URL` (Production).
3. Deploy. Em *Settings > Domains* adicione `infosenior.cassianjo.com.br`.

### CNAME no Registro.br
No painel do domínio `cassianjo.com.br` (DNS > Editar zona), crie: tipo **CNAME**, nome **infosenior**, dados **cname.vercel-dns.com.** (use o valor exato que a Vercel mostrar em Domains). Aguarde a propagação; o HTTPS é emitido automaticamente.

## Segurança (resumo)
Senhas com hash scrypt; CSRF (Flask-WTF) em todos os formulários; cookies `Secure`/`HttpOnly`/`SameSite=Lax`; ORM (queries parametrizadas); limite de 5 falhas de login por 15 min (guardado no banco); CSP, HSTS, X-Frame-Options e demais cabeçalhos; sem recuperação de senha por nome (não há e-mail para confirmar).

## Pendências (TODO)
- Preencher os créditos do time do bootcamp (`templates/base.html` e `templates/creditos.html`).
- Créditos das fotos: `/creditos` (Wikimedia Commons).
- Contatos do rodapé (e-mail e telefone) vieram do projeto original; confirme se continuam valendo.
