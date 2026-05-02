"""
Módulo de fixtures para QA Framework
"""

import time
import random
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class FixtureData:
    """Dados de uma fixture"""
    name: str
    data: Any
    setup_time: float
    teardown_time: float = 0.0


class Fixture(ABC):
    """Classe base para fixtures"""
    
    def __init__(self, name: str):
        self.name = name
        self.data: Any = None
        self.setup_time: float = 0.0
        self.teardown_time: float = 0.0
        self.is_setup = False
    
    @abstractmethod
    def setup(self) -> Any:
        """Setup da fixture"""
        pass
    
    @abstractmethod
    def teardown(self) -> None:
        """Teardown da fixture"""
        pass
    
    def _execute_setup(self) -> Any:
        """Executa setup com medição de tempo"""
        start_time = time.time()
        self.data = self.setup()
        self.setup_time = time.time() - start_time
        self.is_setup = True
        return self.data
    
    def _execute_teardown(self) -> None:
        """Executa teardown com medição de tempo"""
        if self.is_setup:
            start_time = time.time()
            self.teardown()
            self.teardown_time = time.time() - start_time
            self.is_setup = False


class DatabaseFixture(Fixture):
    """Fixture para banco de dados"""
    
    def __init__(self, name: str = "test_db"):
        super().__init__(name)
        self.connection = None
        self.tables = []
    
    def setup(self) -> Any:
        """Setup do banco de dados de teste"""
        # Simulação de setup de DB
        self.connection = f"mock_connection_{random.randint(1000, 9999)}"
        self.tables = ["users", "products", "orders"]
        
        # Simula criação de dados
        return {
            'connection': self.connection,
            'tables': self.tables,
            'type': 'sqlite'
        }
    
    def teardown(self) -> None:
        """Teardown do banco de dados"""
        # Simulação de cleanup
        self.connection = None
        self.tables.clear()


class APIFixture(Fixture):
    """Fixture para APIs"""
    
    def __init__(self, name: str = "test_api", base_url: str = "http://localhost:8000"):
        super().__init__(name)
        self.base_url = base_url
        self.session = None
    
    def setup(self) -> Any:
        """Setup da API de teste"""
        # Simulação de setup de API
        self.session = f"mock_session_{random.randint(1000, 9999)}"
        
        return {
            'base_url': self.base_url,
            'session': self.session,
            'auth_token': f"token_{random.randint(1000, 9999)}",
            'headers': {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer token_{random.randint(1000, 9999)}'
            }
        }
    
    def teardown(self) -> None:
        """Teardown da API"""
        # Simulação de cleanup
        self.session = None


class FileFixture(Fixture):
    """Fixture para arquivos"""
    
    def __init__(self, name: str = "test_files", temp_dir: str = "/tmp/test"):
        super().__init__(name)
        self.temp_dir = temp_dir
        self.created_files = []
    
    def setup(self) -> Any:
        """Setup de arquivos de teste"""
        import os
        
        # Cria diretório temporário
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Cria arquivos de teste
        test_files = {
            'test_input.txt': 'Test content for input',
            'test_config.json': '{"test": true, "version": "1.0"}',
            'test_data.csv': 'name,age,city\nJohn,25,NYC\nJane,30,LA'
        }
        
        for filename, content in test_files.items():
            filepath = os.path.join(self.temp_dir, filename)
            with open(filepath, 'w') as f:
                f.write(content)
            self.created_files.append(filepath)
        
        return {
            'temp_dir': self.temp_dir,
            'files': self.created_files,
            'file_count': len(self.created_files)
        }
    
    def teardown(self) -> None:
        """Teardown de arquivos"""
        import os
        import shutil
        
        # Remove arquivos criados
        for filepath in self.created_files:
            try:
                os.remove(filepath)
            except FileNotFoundError:
                pass
        
        # Remove diretório temporário
        try:
            shutil.rmtree(self.temp_dir)
        except FileNotFoundError:
            pass
        
        self.created_files.clear()


class MockDataFixture(Fixture):
    """Fixture para dados mock"""
    
    def __init__(self, name: str = "mock_data"):
        super().__init__(name)
        self.data_generators = {}
    
    def setup(self) -> Any:
        """Setup de dados mock"""
        # Gera dados mock
        users = [
            {'id': i, 'name': f'User{i}', 'email': f'user{i}@test.com'}
            for i in range(1, 6)
        ]
        
        products = [
            {'id': i, 'name': f'Product{i}', 'price': random.uniform(10, 100)}
            for i in range(1, 11)
        ]
        
        return {
            'users': users,
            'products': products,
            'user_count': len(users),
            'product_count': len(products)
        }
    
    def teardown(self) -> None:
        """Teardown de dados mock"""
        pass


