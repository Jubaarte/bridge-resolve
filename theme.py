"""
Tema visual "Bridge Resolve" (a Jubart solution).

Identidade oceânica/bioluminescente definida em FATHOM_DESIGN.md,
adaptada para o que o Qt Stylesheets (QSS) renderiza bem:
- Cores sólidas, gradientes lineares, border-radius, estados hover/focus: OK
- Glow difuso real e animação de ping: não existem em QSS puro; o halo
  dos cards usa borda accent no hover, e a confirmação de import usa
  feedback na barra de status. Fidelidade total ao mockup HTML fica
  para uma futura migração a Qt WebEngine (decisão documentada no
  design doc).

Fontes: o tema pede Sora/IBM Plex Mono, mas não embarcamos fontes no
executável (peso + licenciamento a revisar depois). Fallback:
Segoe UI (padrão Windows) e Consolas para mono.
"""

# Paleta (FATHOM_DESIGN.md)
ABYSS = "#0B1220"
MIDWATER = "#141F33"
MIDWATER_2 = "#1A2740"
BIO = "#4CF2C0"
BIO_DIM = "rgba(76, 242, 192, 45)"   # QSS usa alpha 0-255
CURRENT = "#3E7CB1"
FOAM = "#E8F1F3"
FOAM_DIM = "#96A6B3"
CORAL = "#E8604C"

STYLESHEET = f"""
QMainWindow, QDialog {{
    background-color: {ABYSS};
}}

QWidget {{
    color: {FOAM};
    font-family: 'Sora', 'Segoe UI', sans-serif;
    font-size: 13px;
}}

/* ---- Barra superior / labels ---- */
QLabel {{
    color: {FOAM};
    background: transparent;
}}

QLabel#appTitle {{
    font-size: 20px;
    font-weight: 600;
    color: {FOAM};
}}

QLabel#appSubtitle {{
    font-size: 11px;
    color: {FOAM_DIM};
}}

QLabel#sectionLabel {{
    font-weight: 600;
    color: {FOAM_DIM};
    padding-top: 8px;
}}

QLabel#hintLabel {{
    color: {FOAM_DIM};
    font-size: 11px;
}}

/* ---- Campo de busca (Sonar) ---- */
QLineEdit {{
    background-color: rgba(255, 255, 255, 8);
    border: 1px solid rgba(255, 255, 255, 20);
    border-radius: 8px;
    padding: 9px 14px;
    color: {FOAM};
    selection-background-color: {CURRENT};
}}
QLineEdit:focus {{
    border: 1px solid {BIO};
    background-color: rgba(76, 242, 192, 10);
}}

/* ---- Botões ---- */
QPushButton {{
    background-color: {MIDWATER};
    border: 1px solid rgba(255, 255, 255, 25);
    border-radius: 8px;
    padding: 8px 16px;
    color: {FOAM};
}}
QPushButton:hover {{
    border-color: {BIO};
    color: {BIO};
}}
QPushButton:pressed {{
    background-color: {MIDWATER_2};
}}
QPushButton:disabled {{
    color: {FOAM_DIM};
    border-color: rgba(255, 255, 255, 12);
}}

/* ---- Árvore de navegação (Correntes) ---- */
QTreeWidget {{
    background-color: transparent;
    border: none;
    border-right: 1px solid rgba(255, 255, 255, 15);
    outline: none;
    padding-right: 6px;
}}
QTreeWidget::item {{
    padding: 7px 8px;
    border-radius: 7px;
    color: {FOAM_DIM};
}}
QTreeWidget::item:hover {{
    background-color: rgba(255, 255, 255, 10);
    color: {FOAM};
}}
QTreeWidget::item:selected {{
    background-color: {BIO_DIM};
    color: {BIO};
}}
QTreeWidget::branch {{
    background: transparent;
}}

/* ---- Grid / scroll ---- */
QScrollArea {{
    background: transparent;
    border: none;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: rgba(255, 255, 255, 30);
    border-radius: 5px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {CURRENT};
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    height: 0;
}}

/* ---- Cards de asset (Poças de maré) ---- */
QToolButton {{
    background-color: rgba(255, 255, 255, 6);
    border: 1px solid rgba(255, 255, 255, 15);
    border-radius: 10px;
    color: {FOAM};
    padding: 6px;
}}
QToolButton:hover {{
    border-color: {BIO};
    background-color: rgba(76, 242, 192, 8);
}}
QToolButton:pressed {{
    background-color: {BIO_DIM};
}}

/* ---- Diálogos / tabela do rename em lote ---- */
QTableWidget {{
    background-color: {MIDWATER};
    border: 1px solid rgba(255, 255, 255, 15);
    border-radius: 8px;
    gridline-color: rgba(255, 255, 255, 12);
}}
QHeaderView::section {{
    background-color: {MIDWATER_2};
    color: {FOAM_DIM};
    border: none;
    padding: 6px;
}}

QSplitter::handle {{
    background: transparent;
    width: 6px;
}}
"""

# Cores expostas para uso programático na UI (status label etc.)
STATUS_OK = BIO
STATUS_WARN = "#F2B84C"
STATUS_ERROR = CORAL
STATUS_NEUTRAL = FOAM_DIM
