# Ein eigener Samba nur für Sonos S1

Wie spielt ein altes Sonos-System Musik von einem NAS, ohne dass das ganze NAS das veraltete SMB1 spricht?

## So geht es

Als root auf dem NAS, Reihenfolge einhalten. Alle Adressen und Namen in den Dateien sind Platzhalter (Tabelle unten), bitte zuerst anpassen.

1. Bestehende Samba-Konfiguration sichern.
2. Normalen Samba an die Hauptadresse binden (`haupt-samba-zusatz.conf`) und neu starten. Danach prüfen, dass die übrigen Geräte weiter zugreifen.
3. Zweite Adresse setzen, Netplan-Datei ablegen (Rechte 600):

       netplan generate && ip addr add 192.0.2.39/24 dev eth0

4. `smb.conf` und Unit ablegen, Dienst starten:

       systemctl daemon-reload && systemctl enable --now smbd-sonos

5. In der S1-App den Pfad `\\192.0.2.39\Musik` eintragen, Benutzername und Passwort leer lassen.

Rückbau: `systemctl disable --now smbd-sonos`, Netplan-Datei löschen, `ip addr del 192.0.2.39/24 dev eth0`, Zusatzoption im normalen Samba entfernen.

## Was dabei herauskommt

    # zweite Adresse: nur Musik und Hoerspiele erscheinen
    smbclient -N -L //192.0.2.39 --option='client min protocol=NT1' -m NT1

    # Hauptadresse: derselbe Versuch muss scheitern
    smbclient -N -L //192.0.2.10 --option='client min protocol=NT1' -m NT1

Danach muss ein Lautsprecher wirklich spielen. Ein erfolgreicher `smbclient` beweist das nicht, denn Sonos stellt andere Anfragen.

## Wie es funktioniert

1. Das NAS bekommt eine zweite Adresse. Dort läuft ein zweiter, eigener Samba.
2. Nur dieser spricht SMB1. Er gibt zwei Ordner frei, nur zum Lesen, als Gast und ohne Passwort.
3. Der normale Samba bleibt auf der Hauptadresse und bei SMB2/SMB3.
4. `smb1 unix extensions = no` schaltet einen Zusatz zu SMB1 aus. Mit ihm meldete Sonos S1 «Zugriff verweigert», obwohl ein Computer denselben Ordner öffnen konnte.

Fehlersuche: `log level = 3` in der `smb.conf` setzen, neu laden mit `smbcontrol --configfile=/etc/samba/sonos/smb.conf smbd reload-config`, abspielen, `/var/log/samba/log.sonos` lesen, danach zurück auf 1. Typisch für das Problem mit dem Zusatz: `qpathinfo` mit Level 512 und `NT_STATUS_INVALID_LEVEL`.

## Dateien

| Datei | Zweck | Ablage auf dem NAS |
|---|---|---|
| `smb.conf` | eigener Samba mit SMB1 | `/etc/samba/sonos/smb.conf` |
| `smbd-sonos.service` | startet ihn als eigenen Dienst | `/etc/systemd/system/smbd-sonos.service` |
| `90-sonos-smb1.yaml` | zweite Adresse | `/etc/netplan/90-sonos-smb1.yaml` |
| `haupt-samba-zusatz.conf` | bindet den normalen Samba an die Hauptadresse | Zusatzoption im normalen Samba |

| Platzhalter | Bedeutung |
|---|---|
| `192.0.2.10` | Hauptadresse des NAS |
| `192.0.2.39` | zweite Adresse, nur für Sonos; muss frei sein und ausserhalb des DHCP-Bereichs liegen |
| `192.0.2.0/24` | das eigene Heimnetz |
| `eth0` | Name der Netzwerkkarte (`ip -br addr` zeigt ihn) |
| `/srv/daten` | Einhängepunkt der Daten |

## Voraussetzungen

Linux-NAS mit systemd, Netplan und Samba ab 4.17 (davor heisst die Option `unix extensions`), zum Beispiel OpenMediaVault. `smb.conf` geprüft mit `testparm` aus Samba 4.23.6.

## Grenzen

- Abgeleitet von einer laufenden Konfiguration. Diese Fassung mit Platzhaltern lief selbst nie als Dienst.
- SMB1 und NTLMv1 sind veraltet und unverschlüsselt. Nie aus dem Internet erreichbar machen, keine Portweiterleitung.
- Jedes Gerät im erlaubten Netz kann diese Ordner lesen, nicht nur Sonos.
- Der Dienst läuft auf demselben NAS wie die übrigen Daten. Vor einer Lücke in Samba selbst schützt «nur lesen» nicht. Updates einspielen.
