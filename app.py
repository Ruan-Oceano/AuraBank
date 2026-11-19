print("EXECUTANDO NOVA VERSÃO DO AURABANK")

import os
from flask import Flask, render_template, request, redirect, url_for
from AuraBank import Agencia, salvar_dados_bancarios, carregar_dados_bancarios

app = Flask(__name__)

ARQUIVO = "banco_dados.json"

if os.path.exists(ARQUIVO):
    agencia = carregar_dados_bancarios(ARQUIVO)[0]
else:
    agencia = Agencia("AuraBank", "001")

def salvar():
    salvar_dados_bancarios([agencia], ARQUIVO)


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/cadastrar-cliente", methods=["GET", "POST"])
def cadastrar_cliente():
    mensagem = None

    if request.method == "POST":
        nome = request.form["nome"].strip()
        cpf = request.form["cpf"].strip()
        telefone = request.form["telefone"].strip()

        try:
            salario = float(request.form["salario"])
            if salario < 0:
                raise ValueError
        except (ValueError, TypeError):
            mensagem = "Informe um salário válido."
            return render_template("cadastrar_cliente.html", mensagem=mensagem)

        cliente = agencia.cadastrar_cliente(nome, cpf, salario, telefone)

        if cliente:
            salvar()
            return redirect(url_for("inicio"))

        mensagem = "Já existe um cliente cadastrado com esse CPF."

    return render_template("cadastrar_cliente.html", mensagem=mensagem)


@app.route("/criar-conta", methods=["GET", "POST"])
def criar_conta():
    mensagem = None

    if request.method == "POST":
        numero_conta = request.form["numero_conta"].strip()
        cpf_cliente = request.form["cpf_cliente"].strip()
        tipo_conta = request.form["tipo_conta"]

        try:
            if tipo_conta == "corrente":
                taxa = float(request.form.get("taxa_manutencao", 0) or 0)
                conta = agencia.criar_conta_corrente(
                    numero_conta, cpf_cliente, taxa
                )
            elif tipo_conta == "poupanca":
                taxa = float(request.form.get("taxa_rendimento", 0) or 0)
                conta = agencia.criar_conta_poupanca(
                    numero_conta, cpf_cliente, taxa
                )
            else:
                conta = False
        except (ValueError, TypeError):
            conta = False

        if conta:
            mensagem = "Conta criada com sucesso!"
        elif agencia.buscar_cliente(cpf_cliente) is None:
            mensagem = "Cliente não encontrado. Cadastre o cliente primeiro."
        elif agencia.buscar_conta(numero_conta) is not None:
            mensagem = "Já existe uma conta com esse número."
        else:
            mensagem = "Não foi possível criar a conta. Verifique os dados."

        if conta:
            salvar()
            mensagem = "Conta criada com sucesso!"
        else:
            mensagem = "Não foi possível criar a conta. Verifique os dados."

    return render_template("criar_conta.html", mensagem=mensagem)


@app.route("/saldo", methods=["GET", "POST"])
def saldo():
    conta = None
    mensagem = None

    if request.method == "POST":
        numero_conta = request.form["numero_conta"].strip()
        conta = agencia.buscar_conta(numero_conta)

        if conta is None:
            mensagem = "Conta não encontrada."

    return render_template("saldo.html", conta=conta, mensagem=mensagem)


@app.route("/depositar", methods=["GET", "POST"])
def depositar():
    mensagem = None

    if request.method == "POST":
        numero_conta = request.form["numero_conta"].strip()

        try:
            valor = float(request.form["valor"])
            conta = agencia.buscar_conta(numero_conta)
            sucesso = conta is not None and conta.depositar(valor)
        except (ValueError, TypeError):
            sucesso = False

        if sucesso:
            salvar()

        mensagem = (
            "Depósito realizado com sucesso!"
            if sucesso else "Não foi possível realizar o depósito."
        )

    return render_template("depositar.html", mensagem=mensagem)


@app.route("/sacar", methods=["GET", "POST"])
def sacar():
    mensagem = None

    if request.method == "POST":
        numero_conta = request.form["numero_conta"].strip()

        try:
            valor = float(request.form["valor"])
            conta = agencia.buscar_conta(numero_conta)
            sucesso = conta is not None and conta.sacar(valor)
        except (ValueError, TypeError):
            sucesso = False

        if sucesso:
            salvar()

        mensagem = (
            "Saque realizado com sucesso!"
            if sucesso else "Não foi possível realizar o saque."
        )

    return render_template("sacar.html", mensagem=mensagem)


@app.route("/contas")
def listar_contas():
    return render_template("contas.html", contas=agencia.contas)


@app.route("/historico/<numero_conta>")
def historico(numero_conta):
    conta = agencia.buscar_conta(numero_conta)
    if conta is None:
        return redirect(url_for("listar_contas"))

    return render_template(
        "historico.html",
        conta=conta,
        historico=conta.exibir_historico_saldo()
    )


@app.route("/patrimonio")
def patrimonio():
    return render_template(
        "patrimonio.html",
        agencia=agencia,
        patrimonio=agencia.calcular_patrimonio()
    )


if __name__ == "__main__":
    app.run(debug=True)
