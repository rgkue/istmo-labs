INTERNOS = ["dev", "admin-ti", "rrhh", "finanzas", "ventas", "auditor", "cau"]
MODULES = [
    {"slug": "directorio", "titulo": "Directorio", "desc": "Equipos y contactos de Istmo Labs", "roles": INTERNOS},
    {"slug": "rrhh", "titulo": "Recursos humanos", "desc": "Altas, bajas y cambios de personal", "roles": ["rrhh"]},
    {"slug": "finanzas", "titulo": "Finanzas", "desc": "Facturas y pagos del mes", "roles": ["finanzas", "auditor"]},
    {"slug": "ventas", "titulo": "Ventas", "desc": "Oportunidades comerciales abiertas", "roles": ["ventas"]},
    {"slug": "desarrollo", "titulo": "Desarrollo", "desc": "Repositorios y despliegues", "roles": ["dev"]},
    {"slug": "ti", "titulo": "Infraestructura", "desc": "Servidores y estado de servicios", "roles": ["admin-ti"]},
    {"slug": "soporte", "titulo": "Soporte a usuarios", "desc": "Solicitudes de acceso y contraseñas", "roles": ["cau"]},
    {"slug": "auditoria", "titulo": "Auditoría", "desc": "Registro de accesos a este portal", "roles": ["auditor"]},
    {"slug": "externos", "titulo": "Proyectos externos", "desc": "Entregables asignados a contratistas", "roles": ["contratista"]},
]
TABLAS = {
    "directorio": {"cols": ["Nombre", "Área", "Ubicación"], "filas": [
        ["Ana Torres", "Desarrollo", "Ciudad de Panamá"], ["Luis Barría", "Finanzas", "Ciudad de Panamá"],
        ["Marta Quintero", "Recursos humanos", "David"], ["Carlos Samaniego", "Ventas", "Remoto"]]},
    "rrhh": {"cols": ["Persona", "Movimiento", "Fecha", "Estado"], "filas": [
        ["Ana Torres", "Alta", "02 dic", "Completado"], ["Diego Ábrego", "Alta (contratista)", "05 dic", "Completado"],
        ["Pedro Vega", "Baja", "09 dic", "Acceso revocado"], ["Luis Barría", "Cambio de área", "11 dic", "Pendiente"]]},
    "finanzas": {"cols": ["Factura", "Proveedor", "Monto", "Estado"], "filas": [
        ["F-2041", "Nube Andina", "$4,820", "Pagada"], ["F-2042", "Licencias Pacífico", "$1,350", "Por aprobar"],
        ["F-2043", "Oficinas Obarrio", "$3,900", "Pagada"]]},
    "ventas": {"cols": ["Cliente", "Oportunidad", "Valor", "Etapa"], "filas": [
        ["Banco Canal", "Plataforma de pagos", "$85,000", "Propuesta"], ["Logística Colón", "Tablero de flota", "$32,500", "Negociación"],
        ["Clínica Pacífico", "Agenda en línea", "$18,000", "Contacto"]]},
    "desarrollo": {"cols": ["Repositorio", "Rama", "Último despliegue", "Estado"], "filas": [
        ["api-pagos", "main", "hoy 09:14", "Estable"], ["app-movil", "release/2.4", "ayer 17:40", "En pruebas"],
        ["portal-clientes", "main", "hace 3 días", "Estable"]]},
    "ti": {"cols": ["Servicio", "Servidor", "Uso de CPU", "Estado"], "filas": [
        ["Keycloak", "iam-01", "12 %", "Activo"], ["Base de datos", "db-01", "41 %", "Activo"],
        ["VPN", "vpn-01", "7 %", "Activo"]]},
    "soporte": {"cols": ["Ticket", "Solicitante", "Pedido", "Estado"], "filas": [
        ["T-310", "Sofía Pinzón", "Restablecer contraseña", "Abierto"], ["T-311", "Diego Ábrego", "Acceso a Proyectos externos", "En revisión"]]},
    "externos": {"cols": ["Entregable", "Proyecto", "Entrega", "Estado"], "filas": [
        ["Módulo de reportes", "Tablero de flota", "20 dic", "En curso"], ["Pruebas de carga", "Plataforma de pagos", "28 dic", "Pendiente"]]},
}
