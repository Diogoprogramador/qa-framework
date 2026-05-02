"""
Testes de performance para QA Framework
"""

import time
import statistics
from typing import List, Dict, Any
from src.qa_framework.core import TestCase, TestResult, TestStatus, QATestRunner
from src.qa_framework.assertions import AssertionHelper


class PerformanceTestCase(TestCase):
    """TestCase para testes de performance"""
    
    def __init__(self, name: str, max_duration: float = 1.0):
        super().__init__(name)
        self.max_duration = max_duration
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        start_time = time.time()
        
        try:
            # Executa teste de performance
            performance_data = self.performance_test()
            
            duration = time.time() - start_time
            
            # Verifica performance
            self.assertions.assert_less_than(duration, self.max_duration, 
                f"Test duration {duration:.3f}s exceeds max {self.max_duration}s")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=duration,
                message="Performance test passed",
                metadata={
                    'performance_data': performance_data,
                    'max_duration': self.max_duration,
                    'actual_duration': duration
                }
            )
        except Exception as e:
            duration = time.time() - start_time
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=duration,
                message=f"Performance test failed: {str(e)}",
                error=str(e),
                metadata={
                    'max_duration': self.max_duration,
                    'actual_duration': duration
                }
            )
    
    def performance_test(self) -> Dict[str, Any]:
        """Método a ser implementado pelas subclasses"""
        return {}


class RunnerPerformanceTest(PerformanceTestCase):
    """Teste de performance do QATestRunner"""
    
    def __init__(self, test_count: int = 100):
        super().__init__(f"runner_performance_{test_count}_tests", max_duration=5.0)
        self.test_count = test_count
    
    def performance_test(self) -> Dict[str, Any]:
        from .test_core import MockTestCase
        
        runner = QATestRunner()
        
        # Adiciona múltiplos testes
        for i in range(self.test_count):
            runner.add_test(MockTestCase(f"test_{i}", should_pass=True))
        
        # Mede tempo de execução
        start_time = time.time()
        results = runner.run_all_tests()
        total_time = time.time() - start_time
        
        # Calcula estatísticas
        durations = [r.duration for r in results]
        
        return {
            'test_count': self.test_count,
            'total_time': total_time,
            'avg_test_duration': statistics.mean(durations),
            'min_test_duration': min(durations),
            'max_test_duration': max(durations),
            'tests_per_second': self.test_count / total_time if total_time > 0 else 0
        }


class AssertionPerformanceTest(PerformanceTestCase):
    """Teste de performance de assertions"""
    
    def __init__(self, assertion_count: int = 1000):
        super().__init__(f"assertion_performance_{assertion_count}_assertions", max_duration=2.0)
        self.assertion_count = assertion_count
    
    def performance_test(self) -> Dict[str, Any]:
        assertions = AssertionHelper()
        
        # Mede tempo das assertions
        start_time = time.time()
        
        for i in range(self.assertion_count):
            assertions.assert_equals(i, i)
            assertions.assert_true(True)
            assertions.assert_not_none(f"value_{i}")
        
        total_time = time.time() - start_time
        
        return {
            'assertion_count': self.assertion_count,
            'total_time': total_time,
            'assertions_per_second': self.assertion_count / total_time if total_time > 0 else 0
        }


class MemoryUsageTest(PerformanceTestCase):
    """Teste de uso de memória"""
    
    def __init__(self):
        super().__init__("memory_usage_test", max_duration=3.0)
    
    def performance_test(self) -> Dict[str, Any]:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Cria muitos objetos
        large_list = []
        for i in range(10000):
            large_list.append({
                'id': i,
                'data': f"test_data_{i}" * 100,
                'nested': {
                    'level1': {
                        'level2': f"deep_data_{i}" * 50
                    }
                }
            })
        
        peak_memory = process.memory_info().rss
        
        # Limpa
        del large_list
        final_memory = process.memory_info().rss
        
        return {
            'initial_memory_mb': initial_memory / 1024 / 1024,
            'peak_memory_mb': peak_memory / 1024 / 1024,
            'final_memory_mb': final_memory / 1024 / 1024,
            'memory_increase_mb': (peak_memory - initial_memory) / 1024 / 1024,
            'memory_recovered_mb': (peak_memory - final_memory) / 1024 / 1024
        }


