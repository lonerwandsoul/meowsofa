# Твоя презентация — слайдами-картинками

Ничего не перерисовано: текст, цвета, фото и вёрстка взяты прямо из исходного
`Эстетизация_принцип_эстетизации_в_СКД (1).pptx`. Каждый слайд отрендерен в картинку,
поэтому шрифты и раскладка не могут «слететь» при открытии на другом компьютере.

## Что отдавать

| файл | зачем |
| --- | --- |
| `original/download/estetizaciya-prezentaciya.pdf` | показывать/сдавать |
| `original/download/estetizaciya-prezentaciya.pptx` | 12 слайдов, на каждом одна картинка |
| `original/download/slajdy-png.zip` | PNG 3840×2160 (4K), по одному на слайд |
| `original/slides/*.png` | те же картинки по отдельности |
| `original/overview.png` | все 12 слайдов сеткой |

## Как это сделано

`build_original.py` распаковывает .pptx, `pptxrender.py` читает OOXML (фигуры, текст,
переносы строк, фото) и рисует слайд через Pillow. Шрифты заменены на метрически
совместимые (лежат в `fonts/`):

* Times New Roman → **Tinos**
* Arial → **Arimo**
* Arial Black → **Golos Text Black** (в Archivo Black нет кириллицы)

## Пересборка

```bash
python3 -m venv .venv && .venv/bin/pip install pillow img2pdf python-pptx
.venv/bin/python presentation/build_original.py
```
