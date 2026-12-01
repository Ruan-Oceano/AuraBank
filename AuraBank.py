from abc import ABC, abstractmethod
from datetime import datetime
import json


class Transacao:

    def __init__(self, tipo, valor, descricao, saldo_apos):
        self.tipo = tipo
        self.valor = float(valor)
        self.descricao = descricao
        self.data_hora = datetime.now()
        self.saldo_apos = float(saldo_apos)


class Cliente:
    def __init__(self, nome, cpf, salario, telefone):
        self.nome = nome
        self.cpf = str(cpf)
        self.salario = float(salario)
        self.telefone = telefone
        self.contas = []

    def adicionar_conta(self, conta):
        if conta not in self.contas:
            self.contas.append(conta)


class Conta(ABC):

    def __init__(self, numero_conta, cliente):
        self.numero_conta = str(numero_conta)
        self.saldo = 0.0
        self.cliente = cliente
        self.historico_transacoes = []

    @property
    @abstractmethod
    def tipo(self):
        raise NotImplementedError

    def _registrar_transacao(self, tipo, valor, descricao):
        self.historico_transacoes.append(
            Transacao(tipo, valor, descricao, self.saldo)
        )

    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            return False

        self.saldo += valor
        self._registrar_transacao("Depósito", valor, "Depósito realizado")
        return True

    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0 or valor > self.saldo:
            return False

        self.saldo -= valor
        self._registrar_transacao("Saque", valor, "Saque realizado")
        return True

    def transferir(self, valor, conta_destino):
        valor = float(valor)

        if not isinstance(conta_destino, Conta):
            return False
        if conta_destino is self or valor <= 0 or valor > self.saldo:
            return False

        self.saldo -= valor
        conta_destino.saldo += valor

        self._registrar_transacao(
            "Transferência enviada",
            valor,
            f"Transferência para a conta {conta_destino.numero_conta}"
        )
        conta_destino._registrar_transacao(
            "Transferência recebida",
            valor,
            f"Transferência recebida da conta {self.numero_conta}"
        )
        return True

    def exibir_historico_saldo(self):
        return self.historico_transacoes


class ContaCorrente(Conta):
    def __init__(self, numero_conta, cliente, taxa_manutencao=0.0):
        super().__init__(numero_conta, cliente)
        self.taxa_manutencao = float(taxa_manutencao)

    @property
    def tipo(self):
        return "Conta Corrente"

    def descontar_taxa(self):
        if self.taxa_manutencao < 0 or self.taxa_manutencao > self.saldo:
            return False

        self.saldo -= self.taxa_manutencao
        self._registrar_transacao(
            "Taxa de manutenção",
            self.taxa_manutencao,
            "Desconto da taxa de manutenção"
        )
        return True


class ContaPoupanca(Conta):
    def __init__(self, numero_conta, cliente, taxa_rendimento=0.0):
        super().__init__(numero_conta, cliente)
        self.taxa_rendimento = float(taxa_rendimento)

    @property
    def tipo(self):
        return "Conta Poupança"

    def aplicar_rendimento(self):
        if self.taxa_rendimento < 0:
            return False

        rendimento = self.saldo * (self.taxa_rendimento / 100)
        self.saldo += rendimento
        self._registrar_transacao(
            "Rendimento",
            rendimento,
            "Rendimento aplicado"
        )
        return True


