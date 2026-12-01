# agent-router

[English version](README.md)

Скил для Claude Code (работает и из Codex, и из Antigravity), который делает из
агента оркестратора долгих сложных задач. Он делит работу на подзадачи, отдаёт
каждую самому дешёвому агенту, который с ней справится, запускает их волнами
параллельно, проверяет результаты и сводит их.

- **Любые модели.** Скил знает уровни (T1 дешёвый … T5 топ), а не модели.
  Какие у вас агенты и модели, сколько они стоят и что умеют, пишется в вашу
  таблицу `~/.config/agent-router/models.md`.
- **Разные агенты.** Claude-подагенты через Agent tool и внешние CLI: Codex,
  Antigravity `agy`, OpenCode. Без окна или в [Herdr](https://herdr.dev), где
  их работу видно и можно вмешаться.
- **Кошельки.** У каждой подзадачи вес, у каждой подписки — кошелёк на задачу;
  план перекраивается на более дешёвые модели, пока не вылез за кошелёк.
- **Экономия контекста.** Оркестратор читает только короткие итоги; брифы и
  полные отчёты лежат в файлах.
- **Песочница.** Каждый внешний агент работает в `bwrap`: пишет только в папку
  проекта, свою временную папку и папку запуска; `$HOME`, `~/.ssh`, `gh`,
  ssh-agent и docker ему недоступны.

## Что нужно

- Linux с [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) и
  Python 3.11+ — для внешних агентов. Одним Claude-подагентам не нужно ни то,
  ни другое.
- CLI агентов, которых хотите использовать: `claude`, `codex`, `agy`,
  `opencode`.
- Необязательно: [herdr-core](https://herdr.dev) (`hc`) и приложение Herdr,
  чтобы видеть работу агентов; `jq`.

## Установка

```bash
git clone https://github.com/vmpartner/agent-router.git ~/.claude/skills/agent-router
mkdir -p ~/.config/agent-router
cp ~/.claude/skills/agent-router/models.example.md ~/.config/agent-router/models.md
```

Заполните `~/.config/agent-router/models.md`: подписки с кошельком на задачу и
по строке на модель и effort — уровень, вес и в чём она сильна. Затем проверьте
CLI (модели не вызываются):

```bash
python3 ~/.claude/skills/agent-router/scripts/agents.py doctor
```

Codex и Antigravity читают ту же папку:

```bash
ln -s ~/.claude/skills/agent-router ~/.codex/skills/agent-router
ln -s ~/.claude/skills/agent-router ~/.gemini/skills/agent-router
```

### Шаблоны Herdr (необязательно)

В `templates/` по шаблону на агента, на модели CLI по умолчанию. Установка
(перезапишет шаблоны с теми же именами):

```bash
mkdir -p ~/.config/herdr-core/templates
for f in ~/.claude/skills/agent-router/templates/*.md; do
  sed "s|{{HOME}}|$HOME|g" "$f" > ~/.config/herdr-core/templates/$(basename "$f")
done
```

Для другой строки таблицы скопируйте шаблон под новым именем, добавьте в его
`command` `--model`/`--effort` и впишите имя в колонку «Шаблон» этой строки.

### Таймер уборки (необязательно)

Законченные дети остаются в `hc`, чтобы вы могли посмотреть их работу. Таймер
systemd убирает тех, кто закончил или простаивает больше 12 часов:

```bash
mkdir -p ~/.config/systemd/user
ln -s ~/.claude/skills/agent-router/systemd/hc-gc.* ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now hc-gc.timer
```

`python3 ~/.claude/skills/agent-router/scripts/agents.py gc --dry-run` покажет,
что он уберёт.

## Использование

Попросите в Claude Code: «используй agent-router: …», «раздай агентам»,
«спроси второе мнение у codex». Роутер пишет план, брифы и отчёты в новую папку
`/var/tmp/agent-router-*` и в конце даёт таблицу: кто запускался, с каким
весом, и список файлов, которые можно удалить.

Запуск одного агента без окна, вне скила:

```bash
python3 ~/.claude/skills/agent-router/scripts/agents.py run --agent codex \
  --cwd ~/src/project --prompt-file brief.md --mode analyze
```

## Проверка песочницы

```bash
python3 ~/.claude/skills/agent-router/scripts/test_jail.py
```

Пробы в настоящем `bwrap` (запись, git, `$HOME`, сокеты, `hc`). Нужен
запущенный `hc`.

## См. также

- [AirHerdr](https://github.com/vmpartner/airherdr) — плагин GoLand, который
  показывает агентов `hc` прямо в IDE. Агенты, которых роутер запустил в
  `hc`, видны деревом суб-агентов под вашей сессией, каждый открывается
  вкладкой редактора. Ставится из
  [JetBrains Marketplace](https://plugins.jetbrains.com/plugin/36536-airherdr).

## Лицензия

[MIT](LICENSE)
