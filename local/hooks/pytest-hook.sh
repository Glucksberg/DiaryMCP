#!/bin/bash
# Hook para pytest - salva resultados automaticamente

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
CACHE_FILE="$PROJECT_ROOT/.diary/cache/last_test_results.json"

# Criar diretório se não existe
mkdir -p "$(dirname "$CACHE_FILE")"

# Rodar pytest e capturar resultados
PYTEST_OUTPUT=$(pytest --tb=no -q 2>&1 | tail -1)

# Parse output (ex: "45 passed, 2 failed, 3 skipped in 5.32s")
PASSED=$(echo "$PYTEST_OUTPUT" | grep -oP '\d+(?= passed)' || echo "0")
FAILED=$(echo "$PYTEST_OUTPUT" | grep -oP '\d+(?= failed)' || echo "0")
SKIPPED=$(echo "$PYTEST_OUTPUT" | grep -oP '\d+(?= skipped)' || echo "0")

# Pegar cobertura se disponível
COVERAGE=$(pytest --cov --cov-report=term 2>/dev/null | grep "TOTAL" | awk '{print $NF}' | tr -d '%' || echo "null")

# Salvar JSON
cat > "$CACHE_FILE" << EOF
{
  "framework": "pytest",
  "passed": $PASSED,
  "failed": $FAILED,
  "skipped": $SKIPPED,
  "coverage": $COVERAGE,
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF

# Mostrar resultado
if [ "$FAILED" -gt 0 ]; then
    echo "⚠️  $FAILED testes falhando! (cached em $CACHE_FILE)"
else
    echo "✓ Todos os testes passando! (cached em $CACHE_FILE)"
fi
