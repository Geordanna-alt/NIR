#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

# Use venv if it exists
if [ -d "venv/bin" ]; then
    export PATH="venv/bin:$PATH"
fi

cleanup() {
    echo ""
    echo "Остановка..."
    kill %1 %2 2>/dev/null || true
    exit 0
}
trap cleanup SIGINT SIGTERM

echo "=== NIR — запуск ==="

# 1. Проверка .env
if [ ! -f .env ]; then
    echo "[!] .env не найден, копирую из .env.example"
    cp .env.example .env
fi

# 2. Инфраструктура
echo "[1/3] Запуск Qdrant + Ollama..."
docker compose up -d qdrant ollama 2>/dev/null || true

# 3. Ожидание Qdrant
echo "[2/3] Ожидание Qdrant..."
for i in $(seq 1 30); do
    if curl -s http://localhost:6333/health > /dev/null 2>&1; then
        echo "  Qdrant готов"
        break
    fi
    sleep 1
done

# 4. Убить старые процессы на портах 8000 и 8501
lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true
lsof -ti:8501 2>/dev/null | xargs kill -9 2>/dev/null || true
sleep 1

# 5. Запуск API + фронтенд
echo "[3/3] Запуск API (8000) + Streamlit (8501)..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
sleep 2
streamlit run app/frontend.py &

echo "=== Готово ==="
echo "  API:       http://localhost:8000"
echo "  Docs:      http://localhost:8000/docs"
echo "  Frontend:  http://localhost:8501"
wait
