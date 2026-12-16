"""API da Ouvidoria Pública Digital de Massapê (Flask + SQLite)."""
import hashlib, hmac, os, re, sqlite3, uuid
from functools import wraps

from flask import Flask, g, jsonify, request, send_from_directory
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE, "..", "banco", "ouvidoria.db"))
SECRET_KEY = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")
TOKEN_VALIDADE = 60 * 60 * 24 * 7  # 7 dias
ORIGENS_PERMITIDAS = os.environ.get("CORS_ORIGINS", "*")

BAIRROS = [
    "Centro", "Cruzeiro", "Ginásio", "Santa Úrsula", "Alto da Cadeia", "São João",
    "Nossa Senhora de Fátima", "Luís da Hora Pereira", "Cartucha", "Alto da Boa Vista",
    "Cohab Nova", "Campos Belos", "Rodagem", "Corte do Ananás", "Tamanduá", "Favelinha",
    "Distrito de Mumbaba", "Distrito de Salgadinho", "Distrito de Padre Linhares",
    "Distrito de Aiuá", "Distrito de Tangente", "Distrito de Ipaguaçu Mirim",
]
CATEGORIAS = ["Obra", "Saúde", "Educação", "Evento", "Comunicado"]
STATUS = ["Pendente", "Em Andamento", "Resolvido"]

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", os.path.join(BASE, "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # fotos de até 5 MB
serializer = URLSafeTimedSerializer(SECRET_KEY, salt="ouvidoria-auth")


# ---------------------------------------------------------------- banco
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def fechar_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def consulta(sql, params=()):
    return [dict(r) for r in get_db().execute(sql, params).fetchall()]


def consulta_um(sql, params=()):
    r = get_db().execute(sql, params).fetchone()
    return dict(r) if r else None


# ---------------------------------------------------------------- utilidades
@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = ORIGENS_PERMITIDAS
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


@app.route("/api/<path:_p>", methods=["OPTIONS"])
def preflight(_p):
    return "", 204


def erro(msg, codigo=400):
    return jsonify({"erro": msg}), codigo


def corpo():
    return request.get_json(silent=True) or {}


def gerar_hash(senha):
    sal = os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), 200_000).hex()
    return f"pbkdf2_sha256$200000${sal}${h}"


def conferir_senha(senha, armazenado):
    try:
        _, it, sal, h = armazenado.split("$")
        novo = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), int(it)).hex()
        return hmac.compare_digest(novo, h)
    except ValueError:
        return False


def cpf_valido(cpf):
    d = re.sub(r"\D", "", cpf)
    if len(d) != 11 or d == d[0] * 11:
        return False
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if (soma * 10 % 11) % 10 != int(d[n]):
            return False
    return True


def formatar_cpf(cpf):
    d = re.sub(r"\D", "", cpf)
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def usuario_atual():
    cab = request.headers.get("Authorization", "")
    if not cab.startswith("Bearer "):
        return None
    try:
        dados = serializer.loads(cab[7:], max_age=TOKEN_VALIDADE)
    except (BadSignature, SignatureExpired):
        return None
    return consulta_um(
        "SELECT id_usuario, nome, email, bairro, tipo_perfil FROM usuarios WHERE id_usuario = ?",
        (dados["id"],),
    )


def exige_login(f):
    @wraps(f)
    def interno(*a, **kw):
        u = usuario_atual()
        if not u:
            return erro("Faça login para continuar.", 401)
        g.usuario = u
        return f(*a, **kw)
    return interno


def exige_admin(f):
    @wraps(f)
    @exige_login
    def interno(*a, **kw):
        if g.usuario["tipo_perfil"] != "admin":
            return erro("Apenas administradores podem fazer isso.", 403)
        return f(*a, **kw)
    return interno


def id_usuario_logado_opcional():
    u = usuario_atual()
    return u["id_usuario"] if u else None


