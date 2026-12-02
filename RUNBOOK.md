# HA Agents Dashboard & Agent Trail — Operatie- en Runbook

Dit runbook beschrijft de installatie, configuratie, verificatie, troubleshooting en rollback procedures voor de **HA Agents Dashboard** add-on repository en het **Agent Trail** add-on component (`2ae8a5e0_agent_trail`) binnen Home Assistant OS (HAOS).

---

## 1. Overzicht & Architectuur

De **Agent Trail** add-on levert een grafisch dashboard voor het observeren van AI-coderingsagenten (zoals Hermes Agent, OpenCode, OpenClaw en Codex) binnen Home Assistant. Het toont actieve sessies, tokenverbruik/kosten, toolaanroepen en sessiereplays.

- **Runtime:** Node.js/Bun in een dedicated add-on container op basis van Alpine/Debian basisondersteuning.
- **Poort:** Standaard op `3030`.
- **Data-isolatie:** In HAOS draaien add-ons in geïsoleerde containers. Om agentgegevens (zoals sessielogs en databases) te tonen, worden pad-overrides of gedeelde `/share/` mappen gebruikt.

---

## 2. Installatie

### Methode A: Via de Home Assistant UI (Aanbevolen voor mensen)
1. Open Home Assistant en ga naar **Settings** (Instellingen) → **Add-ons** → **Add-on Store**.
2. Klik rechtsboven op de drie puntjes (**⋮**) → **Repositories**.
3. Voeg de repository URL toe:
   ```
   https://github.com/Deepdelver/ha-agents-dashboard
   ```
4. Ververs de pagina, zoek naar **Agent Trail** en klik op **Install** (Installeren).

### Methode B: Via HA WebSocket API (Aanbevolen voor agents & automatisering)
Wanneer add-ons worden geïnstalleerd via de Supervisor REST API (`http://supervisor/addons/install`) met een standaard add-on `SUPERVISOR_TOKEN`, faalt dit met een **403 Forbidden** (wegens beperkte `default` rollen). 

Gebruik in plaats daarvan de **HA WebSocket API** (`wss://homeassistant:8123/api/websocket`) met een administrator Long-Lived Access Token:
```json
{
  "id": 1,
  "type": "supervisor/api",
  "endpoint": "/addons/install",
  "method": "post",
  "data": {
    "addon": "2ae8a5e0_agent_trail"
  }
}
```

---

## 3. Configuratie & Data Koppelingen

Configureer de add-on via de HA Add-on configuratie-tab:

```yaml
port: 3030
log_level: info
claude_projects_dir: ""
opencode_db_path: ""
codex_sessions_dir: ""
openclaw_dir: ""
```

### Shared Volume Mapping (`/share/`)
Omdat add-ons elkaars private mappen niet direct kunnen lezen, is de aanbevolen praktijk:
1. Synchroniseer of kopieer agentlogs/databases naar `/share/` (bijv. `/share/opencode/opencode.db` of `/share/claude/projects/`).
2. De startscripts controleren automatisch `/share/` paden als fallback:
   - `/share/claude/projects`
   - `/share/openclaw`
   - `/share/codex/sessions`
   - `/share/opencode/opencode.db`

---

## 4. Gezondheidscontrole & Logs Verificatie

### 1. Controleren of de add-on draait
Via de HA CLI of Supervisor terminal:
```bash
ha addons info 2ae8a5e0_agent_trail
```
Verifieer dat `state: started` is en de poort correct is doorgelinkt.

### 2. Logs inzien
```bash
ha addons logs 2ae8a5e0_agent_trail
```
Verifieer dat de webserver op de geconfigureerde poort (bijv. `3030`) start zonder fatale fouten.

### 3. UI / Health Endpoint verificatie
Open de webinterface via de HA sidebar Ingress knop of rechtstreeks op `http://<homeassistant-ip>:3030`. Controleer of de startpagina laadt en actieve agentdata toont.

---

## 5. Troubleshooting

| Probleem | Oorzaak | Oplossing |
|---|---|---|
| **403 Forbidden bij add-on installatie via CLI** | Standaard add-on `SUPERVISOR_TOKEN` heeft geen store-bevoegdheden | Gebruik de HA WebSocket API met een admin-token (zie Installatie Methode B). |
| **Dashboard toont geen agent data / lege lijsten** | Container isolatie verhindert directe toegang tot andere add-on mappen | Zet de juiste pad-overrides in add-on opties of kopieer bestanden naar `/share/`. |
| **Add-on crash-loop bij start** | Ongeldige configuratie optie of bezette poort | Controleer de logs (`ha addons logs`) en pas `port` of opties aan. |

---

## 6. Rollback & Herstel

Als een update of configuratiewijziging van de add-on problemen veroorzaakt:

1. **Via HA UI:**
   - Ga naar **Settings** → **Add-ons** → **Agent Trail**.
   - Ga naar het **Information** tabblad en kies **Restore** (of installeer een eerdere versie via de backup).
2. **Via Git / Repository Versie:**
   - Als de repository is bijgewerkt via Git, check de vorige stabiele commit uit:
     ```bash
     git log --oneline
     git checkout <previous-commit-hash>
     ```
   - Synchroniseer de wijzigingen met Home Assistant (herlaad repository in Add-on Store).
