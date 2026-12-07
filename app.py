
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import date

app = Flask(__name__)
app.secret_key = "doatech-chave-local"

DB = Path(__file__).with_name("doatech.db")
LIMITE_BAIXO = 5


# CONEXÃO COM O BANCO DE DADOS
def conectar():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


# INICIALIZAÇÃO E ORGANIZAÇÃO DO BANCO
def iniciar_banco():
    with conectar() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                data_recebimento TEXT NOT NULL,
                origem TEXT
            )
        """)

        # Identifica produtos duplicados e soma as quantidades.
        duplicados = db.execute("""
            SELECT
                MIN(id) AS id_principal,
                SUM(quantidade) AS quantidade_total,
                LOWER(TRIM(nome)) AS nome_chave,
                LOWER(TRIM(categoria)) AS categoria_chave
            FROM produtos
            GROUP BY LOWER(TRIM(nome)), LOWER(TRIM(categoria))
            HAVING COUNT(*) > 1
        """).fetchall()

        for item in duplicados:
            principal = item["id_principal"]

            recente = db.execute("""
                SELECT data_recebimento, origem
                FROM produtos
                WHERE LOWER(TRIM(nome)) = ?
                  AND LOWER(TRIM(categoria)) = ?
                ORDER BY data_recebimento DESC, id DESC
                LIMIT 1
            """, (
                item["nome_chave"],
                item["categoria_chave"]
            )).fetchone()

            db.execute("""
                UPDATE produtos
                SET quantidade = ?,
                    data_recebimento = ?,
                    origem = ?
                WHERE id = ?
            """, (
                item["quantidade_total"],
                recente["data_recebimento"],
                recente["origem"],
                principal
            ))

            db.execute("""
                DELETE FROM produtos
                WHERE LOWER(TRIM(nome)) = ?
                  AND LOWER(TRIM(categoria)) = ?
                  AND id != ?
            """, (
                item["nome_chave"],
                item["categoria_chave"],
                principal
            ))


# PÁGINA INICIAL
@app.route("/")
def inicio():
    return render_template("inicio.html")


# CADASTRO DE DOAÇÕES
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    hoje = date.today().isoformat()

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        categoria = request.form.get("categoria", "").strip()
        data_recebimento = request.form.get(
            "data_recebimento", ""
        ).strip()
        origem = request.form.get("origem", "").strip()

        try:
            quantidade = int(
                request.form.get("quantidade", "0")
            )

            if quantidade <= 0:
                raise ValueError

        except (ValueError, TypeError):
            flash("Informe uma quantidade maior que zero.", "erro")
            return render_template("cadastro.html", hoje=hoje)

        if not nome or not categoria or not data_recebimento:
            flash("Preencha nome, categoria e data.", "erro")
            return render_template("cadastro.html", hoje=hoje)

        try:
            date.fromisoformat(data_recebimento)
        except ValueError:
            flash("Informe uma data válida.", "erro")
            return render_template("cadastro.html", hoje=hoje)

        with conectar() as db:
            produto = db.execute("""
                SELECT id, quantidade
                FROM produtos
                WHERE LOWER(TRIM(nome)) = LOWER(TRIM(?))
                  AND LOWER(TRIM(categoria)) = LOWER(TRIM(?))
                LIMIT 1
            """, (nome, categoria)).fetchone()

            if produto:
                # Soma a doação ao produto já cadastrado.
                db.execute("""
                    UPDATE produtos
                    SET quantidade = quantidade + ?,
                        data_recebimento = ?,
                        origem = ?
                    WHERE id = ?
                """, (
                    quantidade,
                    data_recebimento,
                    origem,
                    produto["id"]
                ))

            else:
                # Cadastra um novo produto.
                db.execute("""
                    INSERT INTO produtos
                    (nome, categoria, quantidade, data_recebimento, origem)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    nome,
                    categoria,
                    quantidade,
                    data_recebimento,
                    origem
                ))

        flash("Doação cadastrada com sucesso!", "sucesso")
        return redirect(url_for("estoque"))

    return render_template("cadastro.html", hoje=hoje)


# CONTROLE DE ESTOQUE
@app.route("/estoque")
def estoque():
    with conectar() as db:
        produtos = db.execute("""
            SELECT *
            FROM produtos
            ORDER BY nome COLLATE NOCASE
        """).fetchall()

    total = len(produtos)

    alertas = sum(
        produto["quantidade"] <= LIMITE_BAIXO
        for produto in produtos
    )

    return render_template(
        "estoque.html",
        produtos=produtos,
        total=total,
        alertas=alertas,
        limite=LIMITE_BAIXO
    )


# CONSULTA DE PRODUTOS
@app.route("/consultar")
def consultar():
    termo = request.args.get("q", "").strip()

    with conectar() as db:
        produtos = db.execute("""
            SELECT *
            FROM produtos
            WHERE nome LIKE ? OR categoria LIKE ?
            ORDER BY nome COLLATE NOCASE
        """, (
            f"%{termo}%",
            f"%{termo}%"
        )).fetchall()

    return render_template(
        "consultar.html",
        produtos=produtos,
        termo=termo
    )


# REGISTRO DE SAÍDA DE PRODUTOS
@app.route("/produto/<int:pid>/saida", methods=["POST"])
def saida(pid):
    try:
        quantidade_saida = int(
            request.form.get("quantidade", "0")
        )
    except (ValueError, TypeError):
        quantidade_saida = 0

    with conectar() as db:
        produto = db.execute("""
            SELECT *
            FROM produtos
            WHERE id = ?
        """, (pid,)).fetchone()

        if quantidade_saida <= 0:
            flash("Informe uma quantidade válida.", "erro")

        elif produto is None:
            flash("Produto não encontrado.", "erro")

        elif quantidade_saida > produto["quantidade"]:
            flash(
                "A saída não pode superar o estoque disponível.",
                "erro"
            )

        else:
            db.execute("""
                UPDATE produtos
                SET quantidade = quantidade - ?
                WHERE id = ?
            """, (quantidade_saida, pid))

            flash("Saída registrada com sucesso!", "sucesso")

    return redirect(url_for("estoque"))


# INICIALIZAÇÃO DO BANCO
iniciar_banco()


# EXECUÇÃO DO SISTEMA
if __name__ == "__main__":
    app.run(debug=True)
