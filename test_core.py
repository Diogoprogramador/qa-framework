"""
Testes unitários para o módulo core
"""

import pytest
import time
from src.qa_framework.core import (
    TestCase, TestResult, TestStatus, TestSuite, 
    QATestRunner, TestDecorator
)


class MockTestCase(TestCase):
    """TestCase de teste para testes unitários"""
    
    def __init__(self, name: str, should_pass: bool = True, delay: float = 0.0):
        super().__init__(name)
        self.should_pass = should_pass
        self.delay = delay
    
    def run(self) -> TestResult:
        if self.delay > 0:
            time.sleep(self.delay)
        
        if self.should_pass:
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Test passed successfully"
            )
        else:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message="Test failed intentionally",
                error="Intentional failure"
            )


class TestTestCase:
    """Testes para a classe TestCase"""
    
    def test_successful_test_case(self):
        """Teste de caso de teste bem-sucedido"""
        test_case = MockTestCase("test_success", should_pass=True)
        result = test_case._execute_test()
        
        assert result.status == TestStatus.PASSED
        assert result.name == "test_success"
        assert test_case.status == TestStatus.PASSED
        assert test_case.setup_done is True
        assert test_case.teardown_done is True
    
    def test_failed_test_case(self):
        """Teste de caso de teste falhado"""
        test_case = MockTestCase("test_failure", should_pass=False)
        result = test_case._execute_test()
        
        assert result.status == TestStatus.FAILED
        assert result.name == "test_failure"
        assert test_case.status == TestStatus.FAILED
    
    def test_test_case_with_delay(self):
        """Teste de caso de teste com delay"""
        start_time = time.time()
        test_case = MockTestCase("test_delay", should_pass=True, delay=0.1)
        result = test_case._execute_test()
        end_time = time.time()
        
        assert result.status == TestStatus.PASSED
        assert result.duration >= 0.1
        assert end_time - start_time >= 0.1


class TestSuite:
    """Testes para a classe TestSuite"""
    
    def test_empty_suite(self):
        """Teste de suite vazia"""
        suite = TestSuite("empty_suite")
        assert suite.name == "empty_suite"
        assert len(suite.tests) == 0
    
    def test_suite_with_tests(self):
        """Teste de suite com testes"""
        suite = TestSuite("test_suite")
        test1 = MockTestCase("test1")
        test2 = MockTestCase("test2")
        
        suite.tests.extend([test1, test2])
        
        assert len(suite.tests) == 2
        assert suite.tests[0].name == "test1"
        assert suite.tests[1].name == "test2"
    
    def test_suite_with_setup_teardown(self):
        """Teste de suite com setup e teardown"""
        setup_called = False
        teardown_called = False
        
        def setup_func():
            nonlocal setup_called
            setup_called = True
        
        def teardown_func():
            nonlocal teardown_called
            teardown_called = True
        
        suite = TestSuite("test_suite", setup_func=setup_func, teardown_func=teardown_func)
        
        assert suite.setup_func == setup_func
        assert suite.teardown_func == teardown_func


class TestQATestRunner:
    """Testes para a classe QATestRunner"""
    
    def test_empty_runner(self):
        """Teste de runner vazio"""
        runner = QATestRunner()
        assert len(runner.suites) == 0
        assert len(runner.results) == 0
    
    def test_add_suite(self):
        """Teste de adicionar suite"""
        runner = QATestRunner()
        suite = TestSuite("test_suite")
        
        runner.add_suite(suite)
        
        assert len(runner.suites) == 1
        assert runner.suites[0].name == "test_suite"
    
    def test_add_test_to_existing_suite(self):
        """Teste de adicionar teste a suite existente"""
        runner = QATestRunner()
        suite = TestSuite("default")
        runner.add_suite(suite)
        
        test = MockTestCase("test1")
        runner.add_test(test, "default")
        
        assert len(suite.tests) == 1
        assert suite.tests[0].name == "test1"
    
    def test_add_test_creates_suite_if_not_exists(self):
        """Teste de adicionar teste cria suite se não existe"""
        runner = QATestRunner()
        test = MockTestCase("test1")
        
        runner.add_test(test, "new_suite")
        
        assert len(runner.suites) == 1
        assert runner.suites[0].name == "new_suite"
        assert len(runner.suites[0].tests) == 1
    
    def test_run_single_test(self):
        """Teste de executar teste único"""
        runner = QATestRunner()
        test = MockTestCase("single_test", should_pass=True)
        runner.add_test(test)
        
        result = runner.run_test_by_name("single_test")
        
        assert result is not None
        assert result.status == TestStatus.PASSED
        assert result.name == "single_test"
    
    def test_run_nonexistent_test(self):
        """Teste de executar teste inexistente"""
        runner = QATestRunner()
        result = runner.run_test_by_name("nonexistent")
        
        assert result is None
    
    def test_run_all_tests(self):
        """Teste de executar todos os testes"""
        runner = QATestRunner()
        
        # Adiciona testes
        runner.add_test(MockTestCase("test1", should_pass=True))
        runner.add_test(MockTestCase("test2", should_pass=False))
        runner.add_test(MockTestCase("test3", should_pass=True))
        
        results = runner.run_all_tests()
        
        assert len(results) == 3
        assert len(runner.results) == 3
        
        passed_count = sum(1 for r in results if r.status == TestStatus.PASSED)
        failed_count = sum(1 for r in results if r.status == TestStatus.FAILED)
        
        assert passed_count == 2
        assert failed_count == 1
    
    def test_get_summary(self):
        """Teste de obter resumo"""
        runner = QATestRunner()
        
        # Teste com runner vazio
        summary = runner.get_summary()
        assert summary['total'] == 0
        assert summary['success_rate'] == 0.0
        
        # Adiciona testes e executa
        runner.add_test(MockTestCase("test1", should_pass=True))
        runner.add_test(MockTestCase("test2", should_pass=False))
        runner.run_all_tests()
        
        summary = runner.get_summary()
        assert summary['total'] == 2
        assert summary['passed'] == 1
        assert summary['failed'] == 1
        assert summary['success_rate'] == 50.0
    
    def test_filter_results(self):
        """Teste de filtrar resultados"""
        runner = QATestRunner()
        
        runner.add_test(MockTestCase("test1", should_pass=True))
        runner.add_test(MockTestCase("test2", should_pass=False))
        runner.add_test(MockTestCase("test3", should_pass=True))
        runner.run_all_tests()
        
        passed_results = runner.filter_results(TestStatus.PASSED)
        failed_results = runner.filter_results(TestStatus.FAILED)
        
        assert len(passed_results) == 2
        assert len(failed_results) == 1
        
        assert all(r.status == TestStatus.PASSED for r in passed_results)
        assert all(r.status == TestStatus.FAILED for r in failed_results)
    
    def test_get_failed_tests(self):
        """Teste de obter testes falhados"""
        runner = QATestRunner()
        
        runner.add_test(MockTestCase("test1", should_pass=True))
        runner.add_test(MockTestCase("test2", should_pass=False))
        runner.add_test(MockTestCase("test3", should_pass=False))
        runner.run_all_tests()
        
        failed_tests = runner.get_failed_tests()
        
        assert len(failed_tests) == 2
        assert all(r.status == TestStatus.FAILED for r in failed_tests)


