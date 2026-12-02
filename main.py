"""Sistema bancário orientado a objetos.

Conceitos aplicados: classes, objetos, encapsulamento (@property),
herança, polimorfismo, classes abstratas e métodos especiais (dunder).
"""

import math
import re
from abc import ABC, abstractmethod


class SaldoInsuficienteError(ValueError):
    """Erro lançado quando não há saldo suficiente para a operação."""


class Cliente:
    """Representa o titular de uma conta."""

    def __init__(self, nome, email, cpf):
        # Usa os setters para validar os dados durante a criação.
        self.nome = nome
        self.email = email
        self.cpf = cpf

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ValueError("Nome deve ter pelo menos 3 caracteres.")
        self._nome = valor.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, valor):
        if not isinstance(valor, str):
            raise TypeError("E-mail deve ser um texto.")

        valor = valor.strip()
        if not re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.-]+", valor):
            raise ValueError(f"E-mail inválido: {valor!r}")

        self._email = valor.lower()

    @property
    def cpf(self):
        return self._cpf

    @cpf.setter
    def cpf(self, valor):
        # O CPF é usado no __hash__; por isso, não pode mudar depois
        # que o objeto já foi criado.
        if hasattr(self, "_cpf"):
            raise AttributeError("O CPF não pode ser alterado após a criação.")

        digitos = re.sub(r"\D", "", str(valor))
        if len(digitos) != 11 or len(set(digitos)) == 1:
            raise ValueError(f"CPF inválido: {valor!r}")

        self._cpf = digitos

    def __str__(self):
        return f"{self.nome} ({self.email})"

    def __repr__(self):
        return (
            f"Cliente(nome={self.nome!r}, "
            f"email={self.email!r}, cpf={self.cpf!r})"
        )

    def __eq__(self, outro):
        if not isinstance(outro, Cliente):
            return NotImplemented
        return self.cpf == outro.cpf

    def __hash__(self):
        return hash(self.cpf)


class Conta(ABC):
    """Classe abstrata base para todos os tipos de conta."""

    def __init__(self, numero, titular, saldo_inicial=0.0):
        if not isinstance(titular, Cliente):
            raise TypeError("titular deve ser uma instância de Cliente.")

        if (
            not isinstance(numero, int)
            or isinstance(numero, bool)
            or numero <= 0
        ):
            raise ValueError("Número da conta deve ser um inteiro positivo.")

        self._numero = numero
        self._titular = titular
        self.saldo = saldo_inicial

    @property
    def numero(self):
        return self._numero

    @property
    def titular(self):
        return self._titular

    @property
    def saldo(self):
        return self._saldo

    @saldo.setter
    def saldo(self, valor):
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
        ):
            raise TypeError("Saldo deve ser numérico.")

        if not math.isfinite(valor):
            raise ValueError("Saldo deve ser um número finito.")

        if valor < 0:
            raise ValueError("Saldo não pode ser negativo.")

        self._saldo = round(float(valor), 2)

    @staticmethod
    def _validar_valor_positivo(valor, descricao):
        """Valida valores monetários usados em depósitos e saques."""
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
        ):
            raise TypeError(f"Valor do {descricao} deve ser numérico.")

        if not math.isfinite(valor):
            raise ValueError(f"Valor do {descricao} deve ser finito.")

        if valor <= 0:
            raise ValueError(f"Valor do {descricao} deve ser positivo.")

    def depositar(self, valor):
        """Deposita um valor positivo na conta."""
        self._validar_valor_positivo(valor, "depósito")
        self.saldo = self.saldo + valor

    @abstractmethod
    def sacar(self, valor):
        """Realiza um saque; as regras variam conforme o tipo de conta."""

    @abstractmethod
    def fechar_mes(self):
        """Aplica as regras mensais: tarifas ou rendimentos."""

    def _validar_saque(self, valor):
        self._validar_valor_positivo(valor, "saque")

    def __str__(self):
        return (
            f"{type(self).__name__} nº {self.numero} | "
            f"Titular: {self.titular.nome} | Saldo: R$ {self.saldo:.2f}"
        )

    def __repr__(self):
        return (
            f"{type(self).__name__}(numero={self.numero}, "
            f"titular={self.titular!r}, saldo={self.saldo})"
        )

    def __eq__(self, outro):
        if not isinstance(outro, Conta):
            return NotImplemented
        return self.numero == outro.numero

    def __hash__(self):
        return hash(self.numero)

    def __lt__(self, outro):
        if not isinstance(outro, Conta):
            return NotImplemented
        return self.saldo < outro.saldo


class ContaCorrente(Conta):
    """Conta com tarifa por saque e tarifa mensal de manutenção."""

    TARIFA_SAQUE = 2.50
    TARIFA_MANUTENCAO = 15.00

    def __init__(
        self, numero, titular, saldo_inicial=0.0, limite_saque=1000.0
    ):
        super().__init__(numero, titular, saldo_inicial)
        self.limite_saque = limite_saque

    @property
    def limite_saque(self):
        return self._limite_saque

    @limite_saque.setter
    def limite_saque(self, valor):
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
        ):
            raise TypeError("Limite de saque deve ser numérico.")

        if not math.isfinite(valor) or valor <= 0:
            raise ValueError("Limite de saque deve ser finito e positivo.")

        self._limite_saque = float(valor)

    def sacar(self, valor):
        self._validar_saque(valor)

        if valor > self.limite_saque:
            raise ValueError(
                f"Saque acima do limite de R$ {self.limite_saque:.2f}."
            )

        total = valor + self.TARIFA_SAQUE
        if total > self.saldo:
            raise SaldoInsuficienteError(
                f"Saldo insuficiente (saque + tarifa = R$ {total:.2f})."
            )

        self.saldo -= total

    def fechar_mes(self):
        # Cobra a tarifa sem permitir que o saldo fique negativo.
        self.saldo -= min(self.TARIFA_MANUTENCAO, self.saldo)

    def __str__(self):
        return (
            f"{super().__str__()} | "
            f"Limite de saque: R$ {self.limite_saque:.2f}"
        )


