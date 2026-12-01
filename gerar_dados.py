
import json
import random
from datetime import datetime

# Gerador determinístico: os valores serão reproduzíveis.
rng = random.Random(42)

clientes_config = [
    ("Ruan", "123", 2000.0, "999"),
    ("Joao", "321", 2500.0, "777"),
    ("Ana", "456", 3500.0, "888"),
    ("Maria", "789", 4200.0, "666"),
    ("Pedro", "987", 2800.0, "555"),
    ("Carlos", "147", 5100.0, "444"),
    ("Juliana", "258", 3200.0, "333"),
    ("Marcos", "369", 4500.0, "222"),
    ("Beatriz", "159", 3900.0, "111"),
    ("Lucas", "753", 2300.0, "101"),
    ("Fernanda", "852", 6000.0, "202"),
    ("Gabriel", "951", 3100.0, "303")
]

# Número da conta, índice do cliente e tipo.
contas_config = [
    ("1001", 0, "corrente"),
    ("1002", 0, "poupanca"),
    ("1003", 1, "poupanca"),
    ("1004", 2, "corrente"),
    ("1005", 2, "poupanca"),
    ("1006", 3, "poupanca"),
    ("1007", 4, "corrente"),
    ("1008", 5, "corrente"),
    ("1009", 5, "poupanca"),
    ("1010", 6, "poupanca"),
    ("1011", 7, "corrente"),
    ("1012", 8, "poupanca"),
    ("1013", 9, "corrente"),
    ("1014", 10, "poupanca"),
    ("1015", 11, "corrente")
]

# Criando os clientes.
clientes = []

for nome, cpf, salario, telefone in clientes_config:
    clientes.append({
        "nome": nome,
        "cpf": cpf,
        "salario": salario,
        "telefone": telefone,
        "contas": []
    })


# Criando as contas e suas transações.
for numero, indice_cliente, tipo in contas_config:

    saldo = 0.0
    transacoes = []

    for mes in range(1, 13):

        # Depósito mensal.
        valor_deposito = round(
            rng.uniform(300, 2000), 2
        )

        saldo += valor_deposito

        transacoes.append({
            "tipo": "Depósito",
            "valor": valor_deposito,
            "descricao": "Depósito mensal realizado",
            "data_hora": datetime(
                2026, mes, 5, 10, 0
            ).isoformat(),
            "saldo_apos": round(saldo, 2)
        })

        # Não gerar saques depois de novembro.
        # Dezembro terá uma movimentação em 01/12.
        if mes < 12:

            valor_saque = round(
                rng.uniform(50, min(500, saldo)),
                2
            )

            saldo -= valor_saque

            transacoes.append({
                "tipo": "Saque",
                "valor": valor_saque,
                "descricao": "Saque mensal realizado",
                "data_hora": datetime(
                    2026, mes, 20, 15, 30
                ).isoformat(),
                "saldo_apos": round(saldo, 2)
            })

    conta = {
        "numero_conta": numero,
        "tipo": tipo,
        "saldo": round(saldo, 2),
        "transacoes": transacoes
    }

    if tipo == "corrente":
        conta["taxa_manutencao"] = round(
            rng.uniform(10, 35), 2
        )
    else:
        conta["taxa_rendimento"] = round(
            rng.uniform(3, 15), 2
        )

    clientes[indice_cliente]["contas"].append(conta)


# Montando a agência.
banco = [
    {
        "numero": "001",
        "nome": "AuraBank",
        "clientes": clientes
    }
]


# Salvando o arquivo JSON.
with open(
    "banco_dados.json",
    "w",
    encoding="utf-8"
) as arquivo:

    json.dump(
        banco,
        arquivo,
        indent=2,
        ensure_ascii=False
    )

print("Banco de dados gerado com sucesso!")
print(f"Clientes: {len(clientes)}")
print(f"Contas: {len(contas_config)}")

total_transacoes = sum(
    len(conta["transacoes"])
    for cliente in clientes
    for conta in cliente["contas"]
)

print(f"Transações: {total_transacoes}")
