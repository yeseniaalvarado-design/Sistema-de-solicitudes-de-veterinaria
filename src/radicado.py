"""Módulo del radicado (comprobante) del gestor de PQRS PQRPet.

Arma el comprobante en texto ASCII con un ancho fijo de 120 caracteres,
lo muestra en pantalla y lo guarda como .txt en la carpeta data/radicados.
"""

import os
from archivos import CARPETA_RADICADOS, PREFIJOS, guardar_texto


ANCHO = 120                      # Ancho total de cada línea del radicado
INTERIOR = ANCHO - 2             # Espacio entre los dos bordes |
ANCHO_ETIQUETA = 26              # Espacio para el nombre del campo
ANCHO_VALOR = INTERIOR - 2 - ANCHO_ETIQUETA   # Espacio para el valor (90)


# ---------------------------------------------------------------------------
# Funciones que arman cada tipo de línea
# ---------------------------------------------------------------------------

def linea_borde():
    """Línea de borde: +-----...-----+"""
    return '+' + '-' * INTERIOR + '+'


def linea_separador():
    """Línea que separa secciones: |-----...-----|"""
    return '|' + '-' * INTERIOR + '|'


def linea_centrada(texto):
    """Línea con el texto centrado entre los bordes."""
    return '|' + texto.center(INTERIOR) + '|'


def lineas_campo(etiqueta, valor):
    """Retorna una o varias líneas con la etiqueta y el valor de un campo.

    Si el valor es más largo que el espacio disponible, se corta en
    pedazos y cada pedazo va en una línea nueva (sin repetir la etiqueta).
    """
    valor = str(valor)
    if valor.strip() == '':
        valor = 'N/A'

    lineas = []
    inicio = 0
    while inicio < len(valor):
        pedazo = valor[inicio:inicio + ANCHO_VALOR]
        if inicio == 0:
            texto_etiqueta = etiqueta + ':'
        else:
            texto_etiqueta = ''
        lineas.append('| ' + texto_etiqueta.ljust(ANCHO_ETIQUETA)
                      + pedazo.ljust(ANCHO_VALOR) + ' |')
        inicio = inicio + ANCHO_VALOR
    return lineas


# ---------------------------------------------------------------------------
# Radicado
# ---------------------------------------------------------------------------

def formatear_id(tipo, numero):
    """Convierte el ID entero en texto con prefijo, por ejemplo 15 -> PET-000015."""
    return f'{PREFIJOS[tipo]}-{int(numero):06d}'


def generar_radicado(registro):
    """Retorna la lista de líneas del radicado de una PQRS.

    Por norma del proyecto NO se incluye la descripción detallada.
    """
    tipo = registro['tipo_solicitud']
    lineas = []

    # Encabezado
    lineas.append(linea_borde())
    lineas.append(linea_centrada('PQRPet - SISTEMA DE GESTIÓN DE PQRS VETERINARIAS'))
    lineas.append(linea_centrada('MEPEGA - Movimiento Estudiantil de Perritos y Gaticos'))
    lineas.append(linea_centrada('Universidad de Antioquia'))
    lineas.append(linea_borde())
    lineas.append(linea_centrada('COMPROBANTE DE RADICACIÓN'))
    lineas.append(linea_separador())

    # Datos del radicado
    lineas.append(linea_centrada('DATOS DEL RADICADO'))
    lineas.append(linea_separador())
    lineas += lineas_campo('Número de radicado', formatear_id(tipo, registro['id']))
    lineas += lineas_campo('Fecha y hora radicación', registro['fecha_radicacion'])
    lineas += lineas_campo('Estado', registro['estado_peticion'])
    lineas += lineas_campo('Fecha máxima respuesta', registro['fecha_maxima_respuesta'])
    if registro['estado_peticion'] == 'Solucionada':
        lineas += lineas_campo('Fecha de respuesta', registro['fecha_respuesta'])
    lineas += lineas_campo('Registrado por', registro['usuario_registro'])
    lineas.append(linea_separador())

    # Datos del solicitante
    lineas.append(linea_centrada('DATOS DEL SOLICITANTE'))
    lineas.append(linea_separador())
    lineas += lineas_campo('Nombre completo', registro['nombre_completo'])
    lineas += lineas_campo('Documento', registro['tipo_documento'] + ' '
                           + registro['numero_documento'])
    lineas += lineas_campo('Teléfono', registro['telefono_contacto'] + ' ('
                           + registro['tipo_telefono'] + ')')
    lineas += lineas_campo('Correo electrónico', registro['correo_electronico'])
    lineas += lineas_campo('Dirección', registro['direccion'])
    lineas += lineas_campo('Perfil', registro['perfil_solicitante'])
    lineas.append(linea_separador())

    # Clasificación
    lineas.append(linea_centrada('CLASIFICACIÓN'))
    lineas.append(linea_separador())
    lineas += lineas_campo('Tipo de solicitud', tipo)
    lineas += lineas_campo('Canal de recepción', registro['canal_recepcion'])
    lineas += lineas_campo('Tipo de mascota', registro['tipo_mascota'])
    lineas += lineas_campo('Campus', registro['campus_relacionado'])
    lineas.append(linea_separador())

    # Resumen
    lineas.append(linea_centrada('RESUMEN'))
    lineas.append(linea_separador())
    lineas += lineas_campo('Asunto', registro['asunto_titulo'])
    lineas.append(linea_borde())

    return lineas


def mostrar_radicado(registro):
    """Imprime el radicado en pantalla."""
    print()
    for linea in generar_radicado(registro):
        print(linea)
    print()


def guardar_radicado(registro):
    """Guarda el radicado en data/radicados y retorna la ruta del archivo."""
    nombre = formatear_id(registro['tipo_solicitud'], registro['id']) + '.txt'
    ruta = os.path.join(CARPETA_RADICADOS, nombre)
    guardar_texto(ruta, generar_radicado(registro))
    return ruta
