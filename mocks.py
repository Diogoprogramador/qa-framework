"""
Módulo de mocks para QA Framework
"""

import random
import time
from typing import Any, Dict, List, Optional, Callable, Union
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class MockCall:
    """Registro de uma chamada mock"""
    method: str
    args: tuple
    kwargs: dict
    return_value: Any
    timestamp: float
    call_number: int


class MockBehavior:
    """Define comportamento de mocks"""
    
    def __init__(self):
        self.return_values = []
        self.exceptions = []
        self.call_count = 0
        self.max_calls = None
    
    def then_return(self, *values):
        """Define valores de retorno sequenciais"""
        self.return_values.extend(values)
        return self
    
    def then_raise(self, *exceptions):
        """Define exceções a serem lançadas"""
        self.exceptions.extend(exceptions)
        return self
    
    def times(self, n: int):
        """Define número máximo de chamadas"""
        self.max_calls = n
        return self
    
    def get_next_return(self):
        """Obtém próximo valor de retorno"""
        if self.max_calls is not None and self.call_count >= self.max_calls:
            raise RuntimeError("Número máximo de chamadas excedido")
        
        self.call_count += 1
        
        if self.exceptions:
            raise self.exceptions.pop(0)
        
        if self.return_values:
            return self.return_values.pop(0)
        
        return None


class MockObject:
    """Objeto mock genérico"""
    
    def __init__(self, name: str = "MockObject"):
        self.name = name
        self._calls: List[MockCall] = []
        self._behaviors: Dict[str, MockBehavior] = {}
        self._default_behavior = MockBehavior()
        self._attributes: Dict[str, Any] = {}
    
    def __getattr__(self, name: str):
        """Intercepta acesso a atributos"""
        if name.startswith('_'):
            return super().__getattribute__(name)
        
        if name in self._attributes:
            return self._attributes[name]
        
        # Retorna um método mock
        def mock_method(*args, **kwargs):
            return self._mock_call(name, args, kwargs)
        
        return mock_method
    
    def __setattr__(self, name: str, value: Any):
        """Intercepta definição de atributos"""
        if name.startswith('_'):
            super().__setattr__(name, value)
        else:
            self._attributes[name] = value
    
    def _mock_call(self, method: str, args: tuple, kwargs: dict) -> Any:
        """Registra e processa chamada mock"""
        call_number = len(self._calls) + 1
        timestamp = time.time()
        
        # Obtém comportamento
        behavior = self._behaviors.get(method, self._default_behavior)
        
        try:
            return_value = behavior.get_next_return()
        except Exception as e:
            return_value = e
        
        # Registra chamada
        call = MockCall(
            method=method,
            args=args,
            kwargs=kwargs,
            return_value=return_value,
            timestamp=timestamp,
            call_number=call_number
        )
        
        self._calls.append(call)
        
        # Lança exceção se necessário
        if isinstance(return_value, Exception):
            raise return_value
        
        return return_value
    
    def when(self, method: str) -> MockBehavior:
        """Configura comportamento para um método"""
        if method not in self._behaviors:
            self._behaviors[method] = MockBehavior()
        return self._behaviors[method]
    
    def verify(self, method: str, times: Optional[int] = None) -> bool:
        """Verifica se um método foi chamado"""
        method_calls = [c for c in self._calls if c.method == method]
        
        if times is not None:
            return len(method_calls) == times
        
        return len(method_calls) > 0
    
    def get_call_count(self, method: str) -> int:
        """Retorna número de chamadas de um método"""
        return len([c for c in self._calls if c.method == method])
    
    def get_calls(self, method: Optional[str] = None) -> List[MockCall]:
        """Retorna chamadas registradas"""
        if method is None:
            return self._calls.copy()
        return [c for c in self._calls if c.method == method]
    
    def reset(self):
        """Reseta o mock"""
        self._calls.clear()
        self._behaviors.clear()
        self._default_behavior = MockBehavior()


