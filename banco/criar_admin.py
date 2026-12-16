"""Cria uma conta de administrador"""
import getpass, hashlib, os, secrets, sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ouvidoria.db")

def gerar_hash(senha):
    sal = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), 200_000).hex()
    return f"pbkdf2_sha256$200000${sal}${h}"

nome = input("Nome: ").strip()
cpf = input("CPF (000.000.000-00): ").strip()
email = input("E-mail: ").strip().lower()
senha = getpass.getpass("Senha (mínimo 6 caracteres): ")

if not (nome and cpf and email) or len(senha) < 6:
    raise SystemExit("Preencha todos os campos e use uma senha com 6 caracteres ou mais.")

con = sqlite3.connect(DB)
try:
    con.execute(
        "INSERT INTO usuarios (nome, cpf, email, telefone, bairro, senha_hash, tipo_perfil) VALUES (?,?,?,?,?,?,'admin')",
        (nome, cpf, email, "", "Centro", gerar_hash(senha)),
    )
    con.commit()
    print("Administrador criado:", email)
except sqlite3.IntegrityError:
    print("Já existe uma conta com esse CPF ou e-mail.")
finally:
    con.close()
