# printobserver_camera_service
This repository contains the code for the camera service of the project printobserver

## Automatischer Start mit systemd

Deaktiviere zuerst den automatischen Neustart des alten Docker-Containers,
damit nicht Docker und systemd gleichzeitig auf die Kamera zugreifen:

```bash
docker update --restart=no printobserver_camera_service
```

Beende einen manuell laufenden `python -m app.main`-Prozess mit `Ctrl+C`.
Installiere und starte anschließend den systemd-Dienst:

```bash
cd /home/printobserver/printobserver_camera_service
sudo install -m 644 systemd/printobserver-camera.service /etc/systemd/system/printobserver-camera.service
sudo systemctl daemon-reload
sudo systemctl enable --now printobserver-camera.service
```

Der Dienst startet damit sofort und bei jedem zukünftigen Systemstart. Status
und Logs kannst du so prüfen:

```bash
sudo systemctl status printobserver-camera.service
sudo journalctl -u printobserver-camera.service -f
```

Falls der Docker-Container gerade läuft, stoppe ihn vor dem Start des
systemd-Dienstes mit `docker stop printobserver_camera_service`. Beide Dienste
benötigen exklusiven Zugriff auf die Kamera.

## KY-001 Temperatursensor

Der KY-001 verwendet einen DS18B20-Sensor. Aktiviere auf dem Raspberry Pi den
1-Wire-Bus (zum Beispiel über `sudo raspi-config` unter **Interface Options >
1-Wire**) und starte den Pi neu. Alternativ kann in
`/boot/firmware/config.txt` die Zeile `dtoverlay=w1-gpio,gpiopin=4` eingetragen
werden. Der Service liest den Sensor anschließend unter
`/sys/bus/w1/devices/28-*/w1_slave` und aktualisiert
`data/temperature/status.json` im Fünf-Sekunden-Takt. Bei nicht erkanntem
Sensor enthält die Datei `status: "error"` und eine Fehlerbeschreibung.

Verdrahtung des KY-001:

| KY-001 | Raspberry Pi |
| --- | --- |
| `S` / `DATA` | GPIO 4, physischer Pin 7 |
| `+` / `VCC` | 3.3 V, physischer Pin 1 |
| `-` / `GND` | GND, physischer Pin 6 |

Verwende 3.3 V, nicht 5 V. Viele KY-001-Module haben bereits einen Pull-up-
Widerstand auf dem Modul. Falls nicht, verbinde DATA zusätzlich über einen
4.7-kΩ-Widerstand mit 3.3 V.

Die Sensorstatusdatei wird unter `data/temperature/status.json` angelegt. Beim
Docker-Start bindet `deploy.sh` den 1-Wire-Gerätepfad des Hosts lesend in den
Container ein; der Bus muss daher zuvor auf dem Raspberry Pi aktiviert sein.