class MockHTTPClient:
    """Mock para cliente HTTP"""
    
    def __init__(self, base_url: str = "http://mock-api.com"):
        self.base_url = base_url
        self.responses = {}
        self.requests = []
        self.default_response = {"status": 200, "data": {}}
    
    def set_response(self, method: str, url: str, response: Dict[str, Any]):
        """Define resposta para uma requisição"""
        key = f"{method.upper()}:{url}"
        self.responses[key] = response
    
    def set_default_response(self, response: Dict[str, Any]):
        """Define resposta padrão"""
        self.default_response = response
    
    def request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Simula requisição HTTP"""
        # Registra requisição
        request_data = {
            'method': method,
            'url': url,
            'kwargs': kwargs,
            'timestamp': time.time()
        }
        self.requests.append(request_data)
        
        # Retorna resposta configurada
        key = f"{method.upper()}:{url}"
        return self.responses.get(key, self.default_response)
    
    def get(self, url: str, **kwargs) -> Dict[str, Any]:
        """Simula GET"""
        return self.request('GET', url, **kwargs)
    
    def post(self, url: str, **kwargs) -> Dict[str, Any]:
        """Simula POST"""
        return self.request('POST', url, **kwargs)
    
    def put(self, url: str, **kwargs) -> Dict[str, Any]:
        """Simula PUT"""
        return self.request('PUT', url, **kwargs)
    
    def delete(self, url: str, **kwargs) -> Dict[str, Any]:
        """Simula DELETE"""
        return self.request('DELETE', url, **kwargs)
    
    def verify_request(self, method: str, url: str, times: Optional[int] = None) -> bool:
        """Verifica se uma requisição foi feita"""
        matching_requests = [
            r for r in self.requests 
            if r['method'].upper() == method.upper() and r['url'] == url
        ]
        
        if times is not None:
            return len(matching_requests) == times
        
        return len(matching_requests) > 0


class MockDatabase:
    """Mock para banco de dados"""
    
    def __init__(self):
        self.tables = {}
        self.queries = []
        self.connected = False
    
    def connect(self):
        """Simula conexão"""
        self.connected = True
        return True
    
    def disconnect(self):
        """Simula desconexão"""
        self.connected = False
    
    def create_table(self, name: str, schema: Dict[str, str]):
        """Cria tabela mock"""
        self.tables[name] = {
            'schema': schema,
            'data': []
        }
    
    def insert(self, table: str, data: Dict[str, Any]):
        """Insere dados mock"""
        if table not in self.tables:
            raise ValueError(f"Tabela '{table}' não existe")
        
        # Adiciona ID se não existir
        if 'id' not in data:
            data['id'] = len(self.tables[table]['data']) + 1
        
        self.tables[table]['data'].append(data)
        
        # Registra query
        self.queries.append({
            'type': 'INSERT',
            'table': table,
            'data': data,
            'timestamp': time.time()
        })
        
        return data
    
    def select(self, table: str, where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Seleciona dados mock"""
        if table not in self.tables:
            raise ValueError(f"Tabela '{table}' não existe")
        
        data = self.tables[table]['data']
        
        if where:
            data = [
                row for row in data 
                if all(row.get(k) == v for k, v in where.items())
            ]
        
        # Registra query
        self.queries.append({
            'type': 'SELECT',
            'table': table,
            'where': where,
            'timestamp': time.time()
        })
        
        return data
    
    def update(self, table: str, where: Dict[str, Any], data: Dict[str, Any]) -> int:
        """Atualiza dados mock"""
        if table not in self.tables:
            raise ValueError(f"Tabela '{table}' não existe")
        
        count = 0
        for row in self.tables[table]['data']:
            if all(row.get(k) == v for k, v in where.items()):
                row.update(data)
                count += 1
        
        # Registra query
        self.queries.append({
            'type': 'UPDATE',
            'table': table,
            'where': where,
            'data': data,
            'timestamp': time.time()
        })
        
        return count
    
    def delete(self, table: str, where: Dict[str, Any]) -> int:
        """Deleta dados mock"""
        if table not in self.tables:
            raise ValueError(f"Tabela '{table}' não existe")
        
        original_length = len(self.tables[table]['data'])
        self.tables[table]['data'] = [
            row for row in self.tables[table]['data']
            if not all(row.get(k) == v for k, v in where.items())
        ]
        
        count = original_length - len(self.tables[table]['data'])
        
        # Registra query
        self.queries.append({
            'type': 'DELETE',
            'table': table,
            'where': where,
            'timestamp': time.time()
        })
        
        return count
    
    def get_query_count(self, query_type: Optional[str] = None) -> int:
        """Retorna contador de queries"""
        if query_type:
            return len([q for q in self.queries if q['type'] == query_type])
        return len(self.queries)


