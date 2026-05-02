"""
Módulo de assertions para QA Framework
"""

import re
from typing import Any, List, Dict, Optional, Union
from dataclasses import dataclass


@dataclass
class AssertionResult:
    """Resultado de uma assertion"""
    passed: bool
    message: str
    expected: Any
    actual: Any
    assertion_type: str


class AssertionError(Exception):
    """Exceção customizada para assertions falhadas"""
    
    def __init__(self, message: str, expected: Any = None, actual: Any = None):
        super().__init__(message)
        self.expected = expected
        self.actual = actual


class AssertionHelper:
    """Helper para assertions de teste"""
    
    def __init__(self):
        self.assertions: List[AssertionResult] = []
    
    def assert_equals(self, expected: Any, actual: Any, message: str = "") -> AssertionResult:
        """Verifica se dois valores são iguais"""
        passed = expected == actual
        msg = message or f"Expected {expected}, but got {actual}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=expected,
            actual=actual,
            assertion_type="equals"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, expected, actual)
        
        return result
    
    def assert_not_equals(self, expected: Any, actual: Any, message: str = "") -> AssertionResult:
        """Verifica se dois valores são diferentes"""
        passed = expected != actual
        msg = message or f"Expected {expected} to be different from {actual}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=expected,
            actual=actual,
            assertion_type="not_equals"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, expected, actual)
        
        return result
    
    def assert_true(self, condition: Any, message: str = "") -> AssertionResult:
        """Verifica se uma condição é verdadeira"""
        passed = bool(condition)
        msg = message or f"Expected True, but got {condition}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=True,
            actual=condition,
            assertion_type="true"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, True, condition)
        
        return result
    
    def assert_false(self, condition: Any, message: str = "") -> AssertionResult:
        """Verifica se uma condição é falsa"""
        passed = not bool(condition)
        msg = message or f"Expected False, but got {condition}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=False,
            actual=condition,
            assertion_type="false"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, False, condition)
        
        return result
    
    def assert_none(self, value: Any, message: str = "") -> AssertionResult:
        """Verifica se um valor é None"""
        passed = value is None
        msg = message or f"Expected None, but got {value}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=None,
            actual=value,
            assertion_type="none"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, None, value)
        
        return result
    
    def assert_not_none(self, value: Any, message: str = "") -> AssertionResult:
        """Verifica se um valor não é None"""
        passed = value is not None
        msg = message or f"Expected not None, but got None"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected="not None",
            actual=value,
            assertion_type="not_none"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, "not None", value)
        
        return result
    
    def assert_in(self, item: Any, container: Any, message: str = "") -> AssertionResult:
        """Verifica se um item está em um container"""
        passed = item in container
        msg = message or f"Expected {item} to be in {container}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f"{item} in {container}",
            actual=f"{item} not in {container}",
            assertion_type="in"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f"{item} in {container}", f"{item} not in {container}")
        
        return result
    
    def assert_not_in(self, item: Any, container: Any, message: str = "") -> AssertionResult:
        """Verifica se um item não está em um container"""
        passed = item not in container
        msg = message or f"Expected {item} not to be in {container}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f"{item} not in {container}",
            actual=f"{item} in {container}",
            assertion_type="not_in"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f"{item} not in {container}", f"{item} in {container}")
        
        return result
    
    def assert_type(self, value: Any, expected_type: type, message: str = "") -> AssertionResult:
        """Verifica se um valor é de um tipo específico"""
        passed = isinstance(value, expected_type)
        actual_type = type(value).__name__
        expected_type_name = expected_type.__name__
        msg = message or f"Expected type {expected_type_name}, but got {actual_type}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=expected_type_name,
            actual=actual_type,
            assertion_type="type"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, expected_type_name, actual_type)
        
        return result
    
    def assert_length(self, container: Any, expected_length: int, message: str = "") -> AssertionResult:
        """Verifica o comprimento de um container"""
        try:
            actual_length = len(container)
        except TypeError:
            raise AssertionError(f"Object {container} has no length")
        
        passed = actual_length == expected_length
        msg = message or f"Expected length {expected_length}, but got {actual_length}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=expected_length,
            actual=actual_length,
            assertion_type="length"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, expected_length, actual_length)
        
        return result
    
    def assert_greater_than(self, value: Any, threshold: Any, message: str = "") -> AssertionResult:
        """Verifica se um valor é maior que um threshold"""
        passed = value > threshold
        msg = message or f"Expected {value} > {threshold}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f">{threshold}",
            actual=value,
            assertion_type="greater_than"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f">{threshold}", value)
        
        return result
    
    def assert_less_than(self, value: Any, threshold: Any, message: str = "") -> AssertionResult:
        """Verifica se um valor é menor que um threshold"""
        passed = value < threshold
        msg = message or f"Expected {value} < {threshold}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f"<{threshold}",
            actual=value,
            assertion_type="less_than"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f"<{threshold}", value)
        
        return result
    
    def assert_between(self, value: Any, min_val: Any, max_val: Any, message: str = "") -> AssertionResult:
        """Verifica se um valor está entre dois valores"""
        passed = min_val <= value <= max_val
        msg = message or f"Expected {value} to be between {min_val} and {max_val}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f"[{min_val}, {max_val}]",
            actual=value,
            assertion_type="between"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f"[{min_val}, {max_val}]", value)
        
        return result
    
    def assert_regex(self, text: str, pattern: str, message: str = "") -> AssertionResult:
        """Verifica se um texto corresponde a um padrão regex"""
        try:
            passed = bool(re.search(pattern, text))
        except re.error as e:
            raise AssertionError(f"Invalid regex pattern: {e}")
        
        msg = message or f"Expected '{text}' to match pattern '{pattern}'"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=pattern,
            actual=text,
            assertion_type="regex"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, pattern, text)
        
        return result
    
    def assert_contains(self, text: str, substring: str, message: str = "") -> AssertionResult:
        """Verifica se um texto contém uma substring"""
        passed = substring in text
        msg = message or f"Expected '{text}' to contain '{substring}'"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=substring,
            actual=text,
            assertion_type="contains"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, substring, text)
        
        return result
    
    def assert_almost_equal(self, expected: float, actual: float, tolerance: float = 0.001, message: str = "") -> AssertionResult:
        """Verifica se dois números floats são quase iguais"""
        passed = abs(expected - actual) <= tolerance
        msg = message or f"Expected {expected} ± {tolerance}, but got {actual}"
        
        result = AssertionResult(
            passed=passed,
            message=msg,
            expected=f"{expected} ± {tolerance}",
            actual=actual,
            assertion_type="almost_equal"
        )
        
        self.assertions.append(result)
        
        if not passed:
            raise AssertionError(msg, f"{expected} ± {tolerance}", actual)
        
        return result
    
    def get_assertion_summary(self) -> Dict[str, Any]:
        """Retorna um resumo das assertions"""
        if not self.assertions:
            return {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'success_rate': 0.0
            }
        
        total = len(self.assertions)
        passed = sum(1 for a in self.assertions if a.passed)
        
        return {
            'total': total,
            'passed': passed,
            'failed': total - passed,
            'success_rate': (passed / total * 100) if total > 0 else 0.0
        }
    
    def clear_assertions(self):
        """Limpa o histórico de assertions"""
        self.assertions.clear()
    
    def get_failed_assertions(self) -> List[AssertionResult]:
        """Retorna apenas as assertions que falharam"""
        return [a for a in self.assertions if not a.passed]