class Agencia:
    def __init__(self, nome, numero):
        self.nome = nome
        self.numero = str(numero)
        self.clientes = []
        self.contas = []

    def cadastrar_cliente(self, nome, cpf, salario, telefone):
        cpf = str(cpf)

        if any(cliente.cpf == cpf for cliente in self.clientes):
            return False

        cliente = Cliente(nome, cpf, salario, telefone)
        self.clientes.append(cliente)
        return cliente

    def buscar_cliente(self, cpf):
        cpf = str(cpf)
        for cliente in self.clientes:
            if cliente.cpf == cpf:
                return cliente
        return None

    def adicionar_conta(self, conta):
        if not isinstance(conta, Conta):
            return False
        if self.buscar_conta(conta.numero_conta) is not None:
            return False

        cliente_cadastrado = self.buscar_cliente(conta.cliente.cpf)
        if cliente_cadastrado is not conta.cliente:
            return False

        self.contas.append(conta)
        conta.cliente.adicionar_conta(conta)
        return True

    def criar_conta_corrente(self, numero_conta, cpf_cliente,
                             taxa_manutencao=0.0):
        cliente = self.buscar_cliente(cpf_cliente)
        if cliente is None:
            return False

        conta = ContaCorrente(numero_conta, cliente, taxa_manutencao)
        return conta if self.adicionar_conta(conta) else False

    def criar_conta_poupanca(self, numero_conta, cpf_cliente,
                             taxa_rendimento=0.0):
        cliente = self.buscar_cliente(cpf_cliente)
        if cliente is None:
            return False

        conta = ContaPoupanca(numero_conta, cliente, taxa_rendimento)
        return conta if self.adicionar_conta(conta) else False

    def buscar_conta(self, numero_conta):
        numero_conta = str(numero_conta)
        for conta in self.contas:
            if conta.numero_conta == numero_conta:
                return conta
        return None

    def calcular_patrimonio(self):
        return sum(conta.saldo for conta in self.contas)

def salvar_dados_bancarios(agencias, nome_arquivo="banco_dados.json"):
    dados_export = []

    for agencia in agencias:
        agencia_dict = {
            "numero": agencia.numero,
            "nome": agencia.nome,
            "clientes": []
        }

        for cliente in agencia.clientes:
            cliente_dict = {
                "nome": cliente.nome,
                "cpf": cliente.cpf,
                "salario": cliente.salario,
                "telefone": cliente.telefone,
                "contas": []
            }

            for conta in cliente.contas:
                conta_dict = {
                    "numero_conta": conta.numero_conta,
                    "tipo": (
                        "poupanca"
                        if isinstance(conta, ContaPoupanca)
                        else "corrente"
                    ),
                    "saldo": conta.saldo,
                    "transacoes": [
                        {
                            "tipo": transacao.tipo,
                            "valor": transacao.valor,
                            "descricao": transacao.descricao,
                            "data_hora": transacao.data_hora.isoformat(),
                            "saldo_apos": transacao.saldo_apos
                        }
                        for transacao in conta.historico_transacoes
                    ]
                }

                if isinstance(conta, ContaCorrente):
                    conta_dict["taxa_manutencao"] = conta.taxa_manutencao

                elif isinstance(conta, ContaPoupanca):
                    conta_dict["taxa_rendimento"] = conta.taxa_rendimento

                cliente_dict["contas"].append(conta_dict)

            agencia_dict["clientes"].append(cliente_dict)

        dados_export.append(agencia_dict)

    with open(nome_arquivo, "w", encoding="utf-8") as f:
        json.dump(dados_export, f, indent=2, ensure_ascii=False)

    print(f"Dados bancários salvos em {nome_arquivo}")


def carregar_dados_bancarios(nome_arquivo="banco_dados.json"):
    with open(nome_arquivo, "r", encoding="utf-8") as f:
        dados_brutos = json.load(f)

    agencias = []

    for ag in dados_brutos:
        agencia = Agencia(ag["nome"], ag["numero"])

        for cl in ag["clientes"]:
            cliente = agencia.cadastrar_cliente(
                cl["nome"],
                cl["cpf"],
                cl["salario"],
                cl["telefone"]
            )

            if not cliente:
                continue

            for ct in cl["contas"]:
                if ct["tipo"] == "poupanca":
                    conta = agencia.criar_conta_poupanca(
                        ct["numero_conta"],
                        cliente.cpf,
                        ct.get("taxa_rendimento", 0.0)
                    )
                else:
                    conta = agencia.criar_conta_corrente(
                        ct["numero_conta"],
                        cliente.cpf,
                        ct.get("taxa_manutencao", 0.0)
                    )

                if not conta:
                    continue

                conta.saldo = float(ct["saldo"])

                for tr in ct.get("transacoes", []):
                    transacao = Transacao(
                        tr["tipo"],
                        tr["valor"],
                        tr.get("descricao", ""),
                        tr.get("saldo_apos", 0.0)
                    )

                    if "data_hora" in tr:
                        transacao.data_hora = datetime.fromisoformat(
                            tr["data_hora"]
                        )

                    conta.historico_transacoes.append(transacao)

        agencias.append(agencia)

    return agencias