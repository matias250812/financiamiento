# Instalación del Radar Inteligente de Financiamiento

Guía para instalar el sistema en una VM Ubuntu del CCT CONICET Mendoza, que ya
tiene nginx, python3, pip, venv y sqlite3.

## Esquema

```
Usuarios ──HTTPS──> Proxy institucional ──HTTP:80──> nginx (sólo 172.16.0.0/16)
                                                      │
                                                      └──> Gunicorn 127.0.0.1:8000 (usuario "radar")
                                                              │
                                                              ├── /opt/radar/app/convocatorias.db (SQLite)
                                                              └── Ollama 127.0.0.1:11434 (qwen2.5:1.5b)

Timers systemd:  02:30 respaldo de la base -> /var/backups/radar (30 días)
                 03:00 captura de convocatorias
```

| Qué | Dónde |
|---|---|
| Código (git) | `/opt/radar/app` |
| Entorno virtual | `/opt/radar/venv` |
| Base de datos | `/opt/radar/app/convocatorias.db` (no se versiona) |
| Respaldos | `/var/backups/radar` |
| Logs | `journalctl -u radar`, `-u radar-captura`, `-u radar-backup`; `/var/log/nginx/radar.*.log` |

El repositorio es https://github.com/matias250812/financiamiento (público).

---

## Paso 0. Seguridad inicial (hacerlo primero)

> Mantené **abierta** una sesión SSH durante todo este paso. Si algo sale mal,
> desde esa sesión podés corregirlo.

### 0.1 Cambiar la contraseña, actualizar y poner la hora local

```bash
passwd
sudo apt update && sudo apt upgrade -y
sudo apt install -y zstd                               # lo usa el instalador de Ollama
sudo timedatectl set-timezone America/Argentina/Mendoza   # los timers usan la hora local
```

Si existe `/var/run/reboot-required`, reiniciá al terminar la instalación
(`sudo reboot`) y comprobá que todos los servicios arranquen solos.

### 0.2 Ingreso por SSH sólo con clave

**En tu PC** (no en la VM), si todavía no tenés una clave:

```bash
ssh-keygen -t ed25519 -C "radar-admin"
ssh-copy-id cchavarria@172.16.15.39
ssh cchavarria@172.16.15.39      # tiene que entrar SIN pedir contraseña
```

**En la VM**, sólo cuando ya hayas comprobado que entrás con la clave:

```bash
cd ~ && git clone https://github.com/matias250812/financiamiento.git radar-tmp      # sólo para tener los archivos de deploy/
# Red de seguridad: si en 3 minutos no se cancela, se deshace el cambio.
sudo systemd-run --unit=revertir-ssh --on-active=180 \
  sh -c "rm -f /etc/ssh/sshd_config.d/00-radar-ssh.conf && systemctl restart ssh"
sudo cp ~/radar-tmp/deploy/00-radar-ssh.conf /etc/ssh/sshd_config.d/
sudo sshd -t                                  # no debe mostrar errores
sudo systemctl restart ssh
sudo sshd -T | grep -Ei 'passwordauthentication|permitrootlogin|kbdinteractive'
```

Debe mostrar `passwordauthentication no`, `permitrootlogin no` y
`kbdinteractiveauthentication no`. Desde **otra** terminal, probá
`ssh cchavarria@172.16.15.39`. Si entra con la clave, cancelá la reversión:

```bash
sudo systemctl stop revertir-ssh.timer
```

> En la red del CCT las conexiones llegan a la VM desde el gateway
> `172.16.15.5`, que está dentro de 172.16.0.0/16.

### 0.3 Firewall (ufw)

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 172.16.0.0/16 to any port 22 proto tcp   # SSH: primero, para no quedar afuera
sudo ufw allow from 172.16.0.0/16 to any port 80 proto tcp   # web (proxy institucional)
sudo ufw enable
sudo ufw status verbose
```

Los puertos 8000 (Gunicorn) y 11434 (Ollama) **no** se abren: sólo escuchan
en localhost.

---

## Paso 1. Usuario y carpetas

```bash
sudo useradd --system --home-dir /opt/radar --create-home --shell /usr/sbin/nologin radar
sudo chmod 750 /opt/radar
sudo install -d -o radar -g radar -m 750 /var/backups/radar
sudo apt install -y git      # si no estuviera instalado
```

## Paso 2. Descargar el código

**Si el repositorio es público:**

```bash
sudo -u radar git clone https://github.com/matias250812/financiamiento.git /opt/radar/app
```

**Si el repositorio es privado**, usá una *deploy key* de sólo lectura:

```bash
sudo -u radar mkdir -m 700 /opt/radar/.ssh
sudo -u radar ssh-keygen -t ed25519 -N "" -f /opt/radar/.ssh/id_ed25519 -C "radar@vm"
sudo cat /opt/radar/.ssh/id_ed25519.pub
```

Copiá esa línea en GitHub: repositorio → *Settings* → *Deploy keys* → *Add
deploy key*, **sin** tildar "Allow write access". Después:

```bash
sudo -u radar git clone git@github.com:matias250812/financiamiento.git /opt/radar/app
# La primera vez pregunta por la huella de github.com: responder "yes".
```

## Paso 3. Entorno virtual y dependencias

```bash
sudo -u radar python3 -m venv /opt/radar/venv
sudo -u radar /opt/radar/venv/bin/pip install --upgrade pip
sudo -u radar /opt/radar/venv/bin/pip install -r /opt/radar/app/requirements.txt
```

## Paso 4. Base de datos

La base **no** está en el repositorio. Elegí una opción.

**Opción A: traer la base actual** (con las convocatorias ya capturadas). Desde
la PC donde está:

```bash
scp convocatorias.db cchavarria@172.16.15.39:/tmp/
```

En la VM:

```bash
sudo install -o radar -g radar -m 640 /tmp/convocatorias.db /opt/radar/app/convocatorias.db
rm /tmp/convocatorias.db
```

**Opción B: empezar con una base vacía.**

```bash
cd /opt/radar/app
sudo -u radar /opt/radar/venv/bin/python -c "from database import init_db; init_db()"
sudo -u radar /opt/radar/venv/bin/python agregar_fechas.py   # agrega fecha_inicio / fecha_cierre
```

> `agregar_fechas.py` es obligatorio con una base nueva: `init_db()` no crea
> esas columnas y sin ellas la página `/convocatorias` falla.

## Paso 5. Ollama con qwen2.5:1.5b (sólo en localhost)

```bash
curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh
less /tmp/ollama-install.sh        # revisar antes de ejecutar
sh /tmp/ollama-install.sh          # crea el usuario y el servicio "ollama"

sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo cp /opt/radar/app/deploy/ollama-override.conf /etc/systemd/system/ollama.service.d/override.conf
sudo systemctl daemon-reload
sudo systemctl enable --now ollama
sudo systemctl restart ollama

ollama pull qwen2.5:1.5b
ollama list                                   # debe aparecer qwen2.5:1.5b
ss -ltnp | grep 11434                         # debe decir 127.0.0.1:11434, NO 0.0.0.0
curl -s http://127.0.0.1:11434/api/generate \
  -d '{"model":"qwen2.5:1.5b","prompt":"Hola","stream":false}' | head -c 300; echo
```

## Paso 6. Servicio web (Gunicorn)

```bash
sudo cp /opt/radar/app/deploy/radar.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now radar
sudo systemctl status radar --no-pager
ss -ltnp | grep 8000                          # debe decir 127.0.0.1:8000
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/organismos   # 200
```

## Paso 7. nginx

```bash
sudo cp /opt/radar/app/deploy/nginx-radar.conf /etc/nginx/sites-available/radar
sudo ln -sf /etc/nginx/sites-available/radar /etc/nginx/sites-enabled/radar
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1/organismos         # 200
```

Desde una PC de la red interna, abrí `http://172.16.15.39/organismos`.

> nginx filtra por la IP que se conecta directamente. Detrás del proxy
> institucional, esa IP es la del proxy (que debe estar en 172.16.0.0/16).

## Paso 8. Captura diaria (timer)

```bash
sudo cp /opt/radar/app/deploy/radar-captura.service /opt/radar/app/deploy/radar-captura.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now radar-captura.timer

# Probar una ejecución manual (puede tardar horas: procesa todos los enlaces).
# --no-block devuelve el control de inmediato.
sudo systemctl start --no-block radar-captura.service
journalctl -u radar-captura -f
```

## Paso 9. Respaldo diario

```bash
sudo install -m 755 /opt/radar/app/deploy/radar-backup.sh /usr/local/bin/radar-backup.sh
sudo cp /opt/radar/app/deploy/radar-backup.service /opt/radar/app/deploy/radar-backup.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now radar-backup.timer

sudo systemctl start radar-backup.service        # probarlo ya
ls -l /var/backups/radar
systemctl list-timers 'radar-*'                  # próximas ejecuciones
```

**Restaurar un respaldo:**

```bash
sudo systemctl stop radar
sudo -u radar cp /var/backups/radar/convocatorias-AAAA-MM-DD.db /opt/radar/app/convocatorias.db
sudo systemctl start radar
```

---

## Actualizar el código

```bash
sudo -u radar git -C /opt/radar/app pull
sudo -u radar /opt/radar/venv/bin/pip install -r /opt/radar/app/requirements.txt
sudo systemctl restart radar
```

Si cambió algún archivo de `deploy/`, copialo de nuevo a su destino y ejecutá
`sudo systemctl daemon-reload` (o `sudo systemctl reload nginx`).

## Diagnóstico rápido

```bash
systemctl status radar ollama nginx --no-pager
journalctl -u radar -n 100 --no-pager
journalctl -u radar-captura -n 100 --no-pager
tail -n 50 /var/log/nginx/radar.error.log
sudo ufw status
```

## Observaciones sobre la aplicación

- **La página de inicio (`/`) sólo lee de la base.** El análisis con IA de las
  noticias RSS lo hace `capturar_rss.py`, primer paso de `radar-captura`, y
  saltea lo que ya está analizado. Para correrlo a mano:
  `cd /opt/radar/app && sudo -u radar /opt/radar/venv/bin/python capturar_rss.py`
- **La aplicación no tiene inicio de sesión.** El acceso se limita a la red
  172.16.0.0/16 (nginx y ufw).
- **La base y las exportaciones (`convocatorias.xlsx` y `.pdf`) se guardan en
  `/opt/radar/app`.** El código usa rutas relativas, y git las ignora.
