#!/usr/bin/env python3
"""
Exemplo básico de uso do QA Framework
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from qa_framework.core import TestCase, TestResult, TestStatus, QATestRunner
from qa_framework.assertions import AssertionHelper
from qa_framework.reporting import ReportGenerator


class MathTestCase(TestCase):
    """TestCase para testes matemáticos básicos"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        try:
            # Testes matemáticos
            self.assertions.assert_equals(2 + 2, 4, "Soma básica")
            self.assertions.assert_equals(10 - 5, 5, "Subtração básica")
            self.assertions.assert_equals(3 * 4, 12, "Multiplicação básica")
            self.assertions.assert_equals(15 / 3, 5, "Divisão básica")
            
            # Testes de propriedades
            self.assertions.assert_true(0 == 0, "Zero igual a zero")
            self.assertions.assert_false(1 == 0, "Um diferente de zero")
            self.assertions.assert_not_none(None, "None é válido")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="Math tests passed successfully"
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"Math test failed: {str(e)}",
                error=str(e)
            )


class StringTestCase(TestCase):
    """TestCase para testes de strings"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        try:
            # Testes de strings
            test_string = "Hello, World!"
            
            self.assertions.assert_equals(len(test_string), 13, "Comprimento da string")
            self.assertions.assert_in("Hello", test_string, "Substring presente")
            self.assertions.assert_in("World", test_string, "Substring presente")
            self.assertions.assert_type(test_string, str, "Tipo string")
            
            # Testes de manipulação
            upper_string = test_string.upper()
            self.assertions.assert_equals(upper_string, "HELLO, WORLD!", "Uppercase")
            
            lower_string = test_string.lower()
            self.assertions.assert_equals(lower_string, "hello, world!", "Lowercase")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="String tests passed successfully"
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"String test failed: {str(e)}",
                error=str(e)
            )


class ListTestCase(TestCase):
    """TestCase para testes de listas"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        try:
            # Testes de listas
            test_list = [1, 2, 3, 4, 5]
            
            self.assertions.assert_equals(len(test_list), 5, "Comprimento da lista")
            self.assertions.assert_in(3, test_list, "Elemento presente")
            self.assertions.assert_not_in(6, test_list, "Elemento ausente")
            self.assertions.assert_type(test_list, list, "Tipo lista")
            
            # Testes de operações
            test_list.append(6)
            self.assertions.assert_equals(len(test_list), 6, "Append funcionou")
            self.assertions.assert_in(6, test_list, "Novo elemento presente")
            
            test_list.remove(1)
            self.assertions.assert_equals(len(test_list), 5, "Remove funcionou")
            self.assertions.assert_not_in(1, test_list, "Elemento removido")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="List tests passed successfully"
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"List test failed: {str(e)}",
                error=str(e)
            )


