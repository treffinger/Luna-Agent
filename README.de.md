<p align="center">
  <img src="docs/screenshots/luna.svg" alt="Luna Logo" width="180">
</p>

# Luna Agent

Luna Agent ist ein autonomer Always-on-Agent, der für dich Aufgaben erledigt.
Neben einem eigenen Browser und Terminal, in dem er arbeiten kann, hat er auch Zugriff auf das Telefonnetz, um Anrufe für dich zu tätigen.

> [!NOTE]
> Dieses Projekt wird von mir als Hobby betrieben und befindet sich noch in einer frühen Entwicklungsphase.
> Es können Fehler auftreten, siehe [Bekannte Einschränkungen](#bekannte-einschränkungen).

# Screenshots

<p align="center">
  <img src="docs/screenshots/chat_desktop.png" alt="Chat mit Luna am Desktop" width="72%" align="middle">
  <img src="docs/screenshots/chat_mobile.png" alt="Chat mit Luna auf dem Smartphone" width="23%" align="middle">
</p>

# Installation

## Speicherort

Skills, Erinnerungen, der Chatverlauf, der Zustand der Agenten und die Zertifikate werden im Datenverzeichnis gespeichert.
Standardmäßig ist das das Verzeichnis `data/` im Projekt-Ordner.
Wenn du einen anderen Ort verwenden möchtest, setze `DATA_DIR` in der Datei `.env` (Vorlage: `.env.example`).
Dateianhänge, die Daten für Push-Benachrichtigungen sowie die Logins und Tool-Freigaben der MCP-Server liegen dagegen in Docker-Volumes.

Die `config.yml` liegt standardmäßig direkt im Projekt-Ordner.
Einen anderen Pfad kannst du in der `.env` mit `CONFIG_FILE_PATH` angeben.

## Docker

Zum Starten benötigst du Docker oder Podman mit Compose.

1. Erstelle die `config.yml`.
   Kopiere dazu `config.example.yml` nach `config.yml` und fülle die Datei aus.
   In der Datei stehen bereits einige Anmerkungen und Beispiele zur Konfiguration.
   Alternativ kannst du sie mit dem [Config-Generator](#config-generator) schrittweise interaktiv erstellen.
2. Lege ein TLS-Zertifikat für die Web-Oberfläche ab, siehe [Zertifikat erstellen](#zertifikat-erstellen).
3. Setze ein Passwort für die Web-Oberfläche, siehe [Passwort setzen](#passwort-setzen).
   Das ist nicht nötig, wenn du den Config-Generator verwendet hast.
4. Baue und starte den Agenten:

   ```bash
   docker compose up -d --build
   ```

5. Öffne `https://localhost:8443` im Browser.

Wenn du Podman verwendest, ersetze in den Befehlen `docker` durch `podman`.

## Config-Generator

Statt die `config.yml` von Hand auszufüllen, kannst du sie dir schrittweise erstellen lassen.
Führe dazu folgenden Befehl aus:

```bash
docker compose run --rm tools
```

Wähle im Menü `Generate config`.
Das Tool fragt der Reihe nach:

1. das Sprachmodell (Modell, Reasoning-Aufwand, API-Key) und auf Wunsch MCP-Server,
2. die Web-Oberfläche (Passwort, Sprache, auf Wunsch Push-Benachrichtigungen),
3. die Zeitzone,
4. auf Wunsch die Telefonie.

Passwörter und Schlüssel werden beim Tippen nicht angezeigt.

Am Ende gibt das Tool die fertige Konfiguration am Bildschirm aus.
Speichere sie als `config.yml` im Projektverzeichnis oder unter dem Pfad, den du in `CONFIG_FILE_PATH` angegeben hast.
Sie enthält Zugangsdaten, daher solltest du danach den Verlauf deines Terminals leeren.

## Zertifikat erstellen

Das TLS-Zertifikat wird nicht automatisch erzeugt.
Lege dein Zertifikat als `tls.crt` und den zugehörigen Schlüssel als `tls.key` unter `data/certificates/` ab.

Falls du kein eigenes Zertifikat hast, kannst du zum Testen ein selbstsigniertes erstellen:

```bash
mkdir -p data/certificates
openssl req -x509 -newkey rsa:4096 -nodes -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost" -keyout data/certificates/tls.key -out data/certificates/tls.crt
```

Bei einem selbstsignierten Zertifikat zeigt der Browser eine Warnung an, und Push-Benachrichtigungen funktionieren damit nicht in allen Browsern.

## Passwort setzen

Die Web-Oberfläche ist durch ein Passwort geschützt.
In der Konfigurationsdatei wird nur dessen Hash gespeichert.
Du erzeugst ihn mit dem Tool-Container, der nur bei Bedarf startet:

```bash
docker compose run --rm tools
```

Wähle im Menü `Generate password hash` und gib dein Passwort zweimal ein.
Trage die ausgegebene Zeile in der `config.yml` unter `app` -> `password-hash` ein.

# Bekannte Einschränkungen

Luna befindet sich in einer frühen Entwicklungsphase, daher können Fehler auftreten.
Wenn Luna nicht mehr reagiert, hilft in der Regel ein Neustart:

```bash
docker compose restart agent-runtime chat-app
```

Der interne Verlauf, die Subagenten und ihre Zeitpläne bleiben dabei erhalten.
Falls der Neustart nicht hilft, kannst du Lunas internen Verlauf zurücksetzen:

1. Stoppe die Agenten mit `docker compose stop agent-runtime`.
2. Lösche den Ordner `data/agents/00000000-0000-0000-0000-000000000000/`.
3. Starte die Agenten wieder mit `docker compose start agent-runtime`.

Luna kennt das bisherige Gespräch danach nicht mehr.
Die Erinnerungen, die Subagenten und der Chatverlauf in der Web-Oberfläche bleiben erhalten.

**Laufende API-Kosten:** Luna wird alle 15 bis 20 Minuten automatisch aktiv und sendet dabei Anfragen an das Sprachmodell, auch wenn du nichts schreibst.
Auch bei jedem Neustart werden Luna und ihre Subagenten kurz aktiv.
Dadurch entstehen laufend Kosten, die mit der Länge des Verlaufs steigen können.
Es wird empfohlen, beim Anbieter des Sprachmodells ein Ausgabenlimit zu setzen.

# FAQ

## Allgemeines

### Was ist Luna?

Luna ist ein autonomer Always-on-KI-Agent.
Im Gegensatz zu gängigen KI-Assistenten und Chatbots kommuniziert man mit Luna über nur einen persistenten Chat.
Luna hat neben einem eigenen Browser und einem Terminal zum Arbeiten auch Zugriff auf ein Telefon, um Anrufe zu tätigen.
Der Agent lässt sich wie andere KI-Agenten mit Skills und mit Tools, die von MCP-Servern bereitgestellt werden, erweitern.

### Können mehrere Personen Luna nutzen?

Nein, eine Installation von Luna ist darauf ausgelegt, von einer Person verwendet zu werden.
Es können jedoch mehrere Instanzen des Agenten auf einem Server betrieben werden.

## Installation und Start

### Was brauche ich?

Du benötigst Docker oder Podman mit Compose, einen API-Key für ein Sprachmodell sowie ein TLS-Zertifikat für den Reverse-Proxy.
Die Telefonie ist optional.
Dafür brauchst du zusätzlich einen OpenAI-API-Key, einen API-Key für das Delegationsmodell sowie die Zugangsdaten eines SIP-Anbieters.

### Wie starte ich das Projekt?

Siehe Abschnitt [Installation](#installation).

### Wie erstelle ich die config.yml?

Siehe Abschnitt [Config-Generator](#config-generator).

### Wie erstelle ich das Zertifikat?

Siehe Abschnitt [Zertifikat erstellen](#zertifikat-erstellen).

### Wie setze ich das Passwort?

Siehe Abschnitt [Passwort setzen](#passwort-setzen).

### Kann ich die Daten an einem anderen Ort speichern?

Ja, siehe Abschnitt [Speicherort](#speicherort).

## Konfiguration

### Welche Sprachmodelle werden unterstützt?

Grundsätzlich werden alle Sprachmodelle unterstützt, die LiteLLM ansprechen kann.
Eine Anforderung ist jedoch, dass das Modell Reasoning und Tools unterstützt.
Außerdem sollte das Kontextfenster deutlich größer als 50.000 Tokens sein, siehe [Was passiert, wenn der Verlauf zu lang wird?](#was-passiert-wenn-der-verlauf-zu-lang-wird)

### Was passiert, wenn der Verlauf zu lang wird?

Wird der interne Verlauf eines Agenten zu lang, fasst das Sprachmodell ihn zusammen, und der Agent arbeitet mit der Zusammenfassung weiter.
Ab welcher Größe das passiert, kannst du in der `config.yml` unter `agent` -> `compression-threshold` festlegen (in Tokens, mindestens 50.000, Standard 150.000).
Der Wert sollte deutlich unter dem Kontextfenster des Sprachmodells liegen.
Der Standard passt zu Modellen mit einem Kontextfenster ab 200.000 Tokens, bei kleineren Fenstern solltest du den Wert senken.

### Welche Sprachen gibt es in der Web-Oberfläche?

Aktuell unterstützt die Web-Oberfläche die Sprachen Deutsch und Englisch.

### Kann ich eigene MCP-Server einbinden?

Ja, du kannst eigene MCP-Server in der Konfigurationsdatei hinterlegen.

### Was sind Skills und wie füge ich sie hinzu?

Ein Skill ist eine Anleitung für bestimmte Aufgaben.
Skills können im Datenverzeichnis unter `data/skills/<name>` hinterlegt werden.
Die Anleitung liegt dort in der Datei `SKILL.md`, die im Frontmatter einen `name` und eine `description` enthalten muss.
Nach dem Hinzufügen eines Skills solltest du Luna neu starten, damit der Skill erkannt wird.

## Nutzung

### Kann ich Dateien schicken und empfangen?

Ja, im Chat können Dateien geteilt werden.
Ebenso kann Luna auch Dateien erstellen und dir senden.
Aktuell werden Dateien bis zu 100 MB unterstützt.

### Merkt sich Luna Dinge?

Ja, Luna speichert wichtige Informationen dauerhaft in einem Gedächtnis-System.
Die Erinnerungen liegen unter `data/memories/`.
Ebenso wird der Chatverlauf unter `data/chat-history/` gespeichert.

### Kann ich Luna auf dem Smartphone nutzen?

Ja, die Web-Oberfläche kann auf dem Smartphone verwendet werden.
Unter iOS kann diese auch zum Home-Bildschirm hinzugefügt werden.

### Wie aktiviere ich Push-Benachrichtigungen?

Setze in der `config.yml` unter `app` -> `push-contact` den Wert auf `mailto:<Deine E-Mail-Adresse>`.
Schalte Push-Benachrichtigungen anschließend in der Web-Oberfläche ein.
Damit Push-Benachrichtigungen unter iOS zugestellt werden, muss die App zum Home-Bildschirm hinzugefügt werden.
Außerdem braucht es für Push-Benachrichtigungen ein Zertifikat, dem der Browser vertraut (selbstsignierte Zertifikate funktionieren nicht in allen Browsern).
Benachrichtigungen werden nur zugestellt, wenn der Chat gerade nicht sichtbar ist.

## Telefonie

### Muss ich die Telefonie konfigurieren, wenn ich sie nicht nutze?

Nein, das Telefon-Feature ist optional.
Wenn du es nicht nutzt, lass den Abschnitt `phone` in der `config.yml` auskommentiert.

### Wie telefoniert Luna ins Telefonnetz?

Trage unter `phone` -> `provider` die Zugangsdaten deines SIP-Anbieters ein (`server`, `username`, `password`).

### Darf Luna jede Nummer anrufen?

Nein, alle Nummern, die erlaubt sein sollen, müssen in der Konfigurationsdatei unter `phone` -> `allowed-numbers` im internationalen Format (`+49...`) hinterlegt werden.
Am Ende ist jedoch ein `*` erlaubt, um ganze Nummernbereiche freizugeben.

## Sicherheit und Datenschutz

### Welche Daten verlassen meinen Rechner?

Nachrichten und Arbeitsinhalte gehen an den Anbieter des Sprachmodells.
Bei Telefonaten werden die Gespräche an OpenAI übertragen, Gesprächsinhalte außerdem an den Anbieter des Delegationsmodells.
Anrufe ins Telefonnetz laufen zusätzlich über deinen SIP-Anbieter.
Zugriffe mit dem Browser gehen ins Internet, und Push-Benachrichtigungen laufen über die Push-Dienste der Browserhersteller.
Wenn du eigene MCP-Server einbindest, erhalten diese die Daten der Tool-Aufrufe.

### Hat das Terminal Internetzugriff?

Nein, Luna hat im Terminal standardmäßig keinen Internetzugriff.

### Kann ich Luna aus dem Internet erreichbar machen?

Technisch ist das möglich.
Das Projekt befindet sich allerdings noch in einer frühen Entwicklungsphase.
Es wird empfohlen, den Agenten vorerst nur intern zu betreiben und ggf. über einen VPN-Zugang erreichbar zu machen.
