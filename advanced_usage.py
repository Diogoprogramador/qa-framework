#!/usr/bin/env python3
"""
Exemplo avançado de uso do QA Framework
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from qa_framework.core import TestCase, TestResult, TestStatus, QATestRunner
from qa_framework.assertions import AssertionHelper
from qa_framework.fixtures import FixtureManager, DatabaseFixture, APIFixture, FileFixture
from qa_framework.mocks import MockManager, MockObject, MockHTTPClient, MockDatabase
from qa_framework.reporting import ReportGenerator
import time


class DatabaseIntegrationTest(TestCase):
    """Teste de integração com banco de dados"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
    
    def run(self) -> TestResult:
        try:
            # Setup database fixture
            db_data = self.fixture_manager.setup_fixture("test_db")
            
            # Testa configuração do DB
            self.assertions.assert_not_none(db_data.get('connection'))
            self.assertions.assert_type(db_data.get('tables'), list)
            self.assertions.assert_greater_than(len(db_data.get('tables', [])), 0)
            
            # Testa tabelas esperadas
            tables = db_data.get('tables', [])
            expected_tables = ['users', 'products', 'orders']
            for table in expected_tables:
                self.assertions.assert_in(table, tables)
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Database integration test passed",
                metadata={
                    'tables_count': len(tables),
                    'tables': tables
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"Database integration test failed: {str(e)}",
                error=str(e)
            )
        finally:
            self.fixture_manager.teardown_all()


class APIIntegrationTest(TestCase):
    """Teste de integração com API"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
        self.mock_manager = MockManager()
    
    def run(self) -> TestResult:
        try:
            # Setup API fixture
            api_data = self.fixture_manager.setup_fixture("test_api")
            
            # Setup mock HTTP client
            http_mock = self.mock_manager.create_http_client("external_api")
            
            # Configura respostas mock
            http_mock.set_response('GET', '/users', {
                'status': 200,
                'data': [
                    {'id': 1, 'name': 'User1', 'email': 'user1@test.com'},
                    {'id': 2, 'name': 'User2', 'email': 'user2@test.com'}
                ]
            })
            
            http_mock.set_response('POST', '/users', {
                'status': 201,
                'data': {'id': 3, 'name': 'NewUser', 'email': 'new@test.com'}
            })
            
            # Testa configuração da API
            self.assertions.assert_not_none(api_data.get('base_url'))
            self.assertions.assert_not_none(api_data.get('session'))
            self.assertions.assert_in('Content-Type', api_data.get('headers', {}))
            
            # Testa autenticação
            auth_token = api_data.get('auth_token')
            self.assertions.assert_not_none(auth_token)
            self.assertions.assert_true(auth_token.startswith('token_'))
            
            # Testa chamadas mock
            users_response = http_mock.get('/users')
            self.assertions.assert_equals(200, users_response['status'])
            self.assertions.assert_type(users_response['data'], list)
            self.assertions.assert_equals(len(users_response['data']), 2)
            
            create_response = http_mock.post('/users', {'name': 'NewUser'})
            self.assertions.assert_equals(201, create_response['status'])
            self.assertions.assert_equals(create_response['data']['name'], 'NewUser')
            
            # Verifica requisições registradas
            self.assertions.assert_true(http_mock.verify_request('GET', '/users'))
            self.assertions.assert_true(http_mock.verify_request('POST', '/users'))
            self.assertions.assert_equals(http_mock.get_request_count('GET'), 1)
            self.assertions.assert_equals(http_mock.get_request_count('POST'), 1)
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="API integration test passed",
                metadata={
                    'api_configured': True,
                    'mock_requests': len(http_mock.requests),
                    'auth_token': auth_token[:10] + "..."
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"API integration test failed: {str(e)}",
                error=str(e)
            )
        finally:
            self.fixture_manager.teardown_all()


class MockServiceTest(TestCase):
    """Teste com serviço mock complexo"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.mock_manager = MockManager()
    
    def run(self) -> TestResult:
        try:
            # Cria mock de serviço
            service_mock = self.mock_manager.create_mock("payment_service")
            
            # Configura comportamento complexo
            service_mock.when("process_payment").then_return(
                {"status": "success", "transaction_id": "12345"}
            ).then_return(
                {"status": "success", "transaction_id": "12346"}
            ).then_raise(
                Exception("Payment gateway error")
            )
            
            service_mock.when("validate_card").then_return(True).times(3)
            
            # Testa comportamento
            # Primeira chamada - sucesso
            result1 = service_mock.process_payment({"amount": 100})
            self.assertions.assert_equals(result1["status"], "success")
            self.assertions.assert_equals(result1["transaction_id"], "12345")
            
            # Segunda chamada - sucesso
            result2 = service_mock.process_payment({"amount": 200})
            self.assertions.assert_equals(result2["status"], "success")
            self.assertions.assert_equals(result2["transaction_id"], "12346")
            
            # Terceira chamada - exceção
            try:
                service_mock.process_payment({"amount": 300})
                self.assertions.assert_true(False, "Deveria lançar exceção")
            except Exception as e:
                self.assertions.assert_true("Payment gateway error" in str(e))
            
            # Testa validação de cartão
            valid1 = service_mock.validate_card("4111111111111111")
            valid2 = service_mock.validate_card("4222222222222222")
            valid3 = service_mock.validate_card("4333333333333333")
            
            self.assertions.assert_true(valid1)
            self.assertions.assert_true(valid2)
            self.assertions.assert_true(valid3)
            
            # Quarta chamada - deve falhar (times(3))
            try:
                service_mock.validate_card("4444444444444444")
                self.assertions.assert_true(False, "Deveria falhar após 3 chamadas")
            except RuntimeError:
                pass  # Esperado
            
            # Verifica chamadas
            self.assertions.assert_equals(service_mock.get_call_count("process_payment"), 3)
            self.assertions.assert_equals(service_mock.get_call_count("validate_card"), 4)
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Mock service test passed",
                metadata={
                    'payment_calls': 3,
                    'validation_calls': 4,
                    'exceptions_tested': 1
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"Mock service test failed: {str(e)}",
                error=str(e)
            )


