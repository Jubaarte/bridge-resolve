# Bridge Resolve — Troubleshooting de Build

## Erro: "'pyarmor' não é reconhecido como um comando interno..."

**Causa:** PyArmor não foi instalado ou não está no PATH do Windows.

**Solução rápida:**
```bash
pip install pyarmor --upgrade
```

Depois rode `build.bat` de novo.

---

## Erro: "O sistema não pode encontrar o caminho especificado"

**Causas possíveis:**
1. **Python não está no PATH** — feche tudo, reinstale Python marcando "Add Python to PATH"
2. **Permissões insuficientes** — rode o `build.bat` como Administrador (clique direito > "Executar como administrador")
3. **Antivírus bloqueando pip** — desabilite temporariamente o antivírus e tente de novo

**Testes:**
```bash
python --version           # Confirma que Python funciona
pip --version              # Confirma que pip funciona
pip install pyarmor        # Tenta instalar PyArmor manualmente
pyarmor --version          # Verifica se PyArmor foi instalado
```

Se todos forem OK, rode `build.bat` de novo.

---

## Erro: "ModuleNotFoundError: No module named 'PySide6'"

**Causa:** As dependências Python não foram instaladas.

**Solução:**
```bash
pip install -r requirements.txt
```

Se der erro de permissão, rode como Administrador.

---

## Erro: "PyInstaller: command not found"

**Causa:** PyInstaller não está instalado.

**Solução:**
```bash
pip install pyinstaller --upgrade
```

---

## O executável não abre / fica congelado

**Causas possíveis:**
1. **Caminho longo demais** — tente descompactar em `C:\temp\bridge_resolve\` em vez de uma pasta com nome muito comprido
2. **Antivírus bloqueando** — temporariamente desabilite antivírus/SmartScreen
3. **Resolve não está aberto** — abra um projeto no DaVinci Resolve antes de rodar o app

---

## PyArmor em modo Trial vs. Licença Comercial

### Trial (o que vem no build padrão)
- ✅ Ofusca o código
- ✅ Gera .exe válido
- ⚠️ Marca o binário como "trial"
- ⚠️ Restringe certos recursos (não afeta este app)

### Comercial (depois, se quiser)
```bash
pyarmor reg <seu_arquivo_de_licenca.txt>
```

Depois rode `build.bat` normalmente — o PyArmor usa a licença registrada.

---

## Estou preso num erro que não está aqui

1. **Copie a mensagem exata de erro**
2. **Rode isso no terminal:**
   ```bash
   pip install -r requirements.txt --verbose
   pyarmor gen --output test_ofusc gui_main.pyw --verbose
   ```
   Isso dará mais detalhes
3. **Se nada funcionar:** limpe tudo e comece do zero:
   ```bash
   rmdir /s /q dist_obf
   rmdir /s /q release
   pip install -r requirements.txt --upgrade --force-reinstall
   ```

---

## Checklist rápido antes de reportar erro

- ✅ Python 3.10+ instalado com "Add to PATH"
- ✅ `python --version` retorna 3.10+
- ✅ `pip --version` funciona
- ✅ `pip install -r requirements.txt` rodou sem erro (rode como Admin se precisar)
- ✅ `pyarmor --version` retorna uma versão
- ✅ `pyinstaller --version` retorna uma versão
- ✅ Arquivo `icon.ico` existe na pasta `bridge_resolve/`
- ✅ `build.bat` está na pasta `bridge_resolve/`

Se tudo passar no checklist, o `build.bat` deve funcionar.

---

Preparado por Claude • Bridge Resolve (a Jubart solution) • 2026-07-06