class FailingTestCase(TestCase):
    """TestCase que falha intencionalmente para demonstração"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.assertions = AssertionHelper()
    
    def run(self) -> TestResult:
        try:
            # Testes que vão falhar
            self.assertions.assert_equals(2 + 2, 5, "Soma incorreta para demonstrar falha")
            
            return TestResult(
                name=self.name,
                status=TestStatus.PASSED,
                duration=0.0,
                message="This should not happen"
            )
        except Exception as e:
            return TestResult(
                name=self.name,
                status=TestStatus.FAILED,
                duration=0.0,
                message=f"Intentional failure: {str(e)}",
                error=str(e)
            )


def main():
    print("=== Exemplo Básico do QA Framework ===\n")
    
    # 1. Criando testes individuais
    print("1. Executando testes individuais:")
    
    math_test = MathTestCase("math_operations")
    math_result = math_test._execute_test()
    
    print(f"Teste: {math_result.name}")
    print(f"Status: {math_result.status.value}")
    print(f"Mensagem: {math_result.message}")
    print(f"Duração: {math_result.duration:.3f}s")
    print("-" * 50)
    
    string_test = StringTestCase("string_operations")
    string_result = string_test._execute_test()
    
    print(f"Teste: {string_result.name}")
    print(f"Status: {string_result.status.value}")
    print(f"Mensagem: {string_result.message}")
    print(f"Duração: {string_result.duration:.3f}s")
    print("-" * 50)
    
    # 2. Usando o Test Runner
    print("\n2. Usando o Test Runner:")
    
    runner = QATestRunner()
    
    # Adiciona vários testes
    runner.add_test(MathTestCase("math_test_1"))
    runner.add_test(StringTestCase("string_test_1"))
    runner.add_test(ListTestCase("list_test_1"))
    runner.add_test(FailingTestCase("failing_test_1"))
    runner.add_test(MathTestCase("math_test_2"))
    
    # Executa todos os testes
    results = runner.run_all_tests()
    
    # Mostra resumo
    summary = runner.get_summary()
    print(f"Total de testes: {summary['total']}")
    print(f"Passados: {summary['passed']}")
    print(f"Falhados: {summary['failed']}")
    print(f"Taxa de sucesso: {summary['success_rate']:.1f}%")
    print(f"Duração total: {summary['total_duration']:.3f}s")
    
    # 3. Detalhes dos testes
    print("\n3. Detalhes dos testes:")
    for result in results:
        status_symbol = {
            TestStatus.PASSED: "✓",
            TestStatus.FAILED: "✗",
            TestStatus.ERROR: "E",
            TestStatus.SKIPPED: "S"
        }.get(result.status, "?")
        
        print(f"{status_symbol} [{result.status.value.upper():7}] {result.name} "
              f"({result.duration:.3f}s) - {result.message}")
    
    # 4. Testes falhados
    print("\n4. Testes falhados:")
    failed_tests = runner.get_failed_tests()
    if failed_tests:
        for result in failed_tests:
            print(f"✗ {result.name}: {result.message}")
            if result.error:
                print(f"   Erro: {result.error}")
    else:
        print("Nenhum teste falhou!")
    
    # 5. Gerando relatórios
    print("\n5. Gerando relatórios:")
    
    generator = ReportGenerator()
    
    # Relatório console
    console_report = generator.generate_console_report(results)
    print("\n" + console_report)
    
    # Relatório HTML
    try:
        html_file = generator.generate_html_report(results)
        print(f"\nRelatório HTML gerado: {html_file}")
    except Exception as e:
        print(f"Erro ao gerar relatório HTML: {e}")
    
    # Relatório JSON
    try:
        json_file = generator.generate_json_report(results)
        print(f"Relatório JSON gerado: {json_file}")
    except Exception as e:
        print(f"Erro ao gerar relatório JSON: {e}")
    
    # 6. Demonstração de assertions
    print("\n6. Demonstração de assertions:")
    
    assertions = AssertionHelper()
    
    try:
        # Assertions que passam
        assertions.assert_equals(10, 10)
        assertions.assert_true(True)
        assertions.assert_not_none("test")
        assertions.assert_in("a", "abc")
        
        summary = assertions.get_assertion_summary()
        print(f"Assertions executadas: {summary['total']}")
        print(f"Assertions passadas: {summary['passed']}")
        print(f"Taxa de sucesso: {summary['success_rate']:.1f}%")
        
    except Exception as e:
        print(f"Erro nas assertions: {e}")
    
    # 7. Teste com assertion que falha
    print("\n7. Teste com assertion falha:")
    
    try:
        failing_assertions = AssertionHelper()
        failing_assertions.assert_equals(5, 3, "Este teste vai falhar")
    except Exception as e:
        print(f"Assertion falhou como esperado: {e}")
        
        summary = failing_assertions.get_assertion_summary()
        print(f"Assertions executadas: {summary['total']}")
        print(f"Assertions passadas: {summary['passed']}")
        print(f"Assertions falhadas: {summary['failed']}")
    
    print("\n=== Exemplo concluído com sucesso! ===")


if __name__ == "__main__":
    main()
