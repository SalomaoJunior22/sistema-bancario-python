# Sistema de Gerenciamento Bancário em Python

Projeto desenvolvido para aplicar os conceitos de Programação Orientada a Objetos (POO) por meio da construção de um sistema bancário simplificado.

A aplicação utiliza classes e objetos para representar clientes e diferentes modalidades de contas, explorando recursos como encapsulamento, herança, abstração e polimorfismo.

## Como iniciar o projeto

Para executar a aplicação, é necessário ter o Python 3.8 ou uma versão superior instalado no computador.

No terminal, acesse a pasta do projeto e execute:

```bash
python main.py
```

Não é necessário instalar bibliotecas externas.

## Estrutura das classes

O projeto foi organizado em classes que representam os principais elementos de um sistema bancário:

- **Cliente:** armazena os dados e as informações de identificação do titular.
- **Conta:** classe abstrata que estabelece os atributos e comportamentos comuns às contas.
- **ContaCorrente:** representa uma conta que possui tarifas de movimentação e manutenção.
- **ContaPoupanca:** implementa uma modalidade de conta com rendimento sobre o saldo.
- **SaldoInsuficienteError:** exceção personalizada para situações em que não há saldo disponível para determinada operação.

### Diagrama de classes

```mermaid
classDiagram
    class Conta {
        <<abstract>>
        -int _numero
        -Cliente _titular
        -float _saldo
        +numero int
        +titular Cliente
        +saldo float
        +depositar(valor)
        +sacar(valor)*
        +fechar_mes()*
        +__str__() str
        +__repr__() str
        +__eq__(outro) bool
        +__lt__(outro) bool
    }

    class ContaCorrente {
        +TARIFA_SAQUE float
        +TARIFA_MANUTENCAO float
        -float _limite_saque
        +limite_saque float
        +sacar(valor)
        +fechar_mes()
    }

    class ContaPoupanca {
        -float _taxa_rendimento
        +taxa_rendimento float
        +sacar(valor)
        +fechar_mes()
    }

    class Cliente {
        -str _nome
        -str _email
        -str _cpf
        +nome str
        +email str
        +cpf str
        +__str__() str
        +__repr__() str
        +__eq__(outro) bool
    }

    class SaldoInsuficienteError {
        <<exception>>
    }

    Conta <|-- ContaCorrente
    Conta <|-- ContaPoupanca
    Conta "*" --> "1" Cliente : titular
    ValueError <|-- SaldoInsuficienteError
```

## Conceitos de POO utilizados

Durante o desenvolvimento, foram aplicados diferentes recursos da orientação a objetos:

| Conceito | Aplicação no projeto |
|---|---|
| Herança | As classes `ContaCorrente` e `ContaPoupanca` aproveitam a estrutura definida na classe `Conta`. |
| Composição | A classe `Conta` mantém uma referência ao objeto `Cliente`, que representa seu titular. |
| Abstração | A classe `Conta` define uma estrutura comum e exige a implementação de determinados métodos nas subclasses. |
| Polimorfismo | As operações de saque e fechamento mensal apresentam comportamentos específicos conforme o tipo de conta. |
| Encapsulamento | Os atributos internos são protegidos e acessados por propriedades e métodos. |
| Tratamento de exceções | Uma exceção própria permite identificar situações de saldo insuficiente. |
| Constantes | Tarifas e outros valores fixos são definidos na própria classe, evitando repetições desnecessárias. |

## Controle e validação de dados

Para evitar informações inconsistentes, foram utilizadas propriedades com `@property` e métodos setters.

As verificações são realizadas durante a criação e a alteração dos objetos, conforme as regras estabelecidas para cada atributo.

| Classe | Propriedade | Regra aplicada |
|---|---|---|
| Cliente | nome | Deve conter pelo menos três caracteres. |
| Cliente | email | Precisa apresentar um formato válido e é armazenado em letras minúsculas. |
| Cliente | cpf | Deve possuir 11 dígitos, sem ser composto por números repetidos. |
| Conta | saldo | Aceita valores numéricos, desde que não sejam negativos. |
| Conta | numero | Número inteiro positivo, disponibilizado somente para leitura. |
| Conta | titular | Deve receber um objeto da classe `Cliente`. |
| ContaCorrente | limite_saque | O limite informado deve ser maior que zero. |
| ContaPoupanca | taxa_rendimento | Deve estar dentro do intervalo de 0 a 0,10. |

## Métodos especiais

Também foram utilizados métodos especiais do Python para definir como os objetos se comportam em determinadas situações.

- `__init__`: inicializa os atributos dos objetos.
- `__str__`: fornece uma representação textual mais amigável.
- `__repr__`: apresenta uma representação voltada à identificação do objeto.
- `__eq__`: permite comparar objetos. Clientes são comparados pelo CPF e contas pelo número.
- `__hash__`: possibilita utilizar objetos em estruturas como conjuntos e dicionários, mantendo a compatibilidade com a igualdade definida.
- `__lt__`: estabelece a comparação entre contas com base no saldo, permitindo operações como `sorted()` e `max()`.

## Demonstração de utilização

O exemplo abaixo mostra a criação de um cliente, a abertura de duas modalidades de conta e a realização de operações bancárias.

```python
Salomao = Cliente("Salomao Junior", "salomao@email.com", "111.222.333-44")

corrente = ContaCorrente(1, salomao, saldo_inicial=1500)
poupanca = ContaPoupanca(2, salomao, saldo_inicial=3000)

# Aplicação do polimorfismo
for conta in [corrente, poupanca]:
    conta.sacar(100)
    conta.fechar_mes()
    print(conta)

# Verificação de saldo inválido
try:
    corrente.saldo = -10
except ValueError as erro:
    print(erro)

# Teste da classe abstrata
Conta(3, Salomao)  # Gera TypeError
```

Nesse exemplo, cada modalidade de conta executa suas próprias regras para saque e fechamento mensal, mesmo utilizando os mesmos nomes de métodos.

## Testes realizados

O arquivo `main.py` também funciona como ponto de demonstração das funcionalidades implementadas.

A execução contempla:

- Criação de 5 clientes e 6 contas, totalizando 11 objetos.
- Testes envolvendo as duas modalidades de conta.
- Demonstração de operações com comportamento polimórfico.
- Verificação das regras de validação dos atributos.
- Execução de 10 situações com entradas inválidas, utilizando `try/except` para tratar os erros.
- Verificação do funcionamento da classe abstrata e de suas restrições.

## Considerações finais

O desenvolvimento deste sistema permitiu reunir diferentes conceitos da Programação Orientada a Objetos em uma aplicação prática. A divisão das responsabilidades entre as classes facilita a organização do código, enquanto as validações e o tratamento de exceções ajudam a manter a consistência das operações bancárias.

O projeto também demonstra como a herança, a abstração e o polimorfismo podem ser utilizados para representar diferentes comportamentos dentro de uma mesma aplicação.