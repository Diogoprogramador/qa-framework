"""
Módulo principal do QA Framework
"""

import time
import traceback
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod


class TestStatus(Enum):
    """Status possíveis para testes"""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class TestResult:
    """Resultado de um teste"""
    name: str
    status: TestStatus
    duration: float
    message: str = ""
    error: Optional[str] = None
    traceback: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestSuite:
    """Conjunto de testes"""
    name: str
    tests: List['TestCase'] = field(default_factory=list)
    setup_func: Optional[Callable] = None
    teardown_func: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class TestCase(ABC):
    """Classe base para casos de teste"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.status = TestStatus.PENDING
        self.result: Optional[TestResult] = None
        self.setup_done = False
        self.teardown_done = False
    
    @abstractmethod
    def run(self) -> TestResult:
        """Executa o teste"""
        pass
    
    def setup(self):
        """Setup do teste - pode ser sobrescrito"""
        pass
    
    def teardown(self):
        """Teardown do teste - pode ser sobrescrito"""
        pass
    
    def _execute_test(self) -> TestResult:
        """Executa o teste com setup e teardown"""
        start_time = time.time()
        
        try:
            self.status = TestStatus.RUNNING
            
            # Setup
            self.setup()
            self.setup_done = True
            
            # Execução do teste
            result = self.run()
            
            # Teardown
            self.teardown()
            self.teardown_done = True
            
            result.duration = time.time() - start_time
            self.result = result
            self.status = result.status
            
            return result
            
        except Exception as e:
            duration = time.time() - start_time
            
            # Tenta fazer teardown se ocorreu erro
            try:
                if not self.teardown_done:
                    self.teardown()
                    self.teardown_done = True
            except:
                pass
            
            error_result = TestResult(
                name=self.name,
                status=TestStatus.ERROR,
                duration=duration,
                message=f"Erro durante execução: {str(e)}",
                error=str(e),
                traceback=traceback.format_exc()
            )
            
            self.result = error_result
            self.status = TestStatus.ERROR
            
            return error_result


class QATestRunner:
    """Executor principal de testes"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.suites: List[TestSuite] = []
        self.results: List[TestResult] = []
        self.current_suite: Optional[TestSuite] = None
    
    def add_suite(self, suite: TestSuite):
        """Adiciona uma suite de testes"""
        self.suites.append(suite)
    
    def add_test(self, test: TestCase, suite_name: str = "default"):
        """Adiciona um teste a uma suite"""
        # Procura pela suite
        suite = None
        for s in self.suites:
            if s.name == suite_name:
                suite = s
                break
        
        # Cria suite se não existir
        if suite is None:
            suite = TestSuite(name=suite_name)
            self.add_suite(suite)
        
        suite.tests.append(test)
    
    def run_all_tests(self) -> List[TestResult]:
        """Executa todos os testes de todas as suites"""
        all_results = []
        
        for suite in self.suites:
            suite_results = self.run_suite(suite)
            all_results.extend(suite_results)
        
        self.results = all_results
        return all_results
    
    def run_suite(self, suite: TestSuite) -> List[TestResult]:
        """Executa todos os testes de uma suite"""
        self.current_suite = suite
        suite_results = []
        
        try:
            # Setup da suite
            if suite.setup_func:
                suite.setup_func()
            
            # Executa cada teste
            for test in suite.tests:
                result = test._execute_test()
                suite_results.append(result)
                self.results.append(result)
        
        finally:
            # Teardown da suite
            try:
                if suite.teardown_func:
                    suite.teardown_func()
            except Exception as e:
                # Adiciona resultado de erro no teardown
                error_result = TestResult(
                    name=f"{suite.name}_teardown_error",
                    status=TestStatus.ERROR,
                    duration=0.0,
                    message=f"Erro no teardown da suite: {str(e)}",
                    error=str(e)
                )
                suite_results.append(error_result)
                self.results.append(error_result)
        
        return suite_results
    
    def run_test_by_name(self, test_name: str) -> Optional[TestResult]:
        """Executa um teste específico pelo nome"""
        for suite in self.suites:
            for test in suite.tests:
                if test.name == test_name:
                    return test._execute_test()
        return None
    
    def get_summary(self) -> Dict[str, Any]:
        """Retorna um resumo dos resultados"""
        if not self.results:
            return {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'error': 0,
                'skipped': 0,
                'success_rate': 0.0,
                'total_duration': 0.0
            }
        
        total = len(self.results)
        passed = sum(1 for r in self.results if r.status == TestStatus.PASSED)
        failed = sum(1 for r in self.results if r.status == TestStatus.FAILED)
        error = sum(1 for r in self.results if r.status == TestStatus.ERROR)
        skipped = sum(1 for r in self.results if r.status == TestStatus.SKIPPED)
        total_duration = sum(r.duration for r in self.results)
        
        return {
            'total': total,
            'passed': passed,
            'failed': failed,
            'error': error,
            'skipped': skipped,
            'success_rate': (passed / total * 100) if total > 0 else 0.0,
            'total_duration': total_duration
        }
    
    def filter_results(self, status: TestStatus) -> List[TestResult]:
        """Filtra resultados por status"""
        return [r for r in self.results if r.status == status]
    
    def get_failed_tests(self) -> List[TestResult]:
        """Retorna apenas os testes que falharam"""
        return self.filter_results(TestStatus.FAILED)
    
    def get_error_tests(self) -> List[TestResult]:
        """Retorna apenas os testes com erro"""
        return self.filter_results(TestStatus.ERROR)


class TestDecorator:
    """Decoradores para testes"""
    
    @staticmethod
    def timeout(seconds: float):
        """Decorator para timeout de teste"""
        def decorator(test_func):
            def wrapper(self):
                start_time = time.time()
                
                def check_timeout():
                    if time.time() - start_time > seconds:
                        raise TimeoutError(f"Teste excedeu timeout de {seconds} segundos")
                
                # Executa com verificação de timeout
                import signal
                
                def timeout_handler(signum, frame):
                    raise TimeoutError(f"Teste excedeu timeout de {seconds} segundos")
                
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(int(seconds))
                
                try:
                    return test_func(self)
                finally:
                    signal.alarm(0)
            
            return wrapper
        return decorator
    
    @staticmethod
    def skip(reason: str = ""):
        """Decorator para pular teste"""
        def decorator(test_func):
            def wrapper(self):
                return TestResult(
                    name=self.name,
                    status=TestStatus.SKIPPED,
                    duration=0.0,
                    message=f"Teste pulado: {reason}"
                )
            return wrapper
        return decorator
    
    @staticmethod
    def retry(max_attempts: int = 3, delay: float = 1.0):
        """Decorator para retry de teste"""
        def decorator(test_func):
            def wrapper(self):
                last_exception = None
                
                for attempt in range(max_attempts):
                    try:
                        return test_func(self)
                    except Exception as e:
                        last_exception = e
                        if attempt < max_attempts - 1:
                            time.sleep(delay)
                        continue
                
                # Se todas as tentativas falharam
                raise last_exception
            
            return wrapper
        return decorator
