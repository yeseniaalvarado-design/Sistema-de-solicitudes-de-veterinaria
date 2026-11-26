"""Módulo de validaciones del gestor de PQRS PQRPet.

Aquí están todas las funciones que revisan si un dato ingresado por el
administrador es correcto. Cada función de validación recibe el dato como
texto y retorna True si es válido o False si no lo es.

Al final del archivo hay dos funciones de apoyo (pedir_dato y elegir_opcion)
que vuelven a pedir el dato hasta que el usuario lo escriba bien.
"""

import datetime


# ---------------------------------------------------------------------------
# Listas con los valores permitidos (según el enunciado del proyecto)
# ---------------------------------------------------------------------------

TIPOS_DOCUMENTO = ['CC', 'TI', 'CE', 'PP', 'NIT']

TIPOS_TELEFONO = ['Celular', 'Fijo', 'Corporativo', 'Otro']

# Se escribe "Peticion" sin tilde para que coincida con el archivo Peticion.txt
TIPOS_SOLICITUD = ['Peticion', 'Queja', 'Reclamo', 'Sugerencia']

CANALES_RECEPCION = ['Presencial', 'Correo electrónico', 'Página web',
                     'Teléfono', 'Redes sociales', 'Otro']

TIPOS_MASCOTA = ['Perro', 'Gato', 'Otro']

CAMPUS_UDEA = [
    'Campus Medellín - Ciudad Universitaria',
    'Campus Medellín - Ciudadela Robledo',
    'Campus en el Área de la salud',
    'Campus Medellín - Sede de Posgrado',
    'Campus Medellín - Edificio San Ignacio',
    'Campus Medellín - Antigua Escuela de Derecho',
    'Campus Medellín - Edificio Antioquia',
    'Campus Medellín - Casas Patrimoniales',
    'Campus Medellín - Edificio de Extensión',
]

ESTADOS = ['Registrada', 'En proceso', 'Solucionada']

# Perfil de quien hace la solicitud (necesario para la estadística 6)
PERFILES_SOLICITANTE = ['Estudiante', 'Docente', 'Administrativo', 'Ciudadano']


# ---------------------------------------------------------------------------
# Validaciones de los datos del solicitante
# ---------------------------------------------------------------------------

def validar_nombre(nombre):
    """Valida el nombre: 3 a 100 caracteres, solo letras, espacios, ' y -."""
    nombre = nombre.strip()
    if len(nombre) < 3 or len(nombre) > 100:
        return False

    # Lista con los caracteres que NO son permitidos.
    # isalpha() acepta letras con tilde y la ñ, pero no números.
    invalidos = [c for c in nombre if not (c.isalpha() or c in " '-")]
    return len(invalidos) == 0


def validar_tipo_documento(tipo):
    """Valida que el tipo de documento sea CC, TI, CE, PP o NIT."""
    return tipo in TIPOS_DOCUMENTO


def validar_numero_documento(numero):
    """Valida el número de documento: solo dígitos, entre 3 y 15."""
    return numero.isdigit() and 3 <= len(numero) <= 15


def validar_tipo_telefono(tipo):
    """Valida que el tipo de teléfono esté en la lista permitida."""
    return tipo in TIPOS_TELEFONO


def validar_telefono(telefono):
    """Valida el teléfono: exactamente 10 dígitos."""
    return telefono.isdigit() and len(telefono) == 10


def validar_correo(correo):
    """Valida el correo: estructura usuario@dominio.com, máximo 254 caracteres."""
    if len(correo) == 0 or len(correo) > 254:
        return False
    if ' ' in correo or '|' in correo:
        return False

    # Debe tener un único símbolo @
    if correo.count('@') != 1:
        return False

    usuario, dominio = correo.split('@')
    if len(usuario) == 0:
        return False

    # El dominio debe tener al menos un punto y no empezar ni terminar en punto
    # Ejemplo válido: correo.com    Ejemplos inválidos: correo   .com   correo.
    if '.' not in dominio:
        return False
    if dominio.startswith('.') or dominio.endswith('.'):
        return False

    # La parte final (com, co, edu...) debe tener al menos 2 letras
    extension = dominio.split('.')[-1]
    return extension.isalpha() and len(extension) >= 2


def validar_perfil(perfil):
    """Valida que el perfil sea Estudiante, Docente, Administrativo o Ciudadano."""
    return perfil in PERFILES_SOLICITANTE


def validar_direccion(direccion):
    """Valida la dirección: 5 a 200 caracteres, letras, números y # - . /"""
    if len(direccion) < 5 or len(direccion) > 200:
        return False

    invalidos = [c for c in direccion if not (c.isalnum() or c in ' #-./')]
    return len(invalidos) == 0