class ConcurrencyTest(PerformanceTestCase):
    """Teste de concorrência"""
    
    def __init__(self):
        super().__init__("concurrency_test", max_duration=5.0)
    
    def performance_test(self) -> Dict[str, Any]:
        import threading
        import queue
        
        results_queue = queue.Queue()
        
        def worker_test(worker_id: int):
            """Função executada por cada worker"""
            start_time = time.time()
            
            # Simula trabalho
            total = 0
            for i in range(100000):
                total += i
            
            duration = time.time() - start_time
            results_queue.put({
                'worker_id': worker_id,
                'duration': duration,
                'result': total
            })
        
        # Cria múltiplas threads
        threads = []
        worker_count = 10
        
        start_time = time.time()
        
        for i in range(worker_count):
            thread = threading.Thread(target=worker_test, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Espera todas as threads
        for thread in threads:
            thread.join()
        
        total_time = time.time() - start_time
        
        # Coleta resultados
        results = []
        while not results_queue.empty():
            results.append(results_queue.get())
        
        # Calcula estatísticas
        durations = [r['duration'] for r in results]
        
        return {
            'worker_count': worker_count,
            'total_time': total_time,
            'avg_worker_duration': statistics.mean(durations),
            'min_worker_duration': min(durations),
            'max_worker_duration': max(durations),
            'parallel_efficiency': (statistics.mean(durations) / total_time) if total_time > 0 else 0
        }


class ScalabilityTest(PerformanceTestCase):
    """Teste de escalabilidade"""
    
    def __init__(self):
        super().__init__("scalability_test", max_duration=10.0)
    
    def performance_test(self) -> Dict[str, Any]:
        from .test_core import MockTestCase
        
        test_counts = [10, 50, 100, 500, 1000]
        performance_data = {}
        
        for count in test_counts:
            runner = QATestRunner()
            
            # Adiciona testes
            for i in range(count):
                runner.add_test(MockTestCase(f"scale_test_{i}", should_pass=True))
            
            # Mede tempo
            start_time = time.time()
            results = runner.run_all_tests()
            duration = time.time() - start_time
            
            performance_data[count] = {
                'test_count': count,
                'duration': duration,
                'tests_per_second': count / duration if duration > 0 else 0
            }
        
        # Calcula degradação de performance
        baseline_tps = performance_data[10]['tests_per_second']
        final_tps = performance_data[1000]['tests_per_second']
        performance_degradation = (baseline_tps - final_tps) / baseline_tps * 100
        
        return {
            'performance_by_count': performance_data,
            'baseline_tps': baseline_tps,
            'final_tps': final_tps,
            'performance_degradation_percent': performance_degradation
        }


class LoadTest(PerformanceTestCase):
    """Teste de carga"""
    
    def __init__(self):
        super().__init__("load_test", max_duration=15.0)
    
    def performance_test(self) -> Dict[str, Any]:
        from .test_core import MockTestCase
        
        # Simula alta carga
        runner = QATestRunner()
        
        # Adiciona muitos testes com diferentes características
        test_types = [
            ('fast', 200, 0.001),
            ('medium', 100, 0.01),
            ('slow', 50, 0.05)
        ]
        
        for test_type, count, delay in test_types:
            for i in range(count):
                runner.add_test(MockTestCase(f"{test_type}_test_{i}", should_pass=True, delay=delay))
        
        # Mede recursos durante execução
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        initial_cpu_time = process.cpu_times()
        
        # Executa carga
        start_time = time.time()
        results = runner.run_all_tests()
        total_time = time.time() - start_time
        
        # Mede recursos finais
        final_memory = process.memory_info().rss
        final_cpu_time = process.cpu_times()
        
        # Análise dos resultados
        durations = [r.duration for r in results]
        
        return {
            'total_tests': len(results),
            'total_time': total_time,
            'avg_duration': statistics.mean(durations),
            'max_duration': max(durations),
            'min_duration': min(durations),
            'memory_used_mb': (final_memory - initial_memory) / 1024 / 1024,
            'cpu_time_s': (final_cpu_time.user - initial_cpu_time.user) + (final_cpu_time.system - initial_cpu_time.system),
            'tests_per_second': len(results) / total_time if total_time > 0 else 0
        }


class TestPerformanceAnalysis:
    """Análise de performance dos testes"""
    
    def test_runner_scalability_analysis(self):
        """Análise de escalabilidade do runner"""
        test = ScalabilityTest()
        result = test._execute_test()
        
        assert result.status == TestStatus.PASSED
        
        performance_data = result.metadata['performance_data']
        
        # Verifica se a performance degrada de forma controlada
        degradation = performance_data['performance_degradation_percent']
        
        # Aceita até 50% de degradação (ajustar conforme necessário)
        assert degradation < 50.0, f"Performance degradation too high: {degradation}%"
        
        # Verifica se throughput permanece razoável
        final_tps = performance_data['final_tps']
        assert final_tps > 10, f"Throughput too low: {final_tps} tests/sec"
    
    def test_memory_efficiency(self):
        """Teste de eficiência de memória"""
        test = MemoryUsageTest()
        result = test._execute_test()
        
        assert result.status == TestStatus.PASSED
        
        performance_data = result.metadata['performance_data']
        
        # Verifica se a memória foi recuperada
        memory_recovered = performance_data['memory_recovered_mb']
        assert memory_recovered > 0, "Memory was not properly recovered"
        
        # Verifica se não há vazamento significativo
        final_memory = performance_data['final_memory_mb']
        initial_memory = performance_data['initial_memory_mb']
        memory_leak = final_memory - initial_memory
        
        # Aceita até 50MB de vazamento (ajustar conforme necessário)
        assert memory_leak < 50, f"Memory leak detected: {memory_leak}MB"
    
    def test_assertion_performance(self):
        """Teste de performance de assertions"""
        test = AssertionPerformanceTest(5000)
        result = test._execute_test()
        
        assert result.status == TestStatus.PASSED
        
        performance_data = result.metadata['performance_data']
        
        # Verifica throughput de assertions
        assertions_per_second = performance_data['assertions_per_second']
        assert assertions_per_second > 1000, f"Assertions too slow: {assertions_per_second}/sec"
    
    def test_concurrency_efficiency(self):
        """Teste de eficiência de concorrência"""
        test = ConcurrencyTest()
        result = test._execute_test()
        
        assert result.status == TestStatus.PASSED
        
        performance_data = result.metadata['performance_data']
        
        # Verifica eficiência paralela
        parallel_efficiency = performance_data['parallel_efficiency']
        assert parallel_efficiency > 0.5, f"Parallel efficiency too low: {parallel_efficiency}"
    
    def test_load_handling(self):
        """Teste de manuseio de carga"""
        test = LoadTest()
        result = test._execute_test()
        
        assert result.status == TestStatus.PASSED
        
        performance_data = result.metadata['performance_data']
        
        # Verifica se o sistema aguentou a carga
        tests_per_second = performance_data['tests_per_second']
        assert tests_per_second > 5, f"Load test throughput too low: {tests_per_second}/sec"
        
        # Verifica uso de memória razoável
        memory_used = performance_data['memory_used_mb']
        assert memory_used < 100, f"Memory usage too high: {memory_used}MB"


# Testes de benchmark
class BenchmarkSuite:
    """Suite de benchmarks para o framework"""
    
    @staticmethod
    def run_all_benchmarks() -> Dict[str, Any]:
        """Executa todos os benchmarks"""
        runner = QATestRunner()
        
        # Adiciona testes de benchmark
        runner.add_test(RunnerPerformanceTest(100))
        runner.add_test(AssertionPerformanceTest(1000))
        runner.add_test(MemoryUsageTest())
        runner.add_test(ConcurrencyTest())
        runner.add_test(LoadTest())
        
        results = runner.run_all_tests()
        
        # Compila resultados de performance
        benchmark_results = {}
        for result in results:
            if result.status == TestStatus.PASSED:
                benchmark_results[result.name] = result.metadata.get('performance_data', {})
        
        return {
            'total_benchmarks': len(results),
            'passed_benchmarks': sum(1 for r in results if r.status == TestStatus.PASSED),
            'benchmark_results': benchmark_results,
            'summary': runner.get_summary()
        }
