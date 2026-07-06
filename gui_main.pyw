"""
Bridge Resolve - GUI launcher (sem console).

Este arquivo usa extensão .pyw ao invés de .py, que força Python a rodar
em modo GUI puro no Windows - nenhuma janela CMD aparece, em nenhuma circunstância.
"""
from ui import main

if __name__ == "__main__":
    main()
