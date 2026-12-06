from pathlib import Path
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSlider, QFileDialog, QListWidget, QComboBox
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent


class MusicPlayer(QWidget):
    """Compact offline music player. Uses Qt Multimedia codecs available on the host OS."""
    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.db = database
        self.player = QMediaPlayer(self)
        self.tracks = []
        self.current_index = -1
        self._build_ui()
        self._load_tracks()
        self.player.positionChanged.connect(self._position_changed)
        self.player.durationChanged.connect(self._duration_changed)
        self.player.mediaStatusChanged.connect(self._media_status_changed)

    def _build_ui(self):
        self.setObjectName("musicPlayer")
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 9, 12, 9)
        top = QHBoxLayout()
        self.track_label = QLabel("موسیقی انتخاب نشده است")
        self.track_label.setObjectName("trackLabel")
        self.add_button = QPushButton("＋ افزودن")
        self.add_button.clicked.connect(self.add_tracks)
        self.list_button = QPushButton("فهرست ▾")
        self.list_button.clicked.connect(self.toggle_list)
        top.addWidget(self.track_label, 1)
        top.addWidget(self.add_button)
        top.addWidget(self.list_button)
        root.addLayout(top)

        controls = QHBoxLayout()
        self.previous_button = QPushButton("قبلی")
        self.play_button = QPushButton("▶ پخش")
        self.pause_button = QPushButton("Ⅱ مکث")
        self.stop_button = QPushButton("■ توقف")
        self.next_button = QPushButton("بعدی")
        for button, slot in [
            (self.previous_button, self.previous), (self.play_button, self.play),
            (self.pause_button, self.pause), (self.stop_button, self.stop),
            (self.next_button, self.next)
        ]:
            button.clicked.connect(slot)
            controls.addWidget(button)
        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.sliderMoved.connect(self.player.setPosition)
        controls.addWidget(self.position_slider, 1)
        self.time_label = QLabel("00:00 / 00:00")
        controls.addWidget(self.time_label)
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(65)
        self.volume_slider.setFixedWidth(90)
        self.volume_slider.valueChanged.connect(self.player.setVolume)
        controls.addWidget(QLabel("صدا"))
        controls.addWidget(self.volume_slider)
        root.addLayout(controls)

        self.track_list = QListWidget()
        self.track_list.setMaximumHeight(105)
        self.track_list.hide()
        self.track_list.itemDoubleClicked.connect(self._play_selected)
        root.addWidget(self.track_list)
        self.player.setVolume(65)

    def _load_tracks(self):
        with self.db.session() as con:
            rows = con.execute("SELECT TrackID, FilePath, DisplayName FROM MusicTracks WHERE IsActive=1 ORDER BY SortOrder, TrackID").fetchall()
        self.tracks = [(r["FilePath"], r["DisplayName"], r["TrackID"]) for r in rows if Path(r["FilePath"]).is_file()]
        self._refresh_list()

    def _refresh_list(self):
        self.track_list.clear()
        for path, name, _ in self.tracks:
            self.track_list.addItem(name)

    def add_tracks(self):
        files, _ = QFileDialog.getOpenFileNames(self, "انتخاب فایل موسیقی", "", "Audio (*.mp3 *.wav *.m4a *.aac *.ogg);;All files (*.*)")
        if not files:
            return
        with self.db.session() as con:
            for file_path in files:
                path = str(Path(file_path).resolve())
                con.execute("INSERT OR IGNORE INTO MusicTracks (FilePath, DisplayName, SortOrder) VALUES (?, ?, (SELECT COALESCE(MAX(SortOrder),0)+1 FROM MusicTracks))", (path, Path(path).stem))
        self._load_tracks()
        if self.current_index < 0 and self.tracks:
            self._select(0)

    def toggle_list(self):
        self.track_list.setVisible(not self.track_list.isVisible())

    def _play_selected(self):
        row = self.track_list.currentRow()
        if row >= 0:
            self._select(row)
            self.play()

    def _select(self, index):
        if not self.tracks:
            return
        self.current_index = index % len(self.tracks)
        path, name, _ = self.tracks[self.current_index]
        self.track_label.setText(name)
        self.track_list.setCurrentRow(self.current_index)
        self.player.setMedia(QMediaContent(QUrl.fromLocalFile(path)))

    def play(self):
        if not self.tracks:
            self.add_tracks()
            return
        if self.current_index < 0:
            self._select(0)
        self.player.play()
        self.play_button.setText("▶ در حال پخش")

    def pause(self):
        self.player.pause()
        self.play_button.setText("▶ پخش")

    def stop(self):
        self.player.stop()
        self.play_button.setText("▶ پخش")

    def next(self):
        if self.tracks:
            self._select(self.current_index + 1)
            self.play()

    def previous(self):
        if self.tracks:
            self._select(self.current_index - 1)
            self.play()

    def _media_status_changed(self, status):
        if status == QMediaPlayer.EndOfMedia and self.tracks:
            self.next()

    def _position_changed(self, position):
        self.position_slider.setValue(position)
        self._update_time(position, self.player.duration())

    def _duration_changed(self, duration):
        self.position_slider.setRange(0, duration)
        self._update_time(self.player.position(), duration)

    def _update_time(self, position, duration):
        def fmt(ms):
            seconds = max(0, int(ms / 1000))
            return "%02d:%02d" % (seconds // 60, seconds % 60)
        self.time_label.setText("%s / %s" % (fmt(position), fmt(duration)))
