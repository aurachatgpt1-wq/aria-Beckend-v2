# GitHub Repository Setup - AriA

Guida passo passo per pushare il progetto AriA su GitHub.

## 📋 Step 1: Preparare il Repository Locale

### 1.1 Verificare lo stato del repository locale

```powershell
cd C:\Users\Brahim\Desktop\VisualStudioCode\aria-backend-main
git status
```

Dovresti vedere i file non tracciati (è normale).

### 1.2 Aggiungere i file al repository

```powershell
git add .
```

### 1.3 Commit iniziale

```powershell
git commit -m "Initial commit: AriA v0.0.3 - Production RAG system with stateful conversations"
```

### 1.4 Verificare il commit

```powershell
git log --oneline -n 3
```

---

## 🌐 Step 2: Creare il Repository su GitHub

### 2.1 Andare su GitHub

1. Apri https://github.com/new
2. Accedi al tuo account GitHub (o crea uno se non lo hai)

### 2.2 Configurare il repository

- **Repository name**: `aria-backend` (o come preferisci)
- **Description**: "Industrial Plant Maintenance RAG System with Stateful Conversation Management"
- **Visibility**: `Private` (se vuoi mantenere la proprietà intellettuale) o `Public`
- **Initialize this repository with**: ❌ DESELEZIONA tutti (abbiamo già i file locali)

### 2.3 Creare il repository

Clicca "Create repository"

Dovresti vedere una pagina con istruzioni di push. Usa le istruzioni sotto.

---

## 🚀 Step 3: Push su GitHub

### 3.1 Aggiungere il remote (copia il comando dalla pagina GitHub)

```powershell
git remote add origin https://github.com/TUO_USERNAME/aria-backend.git
```

Sostituisci `TUO_USERNAME` con il tuo username GitHub.

### 3.2 Rinominare il branch principale (se necessario)

```powershell
git branch -M main
```

### 3.3 Push del codice su GitHub

```powershell
git push -u origin main
```

Se GitHub ti chiede di autenticarti, puoi usare:
- **Token di accesso personale (consigliato)**: https://github.com/settings/tokens
  - Crea un token con `repo` e `workflow` permissions
  - Usa il token come password

---

## ✅ Step 4: Verifica

1. Vai su https://github.com/TUO_USERNAME/aria-backend
2. Verifica che i file siano visibili
3. Controlla che il `.gitignore` abbia escluso:
   - `.venv/`
   - `__pycache__/`
   - `.env` (file di configurazione sensibile)
   - `test_*.py` (file di test locali)

---

## 🔐 Step 5: (Opzionale) Proteggere il Repository

Se è un repository privato e importante:

### 5.1 Impostare il branch protection

1. Vai su Settings → Branches
2. Aggiungi rule per `main`:
   - ✅ Require pull request reviews before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging

### 5.2 Aggiungere collaboratori (se necessario)

Settings → Collaborators → Add people

---

## 📝 Comandi Rapidi di Riferimento

```powershell
# Verificare il remot
git remote -v

# Vedere i commit locali non pushati
git log origin/main..main

# Aggiornare il codice da GitHub (dopo il primo push)
git pull origin main

# Creare un nuovo branch per feature development
git checkout -b feature/nome-feature
git push -u origin feature/nome-feature

# Merge di un branch locale (es. dopo aggiornamenti)
git merge feature/nome-feature
git push origin main
```

---

## troubleshooting

### Errore: "fatal: 'origin' does not appear to be a 'git' repository"

Significa che il remote non è correttamente configurato. Esegui:
```powershell
git remote add origin https://github.com/TUO_USERNAME/aria-backend.git
git branch -M main
git push -u origin main
```

### Errore: "Authentication failed"

1. Assicurati di avere un **Personal Access Token** attivo
2. Genera uno nuovo qui: https://github.com/settings/tokens
3. Usa il token come password

### Ho fatto push ma voglio correggere l'ultimo commit

```powershell
git add .
git commit --amend
git push origin main --force
```

⚠️ Usa `--force` solo se sei sicuro (non farlo con repository condivisi!)

---

## ✨ Una volta pushato su GitHub

Il progetto è ora su GitHub! Puoi:

1. **Monitorare gli aggiornamenti**: Aggiungi GitHub Actions per CI/CD
2. **Documentazione**: Mantieni il README.md aggiornato
3. **Release**: Crea release tags (v0.0.3, v0.1.0, etc.)
4. **Collaborazione**: Invita altri sviluppatori

---

**Note importanti:**
- Non fare mai commit di `.env` con password/API keys reali
- Mantieni `requirements/` aggiornato dopo nuove dipendenze
- Usa git flow o trunk-based development per il team

Per domande, consulta: https://docs.github.com/en/get-started