# ---------------------------------------------------------------------------
# Validaciones de la información de la PQRS
# ---------------------------------------------------------------------------

def validar_tipo_solicitud(tipo):
    """Valida que el tipo sea Peticion, Queja, Reclamo o Sugerencia."""
    return tipo in TIPOS_SOLICITUD


def validar_canal_recepcion(canal):
    """Valida que el canal de recepción esté en la lista permitida."""
    return canal in CANALES_RECEPCION


def validar_asunto(asunto):
    """Valida el asunto: 5 a 150 caracteres, letras, números y puntuación."""
    asunto = asunto.strip()
    if len(asunto) < 5 or len(asunto) > 150:
        return False

    permitidos = " .,;:¿?¡!()-'\""
    invalidos = [c for c in asunto if not (c.isalnum() or c in permitidos)]
    return len(invalidos) == 0


def validar_descripcion(descripcion):
    """Valida la descripción: 20 a 2000 caracteres y no solo espacios."""
    descripcion = descripcion.strip()
    if '|' in descripcion:
        # El | se usa para separar los campos en los archivos .txt
        return False
    return 20 <= len(descripcion) <= 2000


def validar_tipo_mascota(mascota):
    """Valida que la mascota sea Perro, Gato u Otro."""
    return mascota in TIPOS_MASCOTA


def validar_campus(campus):
    """Valida que el campus esté en la lista de campus de la UdeA."""
    return campus in CAMPUS_UDEA


# ---------------------------------------------------------------------------
# Validación de fechas
# ---------------------------------------------------------------------------

def es_bisiesto(anio):
    """Retorna True si el año es bisiesto."""
    return (anio % 4 == 0 and anio % 100 != 0) or anio % 400 == 0


def validar_fecha(texto):
    """Valida que el texto sea una fecha real con formato AAAA-MM-DD."""
    # Revisar la forma: 10 caracteres y guiones en las posiciones 4 y 7
    if len(texto) != 10 or texto[4] != '-' or texto[7] != '-':
        return False

    partes = texto.split('-')
    if not (partes[0].isdigit() and partes[1].isdigit() and partes[2].isdigit()):
        return False

    anio = int(partes[0])
    mes = int(partes[1])
    dia = int(partes[2])

    if mes < 1 or mes > 12:
        return False

    # Días que tiene cada mes (posición 0 = enero)
    dias_por_mes = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if es_bisiesto(anio):
        dias_por_mes[1] = 29

    return 1 <= dia <= dias_por_mes[mes - 1]


def validar_fecha_radicacion(texto):
    """Valida la fecha de radicación: formato AAAA-MM-DD y que no sea futura."""
    if not validar_fecha(texto):
        return False

    partes = texto.split('-')
    fecha = datetime.date(int(partes[0]), int(partes[1]), int(partes[2]))
    hoy = datetime.date.today()
    return fecha <= hoy


# ---------------------------------------------------------------------------
# Validación del cambio de estado
# ---------------------------------------------------------------------------

def validar_numero_id(texto):
    """Valida que el ID ingresado sea un número entero mayor que cero."""
    return texto.isdigit() and int(texto) > 0


def validar_cambio_estado(estado_actual, estado_nuevo):
    """Valida el flujo Registrada -> En proceso -> Solucionada (un paso a la vez)."""
    if estado_actual not in ESTADOS or estado_nuevo not in ESTADOS:
        return False

    posicion_actual = ESTADOS.index(estado_actual)
    posicion_nueva = ESTADOS.index(estado_nuevo)

    # Solo se puede avanzar al estado siguiente
    return posicion_nueva == posicion_actual + 1


# ---------------------------------------------------------------------------
# Funciones de apoyo: piden el dato hasta que sea válido
# ---------------------------------------------------------------------------

def pedir_dato(mensaje, funcion_validar, mensaje_error):
    """Pide un dato por teclado y lo repite hasta que la validación sea True.

    funcion_validar es el nombre de una de las funciones de arriba,
    por ejemplo validar_telefono (se escribe sin paréntesis).
    """
    dato = input(mensaje).strip()
    while not funcion_validar(dato):
        print('   [!] ' + mensaje_error)
        dato = input(mensaje).strip()
    return dato


def elegir_opcion(titulo, opciones):
    """Muestra una lista numerada y retorna el texto de la opción elegida."""
    print(titulo)
    for i in range(len(opciones)):
        print(f'   {i + 1}. {opciones[i]}')

    eleccion = input('   Seleccione el número: ').strip()
    while not (eleccion.isdigit() and 1 <= int(eleccion) <= len(opciones)):
        print(f'   [!] Debe escribir un número entre 1 y {len(opciones)}.')
        eleccion = input('   Seleccione el número: ').strip()

    return opciones[int(eleccion) - 1]
