import sys

from PySide6.QtWidgets import QApplication

from pet import Pet
from window import GameWindow

def main():
    print("Starting...")
    app = QApplication(sys.argv)
    window = GameWindow(Pet.load())
    window.show()
    print("Window opened")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
