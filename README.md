# Thesis Semantic Analyzer

Вебзастосунок для семантичного аналізу та перевірки унікальності тем і текстів кваліфікаційних робіт на базі векторної бази даних.

## Основні можливості

- Перевірка нової теми на семантичну схожість з архівом кваліфікаційних робіт за попередні 5 років.
- Пакетний аудит списків тем поточного навчального року (виявлення перетинів з архівом та внутрішніх дублікатів).
- Попарне семантичне порівняння повних текстів робіт (`PDF`, `DOCX`) із розбивкою на секції та формуванням протоколу перевірки.
- Керування архівом робіт кафедри, масовий імпорт із таблиць (`CSV`, `XLSX`) та аналітика кластерів тем.

## Стек технологій

- **Backend:** Python 3.12, FastAPI, SQLAlchemy (async), Alembic
- **Vector Database:** PostgreSQL 16 + `pgvector` (індекси HNSW, косинусна відстань) + `pg_trgm`
- **NLP:** `sentence-transformers` (`intfloat/multilingual-e5-base`), `scikit-learn`
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS
- **Infrastructure:** Docker, Docker Compose

## Локальний запуск

```bash
cp .env.example .env
docker compose up -d db
```
