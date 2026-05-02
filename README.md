# QA Framework

Um framework completo de Quality Assurance (QA) para testes automatizados em Python, projetado para simplificar e padronizar o processo de testes em projetos de software.

## Características

- **Framework Completo**: Testes unitários, integração e performance
- **Assertions Poderosas**: Sistema robusto de validações
- **Fixtures Inteligentes**: Gerenciamento automático de recursos de teste
- **Mocks Avançados**: Sistema de mocking flexível e poderoso
- **Relatórios Detalhados**: Múltiplos formatos de saída (HTML, JSON, XML, CSV)
- **Performance Monitoring**: Análise de performance e escalabilidade
- **CI/CD Ready**: Integração fácil com pipelines de CI/CD

## Instalação

```bash
pip install -r requirements.txt
```

## Guia Rápido

### Teste Unitário Básico

```python
from src.qa_framework.core import TestCase, TestResult, TestStatus
from src.qa_framework.assertions import AssertionHelper

class MyTestCase(TestCase):
    def __init__(self):
        super().__init__("my_test")
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        try:
            # Seus testes aqui
            self.assertions.assert_equals(2 + 2, 4)
            self.assertions.assert_true(True)
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Test passed"
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=str(e)
            )

# Executa o teste
test = MyTestCase()
result = test._execute_test()
print(f"Status: {result.status}")
```

### Usando o Test Runner

```python
from src.qa_framework.core import QATestRunner

runner = QATestRunner()

# Adiciona testes
runner.add_test(MyTestCase())
runner.add_test(AnotherTestCase())

# Executa todos os testes
results = runner.run_all_tests()

# Obtém resumo
summary = runner.get_summary()
print(f"Total: {summary['total']}")
print(f"Passados: {summary['passed']}")
print(f"Taxa de sucesso: {summary['success_rate']:.1f}%")
```

### Assertions

```python
from src.qa_framework.assertions import AssertionHelper

assertions = AssertionHelper()

# Assertions básicas
assertions.assert_equals(5, 5)
assertions.assert_true(condition)
assertions.assert_not_none(value)

# Assertions avançadas
assertions.assert_in(item, container)
assertions.assert_type(value, str)
assertions.assert_between(value, 1, 10)
assertions.assert_regex(text, r"pattern")
assertions.assert_almost_equal(3.14159, 3.14, tolerance=0.01)
```

### Fixtures

```python
from src.qa_framework.fixtures import FixtureManager, DatabaseFixture, APIFixture

fixture_manager = FixtureManager()

# Registra fixtures
fixture_manager.register_fixture(DatabaseFixture("test_db"))
fixture_manager.register_fixture(APIFixture("test_api"))

# Setup de todas as fixtures
data = fixture_manager.setup_all()

# Usa os dados
db_data = data["test_db"]
api_data = data["test_api"]

# Teardown automático
fixture_manager.teardown_all()
```

### Mocks

```python
from src.qa_framework.mocks import MockManager, MockHTTPClient

mock_manager = MockManager()

# Mock de API
api_mock = mock_manager.create_http_client("test_api")
api_mock.set_response('GET', '/users', {
    'status': 200,
    'data': [{'id': 1, 'name': 'User1'}]
})

# Simula chamada
response = api_mock.get('/users')

# Verifica chamada
assert api_mock.verify_request('GET', '/users')
```

### Relatórios

```python
from src.qa_framework.reporting import ReportGenerator

generator = ReportGenerator()

# Gera relatórios em múltiplos formatos
json_file = generator.generate_json_report(results)
html_file = generator.generate_html_report(results)
csv_file = generator.generate_csv_report(results)
xml_file = generator.generate_junit_xml(results)

# Relatório para console
console_report = generator.generate_console_report(results)
print(console_report)
```

## Estrutura do Projeto

```
qa-framework/
├── src/
│   └── qa_framework/
│       ├── __init__.py          # Interface principal
│       ├── core.py              # Núcleo do framework
│       ├── assertions.py        # Sistema de assertions
│       ├── fixtures.py          # Gerenciamento de fixtures
│       ├── mocks.py             # Sistema de mocks
│       └── reporting.py         # Geração de relatórios
├── tests/
│   ├── unit/                    # Testes unitários
│   ├── integration/             # Testes de integração
│   ├── performance/             # Testes de performance
│   └── e2e/                     # Testes end-to-end
├── examples/                    # Exemplos de uso
├── docs/                        # Documentação
├── reports/                     # Relatórios gerados
├── config/                      # Configurações
├── requirements.txt             # Dependências
├── setup.py                     # Setup para distribuição
└── README.md                    # Este arquivo
```

## Tipos de Testes

### Testes Unitários
- Testes isolados de componentes individuais
- Rápidos e determinísticos
- Foco em lógica de negócio

