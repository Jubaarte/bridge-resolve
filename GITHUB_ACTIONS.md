# 🔧 Compilar BridgeResolve.exe no Windows (GitHub Actions)

**O problema:** você compilou no Linux, e Windows não roda.

**A solução:** deixe o GitHub compilar no Windows pra você (grátis, automático).

---

## 📝 3 passos (5 minutos no total)

### Passo 1: Criar repositório no GitHub (2 minutos)

1. Vá em https://github.com/new
2. Nome: `bridge-resolve` (ou qualquer nome)
3. Clique "Create repository"

### Passo 2: Subir o código (2 minutos)

Na pasta do projeto, abra CMD e rode:

```bash
git init
git add .
git commit -m "Primeira versão"
git branch -M main
git remote add origin https://github.com/SEU_USER/bridge-resolve.git
git push -u origin main
```

(Substitua `SEU_USER` pelo seu username do GitHub)

### Passo 3: Compilar no GitHub (1 minuto)

1. Vá em seu repositório no navegador
2. Clique na aba **Actions**
3. Clique em **Build BridgeResolve.exe** (lado esquerdo)
4. Clique em **Run workflow** (botão azul)
5. **Espere 2 minutos** — vê a bolinha rodando
6. Quando terminar, clique no workflow e desça
7. Em **Artifacts**, tem **BridgeResolve.exe** → clique, baixa

**Pronto!** Esse `.exe` funciona de verdade no Windows 💚

---

## ❓ FAQ

**P: Preciso de conta GitHub?**
A: Sim, é grátis em https://github.com/signup

**P: É seguro?**
A: Sim, GitHub é oficial, Microsoft confia. O código fica no seu repositório (privado se quiser).

**P: Quanto custa?**
A: Zero. GitHub Actions é grátis pra repos públicos.

**P: Preciso instalar Git?**
A: Sim (https://git-scm.com/download/win), mas é um clique.

**P: E se der erro?**
A: Volta na aba Actions, abre o workflow, vê a mensagem vermelha, manda screenshot.

---

## 🎁 Bonus: setup.exe automático

Depois que o exe compilar, você pode:
1. Baixar `BridgeResolve.exe`
2. Descompactar `bridge_resolve_installer_ready.zip`
3. Trocar o `.exe` velho pelo novo
4. Compilar o NSIS

Ou avisa que quer um workflow que **automatiza tudo isso também** (gera direto o `Setup.exe`).

---

Preparado por Claude • Bridge Resolve (a Jubart solution) • 2026-07-06
