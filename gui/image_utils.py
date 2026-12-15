from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QLabel

BASE_DIR = Path(__file__).resolve().parent.parent


def resolve_image_path(image_path: str | None) -> Path | None:
    if not image_path:
        return None
    path = Path(image_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def set_label_image(label: QLabel, image_path: str | None, width: int, height: int) -> None:
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    resolved_path = resolve_image_path(image_path)

    if resolved_path and resolved_path.is_file():
        pixmap = QPixmap(str(resolved_path))
        if not pixmap.isNull():
            scaled = pixmap.scaled(
                width,
                height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            label.setPixmap(scaled)
            return

    label.clear()
    label.setText("Brak zdjęcia")
