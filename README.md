# Linux Risk Assessment Tool (LRA)

Strumento a riga di comando (con interfaccia web opzionale) che **valuta
automaticamente i rischi di sicurezza di una macchina Linux**. Integra piu'
strumenti di analisi, assegna a ogni problema un punteggio di rischio
calcolato come **rischio = impatto × probabilità** e mostra il risultato in
una tabella con la legenda a colori (verde / giallo / rosso).

Progetto realizzato per il corso IFTS **Cyb.S.Ex 1.0** (UF 12), consegna
"Tool Risk Assessment Macchina Linux".

## Cosa fa

1. Esegue una serie di **collector**, uno per ogni strumento di analisi.
2. Ogni collector traduce l'output del suo strumento in una lista di *finding*.
3. Un **catalogo** (`lra/catalog.yaml`) assegna a ogni tipo di problema un
   impatto (1-5) e una probabilità (1-5).
4. I finding vengono raggruppati per categoria e ordinati per rischio.
5. Il risultato viene mostrato a schermo e puo' essere esportato.

### Strumenti integrati (fonti di informazione)

| Collector  | Strumento   | Cosa controlla |
|------------|-------------|----------------|
| lynis      | `lynis`     | hardening del sistema + indice |
| ports      | `ss`        | porte/servizi esposti in rete |
| firewall   | `ufw`       | firewall attivo o no |
| updates    | `apt`       | aggiornamenti mancanti (di sicurezza e non) |
| rkhunter   | `rkhunter`  | rootkit |
| chkrootkit | `chkrootkit`| rootkit |
| clamav     | `clamscan`  | virus nei file |
| debsums    | `debsums`   | integrità dei file dei pacchetti |
| openscap   | `oscap`     | vulnerabilità note (CVE) via OVAL di Ubuntu |

Se uno strumento non e' installato, il relativo collector viene **saltato**
senza bloccare il resto, e lo segnala nel report.

## Requisiti

- **Python 3.10+**
- **PyYAML** (necessaria). `rich` (tabella a colori), `paramiko` (modalità SSH)
  e `Flask` (web app) sono consigliate ma opzionali.
- Gli **strumenti di analisi** sopra, installati sulla macchina da valutare.
  Alcuni richiedono i permessi di **root** (`sudo`).

Installazione delle dipendenze Python:

```bash
pip install -r requirements.txt
```

Installazione degli strumenti di analisi su Ubuntu/Debian:

```bash
sudo apt install lynis rkhunter chkrootkit clamav openscap-scanner debsums ufw
```

## Uso

Dopo `git clone`:

```bash
cd linux-risk-assessment-tool
pip install -r requirements.txt
```

### Prova senza installare nulla (demo)

Usa dei dati di esempio inclusi nella cartella `demo/`: utile per vedere subito
come funziona, anche su una macchina senza gli strumenti installati.

```bash
python3 assess.py --demo
```

### Valutazione della macchina locale

```bash
sudo python3 assess.py --local
```

Serve `sudo` perche' diversi strumenti leggono file di sistema.

### Valutazione di una macchina remota via SSH

Lo strumento si collega alla macchina indicata ed esegue li' i controlli:

```bash
python3 assess.py --ssh utente@192.168.1.50 --ask-password
# oppure con chiave:
python3 assess.py --ssh utente@192.168.1.50 --key ~/.ssh/id_ed25519
```

### Opzioni utili

```bash
--only lynis,ports          # esegui solo alcuni collector
--oval-file file.oval.xml   # abilita OpenSCAP con il file OVAL di Ubuntu
--format markdown           # terminal (default), plain, markdown, json, csv
--output report.md          # salva su file invece che a schermo
```

Esempio completo:

```bash
sudo python3 assess.py --local --format markdown --output report.md
```

### Interfaccia web (extra)

```bash
pip install flask
python3 web/app.py
# apri http://127.0.0.1:5000 nel browser
```

Permette di avviare la valutazione (demo o locale) e di scaricare il report in
Markdown. Serve il servizio Flask in esecuzione (lo avvia il comando sopra).

## Come personalizzare i punteggi

I punteggi di impatto e probabilità sono nel file **`lra/catalog.yaml`**.
Ogni regola collega un tipo di finding (per strumento e codice) a una categoria
di rischio con il suo impatto, la sua probabilità e il rimedio consigliato.
Modificando quel file si adattano i punteggi al proprio contesto, senza toccare
il codice. L'ultima regola (match vuoto) fa da default: nessun finding va perso.

## Come aggiungere un nuovo strumento

1. Creare un file in `lra/collectors/` con una sottoclasse di `Collector`.
2. Definire `name`, `tool`, `command()` e `parse()`.
3. Aggiungerlo a `default_collectors()` in `lra/collectors/__init__.py`.
4. Aggiungere al catalogo le regole per i suoi finding.

## Struttura del progetto

```
assess.py                  # interfaccia a riga di comando
requirements.txt
lra/
  finding.py               # modello dati (Finding, CollectorResult)
  runner.py                # esecuzione locale e via SSH
  risk_model.py            # assegna impatto/probabilita' dal catalogo
  catalog.yaml             # catalogo dei rischi (modificabile)
  assessment.py            # orchestratore + aggregazione
  report.py                # tabella colorata + export md/csv/json
  collectors/              # un modulo per ogni strumento
web/                       # interfaccia web (Flask) - extra
demo/                      # output di esempio per la modalita' --demo
```

## Possibili sviluppi futuri

- Confronto automatico **prima/dopo** (due scansioni) per misurare l'effetto
  dell'hardening.
- Collector aggiuntivi: `nmap` da remoto, controllo `sshd -T`, `auditd`, AIDE.
- Invio del report via email o su una dashboard centralizzata.
- Esecuzione pianificata (cron) con storico dei risultati.
- Esportazione in PDF e in formato SARIF per integrazione con altri tool.

## Riferimenti utili

- Lynis — https://cisofy.com/lynis/
- rkhunter — https://rkhunter.sourceforge.net/
- chkrootkit — https://www.chkrootkit.org/
- ClamAV — https://docs.clamav.net/
- OpenSCAP — https://www.open-scap.org/
- OVAL Ubuntu — https://security-metadata.canonical.com/oval/
- NIST SP 800-30 (metodologia di risk assessment) — https://csrc.nist.gov/pubs/sp/800/30/r1/final

## Nota

Usare lo strumento solo su macchine di cui si ha l'autorizzazione.
