"""Módulo de archivos del gestor de PQRS PQRPet.

Aquí está todo lo que lee y escribe los archivos planos de la carpeta data:
- Peticion.txt, Queja.txt, Reclamo.txt y Sugerencia.txt (un archivo por tipo)
- Usuarios.txt (usuarios autorizados para entrar al sistema)

Cada línea de un archivo es un registro y los campos se separan con "|".
La primera línea de cada archivo es el encabezado con el nombre de los campos.
"""

import os


# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------

# Plazo máximo para responder una PQRS (el equipo eligió 20 días calendario)
PLAZO_RESPUESTA_DIAS = 20

# Una PQRS está "próxima a vencer" si le quedan estos días o menos
DIAS_ALERTA = 5

# Formato en el que se guardan las fechas en los archivos
FORMATO_FECHA = '%Y-%m-%d %H:%M:%S'

# Ruta de la carpeta data. Se arma a partir de la ubicación de este archivo
# (src/archivos.py) para que funcione sin importar desde dónde se ejecute.
CARPETA_SRC = os.path.dirname(os.path.abspath(__file__))
CARPETA_DATA = os.path.join(CARPETA_SRC, '..', 'data')
CARPETA_RADICADOS = os.path.join(CARPETA_DATA, 'radicados')
CARPETA_REPORTES = os.path.join(CARPETA_DATA, 'reportes')

ARCHIVO_USUARIOS = os.path.join(CARPETA_DATA, 'Usuarios.txt')

# Un archivo independiente para cada tipo de PQRS
ARCHIVOS_PQRS = {
    'Peticion': os.path.join(CARPETA_DATA, 'Peticion.txt'),
    'Queja': os.path.join(CARPETA_DATA, 'Queja.txt'),
    'Reclamo': os.path.join(CARPETA_DATA, 'Reclamo.txt'),
    'Sugerencia': os.path.join(CARPETA_DATA, 'Sugerencia.txt'),
}

# Prefijo que se muestra en el radicado, por ejemplo PET-000015
PREFIJOS = {'Peticion': 'PET', 'Queja': 'QUE', 'Reclamo': 'REC', 'Sugerencia': 'SUG'}

# Campos de cada registro, en el mismo orden en que se guardan en el archivo
CAMPOS = [
    'id', 'nombre_completo', 'tipo_documento', 'numero_documento',
    'tipo_telefono', 'telefono_contacto', 'correo_electronico', 'direccion',
    'tipo_solicitud', 'fecha_radicacion', 'canal_recepcion', 'asunto_titulo',
    'descripcion_detallada', 'tipo_mascota', 'campus_relacionado',
    'fecha_maxima_respuesta', 'estado_peticion', 'usuario_registro',
    'perfil_solicitante', 'fecha_respuesta',
]

CAMPOS_USUARIO = ['usuario', 'nombre_completo', 'correo_institucional',
                  'contrasena', 'rol', 'estado']


# ---------------------------------------------------------------------------
# Creación de carpetas y archivos
# ---------------------------------------------------------------------------

def asegurar_archivos():
    """Crea las carpetas y los archivos con su encabezado si no existen."""
    for carpeta in [CARPETA_DATA, CARPETA_RADICADOS, CARPETA_REPORTES]:
        if not os.path.exists(carpeta):
            os.makedirs(carpeta)

    for ruta in ARCHIVOS_PQRS.values():
        if not os.path.exists(ruta):
            with open(ruta, 'w', encoding='utf-8') as archivo:
                archivo.write('|'.join(CAMPOS) + '\n')

    if not os.path.exists(ARCHIVO_USUARIOS):
        with open(ARCHIVO_USUARIOS, 'w', encoding='utf-8') as archivo:
            archivo.write('|'.join(CAMPOS_USUARIO) + '\n')
            archivo.write('admin_udea|Administrador Principal MEPEGA|'
                          'admin_udea@udea.edu.co|Adm1n#UdeA2026|'
                          'Administrador|Activo\n')


def leer_lineas(ruta):
    """Lee un archivo y retorna sus líneas sin el encabezado y sin vacías."""
    with open(ruta, 'r', encoding='utf-8') as archivo:
        lineas = archivo.read().splitlines()
    return [linea for linea in lineas[1:] if linea.strip() != '']