class ContaPoupanca(Conta):
    """Conta que rende juros mensais e não cobra tarifas."""

    def __init__(
        self, numero, titular, saldo_inicial=0.0, taxa_rendimento=0.005
    ):
        super().__init__(numero, titular, saldo_inicial)
        self.taxa_rendimento = taxa_rendimento

    @property
    def taxa_rendimento(self):
        return self._taxa_rendimento

    @taxa_rendimento.setter
    def taxa_rendimento(self, valor):
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
        ):
            raise TypeError("Taxa de rendimento deve ser numérica.")

        if not math.isfinite(valor) or not 0 <= valor <= 0.10:
            raise ValueError(
                "Taxa de rendimento deve estar entre 0 e 0,10."
            )

        self._taxa_rendimento = float(valor)

    def sacar(self, valor):
        self._validar_saque(valor)

        if valor > self.saldo:
            raise SaldoInsuficienteError("Saldo insuficiente para o saque.")

        self.saldo -= valor

    def fechar_mes(self):
        self.saldo += self.saldo * self.taxa_rendimento

    def __str__(self):
        return (
            f"{super().__str__()} | "
            f"Rendimento: {self.taxa_rendimento:.2%}"
        )


def criar_clientes():
    """Cria os cinco clientes usados na demonstração."""
    return [
        Cliente("Salomao Junior", "salomao@email.com", "111.222.333-44"),
        Cliente("Thais Geovana", "thais@email.com", "222.333.444-55"),
        Cliente("Pedro Dias", "pedro@email.com", "333.444.555-66"),
        Cliente("Maria Clara", "maria@email.com", "444.555.666-77"),
        Cliente("Luiza Perone", "luiza@email.com", "555.666.777-88"),
    ]


def main():
    print("=== 1. CRIAÇÃO DE OBJETOS ===")
    Salomao, Thais, Pedro, Maria, Luiza = criar_clientes()

    contas = [
        ContaCorrente(1, Salomao, 1500),
        ContaPoupanca(2, Thais, 3000),
        ContaCorrente(3, Pedro, 800, limite_saque=500),
        ContaPoupanca(4, Maria, 200, taxa_rendimento=0.01),
        ContaCorrente(5, Luiza, 50),
        ContaPoupanca(6, Salomao, 10000),
    ]

    for conta in contas:
        print(conta)

    print("\n=== 2. POLIMORFISMO: sacar() e fechar_mes() ===")
    for conta in contas:
        try:
            conta.sacar(100)
            print(f"Saque ok   -> {conta}")
        except SaldoInsuficienteError as erro:
            print(f"Saque falhou na conta {conta.numero}: {erro}")

    for conta in contas:
        conta.fechar_mes()

    print("Após fechamento do mês:")
    for conta in contas:
        print(" ", conta)

    print("\n=== 3. MÉTODOS ESPECIAIS ===")
    print("repr:", repr(contas[0]))
    print("Contas ordenadas por saldo:")
    for conta in sorted(contas):
        print(
            f"  R$ {conta.saldo:>9.2f} - "
            f"{type(conta).__name__} {conta.numero}"
        )

    print("Maior saldo:", max(contas).numero)
    print("Contas 1 e 1 são iguais?", contas[0] == contas[0])
    print("Contas 1 e 2 são iguais?", contas[0] == contas[1])

    print("\n=== 4. TRATAMENTO DE EXCEÇÕES ===")
    testes = [
        (
            "Cliente com e-mail inválido",
            lambda: Cliente("Fulano", "sem-arroba", "123.456.789-00"),
        ),
        (
            "Cliente com CPF inválido",
            lambda: Cliente("Fulano", "f@email.com", "123"),
        ),
        (
            "Nome curto demais",
            lambda: Cliente("Al", "al@email.com", "123.456.789-00"),
        ),
        (
            "Saldo inicial negativo",
            lambda: ContaCorrente(10, Salomao, -50),
        ),
        ("Depósito negativo", lambda: contas[0].depositar(-10)),
        ("Saque maior que o saldo", lambda: contas[4].sacar(40)),
        ("Saque acima do limite", lambda: contas[2].sacar(900)),
        (
            "Taxa de rendimento inválida",
            lambda: ContaPoupanca(
                11, Salomao, 100, taxa_rendimento=5
            ),
        ),
        ("Instanciar classe abstrata", lambda: Conta(12, Salomao)),
        (
            "Titular que não é Cliente",
            lambda: ContaPoupanca(13, "texto", 100),
        ),
    ]

    for descricao, acao in testes:
        try:
            acao()
            print(f"[SEM ERRO] {descricao}")
        except (ValueError, TypeError) as erro:
            print(
                f"[OK] {descricao}: "
                f"{type(erro).__name__} -> {erro}"
            )


if __name__ == "__main__":
    main()