# SELECT base das denúncias. O id do autor NUNCA sai da API; denúncias anônimas
# não revelam o nome, mesmo no JSON.
SQL_DENUNCIAS = """
SELECT d.id_denuncia, d.titulo, d.descricao, d.bairro, d.endereco_referencia, d.foto_url,
       d.status, d.anonima, d.data_criacao,
       s.id_secretaria, s.nome_secretaria, s.sigla,
       CASE WHEN d.anonima = 1 THEN 'Cidadão Anônimo' ELSE u.nome END AS autor,
       (SELECT COUNT(*) FROM apoios_denuncia ap WHERE ap.id_denuncia = d.id_denuncia) AS total_apoios,
       (SELECT COUNT(*) FROM apoios_denuncia ap
         WHERE ap.id_denuncia = d.id_denuncia AND ap.id_usuario = :uid) AS eu_apoiei
FROM denuncias d
JOIN secretarias s ON s.id_secretaria = d.id_secretaria
JOIN usuarios u ON u.id_usuario = d.id_usuario
"""


def listar_denuncias(where="", params=None, ordem="d.data_criacao DESC", limite=50):
    p = {"uid": id_usuario_logado_opcional() or 0}
    p.update(params or {})
    sql = f"{SQL_DENUNCIAS} {where} ORDER BY {ordem} LIMIT {int(limite)}"
    linhas = consulta(sql, p)
    for l in linhas:
        l["anonima"] = bool(l["anonima"])
        l["eu_apoiei"] = bool(l["eu_apoiei"])
    return linhas