### Testes de Integração
- Interação entre múltiplos componentes
- Uso de fixtures e mocks
- Validação de workflows completos

### Testes de Performance
- Análise de tempo de execução
- Monitoramento de memória
- Testes de carga e escalabilidade

### Testes End-to-End
- Fluxos completos do usuário
- Integração com sistemas externos
- Validação de requisitos de negócio

## Fixtures Disponíveis

- **DatabaseFixture**: Mock de banco de dados
- **APIFixture**: Mock de APIs REST
- **FileFixture**: Gerenciamento de arquivos temporários
- **MockDataFixture**: Geração de dados mock

## Sistema de Mocks

- **MockObject**: Objetos mock genéricos
- **MockHTTPClient**: Clientes HTTP mock
- **MockDatabase**: Bancos de dados mock
- **MockManager**: Gerenciador centralizado

## Formatos de Relatório

- **HTML**: Relatório visual e interativo
- **JSON**: Dados estruturados para integração
- **XML**: Formato JUnit para CI/CD
- **CSV**: Dados tabulares para análise
- **Console**: Saída direta para terminal

## Configuração

### Configuração do Runner

```python
config = {
    'timeout': 30.0,
    'parallel': True,
    'max_workers': 4,
    'retry_failed': True,
    'max_retries': 3
}

runner = QATestRunner(config)
```

### Configuração de Relatórios

```python
generator = ReportGenerator(output_dir="custom_reports")
generator.default_format = "html"
generator.include_tracebacks = True
generator.include_metadata = True
```

## Exemplos Avançados

### Teste com Fixtures e Mocks

```python
class AdvancedTestCase(TestCase):
    def __init__(self):
        super().__init__("advanced_test")
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
        self.mock_manager = MockManager()
    
    def run(self) -> TestResult:
        try:
            # Setup fixtures
            db_data = self.fixture_manager.setup_fixture("test_db")
            
            # Setup mocks
            api_mock = self.mock_manager.create_http_client("external_api")
            api_mock.set_response('GET', '/data', {'status': 200, 'data': []})
            
            # Testes de integração
            self.assertions.assert_not_none(db_data)
            response = api_mock.get('/data')
            self.assertions.assert_equals(200, response['status'])
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Integration test passed"
            )
        finally:
            self.fixture_manager.teardown_all()
```

### Teste de Performance

```python
from tests.performance.test_performance import PerformanceTestCase

class LoadTest(PerformanceTestCase):
    def __init__(self):
        super().__init__("load_test", max_duration=10.0)
    
    def performance_test(self):
        # Simula carga de trabalho
        runner = QATestRunner()
        for i in range(1000):
            runner.add_test(MockTestCase(f"load_test_{i}"))
        
        results = runner.run_all_tests()
        return {
            'tests_executed': len(results),
            'success_rate': sum(1 for r in results if r.status == TestStatus.PASSED) / len(results)
        }
```

## CI/CD Integration

### GitHub Actions

```yaml
name: QA Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: pip install -r requirements.txt
    - name: Run QA tests
      run: python -m pytest tests/ --cov=src
    - name: Generate reports
      run: python examples/run_all_tests.py
    - name: Upload reports
      uses: actions/upload-artifact@v2
      with:
        name: qa-reports
        path: reports/
```

### Jenkins

```groovy
pipeline {
    agent any
    stages {
        stage('Test') {
            steps {
                sh 'pip install -r requirements.txt'
                sh 'python -m pytest tests/ --junitxml=reports/junit.xml'
                sh 'python examples/generate_reports.py'
            }
            post {
                always {
                    publishTestResults testResultsPattern: 'reports/junit.xml'
                    publishHTML([
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'reports',
                        reportFiles: 'test_report.html',
                        reportName: 'QA Report'
                    ])
                }
            }
        }
    }
}
```

## Melhores Práticas

### 1. Organização de Testes
- Separe testes por tipo (unit, integration, performance)
- Use nomes descritivos para testes
- Mantenha testes independentes

### 2. Uso de Fixtures
- Prefira fixtures a setup manual
- Limpe recursos automaticamente
- Reuse fixtures quando possível

### 3. Assertions
- Seja específico nas mensagens
- Use o assertion mais apropriado
- Valide condições importantes

### 4. Mocks
- Mock apenas dependências externas
- Verifique interações importantes
- Mantenha mocks simples

### 5. Performance
- Monitore tempo de execução
- Teste sob carga realista
- Identifique gargalos

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Faça commit das suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

MIT License - veja o arquivo LICENSE para detalhes.

## Autor

QA Team - qa@company.com

## Changelog

### v1.0.0
- Release inicial do QA Framework
- Sistema completo de testes
- Fixtures e mocks integrados
- Múltiplos formatos de relatório
- Testes de performance
- Documentação completa
