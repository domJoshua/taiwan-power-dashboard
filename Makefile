# 開發環境-------
.PHONY: dev test lint install

## 安裝所有套件(新人)
install:
	uv sync

## 檢查程式碼品質(ruff+black)
lint:
	uv run ruff check
	uv run black --check

## 跑所有測試
test:
	uv run pytest tests/

## 啟動開發模式
dev:
    uv run python src/agent/main.py