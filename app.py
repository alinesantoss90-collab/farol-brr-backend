from database import criar_tabela, conectar
from flask import Flask, jsonify, request
from flask_cors import CORS
from flasgger import Swagger

app = Flask(__name__)
CORS(app)

app.config["SWAGGER"] = {
    "title": "FAROL BRR - API",
    "uiversion": 3,
    "version": "1.0.0",
    "description": "API para gestão regulatória de ativos de energia."
}

swagger = Swagger(app)


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({
        "projeto": "FAROL BRR",
        "mensagem": "API funcionando!",
        "status": "online"
    })


@app.route("/ativos", methods=["POST"])
def cadastrar_ativo():
    """
    Cadastrar ativo
    ---
    tags:
      - Ativos
    parameters:
      - in: body
        name: ativo
        required: true
        schema:
          type: object
          required:
            - codigo
            - equipamento
            - subestacao
          properties:
            codigo:
              type: string
            equipamento:
              type: string
            subestacao:
              type: string
            tensao:
              type: string
            potencia:
              type: string
            fabricante:
              type: string
            situacao:
              type: string
            tuc:
              type: string
            uc:
              type: string
            uar:
              type: string
            data_incorporacao:
              type: string
            valor_bruto:
              type: number
            depreciacao:
              type: number
            metodo_valoracao:
              type: string
              enum:
                - BANCO_DE_PRECOS
                - VOC
                - NAO_IDENTIFICADO
            status_modulo:
              type: string
              enum:
                - COMPLETO
                - INCOMPLETO
                - NAO_IDENTIFICADO
            elegibilidade:
              type: string
              enum:
                - ELEGIVEL
                - NAO_ELEGIVEL
                - PENDENTE
            documento_referencia:
              type: string
            observacoes:
              type: string
    responses:
      201:
        description: Ativo cadastrado
      400:
        description: Dados inválidos
      409:
        description: Código já cadastrado
    """

    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"erro": "Envie os dados do ativo em JSON."}), 400

    obrigatorios = ["codigo", "equipamento", "subestacao"]

    for campo in obrigatorios:
        if not dados.get(campo):
            return jsonify({
                "erro": f"O campo {campo} é obrigatório."
            }), 400

    campos = [
        "codigo", "equipamento", "subestacao", "tensao",
        "potencia", "fabricante", "situacao", "tuc", "uc",
        "uar", "data_incorporacao", "valor_bruto",
        "depreciacao", "metodo_valoracao", "status_modulo",
        "elegibilidade", "documento_referencia", "observacoes"
    ]

    valores = [dados.get(campo) for campo in campos]

    valores[6] = valores[6] or "NAO_INFORMADA"
    valores[13] = valores[13] or "NAO_IDENTIFICADO"
    valores[14] = valores[14] or "NAO_IDENTIFICADO"
    valores[15] = valores[15] or "PENDENTE"

    try:
        conexao = conectar()

        cursor = conexao.execute(
            f"""
            INSERT INTO ativos ({",".join(campos)})
            VALUES ({",".join(["?"] * len(campos))})
            """,
            valores
        )

        conexao.commit()
        novo_id = cursor.lastrowid
        conexao.close()

        return jsonify({
            "mensagem": "Ativo cadastrado com sucesso!",
            "id": novo_id
        }), 201

    except Exception as erro:
        if "UNIQUE constraint failed" in str(erro):
            return jsonify({"erro": "Código já cadastrado."}), 409

        return jsonify({"erro": str(erro)}), 400


@app.route("/ativos", methods=["GET"])
def listar_ativos():
    """
    Listar todos os ativos
    ---
    tags:
      - Ativos
    responses:
      200:
        description: Lista de ativos cadastrados
    """

    conexao = conectar()
    ativos = conexao.execute(
        "SELECT * FROM ativos ORDER BY id"
    ).fetchall()
    conexao.close()

    return jsonify([dict(ativo) for ativo in ativos])


@app.route("/ativos/<int:id>", methods=["GET"])
def consultar_ativo(id):
    """
    Consultar ativo individual
    ---
    tags:
      - Ativos
    parameters:
      - name: id
        in: path
        required: true
        type: integer
    responses:
      200:
        description: Dados do ativo
      404:
        description: Ativo não encontrado
    """

    conexao = conectar()
    ativo = conexao.execute(
        "SELECT * FROM ativos WHERE id = ?", (id,)
    ).fetchone()
    conexao.close()

    if ativo is None:
        return jsonify({"erro": "Ativo não encontrado."}), 404

    return jsonify(dict(ativo))


@app.route("/ativos/<int:id>", methods=["PUT"])
def atualizar_ativo(id):
    """
    Atualizar ativo
    ---
    tags:
      - Ativos
    parameters:
      - name: id
        in: path
        required: true
        type: integer
      - in: body
        name: dados
        schema:
          type: object
    responses:
      200:
        description: Ativo atualizado
      404:
        description: Ativo não encontrado
    """

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict) or not dados:
        return jsonify({"erro": "Informe os dados para atualização."}), 400

    campos = [
        "codigo", "equipamento", "subestacao", "tensao",
        "potencia", "fabricante", "situacao", "tuc", "uc",
        "uar", "data_incorporacao", "valor_bruto",
        "depreciacao", "metodo_valoracao", "status_modulo",
        "elegibilidade", "documento_referencia", "observacoes"
    ]

    atualizacoes = {
        campo: dados[campo]
        for campo in campos if campo in dados
    }

    if not atualizacoes:
        return jsonify({"erro": "Nenhum campo válido informado."}), 400

    conexao = conectar()

    existente = conexao.execute(
        "SELECT id FROM ativos WHERE id = ?", (id,)
    ).fetchone()

    if existente is None:
        conexao.close()
        return jsonify({"erro": "Ativo não encontrado."}), 404

    sql = ", ".join(
        f"{campo} = ?" for campo in atualizacoes
    )

    try:
        conexao.execute(
            f"UPDATE ativos SET {sql} WHERE id = ?",
            list(atualizacoes.values()) + [id]
        )
        conexao.commit()
        conexao.close()

        return jsonify({"mensagem": "Ativo atualizado com sucesso!"})

    except Exception as erro:
        conexao.close()
        return jsonify({"erro": str(erro)}), 400


@app.route("/ativos/<int:id>", methods=["DELETE"])
def excluir_ativo(id):
    """
    Excluir ativo
    ---
    tags:
      - Ativos
    parameters:
      - name: id
        in: path
        required: true
        type: integer
    responses:
      200:
        description: Ativo excluído
      404:
        description: Ativo não encontrado
    """

    conexao = conectar()

    cursor = conexao.execute(
        "DELETE FROM ativos WHERE id = ?", (id,)
    )

    conexao.commit()
    conexao.close()

    if cursor.rowcount == 0:
        return jsonify({"erro": "Ativo não encontrado."}), 404

    return jsonify({"mensagem": "Ativo excluído com sucesso!"})


if __name__ == "__main__":
    criar_tabela()
    app.run(debug=True)