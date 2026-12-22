# SS14-3D · Arcade

Блочная станция из игровых ассетов SS14. Те же пиксели костюма, маски, плитки и вывесок видны и сверху, и с высоты игрока. Внутри пакета есть сцена Blender, навык для Codex и инструменты для разбора RSI и DMI.

[Скачать ZIP](https://github.com/cryals/ss3d/releases/latest/download/ss14-3d.zip) · [Сцена Blender](gallery/arcade.blend) · [Навык](SKILL.md) · [Авторы ассетов](gallery/sources.json)

![Вид от первого лица](gallery/player.png)

## Одна комната, пять камер

![Обзор без потолка](gallery/arcade.png)

| Шлюз открыт | Инструмент игрока |
|---|---|
| ![Проход](gallery/hall.png) | ![Ключ](gallery/tool.png) |

[Спрайты 32 × 32](gallery/facades) · [Квадратный фасад шлюза](gallery/facade.png) · [Позиции камер и кадры](references/cameras.md) · [Геометрия, цвета и экипировка](references/scene.md) · [Устройство RSI и DMI](references/atlas.md)

## Использовать навык

Распакуй папку `ss14-3d` из ZIP в `~/.codex/skills/` или в `.agents/skills/` проекта. Открой новую сессию Codex и укажи каталог своего билда.

> $ss14-3d Собери из моего билда игровую комнату. Сохрани план, извлеки исходные слои экипировки и сделай объёмных людей с раздельными суставами. Покажи вид игрока и обзор без крыши.

## Открыть сцену или пересобрать её

Готовый arcade.blend содержит геометрию и цвета граней. Для просмотра в Blender 5.2 выбери Rendered. Для пересборки нужны Python 3.10+, Pillow, Blender 5.2 и совместимое дерево Resources/Textures. Из корня пакета выполни команды, заменив путь к билду.

```sh
python -m pip install Pillow
python scripts/extract.py "/path/to/ss14" build/pixels
blender -b --factory-startup --python-exit-code 1 -P scripts/pixel_station.py -- build/pixels build/render 6
```

Первый скрипт собирает слои, лист для сверки, данные персонажей и сведения об источниках. Второй строит сцену и рендерит четыре PNG 1600 × 900 и фронтальный вид шлюза 960 × 960. После числа сэмплов можно перечислить камеры через пробел. Повторный запуск перезапишет одноимённые результаты. Состав и названия состояний зависят от форка. При несовпадении проверь их перед изменением рецепта.

## Проверить отдельный атлас

```sh
python scripts/test_atlas.py
python scripts/atlas.py "path/to/item.rsi" --out build/rsi
python scripts/atlas.py "path/to/item.dmi" --out build/dmi
```

Укажи новый каталог для каждого экспорта. Без --out выводится только список состояний. Разборщик извлекает ячейки и время фаз, геометрию задаёт рецепт сцены. DMI поддерживается для разбора, демонстрация использует RSI и плитки PNG.

## Источники и использование

Графика взята из предоставленной сборки SS14 на ревизии `0ba75ebb4a05840c93b46a60047280ec96842df4`. Пути относительно Resources/Textures, авторы, исходные ссылки и лицензии указаны в [реестре](gallery/sources.json). Базовый проект - [Space Station 14](https://github.com/space-wizards/space-station-14).

В сцене слои совмещены, частично тонированы, обрезаны и перенесены на объёмные поверхности с освещением. Исходные элементы имеют условия [CC0](https://creativecommons.org/publicdomain/zero/1.0/), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) и [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Адаптированная графика сцены и рендеры распространяются по [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). При передаче сохраняй сведения об авторах и изменениях.

Разбор форматов опирается на [Space Wizards Docs](https://github.com/space-wizards/docs), [RobustToolbox](https://github.com/space-wizards/RobustToolbox) и [SpacemanDMM](https://github.com/SpaceManiac/SpacemanDMM).
