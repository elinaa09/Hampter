from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

SOUNDS = Path(__file__).parent / "assets"

class Sound:
    def __init__(self, filename, volume=0.7, loop=False):
        self.output = QAudioOutput()
        self.output.setVolume(volume)
        self.player = QMediaPlayer()
        self.player.setAudioOutput(self.output)
        self.player.setSource(QUrl.fromLocalFile(str(SOUNDS / filename)))
        if loop:
            self.player.setLoops(QMediaPlayer.Loops.Infinite)



    def play(self):
        self.player.stop()  # so fast clicks restart it
        self.player.play()

    def stop(self):
        self.player.stop()
        self.player.play()


    def playing(self):
        return self.player.playbackState() == QMediaPlayer.PlayingState