# ---------------------------------------------------------------------------
# Usuarios
# ---------------------------------------------------------------------------

def leer_usuarios():
    """Retorna una lista de diccionarios, uno por cada usuario del sistema."""
    asegurar_archivos()
    usuarios = []
    for linea in leer_lineas(ARCHIVO_USUARIOS):
        partes = linea.split('|')
        if len(partes) == len(CAMPOS_USUARIO):
            usuario = {CAMPOS_USUARIO[i]: partes[i] for i in range(len(partes))}
            usuarios.append(usuario)
    return usuarios


# ---------------------------------------------------------------------------
# PQRS
# ---------------------------------------------------------------------------

def linea_a_registro(linea):
    """Convierte una línea del archivo en un diccionario con los campos."""
    partes = linea.split('|')
    return {CAMPOS[i]: partes[i] for i in range(len(CAMPOS))}


def registro_a_linea(registro):
    """Convierte un diccionario en una línea de texto separada por |."""
    valores = [str(registro[campo]) for campo in CAMPOS]
    return '|'.join(valores)


def leer_pqrs(tipo):
    """Retorna la lista de PQRS (diccionarios) guardadas en el archivo del tipo."""
    asegurar_archivos()
    lineas = leer_lineas(ARCHIVOS_PQRS[tipo])
    # Solo se toman las líneas que tienen todos los campos completos
    return [linea_a_registro(linea) for linea in lineas
            if len(linea.split('|')) == len(CAMPOS)]


def leer_todas_pqrs():
    """Retorna en una sola lista las PQRS de los cuatro archivos."""
    todas = []
    for tipo in ARCHIVOS_PQRS:
        todas = todas + leer_pqrs(tipo)
    return todas


def siguiente_id(tipo):
    """Calcula el siguiente ID consecutivo del archivo (cada archivo tiene el suyo)."""
    ids = [int(registro['id']) for registro in leer_pqrs(tipo)]
    if len(ids) == 0:
        return 1
    return max(ids) + 1


def buscar_pqrs(tipo, id_buscado):
    """Busca una PQRS por tipo e ID. Retorna el diccionario o None si no existe."""
    for registro in leer_pqrs(tipo):
        if registro['id'] == str(id_buscado):
            return registro
    return None


def guardar_pqrs(registro):
    """Agrega una nueva PQRS al final del archivo de su tipo."""
    asegurar_archivos()
    ruta = ARCHIVOS_PQRS[registro['tipo_solicitud']]
    with open(ruta, 'a', encoding='utf-8') as archivo:
        archivo.write(registro_a_linea(registro) + '\n')


def actualizar_pqrs(registro_actualizado):
    """Reemplaza en el archivo la PQRS que tiene el mismo ID.

    Como en un archivo de texto no se puede cambiar una sola línea,
    se leen todos los registros, se cambia el que corresponde y se
    vuelve a escribir el archivo completo.
    """
    tipo = registro_actualizado['tipo_solicitud']
    registros = leer_pqrs(tipo)

    with open(ARCHIVOS_PQRS[tipo], 'w', encoding='utf-8') as archivo:
        archivo.write('|'.join(CAMPOS) + '\n')
        for registro in registros:
            if registro['id'] == registro_actualizado['id']:
                registro = registro_actualizado
            archivo.write(registro_a_linea(registro) + '\n')


# ---------------------------------------------------------------------------
# Exportar resultados a archivos de texto
# ---------------------------------------------------------------------------

def guardar_texto(ruta, lineas):
    """Guarda una lista de líneas de texto en un archivo .txt."""
    asegurar_archivos()
    with open(ruta, 'w', encoding='utf-8') as archivo:
        for linea in lineas:
            archivo.write(linea + '\n')


def exportar_consolidado():
    """Une las cuatro PQRS en un solo archivo (para cargarlo en Power BI).

    Retorna la ruta del archivo creado y la cantidad de registros.
    """
    todas = leer_todas_pqrs()
    ruta = os.path.join(CARPETA_REPORTES, 'consolidado_pqrs.txt')
    lineas = ['|'.join(CAMPOS)] + [registro_a_linea(r) for r in todas]
    guardar_texto(ruta, lineas)
    return ruta, len(todas)