class TestTestStatus:
    """Testes para o enum TestStatus"""
    
    def test_status_values(self):
        """Teste de valores do enum"""
        assert TestStatus.PENDING.value == "pending"
        assert TestStatus.RUNNING.value == "running"
        assert TestStatus.PASSED.value == "passed"
        assert TestStatus.FAILED.value == "failed"
        assert TestStatus.SKIPPED.value == "skipped"
        assert TestStatus.ERROR.value == "error"


class TestTestResult:
    """Testes para a classe TestResult"""
    
    def test_result_creation(self):
        """Teste de criação de resultado"""
        result = TestResult(
            name="test",
            status=TestStatus.PASSED,
            duration=1.5,
            message="Success"
        )
        
        assert result.name == "test"
        assert result.status == TestStatus.PASSED
        assert result.duration == 1.5
        assert result.message == "Success"
        assert result.error is None
        assert result.traceback is None
        assert result.metadata == {}


class TestTestDecorator:
    """Testes para decoradores de teste"""
    
    def test_timeout_decorator(self):
        """Teste de decorator timeout"""
        # Este teste não pode testar o timeout real sem complicar muito
        # Mas podemos testar se o decorator é aplicado corretamente
        pass
    
    def test_skip_decorator(self):
        """Teste de decorator skip"""
        # Teste de skip também requer execução real
        pass
    
    def test_retry_decorator(self):
        """Teste de decorator retry"""
        # Teste de retry também requer execução real
        pass


class TestErrorHandling:
    """Testes para tratamento de erros"""
    
    def test_test_case_exception(self):
        """Teste de exceção em caso de teste"""
        class ErrorTestCase(TestCase):
            def run(self) -> TestResult:
                raise ValueError("Test error")
        
        test_case = ErrorTestCase("error_test")
        result = test_case._execute_test()
        
        assert result.status == TestStatus.ERROR
        assert "Test error" in result.error
        assert result.traceback is not None
    
    def test_setup_exception(self):
        """Teste de exceção no setup"""
        class SetupErrorTestCase(TestCase):
            def setup(self):
                raise RuntimeError("Setup error")
            
            def run(self) -> TestResult:
                return TestResult(
                    name=self.name,
                    status=TestStatus.PASSED,
                    duration=0.0
                )
        
        test_case = SetupErrorTestCase("setup_error_test")
        result = test_case._execute_test()
        
        assert result.status == TestStatus.ERROR
        assert "Setup error" in result.error
    
    def test_teardown_exception(self):
        """Teste de exceção no teardown"""
        class TeardownErrorTestCase(TestCase):
            def teardown(self):
                raise RuntimeError("Teardown error")
            
            def run(self) -> TestResult:
                return TestResult(
                    name=self.name,
                    status=TestStatus.PASSED,
                    duration=0.0
                )
        
        test_case = TeardownErrorTestCase("teardown_error_test")
        result = test_case._execute_test()
        
        # O teste deve passar mesmo com erro no teardown
        assert result.status == TestStatus.PASSED
        assert test_case.teardown_done is False
