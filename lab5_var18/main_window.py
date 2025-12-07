"""Графический интерфейс для просмотра аудиодатасета через CSV аннотацию."""
import os
import sys
from typing import Optional
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QFileDialog, QMessageBox,
                             QApplication)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtGui import QFont
from iterator import AudioFileIterator


class AudioPlayerWindow(QMainWindow):
    """Главное окно аудиоплеера."""
    
    def __init__(self) -> None:
        """Инициализирует главное окно."""
        super().__init__()
        self.iterator: Optional[AudioFileIterator] = None
        self.current_file_index: int = -1
        self.media_player: Optional[QMediaPlayer] = None
        self.init_ui()
        self.init_media_player()
        
    def init_ui(self) -> None:
        """Инициализирует пользовательский интерфейс."""
        self.setWindowTitle("Просмотр аудиодатасета")
        self.setGeometry(100, 100, 500, 300)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        self.btn_select_csv = QPushButton("Выбрать CSV файл аннотации")
        self.btn_select_csv.clicked.connect(self.select_csv)
        layout.addWidget(self.btn_select_csv)
        
        self.lbl_file_info = QLabel("Файл не выбран")
        self.lbl_file_info.setAlignment(Qt.AlignCenter)
        self.lbl_file_info.setFont(QFont("Arial", 10))
        layout.addWidget(self.lbl_file_info)
        
        self.lbl_duration = QLabel("Длительность: --:--")
        self.lbl_duration.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_duration)
        
        btn_layout = QHBoxLayout()
        
        self.btn_prev = QPushButton("Назад")
        self.btn_prev.clicked.connect(self.previous_track)
        self.btn_prev.setEnabled(False)
        btn_layout.addWidget(self.btn_prev)
        
        self.btn_play = QPushButton("▶ Воспроизвести")
        self.btn_play.clicked.connect(self.play_pause)
        self.btn_play.setEnabled(False)
        btn_layout.addWidget(self.btn_play)
        
        self.btn_stop = QPushButton("Стоп")
        self.btn_stop.clicked.connect(self.stop)
        self.btn_stop.setEnabled(False)
        btn_layout.addWidget(self.btn_stop)
        
        self.btn_next = QPushButton("Вперед")
        self.btn_next.clicked.connect(self.next_track)
        self.btn_next.setEnabled(False)
        btn_layout.addWidget(self.btn_next)
        
        layout.addLayout(btn_layout)
        
    def init_media_player(self) -> None:
        """Инициализирует медиаплеер."""
        try:
            self.media_player = QMediaPlayer()
            self.media_player.durationChanged.connect(lambda d: self.update_duration(d))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка медиаплеера: {e}")
    
    def update_duration(self, duration_ms: int) -> None:
        """Обновляет отображение длительности аудиофайла.
        
        Args:
            duration_ms: Длительность в миллисекундах.
        """
        try:
            if duration_ms > 0:
                total_seconds = duration_ms // 1000
                minutes = total_seconds // 60
                seconds = total_seconds % 60
                self.lbl_duration.setText(f"Длительность: {minutes:02d}:{seconds:02d}")
            else:
                self.lbl_duration.setText("Длительность: --:--")
        except Exception as e:
            print(f"Ошибка при обновлении длительности: {e}")
            self.lbl_duration.setText("Длительность: --:--")
    
    def select_csv(self) -> None:
        """Выбирает CSV файл аннотации."""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Выберите CSV файл", "", "CSV Files (*.csv)"
            )
            
            if file_path:
                self.load_csv(file_path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {e}")
    
    def load_csv(self, csv_path: str) -> None:
        """Загружает CSV файл."""
        try:
            self.iterator = AudioFileIterator(csv_path)
            self.current_file_index = -1
            
            if len(self.iterator) == 0:
                QMessageBox.warning(self, "Ошибка", "В CSV нет аудиофайлов")
                return
            
            self.btn_prev.setEnabled(True)
            self.btn_next.setEnabled(True)
            self.btn_play.setEnabled(True)
            self.btn_stop.setEnabled(True)
            
            self.next_track()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки CSV: {e}")
    
    def next_track(self) -> None:
        """Загружает следующий файл."""
        if not self.iterator:
            return
        
        try:
            self.stop()
            
            if self.current_file_index < len(self.iterator) - 1:
                self.current_file_index += 1
                self.load_current_file()
            else:
                QMessageBox.information(self, "Информация", "Конец датасета")
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {e}")
    
    def previous_track(self) -> None:
        """Загружает предыдущий файл."""
        if not self.iterator:
            return
        
        try:
            self.stop()
            
            if self.current_file_index > 0:
                self.current_file_index -= 1
                self.load_current_file()
            else:
                QMessageBox.information(self, "Информация", "Начало датасета")
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {e}")
    
    def load_current_file(self) -> None:
        """Загружает текущий файл."""
        try:
            if not self.iterator or self.current_file_index < 0:
                return
            
            file_path = self.iterator.paths[self.current_file_index]
            file_name = os.path.basename(file_path)
            
            self.lbl_file_info.setText(f"Файл: {file_name}")
            
            self.lbl_duration.setText("Длительность: --:--")
            
            if self.media_player:
                self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(file_path)))
                self.btn_play.setText("▶ Воспроизвести")
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки файла: {e}")
    
    def play_pause(self) -> None:
        """Воспроизводит или ставит на паузу."""
        if not self.media_player:
            return
        
        try:
            if self.media_player.state() == QMediaPlayer.PlayingState:
                self.media_player.pause()
                self.btn_play.setText("▶ Воспроизвести")
            else:
                self.media_player.play()
                self.btn_play.setText("⏸ Пауза")
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка воспроизведения: {e}")
    
    def stop(self) -> None:
        """Останавливает воспроизведение."""
        if self.media_player:
            try:
                self.media_player.stop()
                self.btn_play.setText("▶ Воспроизвести")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка остановки: {e}")


def main() -> None:
    """Запускает приложение."""
    try:
        os.environ["QT_MULTIMEDIA_PREFERRED_PLUGINS"] = "windowsmediafoundation"
        
        app = QApplication(sys.argv)
        window = AudioPlayerWindow()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()