"""
Testes de integração para QA Framework
"""

import pytest
import time
from src.qa_framework.core import (
    TestCase, TestResult, TestStatus, TestSuite, QATestRunner
)
from src.qa_framework.assertions import AssertionHelper, AssertionError
from src.qa_framework.fixtures import FixtureManager, DatabaseFixture, APIFixture
from src.qa_framework.mocks import MockManager, MockObject, MockHTTPClient


class IntegrationTestCase(TestCase):
    """TestCase de integração com assertions e fixtures"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
        self.fixture_manager = FixtureManager()
    
    def run(self) -> TestResult:
        try:
            # Executa teste de integração
            self.integration_test()
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Integration test passed",
                metadata={
                    'assertions_count': len(self.assertions.assertions),
                    'fixtures_used': list(self.fixture_manager.fixture_data.keys())
                }
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"Integration test failed: {str(e)}",
                error=str(e)
            )
        finally:
            # Cleanup fixtures
            self.fixture_manager.teardown_all()
    
    def integration_test(self):
        """Método a ser implementado pelas subclasses"""
        pass


class APITestCase(IntegrationTestCase):
    """TestCase para testes de API"""
    
    def integration_test(self):
        # Setup API fixture
        api_data = self.fixture_manager.setup_fixture("test_api")
        
        # Testa configuração da API
        self.assertions.assert_not_none(api_data.get('base_url'))
        self.assertions.assert_not_none(api_data.get('session'))
        self.assertions.assert_in('Content-Type', api_data.get('headers', {}))
        
        # Testa autenticação
        auth_token = api_data.get('auth_token')
        self.assertions.assert_not_none(auth_token)
        self.assertions.assert_true(auth_token.startswith('token_'))


class DatabaseTestCase(IntegrationTestCase):
    """TestCase para testes de banco de dados"""
    
    def integration_test(self):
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


class MockIntegrationTestCase(IntegrationTestCase):
    """TestCase para testes com mocks"""
    
    def integration_test(self):
        # Setup mocks
        mock_manager = MockManager()
        api_mock = mock_manager.create_http_client("test_api")
        
        # Configura respostas mock
        api_mock.set_response('GET', '/users', {
            'status': 200,
            'data': [{'id': 1, 'name': 'Test User'}]
        })
        
        # Simula chamada à API
        response = api_mock.get('/users')
        
        # Testa resposta mock
        self.assertions.assert_equals(200, response['status'])
        self.assertions.assert_type(response['data'], list)
        self.assertions.assert_greater_than(len(response['data']), 0)
        
        # Verifica se a requisição foi registrada
        self.assertions.assert_true(api_mock.verify_request('GET', '/users'))


class TestIntegrationWorkflow:
    """Testes de workflow de integração completo"""
    
    def test_complete_workflow(self):
        """Teste de workflow completo com múltiplos componentes"""
        runner = QATestRunner()
        
        # Adiciona diferentes tipos de testes
        runner.add_test(APITestCase("api_integration_test"))
        runner.add_test(DatabaseTestCase("db_integration_test"))
        runner.add_test(MockIntegrationTestCase("mock_integration_test"))
        
        # Executa todos os testes
        results = runner.run_all_tests()
        
        # Verifica resultados
        assert len(results) == 3
        
        # Todos devem passar
        passed_count = sum(1 for r in results if r.status == TestStatus.PASSED)
        assert passed_count == 3
        
        # Verifica metadata
        for result in results:
            assert 'assertions_count' in result.metadata
            assert 'fixtures_used' in result.metadata
    
    def test_workflow_with_failures(self):
        """Teste de workflow com falhas"""
        class FailingTestCase(IntegrationTestCase):
            def integration_test(self):
                self.assertions.assert_true(False, "Intentional failure")
        
        runner = QATestRunner()
        runner.add_test(APITestCase("api_test"))
        runner.add_test(FailingTestCase("failing_test"))
        runner.add_test(DatabaseTestCase("db_test"))
        
        results = runner.run_all_tests()
        
        assert len(results) == 3
        
        passed_count = sum(1 for r in results if r.status == TestStatus.PASSED)
        failed_count = sum(1 for r in results if r.status == TestStatus.FAILED)
        
        assert passed_count == 2
        assert failed_count == 1


class TestFixtureIntegration:
    """Testes de integração de fixtures"""
    
    def test_multiple_fixtures(self):
        """Teste com múltiplas fixtures"""
        fixture_manager = FixtureManager()
        
        # Registra fixtures
        fixture_manager.register_fixture(APIFixture("test_api"))
        fixture_manager.register_fixture(DatabaseFixture("test_db"))
        
        # Setup de todas as fixtures
        all_data = fixture_manager.setup_all()
        
        # Verifica se ambas foram configuradas
        assert len(all_data) == 2
        assert "test_api" in all_data
        assert "test_db" in all_data
        
        # Verifica dados da API
        api_data = all_data["test_api"]
        assert api_data.get('base_url') is not None
        
        # Verifica dados do DB
        db_data = all_data["test_db"]
        assert db_data.get('connection') is not None
        
        # Teardown
        fixture_manager.teardown_all()
        
        # Verifica cleanup
        summary = fixture_manager.get_fixture_summary()
        assert summary['setup_fixtures'] == 0
    
    def test_fixture_dependency(self):
        """Teste de dependência entre fixtures"""
        class DependentFixture(DatabaseFixture):
            def setup(self):
                # Setup do DB primeiro
                super().setup()
                
                # Adiciona dados dependentes
                return {
                    **super().setup(),
                    'dependent_data': {'requires_db': True}
                }
        
        fixture_manager = FixtureManager()
        fixture_manager.register_fixture(DatabaseFixture("base_db"))
        fixture_manager.register_fixture(DependentFixture("dependent_db"))
        
        # Setup em ordem
        base_data = fixture_manager.setup_fixture("base_db")
        dependent_data = fixture_manager.setup_fixture("dependent_db")
        
        # Verifica dependência
        assert dependent_data.get('dependent_data') is not None
        assert dependent_data.get('dependent_data').get('requires_db') is True
        
        fixture_manager.teardown_all()


class TestMockIntegration:
    """Testes de integração de mocks"""
    
    def test_mock_object_integration(self):
        """Teste de integração com objetos mock"""
        mock_manager = MockManager()
        
        # Cria mock
        service_mock = mock_manager.create_mock("test_service")
        
        # Configura comportamento
        service_mock.when("process_data").then_return({"result": "success"})
        service_mock.when("validate_input").then_return(True).times(3)
        
        # Simula uso do serviço
        result1 = service_mock.process_data({"data": "test"})
        valid1 = service_mock.validate_input({"input": "valid"})
        valid2 = service_mock.validate_input({"input": "valid2"})
        
        # Verifica resultados
        assert result1 == {"result": "success"}
        assert valid1 is True
        assert valid2 is True
        
        # Verifica chamadas
        assert service_mock.verify("process_data")
        assert service_mock.verify("validate_input", times=2)
        
        # Verifica contador
        assert service_mock.get_call_count("process_data") == 1
        assert service_mock.get_call_count("validate_input") == 2
    
    def test_http_client_mock_integration(self):
        """Teste de integração com cliente HTTP mock"""
        mock_manager = MockManager()
        
        # Cria cliente HTTP mock
        http_mock = mock_manager.create_http_client("api_client", "http://test-api.com")
        
        # Configura respostas
        http_mock.set_response('GET', '/users', {
            'status': 200,
            'data': [{'id': 1, 'name': 'User1'}, {'id': 2, 'name': 'User2'}]
        })
        
        http_mock.set_response('POST', '/users', {
            'status': 201,
            'data': {'id': 3, 'name': 'NewUser'}
        })
        
        # Simula requisições
        users_response = http_mock.get('/users')
        create_response = http_mock.post('/users', {'name': 'NewUser'})
        
        # Verifica respostas
        assert users_response['status'] == 200
        assert len(users_response['data']) == 2
        
        assert create_response['status'] == 201
        assert create_response['data']['name'] == 'NewUser'
        
        # Verifica requisições registradas
        assert http_mock.verify_request('GET', '/users')
        assert http_mock.verify_request('POST', '/users')
        assert len(http_mock.requests) == 2


class TestAssertionIntegration:
    """Testes de integração de assertions"""
    
    def test_assertion_workflow(self):
        """Teste de workflow com assertions"""
        assertions = AssertionHelper()
        
        # Testes que passam
        assertions.assert_equals(5, 5)
        assertions.assert_true(True)
        assertions.assert_not_none("test")
        assertions.assert_in("a", "abc")
        
        # Verifica resumo
        summary = assertions.get_assertion_summary()
        assert summary['total'] == 4
        assert summary['passed'] == 4
        assert summary['failed'] == 0
        assert summary['success_rate'] == 100.0
    
    def test_assertion_failures(self):
        """Teste de falhas em assertions"""
        assertions = AssertionHelper()
        
        # Teste que falha
        try:
            assertions.assert_equals(5, 3, "Numbers should be equal")
            assert False, "AssertionError should have been raised"
        except AssertionError as e:
            assert "Numbers should be equal" in str(e)
        
        # Verifica resumo com falha
        summary = assertions.get_assertion_summary()
        assert summary['failed'] > 0
        assert summary['success_rate'] < 100.0
        
        # Verifica assertions falhadas
        failed = assertions.get_failed_assertions()
        assert len(failed) > 0
        assert all(not a.passed for a in failed)


class TestEndToEndIntegration:
    """Testes end-to-end completos"""
    
    def test_complete_qa_workflow(self):
        """Teste completo do workflow QA"""
        # Setup
        runner = QATestRunner()
        mock_manager = MockManager()
        
        # Cria teste completo
        class CompleteTestCase(IntegrationTestCase):
            def integration_test(self):
                # Setup fixtures
                api_data = self.fixture_manager.setup_fixture("test_api")
                db_data = self.fixture_manager.setup_fixture("test_db")
                
                # Setup mocks
                http_mock = mock_manager.create_http_client("external_api")
                http_mock.set_response('GET', '/external', {
                    'status': 200,
                    'data': {'external_data': 'test'}
                })
                
                # Testes de integração
                self.assertions.assert_not_none(api_data)
                self.assertions.assert_not_none(db_data)
                
                # Teste com mock externo
                external_response = http_mock.get('/external')
                self.assertions.assert_equals(200, external_response['status'])
                
                # Teste de workflow completo
                workflow_complete = (
                    api_data is not None and 
                    db_data is not None and 
                    external_response['status'] == 200
                )
                self.assertions.assert_true(workflow_complete, "Complete workflow should work")
        
        # Executa teste
        runner.add_test(CompleteTestCase("complete_workflow_test"))
        results = runner.run_all_tests()
        
        # Verifica resultado
        assert len(results) == 1
        assert results[0].status == TestStatus.PASSED
        
        # Verifica metadata
        metadata = results[0].metadata
        assert metadata['assertions_count'] > 0
        assert len(metadata['fixtures_used']) == 2
        
        # Verifica mocks
        mock_summary = mock_manager.get_summary()
        assert 'http_clients' in mock_summary
        assert len(mock_summary['http_clients']) == 1
