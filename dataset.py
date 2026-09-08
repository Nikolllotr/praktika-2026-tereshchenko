from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).with_name("dataset.csv")
REPORT_FILE = Path(__file__).with_name("report.txt")

# Датасет загружается при импорте модуля, как требуется в задании.
df = pd.read_csv(DATA_FILE)

# Индексная колонка из CSV не используется как содержательный медицинский показатель.
SERVICE_COLUMNS = ["Unnamed: 0"]

# Счётные колонки выбраны по смыслу: для них имеют значение среднее, медиана и отклонение.
COUNTABLE_COLUMNS = [
    "platelets",
    "serum creatinine",
    "serum sodium",
    "creatinine phosphokinase",
    "ejection fraction",
]

# Эти колонки кодируют заранее заданные состояния, поэтому сумма их значений не несёт смысла.
CATEGORY_COLUMNS = ["sex", "smoking", "death"]


def _capture_frame_info() -> str:
    buffer = StringIO()
    with redirect_stdout(buffer):
        df.info()
    return buffer.getvalue().rstrip()


def _build_numeric_summary() -> str:
    lines = ["Колонка> среднее; медиана; отклонение"]
    for column in COUNTABLE_COLUMNS:
        series = df[column]
        lines.append(
            f"{column}> {series.mean():.2f}; {series.median():.2f}; {series.std():.2f}"
        )
    return "\n".join(lines)


def _build_category_summary() -> str:
    blocks = []
    for column in CATEGORY_COLUMNS:
        blocks.append(column)
        blocks.append(str(df[column].value_counts().rename_axis(None)))
    return "\n".join(blocks)


def build_report_text() -> str:
    parts = [
        str(df.shape),
        _capture_frame_info(),
        str(df.isna().sum()),
        _build_numeric_summary(),
        _build_category_summary(),
    ]
    return "\n".join(parts)


def write_report() -> str:
    text = build_report_text()
    REPORT_FILE.write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    report_text = write_report()
    print(report_text)
