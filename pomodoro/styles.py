MAIN_STYLESHEET = """
QMainWindow {
    background-color: #F8F9FA;
}

QLabel {
    color: #2C2C2C;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
}

QLabel#statsHeader {
    font-size: 14px;
    font-weight: bold;
    color: #2C2C2C;
}

QLabel#statsValue {
    font-size: 13px;
    color: #6C757D;
    padding-left: 8px;
}

QLabel#modeLabel {
    font-size: 13px;
    font-weight: 500;
}

QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #CED4DA;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    min-width: 120px;
}

QComboBox:hover {
    border-color: #ADB5BD;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QPushButton {
    background-color: #E9ECEF;
    border: 1px solid #CED4DA;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    color: #2C2C2C;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #DEE2E6;
    border-color: #ADB5BD;
}

QPushButton:pressed {
    background-color: #CED4DA;
}

QPushButton#startButton {
    background-color: #E74C3C;
    color: white;
    border: none;
    font-weight: bold;
}

QPushButton#startButton:hover {
    background-color: #C0392B;
}

QFrame#separator {
    background-color: #CED4DA;
    max-height: 1px;
    margin-top: 8px;
    margin-bottom: 8px;
}
"""
