"""Módulo de reportes y estadísticas del gestor de PQRS PQRPet.

Todas las funciones reciben la lista de PQRS (diccionarios) que entrega
archivos.leer_todas_pqrs() y calculan una estadística.
La primera estadística es la obligatoria: promedio de días de respuesta.
"""

import datetime
from archivos import FORMATO_FECHA, DIAS_ALERTA
from validaciones import (TIPOS_SOLICITUD, TIPOS_MASCOTA, CANALES_RECEPCION,
                          CAMPUS_UDEA, ESTADOS, PERFILES_SOLICITANTE)


# ---------------------------------------------------------------------------
# Funciones de apoyo
# ---------------------------------------------------------------------------

def texto_a_fecha(texto):
    """Convierte un texto 'AAAA-MM-DD HH:MM:SS' en un objeto datetime."""
    return datetime.datetime.strptime(texto, FORMATO_FECHA)


def porcentaje(parte, total):
    """Retorna el porcentaje de parte sobre total, redondeado a 1 decimal."""
    if total == 0:
        return 0.0
    return round(parte * 100 / total, 1)


def contar_por_campo(lista_pqrs, campo, opciones):
    """Cuenta cuántas PQRS hay de cada opción en un campo.

    Ejemplo: contar_por_campo(lista, 'tipo_mascota', ['Perro', 'Gato', 'Otro'])
    retorna {'Perro': 4027, 'Gato': 3892, 'Otro': 4081}
    """
    valores = [pqrs[campo] for pqrs in lista_pqrs]
    return {opcion: valores.count(opcion) for opcion in opciones}


def ordenar_por_fecha(lista_pqrs, campo):
    """Ordena las PQRS de la fecha más antigua a la más reciente.

    Las fechas con formato AAAA-MM-DD HH:MM:SS se pueden ordenar como texto.
    Se arma una lista de tuplas (fecha, posición), se ordena y luego se
    toman las PQRS en ese orden.
    """
    parejas = [(lista_pqrs[i][campo], i) for i in range(len(lista_pqrs))]
    parejas = sorted(parejas)
    return [lista_pqrs[i] for fecha, i in parejas]


def activas(lista_pqrs):
    """Retorna solo las PQRS que no están solucionadas."""
    return [p for p in lista_pqrs if p['estado_peticion'] != 'Solucionada']


# ---------------------------------------------------------------------------
# Estadística obligatoria
# ---------------------------------------------------------------------------

def promedio_dias_respuesta(lista_pqrs):
    """Promedio (entero) de días entre la radicación y la respuesta.

    Solo se tienen en cuenta las PQRS solucionadas, porque son las únicas
    que tienen fecha de respuesta.
    """
    dias = [(texto_a_fecha(p['fecha_respuesta']) - texto_a_fecha(p['fecha_radicacion'])).days
            for p in lista_pqrs
            if p['estado_peticion'] == 'Solucionada' and p['fecha_respuesta'] != 'N/A']
    if len(dias) == 0:
        return 0
    return round(sum(dias) / len(dias))


# ---------------------------------------------------------------------------
# Estadísticas adicionales
# ---------------------------------------------------------------------------

def por_tipo(lista_pqrs):
    """Cantidad registrada de cada tipo de documento (P, Q, R, S)."""
    return contar_por_campo(lista_pqrs, 'tipo_solicitud', TIPOS_SOLICITUD)


def por_mascota(lista_pqrs):
    """1. Distribución de solicitudes por tipo de mascota."""
    return contar_por_campo(lista_pqrs, 'tipo_mascota', TIPOS_MASCOTA)


def por_canal(lista_pqrs):
    """2. Cantidad de PQRS por canal de recepción."""
    return contar_por_campo(lista_pqrs, 'canal_recepcion', CANALES_RECEPCION)


def por_campus(lista_pqrs):
    """3. Cantidad de PQRS por campus de la UdeA."""
    return contar_por_campo(lista_pqrs, 'campus_relacionado', CAMPUS_UDEA)


def por_estado(lista_pqrs):
    """4. Cantidad de PQRS en cada estado."""
    return contar_por_campo(lista_pqrs, 'estado_peticion', ESTADOS)


def alertas_vencimiento(lista_pqrs):
    """5. Clasifica las PQRS activas según el plazo de respuesta.

    - vencidas: ya pasó la fecha máxima de respuesta
    - proximas: les quedan DIAS_ALERTA días o menos
    - a_tiempo: todavía tienen más de DIAS_ALERTA días
    También cuenta las solucionadas que se respondieron después del plazo.
    """
    ahora = datetime.datetime.now()
    resultado = {'vencidas': 0, 'proximas': 0, 'a_tiempo': 0,
                 'solucionadas_fuera_de_plazo': 0}

    for p in lista_pqrs:
        fecha_maxima = texto_a_fecha(p['fecha_maxima_respuesta'])
        if p['estado_peticion'] == 'Solucionada':
            if p['fecha_respuesta'] != 'N/A' and texto_a_fecha(p['fecha_respuesta']) > fecha_maxima:
                resultado['solucionadas_fuera_de_plazo'] += 1
        else:
            dias_restantes = (fecha_maxima - ahora).days
            if dias_restantes < 0:
                resultado['vencidas'] += 1
            elif dias_restantes <= DIAS_ALERTA:
                resultado['proximas'] += 1
            else:
                resultado['a_tiempo'] += 1

    return resultado