class FileProcessingTest(TestCase):
    """Teste de processamento de arquivos"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
    
    def run(self) -> TestResult:
        try:
            # Setup file fixture
            file_data = self.fixture_manager.setup_fixture("test_files")
            
            # Testa configuração de arquivos
            self.assertions.assert_not_none(file_data.get('temp_dir'))
            self.assertions.assert_type(file_data.get('files'), list)
            self.assertions.assert_greater_than(file_data.get('file_count', 0), 0)
            
            # Testa processamento dos arquivos
            temp_dir = file_data['temp_dir']
            files = file_data['files']
            
            # Verifica se os arquivos existem
            import os
            for filepath in files:
                self.assertions.assert_true(os.path.exists(filepath))
                self.assertions.assert_greater_than(os.path.getsize(filepath), 0)
            
            # Lê e valida conteúdo dos arquivos
            with open(os.path.join(temp_dir, 'test_input.txt'), 'r') as f:
                content = f.read()
                self.assertions.assert_equals(content, 'Test content for input')
            
            with open(os.path.join(temp_dir, 'test_config.json'), 'r') as f:
                import json
                config = json.load(f)
                self.assertions.assert_true(config.get('test'))
                self.assertions.assert_equals(config.get('version'), '1.0')
            
            with open(os.path.join(temp_dir, 'test_data.csv'), 'r') as f:
                lines = f.readlines()
                self.assertions.assert_equals(len(lines), 3)  # header + 2 data rows
                self.assertions.assert_true(lines[0].startswith('name,age'))
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="File processing test passed",
                metadata={
                    'files_processed': len(files),
                    'temp_dir': temp_dir
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"File processing test failed: {str(e)}",
                error=str(e)
            )
        finally:
            self.fixture_manager.teardown_all()


class EndToEndWorkflowTest(TestCase):
    """Teste end-to-end completo"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
        self.mock_manager = MockManager()
    
    def run(self) -> TestResult:
        try:
            # Setup múltiplas fixtures
            db_data = self.fixture_manager.setup_fixture("test_db")
            api_data = self.fixture_manager.setup_fixture("test_api")
            file_data = self.fixture_manager.setup_fixture("test_files")
            
            # Setup mocks complexos
            user_service_mock = self.mock_manager.create_mock("user_service")
            payment_service_mock = self.mock_manager.create_mock("payment_service")
            
            # Configura mocks
            user_service_mock.when("get_user").then_return({
                'id': 1,
                'name': 'Test User',
                'email': 'test@example.com'
            })
            
            payment_service_mock.when("process_payment").then_return({
                'status': 'success',
                'transaction_id': 'txn_12345'
            })
            
            # Simula workflow completo
            # 1. Buscar usuário
            user = user_service_mock.get_user(1)
            self.assertions.assert_equals(user['id'], 1)
            self.assertions.assert_not_none(user['email'])
            
            # 2. Validar configurações
            self.assertions.assert_not_none(db_data.get('connection'))
            self.assertions.assert_not_none(api_data.get('session'))
            self.assertions.assert_greater_than(file_data.get('file_count', 0), 0)
            
            # 3. Processar pagamento
            payment = payment_service_mock.process_payment({
                'user_id': user['id'],
                'amount': 100.0
            })
            self.assertions.assert_equals(payment['status'], 'success')
            self.assertions.assert_not_none(payment['transaction_id'])
            
            # 4. Verificar integrações
            self.assertions.assert_true(user_service_mock.verify("get_user"))
            self.assertions.assert_true(payment_service_mock.verify("process_payment"))
            
            # 5. Validar estado final
            workflow_complete = (
                user.get('id') == 1 and
                payment.get('status') == 'success' and
                db_data.get('connection') is not None and
                api_data.get('session') is not None
            )
            self.assertions.assert_true(workflow_complete, "Workflow completo deve funcionar")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="End-to-end workflow test passed",
                metadata={
                    'user_id': user['id'],
                    'transaction_id': payment['transaction_id'],
                    'fixtures_used': ['test_db', 'test_api', 'test_files'],
                    'mocks_used': ['user_service', 'payment_service']
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"End-to-end workflow test failed: {str(e)}",
                error=str(e)
            )
        finally:
            self.fixture_manager.teardown_all()