# ---------------------------------------------------------------- auth
@app.post("/api/cadastro")
def cadastro():
    d = corpo()
    nome = (d.get("nome") or "").strip()
    cpf = (d.get("cpf") or "").strip()
    email = (d.get("email") or "").strip().lower()
    telefone = (d.get("telefone") or "").strip()
    bairro = (d.get("bairro") or "").strip()
    senha = d.get("senha") or ""

    if not all([nome, cpf, email, bairro, senha]):
        return erro("Preencha todos os campos obrigatórios.")
    if not cpf_valido(cpf):
        return erro("CPF inválido.")
    if not EMAIL_RE.match(email):
        return erro("E-mail inválido.")
    if len(senha) < 6:
        return erro("A senha deve ter no mínimo 6 caracteres.")
    if bairro not in BAIRROS:
        return erro("Bairro inválido.")

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO usuarios (nome, cpf, email, telefone, bairro, senha_hash) VALUES (?,?,?,?,?,?)",
            (nome, formatar_cpf(cpf), email, telefone, bairro, gerar_hash(senha)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return erro("CPF ou e-mail já cadastrado.", 409)
    return jsonify({"id_usuario": cur.lastrowid, "mensagem": "Cadastro realizado!"}), 201


@app.post("/api/login")
def login():
    d = corpo()
    email = (d.get("email") or "").strip().lower()
    u = consulta_um("SELECT * FROM usuarios WHERE email = ?", (email,))
    if not u or not conferir_senha(d.get("senha") or "", u["senha_hash"]):
        return erro("E-mail ou senha incorretos.", 401)
    token = serializer.dumps({"id": u["id_usuario"]})
    return jsonify({
        "token": token,
        "usuario": {"id_usuario": u["id_usuario"], "nome": u["nome"], "email": u["email"],
                    "bairro": u["bairro"], "tipo_perfil": u["tipo_perfil"]},
    })


@app.post("/api/admin/login")
def login_admin():
    d = corpo()
    u = consulta_um("SELECT * FROM usuarios WHERE email = ?", ((d.get("email") or "").strip().lower(),))
    if not u or not conferir_senha(d.get("senha") or "", u["senha_hash"]):
        return erro("E-mail ou senha incorretos.", 401)
    if u["tipo_perfil"] != "admin":
        return erro("Esta conta não tem acesso à área da Prefeitura.", 403)
    return jsonify({
        "token": serializer.dumps({"id": u["id_usuario"]}),
        "usuario": {"id_usuario": u["id_usuario"], "nome": u["nome"], "email": u["email"],
                    "bairro": u["bairro"], "tipo_perfil": u["tipo_perfil"]},
    })


@app.get("/api/me")
@exige_login
def me():
    return jsonify(g.usuario)


# ---------------------------------------------------------------- upload de fotos
NOME_FOTO_RE = re.compile(r"^[0-9a-f]{32}\.(jpg|png|webp)$")


def foto_ok(url):
    """Aceita link http(s) ou uma foto enviada para esta API (/uploads/<nome>)."""
    return bool(re.match(r"^https?://", url) or (url.startswith("/uploads/") and NOME_FOTO_RE.match(url[9:])))


def tipo_imagem(dados):
    """Confere o conteúdo real do arquivo, não só a extensão."""
    if dados.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return "webp"
    return None


@app.errorhandler(413)
def arquivo_grande(_e):
    return erro("A foto pode ter no máximo 5 MB.", 413)


@app.post("/api/uploads")
@exige_login
def enviar_foto():
    arq = request.files.get("foto")
    if not arq:
        return erro("Nenhuma foto enviada.")
    dados = arq.read()
    ext = tipo_imagem(dados)
    if not ext:
        return erro("Use uma foto JPG, PNG ou WEBP.")
    nome = f"{uuid.uuid4().hex}.{ext}"
    with open(os.path.join(UPLOAD_DIR, nome), "wb") as f:
        f.write(dados)
    return jsonify({"url": f"/uploads/{nome}"}), 201


@app.get("/uploads/<nome>")
def ver_foto(nome):
    if not NOME_FOTO_RE.match(nome):
        return erro("Arquivo não encontrado.", 404)
    return send_from_directory(UPLOAD_DIR, nome)


# ---------------------------------------------------------------- listas
@app.get("/api/bairros")
def bairros():
    return jsonify(BAIRROS)


@app.get("/api/secretarias")
def secretarias():
    return jsonify(consulta("SELECT id_secretaria, nome_secretaria, sigla, descricao FROM secretarias ORDER BY nome_secretaria"))


# ---------------------------------------------------------------- denúncias
@app.get("/api/denuncias")
def denuncias():
    where, params = [], {}
    sec = request.args.get("secretaria")
    if sec:
        where.append("d.id_secretaria = :sec")
        params["sec"] = sec
    st = request.args.get("status")
    if st in STATUS:
        where.append("d.status = :st")
        params["st"] = st
    bairro = request.args.get("bairro")
    if bairro:
        where.append("d.bairro = :bairro")
        params["bairro"] = bairro
    ordem = "total_apoios DESC, d.data_criacao DESC" if request.args.get("ordem") == "apoios" else "d.data_criacao DESC"
    limite = min(int(request.args.get("limite", 50) or 50), 200)
    sql_where = ("WHERE " + " AND ".join(where)) if where else ""
    return jsonify(listar_denuncias(sql_where, params, ordem, limite))


@app.get("/api/denuncias/recentes")
def denuncias_recentes():
    return jsonify(listar_denuncias("WHERE d.status != 'Resolvido'", {}, "d.data_criacao DESC", 10))


@app.get("/api/ranking")
def ranking():
    sec = request.args.get("secretaria")
    where, params = "WHERE d.status != 'Resolvido'", {}
    if sec:
        where += " AND d.id_secretaria = :sec"
        params["sec"] = sec
    return jsonify(listar_denuncias(where, params, "total_apoios DESC, d.data_criacao DESC", 50))


@app.post("/api/denuncias")
@exige_login
def criar_denuncia():
    d = corpo()
    titulo = (d.get("titulo") or "").strip()
    descricao = (d.get("descricao") or "").strip()
    bairro = (d.get("bairro") or "").strip()
    id_sec = d.get("id_secretaria")
    if not (titulo and descricao and bairro and id_sec):
        return erro("Preencha título, secretaria, bairro e relato.")
    if bairro not in BAIRROS:
        return erro("Bairro inválido.")
    if len(titulo) > 150:
        return erro("O título pode ter no máximo 150 caracteres.")
    foto = (d.get("foto_url") or "").strip() or None
    if foto and not foto_ok(foto):
        return erro("A foto deve ser um link http(s).")
    if not consulta_um("SELECT 1 FROM secretarias WHERE id_secretaria = ?", (id_sec,)):
        return erro("Secretaria inválida.")
    db = get_db()
    cur = db.execute(
        """INSERT INTO denuncias (id_usuario, id_secretaria, titulo, descricao, bairro,
                                  endereco_referencia, foto_url, anonima)
           VALUES (?,?,?,?,?,?,?,?)""",
        (g.usuario["id_usuario"], id_sec, titulo, descricao, bairro,
         (d.get("endereco_referencia") or "").strip() or None, foto, 1 if d.get("anonima") else 0),
    )
    db.commit()
    return jsonify({"id_denuncia": cur.lastrowid, "mensagem": "Denúncia registrada!"}), 201


@app.post("/api/denuncias/<int:id_denuncia>/apoio")
@exige_login
def apoiar(id_denuncia):
    if not consulta_um("SELECT 1 FROM denuncias WHERE id_denuncia = ?", (id_denuncia,)):
        return erro("Denúncia não encontrada.", 404)
    db = get_db()
    try:
        db.execute("INSERT INTO apoios_denuncia (id_denuncia, id_usuario) VALUES (?,?)",
                   (id_denuncia, g.usuario["id_usuario"]))
        db.commit()
    except sqlite3.IntegrityError:
        return erro("Você já apoiou esta denúncia.", 409)
    total = consulta_um("SELECT COUNT(*) AS n FROM apoios_denuncia WHERE id_denuncia = ?", (id_denuncia,))["n"]
    return jsonify({"total_apoios": total, "eu_apoiei": True}), 201


@app.delete("/api/denuncias/<int:id_denuncia>/apoio")
@exige_login
def remover_apoio(id_denuncia):
    db = get_db()
    db.execute("DELETE FROM apoios_denuncia WHERE id_denuncia = ? AND id_usuario = ?",
               (id_denuncia, g.usuario["id_usuario"]))
    db.commit()
    total = consulta_um("SELECT COUNT(*) AS n FROM apoios_denuncia WHERE id_denuncia = ?", (id_denuncia,))["n"]
    return jsonify({"total_apoios": total, "eu_apoiei": False})


@app.patch("/api/denuncias/<int:id_denuncia>/status")
@exige_admin
def mudar_status(id_denuncia):
    novo = corpo().get("status")
    if novo not in ("Pendente", "Em Andamento"):
        return erro("Use 'Pendente' ou 'Em Andamento'. Para resolver, registre a solução.")
    db = get_db()
    cur = db.execute("UPDATE denuncias SET status = ? WHERE id_denuncia = ?", (novo, id_denuncia))
    db.commit()
    if cur.rowcount == 0:
        return erro("Denúncia não encontrada.", 404)
    return jsonify({"status": novo})


@app.post("/api/denuncias/<int:id_denuncia>/solucao")
@exige_admin
def registrar_solucao(id_denuncia):
    d = corpo()
    desc = (d.get("descricao_solucao") or "").strip()
    if not desc:
        return erro("Descreva o serviço executado.")
    foto = (d.get("foto_depois_url") or "").strip() or None
    if foto and not foto_ok(foto):
        return erro("A foto deve ser um link http(s).")
    if not consulta_um("SELECT 1 FROM denuncias WHERE id_denuncia = ?", (id_denuncia,)):
        return erro("Denúncia não encontrada.", 404)
    db = get_db()
    try:
        cur = db.execute("INSERT INTO solucoes (id_denuncia, descricao_solucao, foto_depois_url) VALUES (?,?,?)",
                         (id_denuncia, desc, foto))
    except sqlite3.IntegrityError:
        return erro("Esta denúncia já possui solução registrada.", 409)
    db.execute("UPDATE denuncias SET status = 'Resolvido' WHERE id_denuncia = ?", (id_denuncia,))
    db.commit()
    return jsonify({"id_solucao": cur.lastrowid}), 201


# ---------------------------------------------------------------- resolvidos
@app.get("/api/resolvidos")
def resolvidos():
    uid = id_usuario_logado_opcional() or 0
    itens = consulta(
        """
        SELECT sol.id_solucao, sol.descricao_solucao, sol.foto_depois_url, sol.data_resolucao,
               d.id_denuncia, d.titulo, d.descricao, d.bairro, d.foto_url AS foto_antes_url,
               s.nome_secretaria, s.sigla,
               COUNT(DISTINCT CASE WHEN i.curtiu = 1 THEN i.id_usuario END) AS total_curtidas,
               COUNT(DISTINCT CASE WHEN i.curtiu = 1 AND i.id_usuario = :uid THEN i.id_usuario END) AS eu_curti
        FROM solucoes sol
        JOIN denuncias d ON d.id_denuncia = sol.id_denuncia
        JOIN secretarias s ON s.id_secretaria = d.id_secretaria
        LEFT JOIN interacoes_solucao i ON i.id_solucao = sol.id_solucao
        GROUP BY sol.id_solucao
        ORDER BY sol.data_resolucao DESC
        """,
        {"uid": uid},
    )
    for it in itens:
        it["eu_curti"] = bool(it["eu_curti"])
        it["comentarios"] = consulta(
            """SELECT u.nome AS autor, i.comentario, i.data_interacao
               FROM interacoes_solucao i JOIN usuarios u ON u.id_usuario = i.id_usuario
               WHERE i.id_solucao = ? AND i.comentario IS NOT NULL AND TRIM(i.comentario) != ''
               ORDER BY i.data_interacao ASC""",
            (it["id_solucao"],),
        )
    return jsonify(itens)


@app.post("/api/solucoes/<int:id_solucao>/curtir")
@exige_login
def curtir(id_solucao):
    if not consulta_um("SELECT 1 FROM solucoes WHERE id_solucao = ?", (id_solucao,)):
        return erro("Solução não encontrada.", 404)
    db, uid = get_db(), g.usuario["id_usuario"]
    ja = consulta_um("SELECT 1 FROM interacoes_solucao WHERE id_solucao = ? AND id_usuario = ? AND curtiu = 1",
                     (id_solucao, uid))
    if ja:  # descurtir
        db.execute("UPDATE interacoes_solucao SET curtiu = 0 WHERE id_solucao = ? AND id_usuario = ?",
                   (id_solucao, uid))
        curtiu = False
    else:
        db.execute("INSERT INTO interacoes_solucao (id_solucao, id_usuario, curtiu) VALUES (?,?,1)",
                   (id_solucao, uid))
        curtiu = True
    db.commit()
    total = consulta_um(
        "SELECT COUNT(DISTINCT id_usuario) AS n FROM interacoes_solucao WHERE id_solucao = ? AND curtiu = 1",
        (id_solucao,))["n"]
    return jsonify({"eu_curti": curtiu, "total_curtidas": total})


@app.post("/api/solucoes/<int:id_solucao>/comentar")
@exige_login
def comentar(id_solucao):
    texto = (corpo().get("comentario") or "").strip()
    if not texto:
        return erro("Escreva um comentário.")
    if len(texto) > 500:
        return erro("O comentário pode ter no máximo 500 caracteres.")
    if not consulta_um("SELECT 1 FROM solucoes WHERE id_solucao = ?", (id_solucao,)):
        return erro("Solução não encontrada.", 404)
    db = get_db()
    db.execute("INSERT INTO interacoes_solucao (id_solucao, id_usuario, curtiu, comentario) VALUES (?,?,0,?)",
               (id_solucao, g.usuario["id_usuario"], texto))
    db.commit()
    return jsonify({"autor": g.usuario["nome"], "comentario": texto}), 201


# ---------------------------------------------------------------- ações da prefeitura
@app.get("/api/acoes")
def acoes():
    return jsonify(consulta(
        """SELECT a.id_acao, a.titulo, a.resumo, a.conteudo, a.foto_capa_url, a.categoria,
                  a.data_publicacao, s.nome_secretaria, s.sigla
           FROM acoes_prefeitura a JOIN secretarias s ON s.id_secretaria = a.id_secretaria
           ORDER BY a.data_publicacao DESC LIMIT 20"""))


@app.post("/api/acoes")
@exige_admin
def criar_acao():
    d = corpo()
    titulo, resumo, conteudo = (d.get("titulo") or "").strip(), (d.get("resumo") or "").strip(), (d.get("conteudo") or "").strip()
    if not (titulo and resumo and conteudo and d.get("id_secretaria")):
        return erro("Preencha título, resumo, conteúdo e secretaria.")
    if d.get("categoria") not in CATEGORIAS:
        return erro("Categoria inválida.")
    if len(resumo) > 255:
        return erro("O resumo pode ter no máximo 255 caracteres.")
    foto = (d.get("foto_capa_url") or "").strip() or None
    db = get_db()
    try:
        cur = db.execute(
            """INSERT INTO acoes_prefeitura (id_secretaria, id_admin, titulo, resumo, conteudo, foto_capa_url, categoria)
               VALUES (?,?,?,?,?,?,?)""",
            (d["id_secretaria"], g.usuario["id_usuario"], titulo, resumo, conteudo, foto, d["categoria"]))
    except sqlite3.IntegrityError:
        return erro("Secretaria inválida.")
    db.commit()
    return jsonify({"id_acao": cur.lastrowid}), 201


# ---------------------------------------------------------------- relatório
@app.get("/api/relatorio")
@exige_admin
def relatorio():
    por_secretaria = consulta("""
        SELECT s.nome_secretaria, s.sigla,
               COUNT(d.id_denuncia) AS total_denuncias,
               COALESCE(SUM(d.status = 'Pendente'), 0)      AS pendentes,
               COALESCE(SUM(d.status = 'Em Andamento'), 0)  AS em_andamento,
               COALESCE(SUM(d.status = 'Resolvido'), 0)     AS resolvidas,
               (SELECT COUNT(*) FROM acoes_prefeitura a WHERE a.id_secretaria = s.id_secretaria) AS acoes_preventivas
        FROM secretarias s
        LEFT JOIN denuncias d ON d.id_secretaria = s.id_secretaria
        GROUP BY s.id_secretaria
        ORDER BY total_denuncias DESC, s.sigla""")
    top5 = consulta("""
        SELECT d.id_denuncia, d.titulo, d.bairro, s.sigla, d.status, COUNT(ap.id_apoio) AS total_apoios
        FROM denuncias d
        JOIN secretarias s ON s.id_secretaria = d.id_secretaria
        LEFT JOIN apoios_denuncia ap ON ap.id_denuncia = d.id_denuncia
        GROUP BY d.id_denuncia
        ORDER BY total_apoios DESC, d.data_criacao DESC
        LIMIT 5""")
    por_bairro = consulta("""
        SELECT bairro, COUNT(*) AS total FROM denuncias GROUP BY bairro ORDER BY total DESC, bairro""")
    resumo = consulta_um("""
        SELECT COUNT(*) AS total,
               COALESCE(SUM(status = 'Pendente'), 0) AS pendentes,
               COALESCE(SUM(status = 'Em Andamento'), 0) AS em_andamento,
               COALESCE(SUM(status = 'Resolvido'), 0) AS resolvidas
        FROM denuncias""")
    return jsonify({"resumo": resumo, "por_secretaria": por_secretaria, "top5": top5, "por_bairro": por_bairro})


@app.get("/api/saude")
def saude():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
