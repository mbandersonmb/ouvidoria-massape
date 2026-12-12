"""Queries do relatório gerencial (corrigidas)."""
import os, sqlite3
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ouvidoria.db")

Q_POR_SECRETARIA = """
SELECT s.nome_secretaria, s.sigla,
       COUNT(d.id_denuncia) AS total_denuncias,
       COALESCE(SUM(d.status = 'Pendente'), 0)      AS pendentes,
       COALESCE(SUM(d.status = 'Em Andamento'), 0)  AS em_andamento,
       COALESCE(SUM(d.status = 'Resolvido'), 0)     AS resolvidas,
       (SELECT COUNT(*) FROM acoes_prefeitura a
         WHERE a.id_secretaria = s.id_secretaria)   AS acoes_preventivas
FROM secretarias s
LEFT JOIN denuncias d ON d.id_secretaria = s.id_secretaria
GROUP BY s.id_secretaria
ORDER BY total_denuncias DESC;
"""

Q_TOP5 = """
SELECT d.id_denuncia, d.titulo, d.bairro, s.sigla, d.status,
       COUNT(ap.id_apoio) AS total_apoios
FROM denuncias d
JOIN secretarias s ON s.id_secretaria = d.id_secretaria
LEFT JOIN apoios_denuncia ap ON ap.id_denuncia = d.id_denuncia
GROUP BY d.id_denuncia
ORDER BY total_apoios DESC
LIMIT 5;
"""

Q_BAIRROS = """
SELECT bairro, COUNT(*) AS total
FROM denuncias GROUP BY bairro ORDER BY total DESC;
"""

if __name__ == "__main__":
    con = sqlite3.connect(DB)
    for nome, q in [("POR SECRETARIA", Q_POR_SECRETARIA), ("TOP 5", Q_TOP5), ("BAIRROS", Q_BAIRROS)]:
        print("\n==", nome)
        for r in con.execute(q):
            print(r)