def main():
    print("=== Exemplo Avançado do QA Framework ===\n")
    
    # 1. Teste de integração com banco de dados
    print("1. Teste de Integração com Banco de Dados:")
    db_test = DatabaseIntegrationTest("db_integration")
    db_result = db_test._execute_test()
    
    print(f"Status: {db_result.status.value}")
    print(f"Mensagem: {db_result.message}")
    if db_result.metadata:
        print(f"Metadata: {db_result.metadata}")
    print("-" * 60)
    
    # 2. Teste de integração com API
    print("2. Teste de Integração com API:")
    api_test = APIIntegrationTest("api_integration")
    api_result = api_test._execute_test()
    
    print(f"Status: {api_result.status.value}")
    print(f"Mensagem: {api_result.message}")
    if api_result.metadata:
        print(f"Metadata: {api_result.metadata}")
    print("-" * 60)
    
    # 3. Teste com serviço mock complexo
    print("3. Teste com Serviço Mock Complexo:")
    mock_test = MockServiceTest("mock_service")
    mock_result = mock_test._execute_test()
    
    print(f"Status: {mock_result.status.value}")
    print(f"Mensagem: {mock_result.message}")
    if mock_result.metadata:
        print(f"Metadata: {mock_result.metadata}")
    print("-" * 60)
    
    # 4. Teste de processamento de arquivos
    print("4. Teste de Processamento de Arquivos:")
    file_test = FileProcessingTest("file_processing")
    file_result = file_test._execute_test()
    
    print(f"Status: {file_result.status.value}")
    print(f"Mensagem: {file_result.message}")
    if file_result.metadata:
        print(f"Metadata: {file_result.metadata}")
    print("-" * 60)
    
    # 5. Teste end-to-end completo
    print("5. Teste End-to-End Completo:")
    e2e_test = EndToEndWorkflowTest("e2e_workflow")
    e2e_result = e2e_test._execute_test()
    
    print(f"Status: {e2e_result.status.value}")
    print(f"Mensagem: {e2e_result.message}")
    if e2e_result.metadata:
        print(f"Metadata: {e2e_result.metadata}")
    print("-" * 60)
    
    # 6. Executa todos os testes com runner
    print("\n6. Executando Todos os Testes com Runner:")
    
    runner = QATestRunner()
    
    # Adiciona todos os testes
    runner.add_test(DatabaseIntegrationTest("db_test_1"))
    runner.add_test(APIIntegrationTest("api_test_1"))
    runner.add_test(MockServiceTest("mock_test_1"))
    runner.add_test(FileProcessingTest("file_test_1"))
    runner.add_test(EndToEndWorkflowTest("e2e_test_1"))
    
    # Executa todos
    start_time = time.time()
    results = runner.run_all_tests()
    total_time = time.time() - start_time
    
    # Mostra resumo detalhado
    summary = runner.get_summary()
    print(f"\nResumo da Execução:")
    print(f"Total de testes: {summary['total']}")
    print(f"Passados: {summary['passed']}")
    print(f"Falhados: {summary['failed']}")
    print(f"Erros: {summary['error']}")
    print(f"Taxa de sucesso: {summary['success_rate']:.1f}%")
    print(f"Duração total: {summary['total_duration']:.3f}s")
    print(f"Tempo real: {total_time:.3f}s")
    
    # 7. Análise detalhada dos resultados
    print(f"\n7. Análise Detalhada:")
    
    passed_tests = [r for r in results if r.status == TestStatus.PASSED]
    failed_tests = [r for r in results if r.status == TestStatus.FAILED]
    
    if passed_tests:
        print(f"\n✓ Testes Passados ({len(passed_tests)}):")
        for result in passed_tests:
            print(f"  - {result.name} ({result.duration:.3f}s)")
            if result.metadata:
                for key, value in result.metadata.items():
                    if isinstance(value, (list, dict)):
                        print(f"    {key}: {len(value)} items")
                    else:
                        print(f"    {key}: {value}")
    
    if failed_tests:
        print(f"\n✗ Testes Falhados ({len(failed_tests)}):")
        for result in failed_tests:
            print(f"  - {result.name}: {result.message}")
            if result.error:
                print(f"    Erro: {result.error}")
    
    # 8. Geração de relatórios avançados
    print(f"\n8. Gerando Relatórios Avançados:")
    
    generator = ReportGenerator()
    
    try:
        # Gera todos os formatos
        all_reports = generator.generate_all_formats(results)
        
        print("Relatórios gerados:")
        for format_type, filepath in all_reports.items():
            print(f"  - {format_type.upper()}: {filepath}")
        
        # Relatório console
        console_report = generator.generate_console_report(results)
        print(f"\n{console_report}")
        
    except Exception as e:
        print(f"Erro ao gerar relatórios: {e}")
    
    # 9. Estatísticas dos mocks
    print(f"\n9. Estatísticas dos Mocks:")
    
    # Coleta estatísticas de todos os testes que usaram mocks
    total_mock_summary = {
        'mocks_created': 0,
        'http_requests': 0,
        'database_operations': 0
    }
    
    # Simula coleta de estatísticas (em um caso real, viria dos testes)
    for result in results:
        if result.metadata and 'mocks_used' in result.metadata:
            total_mock_summary['mocks_created'] += len(result.metadata['mocks_used'])
    
    print(f"Mocks criados: {total_mock_summary['mocks_created']}")
    print(f"Requisições HTTP simuladas: {total_mock_summary['http_requests']}")
    print(f"Operações de BD simuladas: {total_mock_summary['database_operations']}")
    
    print("\n=== Exemplo Avançado Concluído! ===")


if __name__ == "__main__":
    main()
