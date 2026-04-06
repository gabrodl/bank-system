import textwrap
from abc import ABC, abstractmethod


class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self):
        pass

    def adicionar_conta(self, conta: 'Conta'):
        self.contas.append(conta)


class Conta():
    def __init__(self, cliente: Cliente, numero: str):
        self._saldo: float = 0
        self._numero = numero
        self._agencia = '0001'
        self._cliente: Cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente: Cliente, numero: str) -> 'Conta':
        return cls(cliente, numero)

    @property
    def saldo(self):
        return self._saldo

    def sacar(self, valor: float) -> bool:
        if self._saldo >= valor:
            self._saldo -= valor
            print("\n=== Saque realizado com sucesso! ===")
            return True
        elif valor <= 0:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

    def depositar(self, valor: float) -> bool:
        if valor <= 0:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False
        else:
            self._saldo += valor
            print("\n=== Depósito realizado com sucesso! ===")
            return True

    def print_conta(self) -> None:
        print(f"{self.saldo},{self._numero},{self._agencia}")


class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta: Conta) -> None:
        pass


class Deposito(Transacao):
    def __init__(self, valor: float):
        self._valor = valor

    def registrar(self, conta: Conta) -> bool:
        return conta.depositar(self._valor)

    def exibir_no_extrato(self):
        return f'Deposito +{self._valor:.2f}'


class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    def registrar(self, conta: Conta) -> bool:
        return conta.sacar(self._valor)

    def exibir_no_extrato(self):
        return f'Saque -{self._valor}'


class Historico:
    def __init__(self):
        self.transacoes: list[Transacao] = []

    def adicionar_transacao(self, transacao: Transacao) -> None:
        self.transacoes.append(transacao)


class PessoaFisica(Cliente):
    def __init__(self, endereco, cpf, nome, data_nascimento):
        super().__init__(endereco)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento


class ContaCorrente(Conta):
    def __init__(self, limite: float, limite_saques: int):
        self._limite = limite
        self._limite_saques = limite_saques

    @property
    def limite(self) -> float:
        return self._limite

    @property
    def limite_saques(self) -> int:
        return self._limite_saques


def menu():
    menu = """\n
    ================ MENU ================
    [ac]\tAcessar Cliente
    [nc]\tNovo Cliente
    [q]\tSair
    => """
    return input(textwrap.dedent(menu))

def menu_cliente():
    menu = """\n
    ================ MENU ================
    [d]\tDepositar
    [s]\tSacar
    [ncc]\tNova conta de Cliente
    [lc]\tListar Contas
    [e]\tExtrato
    [q]\tSair
    => """
    return input(textwrap.dedent(menu))

def listar_contas(cpf, clientes: list[Cliente]):
    cliente = next((cliente for cliente in clientes if cliente.cpf == cpf), None)
    if cliente is not None:
        print('Contas:')
        for conta in cliente.contas:
            conta.print_conta()
    else:
        print('Cliente nao encontrado!!!')

def encontrar_conta(numero_conta, contas):
    for conta in contas:
        if conta._numero == numero_conta:
            return conta
    return None


def main():
    clientes = []
    qt_contas = 0

    while True:
        opcao = menu()

        if opcao == "nc":
            cpf = int(input("Informe o CPF (somente número): "))

            if any(cliente.cpf == cpf for cliente in clientes):
                print('Não foi possivel cadastrar esse cliente')
                continue

            nome = input("Informe o nome completo: ")
            data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
            endereco = input(
                "Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): "
            )
            clientes.append(PessoaFisica(endereco, cpf, nome, data_nascimento))

        elif opcao == "ac":
            cpf_cliente = int(input('Digite o cpf da conta a ser acessada:'))
            cliente = next(
                (cliente for cliente in clientes if cliente.cpf == cpf_cliente)
            )

            if cliente:
                while True:
                    opcao = menu_cliente()

                    if opcao == "d":
                        numero_conta = input(
                            'Digite o numero da conta em que conta deseja depositar: '
                        )
                        valor = float(input("Informe o valor do depósito: "))
                        conta: Conta = encontrar_conta(numero_conta, cliente.contas)

                        if conta:
                            transacao = Deposito(valor)
                            transacao.registrar(conta)
                            conta._historico.adicionar_transacao(transacao)
                        else:
                            print('Conta nao encontrada!!!')

                    elif opcao == "s":
                        valor = float(input("Informe o valor do saque: "))
                        numero_conta = input(
                            'Digite o numero da conta em que conta deseja sacar: '
                        )
                        conta: Conta = encontrar_conta(numero_conta, cliente.contas)

                        if conta and conta._saldo >= valor:
                            transacao = Saque(valor)
                            transacao.registrar(conta)
                            conta._historico.adicionar_transacao(transacao)
                        else:
                            print('Conta nao encontrada!!!')

                    elif opcao == "ncc":
                        qt_contas += 1

                        cliente = next(
                            (cliente for cliente in clientes if cliente.cpf == cpf_cliente)
                        )
                        cliente.adicionar_conta(Conta.nova_conta(cliente, str(qt_contas)))
                        print('\n==== Conta criada com sucesso ====')

                    elif opcao == "lc":
                        listar_contas(cpf_cliente, clientes)

                    elif opcao == "e":
                        numero_conta = input('Digite o numero da conta em que conta deseja o extrato: ')
                        conta: Conta = encontrar_conta(numero_conta, cliente.contas)

                        if conta:
                            print("\n================ EXTRATO ================")
                            for transacao in conta._historico.transacoes:
                                print(f"Movimentação:\t\tR$ {transacao.exibir_no_extrato()}")
                            print("==========================================")
                            print(f'Saldo:{conta._saldo:.2f}')
                            print("==========================================")

                        else:
                            print("\n@@@ Conta nao encontrada @@@")

                    elif opcao == "q":
                        break

            else:
                print("\n@@@ Cliente não cadastrado @@@")
                break

        elif opcao == "q":
            break

        else:
            print("Operação inválida, por favor selecione novamente a operação desejada.")


main()