class MockManager:
    """Gerenciador de mocks"""
    
    def __init__(self):
        self.mocks: Dict[str, MockObject] = {}
        self.http_clients: Dict[str, MockHTTPClient] = {}
        self.databases: Dict[str, MockDatabase] = {}
    
    def create_mock(self, name: str) -> MockObject:
        """Cria um novo mock"""
        mock = MockObject(name)
        self.mocks[name] = mock
        return mock
    
    def get_mock(self, name: str) -> Optional[MockObject]:
        """Retorna um mock existente"""
        return self.mocks.get(name)
    
    def create_http_client(self, name: str, base_url: str = "http://mock-api.com") -> MockHTTPClient:
        """Cria um cliente HTTP mock"""
        client = MockHTTPClient(base_url)
        self.http_clients[name] = client
        return client
    
    def get_http_client(self, name: str) -> Optional[MockHTTPClient]:
        """Retorna um cliente HTTP mock"""
        return self.http_clients.get(name)
    
    def create_database(self, name: str) -> MockDatabase:
        """Cria um banco de dados mock"""
        db = MockDatabase()
        self.databases[name] = db
        return db
    
    def get_database(self, name: str) -> Optional[MockDatabase]:
        """Retorna um banco de dados mock"""
        return self.databases.get(name)
    
    def reset_all(self):
        """Reseta todos os mocks"""
        for mock in self.mocks.values():
            mock.reset()
        
        for client in self.http_clients.values():
            client.responses.clear()
            client.requests.clear()
        
        for db in self.databases.values():
            db.tables.clear()
            db.queries.clear()
    
    def get_summary(self) -> Dict[str, Any]:
        """Retorna resumo dos mocks"""
        return {
            'mocks': {
                name: {
                    'calls': len(mock._calls),
                    'behaviors': len(mock._behaviors),
                    'attributes': len(mock._attributes)
                }
                for name, mock in self.mocks.items()
            },
            'http_clients': {
                name: {
                    'responses': len(client.responses),
                    'requests': len(client.requests)
                }
                for name, client in self.http_clients.items()
            },
            'databases': {
                name: {
                    'tables': len(db.tables),
                    'queries': len(db.queries),
                    'connected': db.connected
                }
                for name, db in self.databases.items()
            }
        }


# Funções utilitárias
def mock_function(return_value: Any = None, side_effect: Optional[Callable] = None):
    """Cria uma função mock"""
    def mock_func(*args, **kwargs):
        if side_effect:
            return side_effect(*args, **kwargs)
        return return_value
    return mock_func


def mock_sequence(*values):
    """Cria uma sequência de valores mock"""
    values_list = list(values)
    def mock_seq(*args, **kwargs):
        if values_list:
            return values_list.pop(0)
        return None
    return mock_seq


def mock_exception(exception: Exception):
    """Cria uma função que lança exceção"""
    def mock_exc(*args, **kwargs):
        raise exception
    return mock_exc
