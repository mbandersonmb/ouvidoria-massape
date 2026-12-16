"""Teste rápido da API usando o test client do Flask (não precisa subir servidor)."""
import shutil, tempfile, os, sys
base = os.path.dirname(os.path.abspath(__file__))
tmp = os.path.join(tempfile.mkdtemp(), "t.db")
shutil.copy(os.path.join(base, "..", "banco", "ouvidoria.db"), tmp)
os.environ["DB_PATH"] = tmp
sys.path.insert(0, base)
from app import app

c = app.test_client()
def ok(cond, msg):
    print(("OK   " if cond else "FALHA"), msg)
    if not cond: sys.exit(1)

def login(email, senha):
    r = c.post("/api/login", json={"email": email, "senha": senha})
    return r, {"Authorization": "Bearer " + (r.json or {}).get("token", "")}

# login
r, H_MARIA = login("maria@email.com", "senha123"); ok(r.status_code == 200, "login cidadão")
r, _ = login("maria@email.com", "errada");          ok(r.status_code == 401, "senha errada bloqueia")
r, H_ADMIN = login("admin@massape.ce.gov.br", "admin123"); ok(r.status_code == 200, "login admin")

r = c.post("/api/admin/login", json={"email": "maria@email.com", "senha": "senha123"}); ok(r.status_code == 403, "login da Prefeitura recusa cidadão")
r = c.post("/api/admin/login", json={"email": "admin@massape.ce.gov.br", "senha": "admin123"}); ok(r.status_code == 200 and r.json["usuario"]["tipo_perfil"] == "admin", "login da Prefeitura aceita admin")

# cadastro
r = c.post("/api/cadastro", json={"nome": "Teste", "cpf": "123.456.789-00", "email": "t@t.com", "bairro": "Centro", "senha": "123456"})
ok(r.status_code == 400, "CPF inválido recusado")
r = c.post("/api/cadastro", json={"nome": "Teste", "cpf": "529.982.247-25", "email": "t@t.com", "bairro": "Centro", "senha": "123"})
ok(r.status_code == 400, "senha curta recusada")
r = c.post("/api/cadastro", json={"nome": "Teste", "cpf": "529.982.247-25", "email": "t@t.com", "bairro": "Centro", "senha": "123456"})
ok(r.status_code == 201, "cadastro válido")
r = c.post("/api/cadastro", json={"nome": "Teste", "cpf": "529.982.247-25", "email": "t2@t.com", "bairro": "Centro", "senha": "123456"})
ok(r.status_code == 409, "CPF duplicado recusado")

# anonimato
lista = c.get("/api/denuncias").json
anon = [d for d in lista if d["anonima"]]
ok(anon and all(d["autor"] == "Cidadão Anônimo" for d in anon), "anônimas ocultam o autor")
ok(all("id_usuario" not in d for d in lista), "id_usuario não vaza na API")

# nova denúncia exige login
body = {"titulo": "Teste", "descricao": "x", "bairro": "Centro", "id_secretaria": 9, "anonima": True}
ok(c.post("/api/denuncias", json=body).status_code == 401, "denúncia sem login = 401")
r = c.post("/api/denuncias", json=body, headers=H_MARIA); ok(r.status_code == 201, "denúncia criada")
novo = r.json["id_denuncia"]

# apoio: 1 por cidadão
r = c.post(f"/api/denuncias/{novo}/apoio", headers=H_MARIA); ok(r.status_code == 201 and r.json["total_apoios"] == 1, "apoio registrado")
r = c.post(f"/api/denuncias/{novo}/apoio", headers=H_MARIA); ok(r.status_code == 409, "apoio duplicado recusado")
r = c.delete(f"/api/denuncias/{novo}/apoio", headers=H_MARIA); ok(r.json["total_apoios"] == 0, "apoio removido")

# ranking
rk = c.get("/api/ranking").json
ok(rk == sorted(rk, key=lambda x: -x["total_apoios"]), "ranking ordenado por apoios")
ok(len(c.get("/api/ranking?secretaria=9").json) > 0, "filtro por secretaria")

# admin
ok(c.post(f"/api/denuncias/{novo}/solucao", json={"descricao_solucao": "ok"}, headers=H_MARIA).status_code == 403, "cidadão não registra solução")
r = c.post(f"/api/denuncias/{novo}/solucao", json={"descricao_solucao": "Resolvido"}, headers=H_ADMIN); ok(r.status_code == 201, "admin registra solução")
sol = r.json["id_solucao"]

# resolvidos / curtir / comentar
r = c.post(f"/api/solucoes/{sol}/curtir", headers=H_MARIA); ok(r.json["total_curtidas"] == 1, "curtida")
r = c.post(f"/api/solucoes/{sol}/curtir", headers=H_MARIA); ok(r.json["total_curtidas"] == 0, "descurtida")
r = c.post(f"/api/solucoes/{sol}/comentar", json={"comentario": "Boa!"}, headers=H_MARIA); ok(r.status_code == 201, "comentário")
res = c.get("/api/resolvidos").json
ok(any(x["id_solucao"] == sol and x["comentarios"] for x in res), "resolvidos traz comentários")

# ações e relatório
ok(c.post("/api/acoes", json={"titulo": "a", "resumo": "b", "conteudo": "c", "id_secretaria": 1, "categoria": "Obra"}, headers=H_MARIA).status_code == 403, "cidadão não cria ação")
r = c.post("/api/acoes", json={"titulo": "a", "resumo": "b", "conteudo": "c", "id_secretaria": 1, "categoria": "Obra"}, headers=H_ADMIN); ok(r.status_code == 201, "admin cria ação")
ok(c.get("/api/relatorio").status_code == 401, "relatório exige login")
ok(c.get("/api/relatorio", headers=H_MARIA).status_code == 403, "cidadão não vê o relatório")
rel = c.get("/api/relatorio", headers=H_ADMIN).json
ok(rel["resumo"]["total"] == sum(x["total_denuncias"] for x in rel["por_secretaria"]), "relatório consistente")
print("\nTodos os testes passaram.")
