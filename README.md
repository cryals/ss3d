# SS14-3D · Skill Pack

Как перенести визуальную логику космической станции из плоских спрайтов в объём. Руководство на русском, разборщик RSI и DMI и редактируемая сцена Blender с анимированным шлюзом.

[Скачать ZIP](https://github.com/cryals/ss3d/releases/latest/download/ss14-3d.zip) · [Открыть исходник Blender](gallery/dock.blend) · [Инструкции для агента](SKILL.md)

![Грузовой док 03](gallery/dock.png)

| Внутри отсека | Проход в соседний модуль |
|---|---|
| ![Экипаж](gallery/crew.png) | ![Переход](gallery/transit.png) |

## С чего начать

- **Художнику** - [размеры, соединения стен, устройство шлюза и экипировка](references/scene.md).
- **Аниматору** - [четыре камеры и ключевые кадры](references/cameras.md).
- **Разработчику** - [порядок направлений, слои и длительность фаз](references/atlas.md).

## Установить навык

Распакуй папку `ss14-3d` из ZIP в `~/.codex/skills/` или в `.agents/skills/` проекта. Проверь, что внутри неё сразу лежит SKILL.md. Открой новую сессию Codex. Пример запроса для первой сцены

> $ss14-3d Спроектируй приёмную медотсека на 6 × 5 клеток. Проверь разворот носилок у шлюза. Покажи план сверху, вид с каталки и фасад с открытой дверью. Отдай .blend и укажи, какие размеры ты выбрал самостоятельно.

## Воспроизвести рендеры

Из корня пакета запусти Blender 5.2 в фоновом режиме. Сцена строится с нуля в отдельном процессе. Последние аргументы задают каталог вывода и число сэмплов Cycles.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/station.py -- build 8
```

Получишь dock.blend и четыре PNG 1400 × 1000. Для просмотра готовой сцены достаточно Blender. Все формы и материалы созданы скриптом, внешние текстуры не нужны.

## Разобрать спрайты

Для этой части установи Python 3.10+ и Pillow. Подставь локальный путь к папке RSI или файлу DMI. Без --out скрипт только перечисляет состояния.

```sh
python -m pip install Pillow
python scripts/test_atlas.py
python scripts/atlas.py "path/to/item.rsi" --out build/rsi
python scripts/atlas.py "path/to/item.dmi" --out build/dmi
```

Разборщик выдаёт PNG и atlas.json. Геометрию, точки крепления и глубину определяет художник. Демосцена построена независимо от извлечённых кадров. Коллизии, атмосфера и сетевое поведение в неё не входят.

![Фасад шлюза в масштабе персонажа](gallery/portal.png)

Неофициальный набор. Основа для разбора форматов - [Space Wizards Docs](https://github.com/space-wizards/docs), [RobustToolbox](https://github.com/space-wizards/RobustToolbox) и [SpacemanDMM](https://github.com/SpaceManiac/SpacemanDMM). Игровые атласы не входят в пакет.