class FixtureManager:
    """Gerenciador de fixtures"""
    
    def __init__(self):
        self.fixtures: Dict[str, Fixture] = {}
        self.fixture_data: Dict[str, FixtureData] = {}
        self.setup_order: List[str] = []
    
    def register_fixture(self, fixture: Fixture):
        """Registra uma fixture"""
        self.fixtures[fixture.name] = fixture
    
    def setup_fixture(self, fixture_name: str) -> Any:
        """Setup de uma fixture específica"""
        if fixture_name not in self.fixtures:
            raise ValueError(f"Fixture '{fixture_name}' não encontrada")
        
        fixture = self.fixtures[fixture_name]
        data = fixture._execute_setup()
        
        self.fixture_data[fixture_name] = FixtureData(
            name=fixture_name,
            data=data,
            setup_time=fixture.setup_time
        )
        
        if fixture_name not in self.setup_order:
            self.setup_order.append(fixture_name)
        
        return data
    
    def teardown_fixture(self, fixture_name: str):
        """Teardown de uma fixture específica"""
        if fixture_name not in self.fixtures:
            return
        
        fixture = self.fixtures[fixture_name]
        fixture._execute_teardown()
        
        if fixture_name in self.fixture_data:
            self.fixture_data[fixture_name].teardown_time = fixture.teardown_time
    
    def setup_all(self) -> Dict[str, Any]:
        """Setup de todas as fixtures"""
        results = {}
        
        for fixture_name, fixture in self.fixtures.items():
            try:
                data = fixture._execute_setup()
                results[fixture_name] = data
                
                self.fixture_data[fixture_name] = FixtureData(
                    name=fixture_name,
                    data=data,
                    setup_time=fixture.setup_time
                )
                
                if fixture_name not in self.setup_order:
                    self.setup_order.append(fixture_name)
                    
            except Exception as e:
                # Faz teardown das fixtures já configuradas
                self._rollback_setup()
                raise RuntimeError(f"Erro no setup da fixture '{fixture_name}': {e}")
        
        return results
    
    def teardown_all(self):
        """Teardown de todas as fixtures (em ordem reversa)"""
        for fixture_name in reversed(self.setup_order):
            try:
                self.teardown_fixture(fixture_name)
            except Exception as e:
                print(f"Erro no teardown da fixture '{fixture_name}': {e}")
        
        self.setup_order.clear()
        self.fixture_data.clear()
    
    def get_fixture_data(self, fixture_name: str) -> Any:
        """Retorna dados de uma fixture"""
        if fixture_name not in self.fixture_data:
            raise ValueError(f"Fixture '{fixture_name}' não foi configurada")
        
        return self.fixture_data[fixture_name].data
    
    def get_fixture_summary(self) -> Dict[str, Any]:
        """Retorna resumo das fixtures"""
        return {
            'total_fixtures': len(self.fixtures),
            'setup_fixtures': len(self.fixture_data),
            'total_setup_time': sum(f.setup_time for f in self.fixture_data.values()),
            'total_teardown_time': sum(f.teardown_time for f in self.fixture_data.values()),
            'fixtures': {
                name: {
                    'setup_time': data.setup_time,
                    'teardown_time': data.teardown_time,
                    'is_setup': name in self.fixture_data
                }
                for name, data in self.fixture_data.items()
            }
        }
    
    def _rollback_setup(self):
        """Faz rollback das fixtures já configuradas"""
        for fixture_name in reversed(self.setup_order):
            try:
                self.teardown_fixture(fixture_name)
            except Exception:
                pass


# Decorator para fixtures
def with_fixture(fixture_name: str):
    """Decorator para usar fixtures em testes"""
    def decorator(test_func):
        def wrapper(self, *args, **kwargs):
            # Assume que self tem um fixture_manager
            if hasattr(self, 'fixture_manager'):
                fixture_data = self.fixture_manager.setup_fixture(fixture_name)
                kwargs[fixture_name] = fixture_data
                
                try:
                    return test_func(self, *args, **kwargs)
                finally:
                    self.fixture_manager.teardown_fixture(fixture_name)
            else:
                raise AttributeError("Test class precisa ter um 'fixture_manager'")
        
        return wrapper
    return decorator


# Fixtures pré-definidas
def create_database_fixture(name: str = "test_db") -> DatabaseFixture:
    """Cria uma fixture de banco de dados"""
    return DatabaseFixture(name)


def create_api_fixture(name: str = "test_api", base_url: str = "http://localhost:8000") -> APIFixture:
    """Cria uma fixture de API"""
    return APIFixture(name, base_url)


def create_file_fixture(name: str = "test_files", temp_dir: str = "/tmp/test") -> FileFixture:
    """Cria uma fixture de arquivos"""
    return FileFixture(name, temp_dir)


def create_mock_data_fixture(name: str = "mock_data") -> MockDataFixture:
    """Cria uma fixture de dados mock"""
    return MockDataFixture(name)
