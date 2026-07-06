"""
Diálogo de renomeação em lote.

Renomear asset por asset via clique direito não escala quando uma
biblioteca tem muitos itens. Este diálogo lista todos os assets de UMA
biblioteca de uma vez, com um campo de texto editável para cada um,
encadeados por Tab - dá pra digitar nome, Tab, nome, Tab, nome... sem
tirar a mão do teclado, bem mais rápido que renomear um por um.
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QLineEdit, QLabel,
    QPushButton, QWidget, QHeaderView, QAbstractItemView,
)

from aliases import set_asset_alias


class BatchRenameDialog(QDialog):
    def __init__(self, assets: list, group_name: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Renomear assets - {group_name}")
        self.resize(480, 620)
        self.assets = assets
        self.line_edits: list[QLineEdit] = []

        layout = QVBoxLayout(self)

        info = QLabel(
            "Dê um nome pra cada asset (ex: nome do cliente + tipo de "
            "logo/cor). Use Tab ou Enter para ir pro próximo campo rápido."
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        self.table = QTableWidget(len(assets), 2)
        self.table.setHorizontalHeaderLabels(["", "Nome"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 56)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        for row, asset in enumerate(assets):
            self.table.setRowHeight(row, 48)

            thumb_label = QLabel()
            thumb_label.setAlignment(Qt.AlignCenter)
            if asset.asset_type == "logo" and asset.thumbnail_path:
                pix = QPixmap(str(asset.thumbnail_path))
                if not pix.isNull():
                    pix = pix.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    thumb_label.setPixmap(pix)
            elif asset.asset_type == "color" and asset.hex_color:
                pix = QPixmap(40, 40)
                pix.fill(QColor(f"#{asset.hex_color}"))
                thumb_label.setPixmap(pix)
            self.table.setCellWidget(row, 0, thumb_label)

            line_edit = QLineEdit(asset.name)
            self.table.setCellWidget(row, 1, line_edit)
            self.line_edits.append(line_edit)

        # Encadeia Tab entre os campos, na ordem da lista
        for i in range(len(self.line_edits) - 1):
            QWidget.setTabOrder(self.line_edits[i], self.line_edits[i + 1])

        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Salvar tudo")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save_and_accept)
        btn_row.addStretch(1)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

        if self.line_edits:
            self.line_edits[0].setFocus()
            self.line_edits[0].selectAll()

    def save_and_accept(self):
        for asset, line_edit in zip(self.assets, self.line_edits):
            new_name = line_edit.text().strip()
            if new_name and new_name != asset.name:
                set_asset_alias(asset.id, new_name)
        self.accept()
