from datetime import datetime

try:
    from .archivos import obtener_todas_pqrs
except ImportError:
    from archivos import obtener_todas_pqrs


def _parsear_fecha(valor_fecha):
    """Intenta convertir una cadena de fecha/hora en datetime; retorna None si no es válida."""
    if not valor_fecha:
        return None
    texto = str(valor_fecha).strip()
    formatos = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d")
    for fmt in formatos:
        try:
            return datetime.strptime(texto, fmt)
        except ValueError:
            continue
    return None


def calcular_promedio_dias_respuesta():
    """
    Calcula la primera estadística obligatoria de la rúbrica:
    El promedio de días en valores enteros que toma dar respuesta a una PQRS.
    Usa fecha de solución/actualización si está disponible; de lo contrario recurre a fecha actual.
    """
    lista_pqrs = obtener_todas_pqrs()
    if not lista_pqrs:
        return 0

    dias_totales = 0
    contador_solucionadas = 0

    for pqrs in lista_pqrs:
        estado = str(pqrs.get("estado_peticion", "")).strip().lower()
        if estado == "solucionada":
            f_radicacion = _parsear_fecha(pqrs.get("fecha_radicacion"))
            if not f_radicacion:
                continue

            f_cierre = (
                _parsear_fecha(pqrs.get("fecha_solucion"))
                or _parsear_fecha(pqrs.get("fecha_actualizacion"))
                or datetime.now()
            )
            delta_dias = max(0, (f_cierre - f_radicacion).days)
            dias_totales += delta_dias
            contador_solucionadas += 1

    if contador_solucionadas == 0:
        return 0

    return int(round(dias_totales / contador_solucionadas))


def estadisticas_por_mascota():
    """1. Distribución de solicitudes por tipo de mascota (Perro vs. Gato vs. Otro)."""
    lista_pqrs = obtener_todas_pqrs()
    conteo = {"Perro": 0, "Gato": 0, "Otro": 0}
    mapa = {"perro": "Perro", "gato": "Gato", "otro": "Otro"}

    for pqrs in lista_pqrs:
        clave = str(pqrs.get("tipo_mascota", "")).strip().lower()
        categoria = mapa.get(clave, "Otro")
        conteo[categoria] += 1

    return conteo


def estadisticas_por_canal():
    """2. Proporción de PQRS por canal de recepción[cite: 11]."""
    lista_pqrs = obtener_todas_pqrs()
    total = len(lista_pqrs)
    conteos = {}

    for pqrs in lista_pqrs:
        canal = str(pqrs.get("canal_recepcion", "")).strip() or "Desconocido"
        conteos[canal] = conteos.get(canal, 0) + 1

    if total == 0:
        return {}

    return {
        canal: {
            "cantidad": cant,
            "porcentaje": round((cant / total) * 100, 2),
        }
        for canal, cant in conteos.items()
    }


def estadisticas_por_campus():
    """3. Distribución geográfica de solicitudes por Campus UdeA[cite: 11]."""
    lista_pqrs = obtener_todas_pqrs()
    conteo = {}

    for pqrs in lista_pqrs:
        campus = str(pqrs.get("campus_relacionado", "")).strip() or "Desconocido"
        conteo[campus] = conteo.get(campus, 0) + 1

    return conteo


def estadisticas_efectividad_estados():
    """4. Porcentaje de efectividad y resolución por estado de PQRS[cite: 11]."""
    lista_pqrs = obtener_todas_pqrs()
    total = len(lista_pqrs)
    estados_orden = ["Registrada", "En proceso", "Solucionada"]
    mapa_estados = {e.lower(): e for e in estados_orden}
    conteos = {e: 0 for e in estados_orden}

    for pqrs in lista_pqrs:
        estado_raw = str(pqrs.get("estado_peticion", "Registrada")).strip().lower()
        estado_canon = mapa_estados.get(estado_raw, "Registrada")
        conteos[estado_canon] += 1

    if total == 0:
        return {e: {"cantidad": 0, "porcentaje": 0.0} for e in estados_orden}

    return {
        estado: {
            "cantidad": cant,
            "porcentaje": round((cant / total) * 100, 2),
        }
        for estado, cant in conteos.items()
    }


def alertas_vencimiento_plazo(dias_alerta=5):
    """
    5. Alerta de vencimiento y control de plazo legal (30 días)[cite: 11].
    Retorna cantidad y porcentaje de PQRS próximas a vencer y vencidas entre las no solucionadas.
    """
    lista_pqrs = obtener_todas_pqrs()
    hoy = datetime.now()
    vencidas = 0
    por_vencer = 0
    activas_evaluadas = 0

    for pqrs in lista_pqrs:
        estado = str(pqrs.get("estado_peticion", "")).strip().lower()
        if estado == "solucionada":
            continue

        f_maxima = _parsear_fecha(pqrs.get("fecha_maxima_respuesta"))
        if not f_maxima:
            continue

        activas_evaluadas += 1
        dias_restantes = (f_maxima - hoy).days

        if dias_restantes < 0:
            vencidas += 1
        elif dias_restantes <= dias_alerta:
            por_vencer += 1

    def _pct(parte):
        if activas_evaluadas == 0:
            return 0.0
        return round((parte / activas_evaluadas) * 100, 2)

    return {
        "Vencidas": {"cantidad": vencidas, "porcentaje": _pct(vencidas)},
        "Proximas_a_vencer": {"cantidad": por_vencer, "porcentaje": _pct(por_vencer)},
        "Total_activas_evaluadas": activas_evaluadas,
    }


def obtener_pqrs_mas_antiguas():
    """Retorna la(s) PQRS con fecha de radicación más antigua[cite: 3]."""
    lista_pqrs = obtener_todas_pqrs()
    con_fecha = []

    for pqrs in lista_pqrs:
        f_rad = _parsear_fecha(pqrs.get("fecha_radicacion"))
        if f_rad:
            con_fecha.append((f_rad, pqrs))

    if not con_fecha:
        return []

    fecha_minima = min(item[0] for item in con_fecha)
    return [item[1] for item in con_fecha if item[0] == fecha_minima]