def por_perfil(lista_pqrs):
    """6a. Cantidad de PQRS según el perfil del solicitante."""
    return contar_por_campo(lista_pqrs, 'perfil_solicitante', PERFILES_SOLICITANTE)


def por_usuario_registro(lista_pqrs):
    """6b. Cantidad de PQRS registradas por cada funcionario (carga operativa)."""
    usuarios = []
    for p in lista_pqrs:
        if p['usuario_registro'] not in usuarios:
            usuarios.append(p['usuario_registro'])
    usuarios = sorted(usuarios)
    return contar_por_campo(lista_pqrs, 'usuario_registro', usuarios)


def mas_antiguas(lista_pqrs, cantidad=5):
    """Retorna las PQRS activas más antiguas (por fecha de radicación)."""
    return ordenar_por_fecha(activas(lista_pqrs), 'fecha_radicacion')[:cantidad]


def proximas_a_vencer(lista_pqrs):
    """Retorna las PQRS activas a las que les quedan DIAS_ALERTA días o menos."""
    ahora = datetime.datetime.now()
    resultado = []
    for p in activas(lista_pqrs):
        dias_restantes = (texto_a_fecha(p['fecha_maxima_respuesta']) - ahora).days
        if 0 <= dias_restantes <= DIAS_ALERTA:
            resultado.append(p)
    return ordenar_por_fecha(resultado, 'fecha_maxima_respuesta')


# ---------------------------------------------------------------------------
# Reporte completo en texto
# ---------------------------------------------------------------------------

def lineas_conteo(titulo, conteo, total):
    """Arma las líneas de una tabla: opción, cantidad y porcentaje."""
    lineas = ['', titulo, '-' * 70]
    for opcion, cantidad in conteo.items():
        lineas.append(f'   {opcion:<48}{cantidad:>8}{porcentaje(cantidad, total):>9}%')
    return lineas


def generar_reporte(lista_pqrs):
    """Retorna una lista de líneas con todas las estadísticas."""
    total = len(lista_pqrs)
    estados = por_estado(lista_pqrs)
    alertas = alertas_vencimiento(lista_pqrs)
    total_activas = len(activas(lista_pqrs))
    fecha_reporte = datetime.datetime.now().strftime(FORMATO_FECHA)

    lineas = ['=' * 70,
              'PQRPet - REPORTE DE ESTADÍSTICAS'.center(70),
              ('Generado: ' + fecha_reporte).center(70),
              '=' * 70,
              f'Total de PQRS registradas: {total}',
              '',
              'ESTADÍSTICA OBLIGATORIA',
              '-' * 70,
              f'   Promedio de días de respuesta: {promedio_dias_respuesta(lista_pqrs)} días']

    lineas += lineas_conteo('CANTIDAD POR TIPO DE DOCUMENTO', por_tipo(lista_pqrs), total)
    lineas += lineas_conteo('1. DISTRIBUCIÓN POR TIPO DE MASCOTA', por_mascota(lista_pqrs), total)
    lineas += lineas_conteo('2. PROPORCIÓN POR CANAL DE RECEPCIÓN', por_canal(lista_pqrs), total)
    lineas += lineas_conteo('3. DISTRIBUCIÓN POR CAMPUS UDEA', por_campus(lista_pqrs), total)
    lineas += lineas_conteo('4. EFECTIVIDAD Y RESOLUCIÓN POR ESTADO', estados, total)
    lineas.append(f'   Tasa de efectividad (solucionadas): '
                  f'{porcentaje(estados["Solucionada"], total)}%')

    lineas += ['', f'5. ALERTA DE VENCIMIENTO (plazo superado o {DIAS_ALERTA} días o menos)',
               '-' * 70,
               f'   PQRS activas: {total_activas}']
    lineas.append(f'   {"Vencidas":<48}{alertas["vencidas"]:>8}'
                  f'{porcentaje(alertas["vencidas"], total_activas):>9}%')
    lineas.append(f'   {"Próximas a vencer":<48}{alertas["proximas"]:>8}'
                  f'{porcentaje(alertas["proximas"], total_activas):>9}%')
    lineas.append(f'   {"A tiempo":<48}{alertas["a_tiempo"]:>8}'
                  f'{porcentaje(alertas["a_tiempo"], total_activas):>9}%')
    lineas.append(f'   Solucionadas después del plazo: {alertas["solucionadas_fuera_de_plazo"]}')

    lineas += lineas_conteo('6a. PQRS POR PERFIL DEL SOLICITANTE', por_perfil(lista_pqrs), total)
    lineas += lineas_conteo('6b. PQRS REGISTRADAS POR FUNCIONARIO', por_usuario_registro(lista_pqrs), total)

    lineas += ['', 'PQRS ACTIVAS MÁS ANTIGUAS', '-' * 70]
    for p in mas_antiguas(lista_pqrs):
        lineas.append(f'   {p["tipo_solicitud"]:<12} ID {p["id"]:<6} '
                      f'radicada {p["fecha_radicacion"]}  ({p["estado_peticion"]})')

    lineas.append('=' * 70)
    return lineas
