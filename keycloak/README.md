# Istmo Labs IAM

Laboratorio de onboarding y offboarding con Keycloak, un portal Flask y un script de altas, cambios y bajas. Proyecto de Ciberseguridad II (UTP).

La VM ya viene instalada y configurada en un archivo `.ova`, que se comparte por privado junto con las credenciales.

> Solo para laboratorio: usa HTTP y Keycloak en modo desarrollo.

## 1. Importar la VM

En VirtualBox: **Archivo → Importar servicio virtualizado** y elige el `.ova`. Antes de encenderla, en **Configuración → Red**, deja **Adaptador puente** y selecciona tu tarjeta de red (Wi-Fi o Ethernet).

## 2. Obtener la IP

Enciende la VM, inicia sesión y ejecuta:

```bash
ip -4 a
```

Anota la IP de la red local. En los pasos siguientes reemplaza `IP_VM` por ella.

## 3. Conectarse por SSH

Desde tu PC:

```bash
ssh isaac@IP_VM
```

## 4. Ajustar la IP

Cada red entrega una IP distinta. Actualiza la dirección de Keycloak en el portal:

```bash
nano /var/www/istmolabs/portal/.env
```

En tu PC, agrega esta línea al archivo hosts (`C:\Windows\System32\drivers\etc\hosts`, como administrador):

```
IP_VM istmolabs.local
```

## 5. Levantar los servicios

```bash
docker ps                # debe aparecer keycloak
docker start keycloak    # solo si no aparece
curl -I http://localhost # ¿responde el portal?
```

Si el portal no responde:

```bash
cd /var/www/istmolabs/portal
sudo .venv/bin/flask --app app run --host 0.0.0.0 --port 80
```

## 6. Probar

- Portal: `http://istmolabs.local`
- Consola de Keycloak: `http://IP_VM:8080`

Para las pruebas de alta, cambio y baja:

```bash
cd /var/www/istmolabs/provisioning
../portal/.venv/bin/python test.py
```

Si un usuario pide un código OTP que no tienes, entra a la consola, abre **Users → usuario → Credentials**, borra la credencial OTP y vuelve a registrarla en tu celular.
