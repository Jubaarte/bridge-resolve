"""
Janela flutuante do Resolve Asset Bridge.

Navegação em 2 níveis: biblioteca (privada/compartilhada) > cliente
(o "grupo/pasta" real dentro da biblioteca, lido do manifest). Como a
maioria dos editores usa UMA biblioteca compartilhada com tudo dentro,
a divisão que realmente importa no dia a dia é por CLIENTE, não por
biblioteca.

Threading: toda operação pesada (leitura de disco, API do Resolve) roda
em QThreadPool, nunca na thread da UI - ver worker.py.
"""
import sys
from collections import defaultdict
from pathlib import Path

from PySide6.QtCore import Qt, QSize, QTimer, QThreadPool
from PySide6.QtGui import QPixmap, QColor, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QGridLayout, QPushButton, QLabel, QLineEdit, QToolButton,
    QTreeWidget, QTreeWidgetItem, QSplitter, QInputDialog,
)

from config import get_cc_libraries_path, APP_NAME, APP_SUBTITLE, AUTO_REFRESH_INTERVAL_MS
from cc_parser import parse_all_libraries, LibraryAsset
from resolve_bridge import ResolveBridge
from aliases import set_library_alias, set_asset_alias
from rename_dialog import BatchRenameDialog
from worker import Worker
import theme

THUMB_SIZE = 88
GRID_COLUMNS = 3
ALL_KEY = "__ALL__"

OWNERSHIP_ICON = {
    "private": "🔒",
    "shared": "🤝",
}


class SectionLabel(QLabel):
    def __init__(self, text: str):
        super().__init__(text)
        self.setObjectName("sectionLabel")


