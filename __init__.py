"""
QA Framework - Framework completo para Quality Assurance

Este pacote fornece ferramentas completas para testes automatizados,
validação de qualidade, e relatórios de QA.
"""

__version__ = "1.0.0"
__author__ = "QA Team"
__email__ = "qa@company.com"

from .core import QATestRunner, TestCase, TestResult
from .assertions import AssertionHelper
from .reporting import ReportGenerator
from .fixtures import FixtureManager
from .mocks import MockManager

__all__ = [
    "QATestRunner",
    "TestCase", 
    "TestResult",
    "AssertionHelper",
    "ReportGenerator",
    "FixtureManager",
    "MockManager"
]
