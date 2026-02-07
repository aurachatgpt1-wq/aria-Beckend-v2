# 🚀 Come Avviare AriA in Locale con VS Code

## ⚡ Quick Start (5 minuti)

### 1️⃣ **Apri il Progetto in VS Code**
```bash
cd c:\Users\Brahim\Desktop\VisualStudioCode\aria-backend-main
code .
```

### 2️⃣ **Apri il Terminale Integrato**
- Premi `Ctrl + `` (backtick)
- Oppure: **View → Terminal**

### 3️⃣ **Attiva l'Ambiente Virtuale**
```powershell
.\.venv\Scripts\Activate.ps1
```

✅ Vedrai `(.venv)` all'inizio della riga nel terminale

### 4️⃣ **Avvia il Server**
```bash
python -m aria serve --reload
```

✅ Vedrai:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Il server è online!** 🎉

---

## 🧪 Test in Locale

### **Metodo 1: Browser (più semplice)**

1. Apri un nuovo terminale in VS Code (`Ctrl + Shift + `` `)
2. Copia questo comando:
```powershell
$body = @{
    messages = @(@{role = "user"; content = "Ciao, chi sei?"})
    model = "llama2"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/v1/chat/completions" `
  -Method POST `
  -Headers @{"Content-Type" = "application/json"} `
  -Body $body
```

3. Premi **Enter**
4. Vedrai la risposta JSON con la chat

---

### **Metodo 2: Script Python (consigliato)**

Crea un file `test_chat.py` nella root:

```python
import requests

# URL del server
url = "http://localhost:8000/v1/chat/completions"

# Query
query = "ho l'allarme F3046, cosa significa?"

# Payload
payload = {
    "messages": [{"role": "user", "content": query}],
    "model": "llama2",
    "temperature": 0.1
}

# Request
response = requests.post(url, json=payload, timeout=60)
data = response.json()

# Estrai risposta
resposta = data['choices'][0]['message']['content']
print(resposta)
```

Poi nel secondo terminale:
```bash
python test_chat.py
```

---

### **Metodo 3: Endpoint di Debug**

#### Verificare i Documenti
```powershell
Invoke-WebRequest "http://localhost:8000/v1/debug/retrieval?query=allarme%20F3046"
```

#### Diagnostica Completa
```powershell
Invoke-WebRequest "http://localhost:8000/v1/debug/rag-diagnostics?query=allarme%20F3046"
```

---

## 📁 Struttura Terminali VS Code

```
╔═══════════════════════════════════╗
║   Terminale 1: SERVER (--reload)  ║
║   $ python -m aria serve --reload ║
║   ✅ http://localhost:8000        ║
╠═══════════════════════════════════╣
║   Terminale 2: TESTING            ║
║   $ python test_chat.py           ║
║   $ Invoke-WebRequest ...         ║
╚═══════════════════════════════════╝
```

---

## 🔧 Troubleshooting

### ❌ "Porta 8000 già in uso"
```powershell
# Uccidi il processo
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### ❌ ".venv\Scripts\Activate.ps1 non si esegue"
Esegui in PowerShell **come Amministratore**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### ❌ "Connection refused"
- Verifica che il server sia attivo nel Terminale 1
- Controlla che http://localhost:8000 sia raggiungibile

### ❌ "Ollama not found"
Verifica che Ollama sia in esecuzione:
```powershell
# In un nuovo terminale
ollama serve
```

---

## 🎯 Test Rapidi da Fare

### Test 1: Health Check
```powershell
Invoke-WebRequest "http://localhost:8000/v1/health"
```
✅ Deve tornare `{"status":"ok"}`

### Test 2: Chat Semplice
```powershell
$body = @{
    messages = @(@{role = "user"; content = "Ciao"})
    model = "llama2"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/v1/chat/completions" `
  -Method POST `
  -Headers @{"Content-Type" = "application/json"} `
  -Body $body | Select -ExpandProperty Content | ConvertFrom-Json | Select -ExpandProperty choices
```

### Test 3: F3046 (con manuale caricato)
```powershell
$body = @{
    messages = @(@{role = "user"; content = "F3046"})
    model = "llama2"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/v1/chat/completions" `
  -Method POST `
  -Headers @{"Content-Type" = "application/json"} `
  -Body $body | Select -ExpandProperty Content
```

---

## 📊 Dashboard di Debug

Apri nel terminale 2 questo script per monitorare sistema:

```python
import requests
import json
from datetime import datetime

print("\n" + "="*60)
print("🔍 AriA SYSTEM MONITOR")
print("="*60 + "\n")

# Health check
try:
    health = requests.get("http://localhost:8000/v1/health", timeout=5)
    print(f"✅ Server: {health.status_code} OK")
except:
    print(f"❌ Server: Cannot connect")
    exit()

# Diagnostica
try:
    diag = requests.get("http://localhost:8000/v1/debug/rag-diagnostics?query=test", timeout=10)
    data = diag.json()
    print(f"✅ RAG System: Ready")
    print(f"   • Ollama Model: {data.get('ollama_model')}")
    print(f"   • Embedder: {data.get('embedder_model')}")
    print(f"   • DB Size: {data.get('db_stats', {}).get('total_documents')} chunks")
except Exception as e:
    print(f"❌ RAG System: Error - {e}")

print("\n" + "="*60)
print(f"🟢 Ready to test! Time: {datetime.now().strftime('%H:%M:%S')}")
print("="*60 + "\n")
```

Salva come `monitor.py` e esegui con:
```bash
python monitor.py
```

---

## 🎓 Test Completo: Passo per Passo

### Step 1: Prepara il file di test
1. In VS Code, crea nuovo file: **File → New File**
2. Copia questo codice:

```python
import requests
import json

print("\n🧪 TEST COMPLETO AriA\n")

# 1. Test health
print("1️⃣ Health Check...")
r = requests.get("http://localhost:8000/v1/health")
print(f"   Status: {r.status_code}\n")

# 2. Chat semplice
print("2️⃣ Chat Semplice...")
payload = {
    "messages": [{"role": "user", "content": "Chi sei?"}],
    "model": "llama2",
    "temperature": 0.1
}
r = requests.post("http://localhost:8000/v1/chat/completions", json=payload)
msg = r.json()['choices'][0]['message']['content']
print(f"   Q: Chi sei?")
print(f"   A: {msg[:100]}...\n")

# 3. Retrieval debug
print("3️⃣ Retrieval Documents...")
r = requests.get("http://localhost:8000/v1/debug/retrieval?query=allarme&k=3")
docs = r.json()
print(f"   Documents found: {len(docs.get('documents', []))}")
if docs.get('documents'):
    print(f"   Top result: {docs['documents'][0]['file']}\n")

# 4. F3046 Test
print("4️⃣ F3046 Alarm Test...")
payload = {
    "messages": [{"role": "user", "content": "F3046"}],
    "model": "llama2",
    "temperature": 0.1
}
r = requests.post("http://localhost:8000/v1/chat/completions", json=payload)
msg = r.json()['choices'][0]['message']['content']
print(f"   Q: F3046")
print(f"   A: {msg[:150]}...\n")

print("✅ TEST COMPLETATO!\n")
```

3. Salva come: **test_completo.py**
4. Nel terminale 2: `python test_completo.py`

---

## 🔄 Workflow di Sviluppo

```
Terminal 1: Avvio Server
├─ python -m aria serve --reload
└─ Auto-reload quando modifichi codice

Terminal 2: Testing
├─ python test_completo.py
├─ python monitor.py
└─ Invoke-WebRequest ...

Terminal 3: Controllo File
├─ get-content src/aria/...
└─ Monitorare cambiamenti
```

---

## ⚡ Shortcuts Utili

| Comando | Effetto |
|---------|---------|
| `Ctrl + `` | Toggle terminale |
| `Ctrl + Shift + `` | Nuovo terminale |
| `Ctrl + C` | Ferma server |
| `Ctrl + Shift + P` | Command palette |
| `F5` | Debug (se configurato) |
| `Ctrl + .` | Quick fix |

---

## ✅ Checklist Before Testing

- [ ] `.venv` attivato (vedi `(.venv)` nel prompt)
- [ ] Ollama running (`ollama serve` in altra finestra)
- [ ] Server avviato con `--reload`
- [ ] Manuale caricato in `data/`
- [ ] Port 8000 libera
- [ ] Connessione a http://localhost:8000 OK

---

**Sei pronto! 🎯 Inizia con il Test 1 (Health Check) e prosegui gradualmente.**