class AssetButton(QToolButton):
    def __init__(self, asset: LibraryAsset, on_click, on_rename):
        super().__init__()
        self.asset = asset
        self.setIconSize(QSize(THUMB_SIZE, THUMB_SIZE))
        self.setFixedSize(THUMB_SIZE + 20, THUMB_SIZE + 40)
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setToolTip(f"{asset.name}\n{asset.group_name}\nClique direito para renomear")
        self.setCursor(Qt.PointingHandCursor)
        self.setContextMenuPolicy(Qt.CustomContextMenu)

        if asset.asset_type == "logo" and asset.thumbnail_path:
            pix = QPixmap(str(asset.thumbnail_path))
            if not pix.isNull():
                pix = pix.scaled(
                    THUMB_SIZE, THUMB_SIZE,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation,
                )
                self.setIcon(QIcon(pix))
            self.setText(asset.name[:16])
        elif asset.asset_type == "color" and asset.hex_color:
            pix = QPixmap(THUMB_SIZE, THUMB_SIZE)
            pix.fill(QColor(f"#{asset.hex_color}"))
            self.setIcon(QIcon(pix))
            self.setText(asset.name[:16] if asset.name else f"#{asset.hex_color}")

        self.clicked.connect(lambda: on_click(asset, self))
        self.customContextMenuRequested.connect(lambda _pos: on_rename(asset))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        self.resize(760, 660)

        # Tentar usar o ícone da baleia se disponível
        try:
            icon_path = Path(__file__).parent / 'icon.ico'
            if not icon_path.exists():
                # Se não está na mesma pasta, tenta em _internal (estrutura do PyInstaller)
                icon_path = Path(__file__).parent / '_internal' / 'icon.ico'
            if icon_path.exists():
                self.setWindowIcon(QIcon(str(icon_path)))
        except Exception:
            pass  # Se não conseguir carregar, continua sem ícone

        self.thread_pool = QThreadPool.globalInstance()
        self.bridge = ResolveBridge()
        self.all_assets: list[LibraryAsset] = []
        self.selected_key: tuple = (ALL_KEY,)
        self._refresh_in_flight = False
        self._connect_in_flight = False

        central = QWidget()
        self.setCentralWidget(central)
        outer_layout = QVBoxLayout(central)
        outer_layout.setContentsMargins(20, 16, 20, 12)

        # ---- Cabeçalho com a marca ----
        brand_bar = QHBoxLayout()
        title = QLabel(APP_NAME)
        title.setObjectName("appTitle")
        subtitle = QLabel(APP_SUBTITLE)
        subtitle.setObjectName("appSubtitle")
        brand_bar.addWidget(title)
        brand_bar.addWidget(subtitle, 1, Qt.AlignBottom)
        outer_layout.addLayout(brand_bar)

        top_bar = QHBoxLayout()
        self.status_label = QLabel("Conectando ao Resolve...")
        self.batch_rename_btn = QPushButton("Renomear em lote")
        self.batch_rename_btn.setEnabled(False)
        self.batch_rename_btn.setToolTip("Selecione um cliente específico na árvore primeiro")
        self.batch_rename_btn.clicked.connect(self.open_batch_rename)
        self.refresh_btn = QPushButton("Atualizar")
        self.refresh_btn.clicked.connect(self.refresh_assets)
        top_bar.addWidget(self.status_label, 1)
        top_bar.addWidget(self.batch_rename_btn)
        top_bar.addWidget(self.refresh_btn)
        outer_layout.addLayout(top_bar)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Buscar logo ou cor por nome ou cliente...")
        self.search_box.textChanged.connect(self.on_search_changed)
        outer_layout.addWidget(self.search_box)

        splitter = QSplitter(Qt.Horizontal)
        outer_layout.addWidget(splitter, 1)

        self.nav_tree = QTreeWidget()
        self.nav_tree.setHeaderHidden(True)
        self.nav_tree.setMinimumWidth(220)
        self.nav_tree.itemClicked.connect(self.on_tree_item_selected)
        self.nav_tree.itemDoubleClicked.connect(self.on_tree_item_rename_requested)
        splitter.addWidget(self.nav_tree)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.grid_container = QWidget()
        self.grid = QGridLayout(self.grid_container)
        self.scroll.setWidget(self.grid_container)
        splitter.addWidget(self.scroll)
        splitter.setSizes([260, 500])

        hint = QLabel(
            "Dica: duplo clique numa biblioteca renomeia a biblioteca. "
            "Clique direito num asset renomeia só ele."
        )
        hint.setObjectName("hintLabel")
        outer_layout.addWidget(hint)

        self.connect_timer = QTimer(self)
        self.connect_timer.timeout.connect(self.try_connect_resolve_async)
        self.connect_timer.start(4000)

        self.library_timer = QTimer(self)
        self.library_timer.timeout.connect(self.refresh_assets)
        self.library_timer.start(AUTO_REFRESH_INTERVAL_MS)

        self.refresh_assets()
        self.try_connect_resolve_async()

    # ------------------------------------------------------------------
    # Conexão com o Resolve (assíncrona)
    # ------------------------------------------------------------------
    def try_connect_resolve_async(self):
        if self._connect_in_flight:
            return
        self._connect_in_flight = True
        worker = Worker(self.bridge.connect)
        worker.signals.finished.connect(self._on_connect_result)
        worker.signals.error.connect(self._on_connect_error)
        self.thread_pool.start(worker)

    def _on_connect_result(self, ok: bool):
        self._connect_in_flight = False
        if ok:
            self.status_label.setText("Conectado ao Resolve")
            self.status_label.setStyleSheet(f"color: {theme.STATUS_OK}; font-weight: bold;")
        else:
            self.status_label.setText("Aguardando DaVinci Resolve (abra um projeto)...")
            self.status_label.setStyleSheet(f"color: {theme.STATUS_WARN};")

    def _on_connect_error(self, message: str):
        self._connect_in_flight = False
        self.status_label.setText("Erro ao conectar no Resolve (veja o console)")
        self.status_label.setStyleSheet(f"color: {theme.STATUS_ERROR};")
        print(message)

    # ------------------------------------------------------------------
    # Leitura da CC Library (assíncrona)
    # ------------------------------------------------------------------
    def refresh_assets(self):
        if self._refresh_in_flight:
            return
        self._refresh_in_flight = True
        self.refresh_btn.setEnabled(False)

        def _read():
            path = get_cc_libraries_path()
            return parse_all_libraries(path)

        worker = Worker(_read)
        worker.signals.finished.connect(self._on_assets_loaded)
        worker.signals.error.connect(self._on_assets_error)
        self.thread_pool.start(worker)

    def _on_assets_loaded(self, assets: list):
        self._refresh_in_flight = False
        self.refresh_btn.setEnabled(True)
        self.all_assets = sorted(assets, key=lambda a: (a.group_name.lower(), a.sort_key))
        self.rebuild_nav_tree()
        self.apply_current_view()

    def _on_assets_error(self, message: str):
        self._refresh_in_flight = False
        self.refresh_btn.setEnabled(True)
        self.status_label.setText("Erro lendo a CC Library (veja o console)")
        self.status_label.setStyleSheet(f"color: {theme.STATUS_ERROR};")
        print(message)

    # ------------------------------------------------------------------
    # Árvore de navegação: biblioteca > cliente
    # ------------------------------------------------------------------
    def rebuild_nav_tree(self):
        self.nav_tree.clear()

        libraries: dict[str, dict] = {}
        for a in self.all_assets:
            lib = libraries.setdefault(a.library_id, {
                "name": a.library_name, "ownership": a.ownership, "groups": defaultdict(list),
            })
            lib["groups"][a.group_name].append(a)

        all_item = QTreeWidgetItem([f"Todos os clientes ({len(self.all_assets)})"])
        all_item.setData(0, Qt.UserRole, (ALL_KEY,))
        self.nav_tree.addTopLevelItem(all_item)

        for library_id, lib in sorted(libraries.items(), key=lambda kv: kv[1]["name"].lower()):
            icon = OWNERSHIP_ICON.get(lib["ownership"], "📁")
            total = sum(len(v) for v in lib["groups"].values())
            lib_item = QTreeWidgetItem([f"{icon} {lib['name']} ({total})"])
            lib_item.setData(0, Qt.UserRole, ("library", library_id))
            self.nav_tree.addTopLevelItem(lib_item)

            for group_name, group_assets in sorted(lib["groups"].items(), key=lambda kv: kv[0].lower()):
                group_item = QTreeWidgetItem([f"{group_name} ({len(group_assets)})"])
                group_item.setData(0, Qt.UserRole, ("group", library_id, group_name))
                lib_item.addChild(group_item)

        self.nav_tree.expandAll()

    def on_tree_item_selected(self, item: QTreeWidgetItem):
        self.selected_key = tuple(item.data(0, Qt.UserRole))
        self.batch_rename_btn.setEnabled(self.selected_key[0] == "group")
        self.search_box.blockSignals(True)
        self.search_box.clear()
        self.search_box.blockSignals(False)
        self.apply_current_view()

    def on_tree_item_rename_requested(self, item: QTreeWidgetItem):
        key = tuple(item.data(0, Qt.UserRole))
        if key[0] != "library":
            return
        library_id = key[1]
        current_name = next(
            (a.library_name for a in self.all_assets if a.library_id == library_id),
            library_id,
        )
        new_name, ok = QInputDialog.getText(
            self, "Renomear biblioteca", "Nome de exibição:", text=current_name
        )
        if ok and new_name.strip():
            set_library_alias(library_id, new_name.strip())
            self.refresh_assets()

    # ------------------------------------------------------------------
    # Renomear em lote (por cliente)
    # ------------------------------------------------------------------
    def open_batch_rename(self):
        if self.selected_key[0] != "group":
            return
        _, library_id, group_name = self.selected_key
        assets = [
            a for a in self.all_assets
            if a.library_id == library_id and a.group_name == group_name
        ]
        if not assets:
            return

        dialog = BatchRenameDialog(assets, group_name, parent=self)
        if dialog.exec():
            self.refresh_assets()

    # ------------------------------------------------------------------
    # Renomear asset individual
    # ------------------------------------------------------------------
    def on_asset_rename_requested(self, asset: LibraryAsset):
        new_name, ok = QInputDialog.getText(
            self, "Renomear asset", "Nome de exibição:", text=asset.name
        )
        if ok and new_name.strip():
            set_asset_alias(asset.id, new_name.strip())
            self.refresh_assets()

    # ------------------------------------------------------------------
    # Busca + renderização do grid
    # ------------------------------------------------------------------
    def on_search_changed(self, text: str):
        if text.strip():
            self.selected_key = (ALL_KEY,)
            self.nav_tree.clearSelection()
        self.apply_current_view()

    def apply_current_view(self):
        text = self.search_box.text().lower().strip()

        if self.selected_key[0] == ALL_KEY:
            visible = self.all_assets
        elif self.selected_key[0] == "library":
            library_id = self.selected_key[1]
            visible = [a for a in self.all_assets if a.library_id == library_id]
        elif self.selected_key[0] == "group":
            _, library_id, group_name = self.selected_key
            visible = [
                a for a in self.all_assets
                if a.library_id == library_id and a.group_name == group_name
            ]
        else:
            visible = self.all_assets

        if text:
            visible = [
                a for a in visible
                if text in a.name.lower() or text in a.group_name.lower()
            ]

        self.render_grid(visible)

    def render_grid(self, assets: list[LibraryAsset]):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        if not assets:
            empty_label = QLabel("Nenhum asset encontrado.")
            empty_label.setAlignment(Qt.AlignCenter)
            self.grid.addWidget(empty_label, 0, 0, 1, GRID_COLUMNS)
            return

        by_group: dict[str, list[LibraryAsset]] = defaultdict(list)
        for a in assets:
            by_group[a.group_name].append(a)

        show_group_headers = len(by_group) > 1
        row = 0
        for group_name in sorted(by_group.keys(), key=str.lower):
            group_assets = by_group[group_name]
            if show_group_headers:
                self.grid.addWidget(
                    SectionLabel(f"👤 {group_name} ({len(group_assets)})"),
                    row, 0, 1, GRID_COLUMNS,
                )
                row += 1

            logos = [a for a in group_assets if a.asset_type == "logo"]
            colors = [a for a in group_assets if a.asset_type == "color"]

            if logos:
                self.grid.addWidget(SectionLabel(f"🖼 Logos ({len(logos)})"), row, 0, 1, GRID_COLUMNS)
                row += 1
                for idx, asset in enumerate(logos):
                    btn = AssetButton(asset, self.on_asset_clicked, self.on_asset_rename_requested)
                    self.grid.addWidget(btn, row + idx // GRID_COLUMNS, idx % GRID_COLUMNS)
                row += (len(logos) + GRID_COLUMNS - 1) // GRID_COLUMNS

            if colors:
                self.grid.addWidget(SectionLabel(f"🎨 Cores ({len(colors)})"), row, 0, 1, GRID_COLUMNS)
                row += 1
                for idx, asset in enumerate(colors):
                    btn = AssetButton(asset, self.on_asset_clicked, self.on_asset_rename_requested)
                    self.grid.addWidget(btn, row + idx // GRID_COLUMNS, idx % GRID_COLUMNS)
                row += (len(colors) + GRID_COLUMNS - 1) // GRID_COLUMNS

    # ------------------------------------------------------------------
    # Importação para o Media Pool (assíncrona)
    # ------------------------------------------------------------------
    def on_asset_clicked(self, asset: LibraryAsset, button: AssetButton):
        if not self.bridge.is_connected():
            self.status_label.setText("Resolve não conectado - abra um projeto no Resolve")
            self.status_label.setStyleSheet(f"color: {theme.STATUS_ERROR};")
            return

        button.setEnabled(False)
        original_text = button.text()
        button.setText("...")
        self.status_label.setText(f"Importando '{asset.name}'...")
        self.status_label.setStyleSheet(f"color: {theme.STATUS_NEUTRAL};")

        def _do_import():
            if asset.asset_type == "logo" and asset.thumbnail_path:
                return self.bridge.import_logo(str(asset.thumbnail_path))
            elif asset.asset_type == "color" and asset.hex_color:
                return self.bridge.import_color(asset.hex_color, asset.name)
            return False

        worker = Worker(_do_import)
        worker.signals.finished.connect(
            lambda ok: self._on_import_finished(ok, asset, button, original_text)
        )
        worker.signals.error.connect(
            lambda msg: self._on_import_error(msg, button, original_text)
        )
        self.thread_pool.start(worker)

    def _on_import_finished(self, ok: bool, asset: LibraryAsset, button: AssetButton, original_text: str):
        button.setEnabled(True)
        button.setText(original_text)
        if ok:
            self.status_label.setText(f"'{asset.name}' importado para o Media Pool ✓")
            self.status_label.setStyleSheet(f"color: {theme.STATUS_OK}; font-weight: bold;")
        else:
            self.status_label.setText(f"Falha ao importar '{asset.name}'")
            self.status_label.setStyleSheet(f"color: {theme.STATUS_ERROR};")

    def _on_import_error(self, message: str, button: AssetButton, original_text: str):
        button.setEnabled(True)
        button.setText(original_text)
        self.status_label.setText("Erro ao importar (veja o console)")
        self.status_label.setStyleSheet(f"color: {theme.STATUS_ERROR};")
        print(message)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(theme.STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
