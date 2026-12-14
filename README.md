# Istmo Labs IAM

Laboratorio de onboarding y offboarding con Keycloak, un portal Flask y un script de altas, cambios y bajas. Proyecto de Ciberseguridad II (UTP).

## Si ya tienes el archivo **.ova** del OneDrive compartido, omite este readme y lee este otro:
## [Ir a la segunda guía](./keycloak/README.md)

```
keycloak/       configuración del realm istmo
portal/         portal del empleado (Flask)
provisioning/   script y CSV de RR. HH.
```

En los comandos, cambia `IP_VM` y `usuario` por los tuyos.

## 1. Creación de la VM

En VirtualBox crea una VM con **Ubuntu Server**, 4 GB de RAM, 2 CPU y 25 GB de disco. En **Configuración → Red**, elige **Adaptador puente**. Instala Ubuntu y anota la IP:

```bash
ip -4 a
```

## 2. Instalación de sshd y Docker

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y openssh-server docker.io git
sudo systemctl enable --now ssh docker
sudo usermod -aG docker $USER && newgrp docker
```

## 3. Despliegue de Keycloak

```bash
docker run -d --name keycloak -p 8080:8080 \
  --restart unless-stopped \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD='CAMBIA_ESTA_CLAVE' \
  quay.io/keycloak/keycloak:26.8.0 start-dev
docker logs -f keycloak   # espera "Listening on" y sal con Ctrl+C
```

La consola queda en `http://IP_VM:8080`.

## 4. Conexión por SSH

Desde tu PC:

```bash
ssh usuario@IP_VM
```

Los pasos siguientes se hacen en esta sesión.

## 5. Clonar el repo

```bash
sudo mkdir -p /var/www/istmolabs
sudo chown $USER: /var/www/istmolabs
git clone https://github.com/rgkue/istmo-labs.git /var/www/istmolabs
```

Importa el realm: en la consola, **Create realm → Resource file** y sube `keycloak/istmo-realm.json`. En **Clients**, revisa que las *redirect URIs* de `portal-istmo` coincidan con la dirección del portal (`http://istmolabs.local/*`).

## 6. Python y librerías

```bash
sudo apt install -y python3-venv python3-pip
cd /var/www/istmolabs/portal
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt requests
```

## 7. Despliegue de la app Flask

```bash
cp .env.example .env
nano .env   # URL de Keycloak y secreto de portal-istmo
sudo .venv/bin/flask --app app run --host 0.0.0.0 --port 80
```

El secreto está en **Clients → portal-istmo → Credentials**.

En tu PC, agrega esta línea al archivo hosts (`C:\Windows\System32\drivers\etc\hosts`, como administrador):

```
IP_VM istmolabs.local
```

## 8. ¿Listo?

Abre `http://istmolabs.local`. Para probar altas y bajas, en otra sesión SSH:

```bash
cd /var/www/istmolabs/provisioning
read -rsp "Secreto de script-provisioner: " s; echo
(umask 077; echo "KC_CLIENT_SECRET=$s" > .env); unset s
../portal/.venv/bin/python test.py
```

Ejecuta las opciones en orden: **1** alta, **2** cambio de área y **3** baja.
