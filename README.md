# Fireworks (Python)

Тунги шаҳар устида салют чизувчи код. `music.mp3` файли бўлса, видеога мусиқа қўшилади.

## Папка тузилиши
```
fireworks/
├── fireworks.py
├── music.mp3        <- ўз мусиқангиз (номи music.mp3 бўлсин)
├── requirements.txt
└── README.md
```

## Ишга тушириш
1. Python 3 ва [ffmpeg](https://ffmpeg.org/download.html) ўрнатилган бўлсин.
2. `pip install -r requirements.txt`
3. `python fireworks.py`  -> `fireworks.mp4` (60 FPS, 18 сония, мусиқа билан)

Тез синов: `python fireworks.py 30 6` (30 FPS, 6 сония).

## Эслатма
- Фақат ўзингизнинг ёки эркин лицензияли мусиқани қўйинг.
- `fireworks()` функцияси идеясининг муаллифи — бошқа киши (видео асосида).
