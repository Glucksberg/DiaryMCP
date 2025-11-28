# DiaryMCP Tests

Este diretório contém os testes automatizados do DiaryMCP v2.

## Estrutura

```
tests/
├── conftest.py          # Fixtures compartilhadas
├── unit/                # Testes unitários
│   ├── test_validators.py
│   ├── test_consensus.py
│   ├── test_api.py
│   └── test_collector.py
├── integration/         # Testes de integração (futuros)
└── fixtures/            # Dados de teste
```

## Executando os Testes

### Instalar Dependências de Teste

```bash
pip install -r requirements-dev.txt
```

Ou apenas pytest:

```bash
pip install pytest pytest-asyncio pytest-cov httpx
```

### Rodar Todos os Testes

```bash
pytest
```

### Rodar Testes Específicos

```bash
# Rodar apenas testes unitários
pytest tests/unit/

# Rodar testes de um módulo específico
pytest tests/unit/test_validators.py

# Rodar um teste específico
pytest tests/unit/test_validators.py::TestValidateSessionPayload::test_valid_payload

# Rodar testes com uma palavra-chave
pytest -k "consensus"
```

### Com Cobertura

```bash
# Gerar relatório de cobertura
pytest --cov=cloud --cov=local --cov=shared --cov-report=html --cov-report=term

# Ver relatório HTML
open htmlcov/index.html  # Mac
xdg-open htmlcov/index.html  # Linux
```

### Modo Verbose

```bash
# Mais detalhes
pytest -v

# Muito detalhado
pytest -vv

# Mostrar logs
pytest -v --log-cli-level=DEBUG
```

### Rodar Testes em Paralelo (Mais Rápido)

```bash
pip install pytest-xdist

pytest -n auto  # Usa todos os CPUs disponíveis
pytest -n 4     # Usa 4 workers
```

## Escrevendo Testes

### Estrutura Básica

```python
import pytest

class TestMyComponent:
    """Tests for MyComponent."""

    def test_something(self):
        """Test that something works."""
        result = my_function()
        assert result == expected
```

### Usando Fixtures

```python
def test_with_fixture(sample_session_context):
    """Test using a fixture from conftest.py."""
    assert "session_hash" in sample_session_context
```

### Testes Assíncronos

```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    """Test async function."""
    result = await my_async_function()
    assert result is not None
```

### Testando Exceções

```python
def test_raises_error():
    """Test that function raises error."""
    with pytest.raises(ValueError, match="invalid"):
        my_function_that_fails()
```

### Parametrização

```python
@pytest.mark.parametrize("input,expected", [
    ("abc", 3),
    ("hello", 5),
    ("", 0),
])
def test_length(input, expected):
    """Test string length."""
    assert len(input) == expected
```

## Fixtures Disponíveis

Ver `conftest.py` para todas as fixtures. Principais:

- `sample_session_context`: Contexto de sessão de exemplo
- `sample_agent_results`: Resultados de agentes para teste de consenso
- `temp_project_dir`: Diretório de projeto temporário
- `mock_env_vars`: Variáveis de ambiente mockadas

## Marcadores (Markers)

Use marcadores para categorizar testes:

```python
@pytest.mark.unit
def test_unit():
    """Unit test."""
    pass

@pytest.mark.integration
def test_integration():
    """Integration test."""
    pass

@pytest.mark.slow
def test_slow():
    """Slow running test."""
    pass
```

Rodar apenas testes marcados:

```bash
pytest -m unit           # Apenas testes unitários
pytest -m "not slow"     # Pular testes lentos
```

## CI/CD

Os testes devem ser executados automaticamente em CI/CD:

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest --cov --cov-report=xml
      - uses: codecov/codecov-action@v2
```

## Metas de Cobertura

- **Objetivo mínimo**: 70% de cobertura
- **Objetivo ideal**: 85% de cobertura
- **Componentes críticos**: 90%+ (validators, consensus, api)

## Troubleshooting

### ImportError

```bash
# Certifique-se de estar no diretório raiz
cd /root/DiaryMCP

# Adicione ao PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Testes Assíncronos Falhando

```bash
# Instale pytest-asyncio
pip install pytest-asyncio
```

### Fixtures Não Encontradas

Verifique se `conftest.py` está no diretório correto e não tem erros de sintaxe.

## Próximos Passos

1. [ ] Adicionar testes de integração end-to-end
2. [ ] Adicionar testes de carga/performance
3. [ ] Configurar CI/CD com GitHub Actions
4. [ ] Aumentar cobertura para 85%+
5. [ ] Adicionar property-based testing com Hypothesis
6. [ ] Adicionar mutation testing com mutmut
