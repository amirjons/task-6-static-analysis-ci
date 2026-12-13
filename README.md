# Task 6 — статический анализ и CI

Проект настроен на последовательный запуск Black, Flake8, Flake8 Cognitive
Complexity, Pyrefly, Vulture, Bandit и pytest через GitHub Actions.

Workflow: `.github/workflows/static-analysis.yml`.

Аналитическое описание замечаний и конфигурации: `ANALYTICAL_REPORT.md`.
Каждый запуск Actions прикрепляет `reports/static-analysis.md` как artifact.

Публичный репозиторий: https://github.com/amirjons/task-6-static-analysis-ci
