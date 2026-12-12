"""Cria o banco SQLite da Ouvidoria de Massapê e gera o dump .sql."""
import hashlib, os, secrets, sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "ouvidoria.db")

def gerar_hash(senha: str) -> str:
    sal = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), 200_000).hex()
    return f"pbkdf2_sha256$200000${sal}${h}"

def ler(nome):
    with open(os.path.join(BASE, nome), encoding="utf-8") as f:
        return f.read()

USUARIOS = [  # nome, cpf, email, telefone, bairro, senha, perfil
    ("Administrador", "000.000.000-00", "admin@massape.ce.gov.br", "(88) 90000-0000", "Centro", "admin123", "admin"),
    ("Maria Souza", "111.111.111-11", "maria@email.com", "(88) 91111-1111", "Centro", "senha123", "cidadao"),
    ("João Lima", "222.222.222-22", "joao@email.com", "(88) 92222-2222", "Cohab Nova", "senha123", "cidadao"),
    ("Ana Pereira", "333.333.333-33", "ana@email.com", "(88) 93333-3333", "Santa Úrsula", "senha123", "cidadao"),
    ("Carlos Alves", "444.444.444-44", "carlos@email.com", "(88) 94444-4444", "Cruzeiro", "senha123", "cidadao"),
]

if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
con.executescript(ler("schema.sql"))
con.executemany(
    "INSERT INTO usuarios (nome, cpf, email, telefone, bairro, senha_hash, tipo_perfil) VALUES (?,?,?,?,?,?,?)",
    [(n, c, e, t, b, gerar_hash(s), p) for n, c, e, t, b, s, p in USUARIOS],
)
con.executescript(ler("seed.sql"))
con.commit()

with open(os.path.join(BASE, "dump.sql"), "w", encoding="utf-8") as f:
    for linha in con.iterdump():
        f.write(linha + "\n")
con.close()
print("Banco criado:", DB)
print("Dump gerado: dump.sql")
