# RUST WIPES — календарь вайпов Rust

Статический сайт с точным расписанием вайпов топ-50 серверов Rust.
Данные берутся с [BattleMetrics API](https://www.battlemetrics.com/developers).

## Что внутри
- `index.html` — сам сайт (открывается в браузере)
- `update_data.py` — получает данные с BattleMetrics и пишет `servers.json` + `data.js`
- `logo.png`, `hero.jpg` — картинки
- `.github/workflows/update.yml` — авто-обновление данных на GitHub Pages

## Локальный запуск
1. Просто открой `index.html` в браузере (нужен свежий `data.js`).
2. Чтобы обновить данные:
   ```
   python update_data.py          # один раз
   python update_data.py --watch   # фоновый цикл (Ctrl+C для выхода)
   ```
3. Для живого авто-обновления в браузере запусти локальный сервер:
   ```
   python -m http.server 8000
   ```
   и открой http://localhost:8000 (сайт сам тянет `servers.json` каждые 30с).

## Публикация на GitHub Pages
1. Создай пустой репозиторий на https://github.com (например `rust-wipes`).
2. Залей все файлы этой папки в репозиторий (через `git push` или drag-and-drop на сайте GitHub).
3. В репозитории: **Settings → Pages → Build and deployment → Source: Deploy from a branch**,
   выбери ветку `main` (или `master`) и папку `/root`, нажми Save.
4. Через 1–2 минуты сайт будет на `https://<твой-логин>.github.io/<имя-репо>/`.
5. Данные обновляются сами раз в час благодаря GitHub Actions
   (вкладка **Actions** — видно, когда последний прогон).

## Переменные (опционально)
BattleMetrics работает и без токена (бесплатный лимит ~60 запросов/мин).
Чтобы поднять лимит, задай токен в переменной окружения `BM_API_TOKEN`
(в GitHub: Settings → Secrets and variables → Actions → New repository variable).
