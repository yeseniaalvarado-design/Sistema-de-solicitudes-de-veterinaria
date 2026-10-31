import os
from datetime import datetime
from .archivos import obtener_todas_pqrs

def calcular_promedio_dias_respuesta():
    """
    Calcula la primera estadística obligatoria de la rúbrica:
    El promedio de días en valores enteros que toma dar respuesta a una PQRS.
    """
    lista_pqrs = obtener_todas_pqrs()
    if not lista_pqrs:
        return 0

    dias_totales = 0
    contador_solucionadas = 0

    for pqrs in lista_pqrs:
        if pqrs.get('estado_peticion', '').strip().lower() == 'solucionada':
            try:
                f_radicacion = datetime.strptime(pqrs['fecha_radicacion'].split()[0], '%Y-%m-%d')
                f_actual = datetime.now()
                delta = (f_actual - f_radicacion).days
                dias_totales += max(0, delta)
                contador_solucionadas += 1
            except Exception:
                continue

    if contador_solucionadas == 0:
        return 0

    return round(dias_totales / contador_solucionadas)

def estadisticas_por_mascota():
    """1. Distribución de solicitudes por tipo de mascota (Perro vs Gato vs Otro)."""
    lista_pqrs = obtener_todas_pqrs()
    conteo = {'Perro': 0, 'Gato': 0, 'Otro': 0}

    for pqrs in lista_pqrs:
        mascota = pqrs.get('tipo_mascota', '').strip()
        if mascota in conteo:
            conteo[mascota] += 1
        else:
            conteo['Otro'] += 1

    return conteo

def estadisticas_por_canal():
    """2. Proporción de PQRS por canal de recepción."""
    lista_pqrs = obtener_todas_pqrs()
    conteo = {}

    for pqrs in lista_pqrs:
        canal = pqrs.get('canal_recepcion', 'Desconocido').strip()
        conteo[canal] = conteo.get(canal, 0) + 1

    return conteo

def estadisticas_por_campus():
    """3. Distribución geográfica de solicitudes por Campus UdeA."""
    lista_pqrs = obtener_todas_pqrs()
    conteo = {}

    for pqrs in lista_pqrs:
        campus = pqrs.get('campus_relacionado', 'Desconocido').strip()
        conteo[campus] = conteo.get(campus, 0) + 1

    return conteo

def estadisticas_efectividad_estados():
    """4. Porcentaje de efectividad y resolución por estado de PQRS."""
    lista_pqrs = obtener_todas_pqrs()
    total = len(lista_pqrs)
    if total == 0:
        return {'Registrada': 0, 'En proceso': 0, 'Solucionada': 0}

    conteo = {'Registrada': 0, 'En proceso': 0, 'Solucionada': 0}

    for pqrs in lista_pqrs:
        estado = pqrs.get('estado_peticion', 'Registrada').strip()
        if estado in conteo:
            conteo[estado] += 1

    return conteo

def alertas_vencimiento_plazo():
    """5. Alerta de vencimiento y control de plazo legal (30 días)."""
    lista_pqrs = obtener_todas_pqrs()
    hoy = datetime.now()
    vencidas = 0
    por_vencer = 0

    for pqrs in lista_pqrs:
        if pqrs.get('estado_peticion', '').strip().lower() != 'solucionada':
            try:
                f_maxima = datetime.strptime(pqrs['fecha_maxima_respuesta'].split()[0], '%Y-%m-%d')
                dias_restantes = (f_maxima - hoy).days

                if dias_restantes < 0:
                    vencidas += 1
                elif dias_restantes <= 5:
                    por_vencer += 1
            except Exception:
                continue

    return {'Vencidas': vencidas, 'Proximas_a_vencer': por_vencer}
