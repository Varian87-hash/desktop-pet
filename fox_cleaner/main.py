import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from pet_window import PetWindow

INSTANCE_KEY = "FoxCleanerSingleInstance"


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # Single-instance check
    socket = QLocalSocket()
    socket.connectToServer(INSTANCE_KEY)
    if socket.waitForConnected(300):
        QMessageBox.information(None, "九尾狐桌宠", "程序已经在运行了！")
        sys.exit(0)

    server = QLocalServer()
    QLocalServer.removeServer(INSTANCE_KEY)
    server.listen(INSTANCE_KEY)

    window = PetWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
