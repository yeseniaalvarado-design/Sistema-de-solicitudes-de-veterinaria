import os
from datetime import datetime

_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RUTA_DATA = os.path.join(_BASE_DIR, 'Data')

ARCHIVOS_PQRS = {
    'Petición': os.path.join(RUTA_DATA, 'Peticion.txt'),
    'Queja': os.path.join(RUTA_DATA, 'Queja.txt'),
    'Reclamo': os.path.join(RUTA_DATA, 'Reclamo.txt'),
    'Sugerencia': os.path.join(RUTA_DATA, 'Sugerencia.txt')
}

ARCHIVO_USUARIOS = os.path.join(RUTA_DATA, 'Usuarios.txt')
CARPETA_RADICADOS = os.path.join(RUTA_DATA, 'radicados')

CAMPOS_PQRS = [
    'id', 'nombre_completo', 'tipo_documento', 'numero_documento', 'tipo_telefono',
    'telefono_contacto', 'correo_electronico', 'direccion', 'tipo_solicitud',
    'fecha_radicacion', 'canal_recepcion', 'asunto_titulo', 'descripcion_detallada',
    'tipo_mascota', 'campus_relacionado', 'fecha_maxima_respuesta', 'estado_peticion',
    'usuario_registra'
]

FLUJO_ESTADOS = {
    'Registrada': 'En proceso',
    'En proceso': 'Solucionada'
}


def _sanitizar_campo(valor):
    """Evita que separadores '|' o saltos de línea rompan la estructura del archivo plano."""
    if valor is None:
        return ""
    return str(valor).replace('|', '/').replace('\r', ' ').replace('\n', ' ').strip()


def asegurar_existencia_archivos():
    """Garantiza que la carpeta Data, los 4 archivos planos y Usuarios.txt existan."""
    os.makedirs(RUTA_DATA, exist_ok=True)
    os.makedirs(CARPETA_RADICADOS, exist_ok=True)

    for ruta in ARCHIVOS_PQRS.values():
        if not os.path.exists(ruta):
            with open(ruta, 'w', encoding='utf-8'):
                pass

    if not os.path.exists(ARCHIVO_USUARIOS):
        with open(ARCHIVO_USUARIOS, 'w', encoding='utf-8') as f:
            f.write("admin_udea|admin_udea@udea.edu.co|123456|Admin General\n")


# ==========================================
# GESTIÓN DE USUARIOS Y AUTENTICACIÓN
# ==========================================

def obtener_usuarios_autorizados():
    """Retorna la lista de usuarios autorizados desde Usuarios.txt[cite: 5]."""
    asegurar_existencia_archivos()
    usuarios = []
    with open(ARCHIVO_USUARIOS, 'r', encoding='utf-8') as f:
        for linea in f:
            partes = [p.strip() for p in linea.strip().split('|')]
            if len(partes) >= 4:
                usuarios.append({
                    'usuario': partes[0],
                    'correo': partes[1],
                    'clave': partes[2],
                    'nombre': partes[3]
                })
            elif len(partes) == 3:
                usuarios.append({
                    'usuario': partes[0],
                    'correo': partes[0],
                    'clave': partes[1],
                    'nombre': partes[2]
                })
    return usuarios


def validar_credenciales_usuario(identificador, clave):
    """
    Valida usuario o correo institucional y contraseña contra Usuarios.txt.
    Retorna el diccionario del usuario si coincide, o None si falla.
    """
    id_limpio = str(identificador).strip().lower()
    clave_limpia = str(clave).strip()
    for u in obtener_usuarios_autorizados():
        if (u['usuario'].lower() == id_limpio or u['correo'].lower() == id_limpio) and u['clave'] == clave_limpia:
            return u
    return None


# ==========================================
# GESTIÓN DE REGISTROS PQRS
# ==========================================

def obtener_siguiente_id(tipo_solicitud):
    """
    Calcula el ID entero auto-incremental comenzando en 1 y sin repetidos,
    independiente por cada archivo plano.
    """
    asegurar_existencia_archivos()
    archivo = ARCHIVOS_PQRS.get(tipo_solicitud)
    if not archivo or not os.path.exists(archivo):
        return 1

    max_id = 0
    with open(archivo, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split('|')
            try:
                id_actual = int(partes[0])
                if id_actual > max_id:
                    max_id = id_actual
            except ValueError:
                continue

    return max_id + 1


def guardar_pqrs(datos):
    """Guarda una nueva PQRS en su correspondiente archivo plano."""
    asegurar_existencia_archivos()
    tipo = datos.get('tipo_solicitud')
    archivo = ARCHIVOS_PQRS.get(tipo)

    if not archivo:
        return False, "Tipo de solicitud no válido."

    usuario_reg = _sanitizar_campo(datos.get('usuario_registra'))
    if not usuario_reg:
        return False, "No se permite guardar la PQRS sin un usuario registrador asignado."

    direccion_val = _sanitizar_campo(datos.get('direccion')) or "N/A"
    estado_val = _sanitizar_campo(datos.get('estado_peticion')) or "Registrada"

    valores = [
        _sanitizar_campo(datos['id']),
        _sanitizar_campo(datos['nombre_completo']),
        _sanitizar_campo(datos['tipo_documento']),
        _sanitizar_campo(datos['numero_documento']),
        _sanitizar_campo(datos['tipo_telefono']),
        _sanitizar_campo(datos['telefono_contacto']),
        _sanitizar_campo(datos['correo_electronico']),
        direccion_val,
        _sanitizar_campo(datos['tipo_solicitud']),
        _sanitizar_campo(datos['fecha_radicacion']),
        _sanitizar_campo(datos['canal_recepcion']),
        _sanitizar_campo(datos['asunto_titulo']),
        _sanitizar_campo(datos['descripcion_detallada']),
        _sanitizar_campo(datos['tipo_mascota']),
        _sanitizar_campo(datos['campus_relacionado']),
        _sanitizar_campo(datos['fecha_maxima_respuesta']),
        estado_val,
        usuario_reg
    ]

    with open(archivo, 'a', encoding='utf-8') as f:
        f.write('|'.join(valores) + '\n')

    return True, "Registro guardado exitosamente."


def obtener_todas_pqrs():
    """Lee y consolida todas las PQRS de los 4 archivos planos."""
    asegurar_existencia_archivos()
    lista_pqrs = []

    for tipo, ruta in ARCHIVOS_PQRS.items():
        if os.path.exists(ruta):
            with open(ruta, 'r', encoding='utf-8') as f:
                for linea in f:
                    linea_limpia = linea.strip()
                    if not linea_limpia:
                        continue
                    partes = linea_limpia.split('|')
                    if len(partes) >= len(CAMPOS_PQRS):
                        pqrs_dict = dict(zip(CAMPOS_PQRS, partes[:len(CAMPOS_PQRS)]))
                        if len(partes) > len(CAMPOS_PQRS):
                            pqrs_dict['fecha_solucion'] = partes[len(CAMPOS_PQRS)]
                        lista_pqrs.append(pqrs_dict)

    return lista_pqrs


def buscar_pqrs_por_tipo_y_id(tipo_solicitud, id_registro):
    """Busca una PQRS específica por tipo de solicitud e ID."""
    id_objetivo = str(id_registro).strip()
    for pqrs in obtener_todas_pqrs():
        if pqrs['tipo_solicitud'] == tipo_solicitud and str(pqrs['id']).strip() == id_objetivo:
            return pqrs
    return None


def actualizar_estado_pqrs(tipo_solicitud, id_registro, nuevo_estado):
    """
    Actualiza el estado respetando estrictamente el flujo:
    Registrada -> En proceso -> Solucionada.
    """
    asegurar_existencia_archivos()
    archivo = ARCHIVOS_PQRS.get(tipo_solicitud)
    if not archivo or not os.path.exists(archivo):
        return False, "Tipo de solicitud o archivo no encontrado."

    id_objetivo = str(id_registro).strip()
    actualizado = False
    mensaje = "No se encontró una PQRS con ese ID en el archivo seleccionado."
    nuevas_lineas = []

    with open(archivo, 'r', encoding='utf-8') as f:
        for linea in f:
            linea_limpia = linea.strip()
            if not linea_limpia:
                continue
            partes = linea_limpia.split('|')
            if len(partes) >= len(CAMPOS_PQRS) and partes[0].strip() == id_objetivo:
                estado_actual = partes[16].strip()
                estado_esperado = FLUJO_ESTADOS.get(estado_actual)
                if estado_esperado != nuevo_estado:
                    mensaje = (
                        f"Transición no permitida de '{estado_actual}' a '{nuevo_estado}'. "
                        f"Flujo válido: Registrada -> En proceso -> Solucionada."
                    )
                    nuevas_lineas.append(linea_limpia)
                else:
                    partes[16] = nuevo_estado
                    if nuevo_estado == 'Solucionada':
                        fecha_cierre = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        if len(partes) > len(CAMPOS_PQRS):
                            partes[len(CAMPOS_PQRS)] = fecha_cierre
                        else:
                            partes.append(fecha_cierre)
                    nuevas_lineas.append('|'.join(partes))
                    actualizado = True
                    mensaje = f"Estado actualizado correctamente a '{nuevo_estado}'."
            else:
                nuevas_lineas.append(linea_limpia)

    if actualizado:
        with open(archivo, 'w', encoding='utf-8') as f:
            for item in nuevas_lineas:
                f.write(item + '\n')

    return actualizado, mensaje


# ==========================================
# IMPRESIÓN DE RADICADO ASCII (120 CARACTERES)
# ==========================================

def generar_texto_radicado_120(datos, nombre_sistema="GESTOR DE PQRS - PQR Pets"):
    """
    Construye el comprobante o radicado en texto ASCII con ancho fijo exacto de 120 caracteres.
    Excluye la descripción detallada y muestra 'N/A' si no hay dirección.
    """
    ANCHO = 120
    INTERIOR = ANCHO - 4
    borde = "+" + "-" * (ANCHO - 2) + "+"
    separador = "+" + "=" * (ANCHO - 2) + "+"

    def linea_centrada(texto):
        txt = str(texto)[:INTERIOR]
        return f"| {txt.center(INTERIOR)} |"

    def linea_izquierda(texto):
        txt = str(texto)[:INTERIOR]
        return f"| {txt.ljust(INTERIOR)} |"

    def linea_dos_columnas(izq, der):
        mitad = INTERIOR // 2
        col1 = str(izq)[:mitad - 1].ljust(mitad - 1)
        col2 = str(der)[:INTERIOR - mitad].ljust(INTERIOR - mitad)
        return f"| {col1} {col2} |"

    direccion = str(datos.get('direccion', '')).strip() or "N/A"
    id_formateado = f"{int(datos['id']):05d}" if str(datos.get('id', '')).isdigit() else str(datos.get('id', ''))

    lineas = [
        borde,
        linea_centrada("UNIVERSIDAD DE ANTIOQUIA - COMPROBANTE OFICIAL DE RADICADO PQRS"),
        linea_centrada(nombre_sistema),
        separador,
        linea_centrada("DATOS DEL RADICADO"),
        borde,
        linea_dos_columnas(f"ID Radicado     : {id_formateado}", f"Estado          : {datos.get('estado_peticion', 'Registrada')}"),
        linea_dos_columnas(f"Fecha Radicacion: {datos.get('fecha_radicacion', '')}", f"Fecha Max. Resp.: {datos.get('fecha_maxima_respuesta', '')}"),
        linea_izquierda(f"Registrado por  : {datos.get('usuario_registra', '')}"),
        borde,
        linea_centrada("DATOS DEL SOLICITANTE"),
        borde,
        linea_izquierda(f"Nombre Completo : {datos.get('nombre_completo', '')}"),
        linea_dos_columnas(
            f"Documento       : {datos.get('tipo_documento', '')} {datos.get('numero_documento', '')}",
            f"Telefono        : ({datos.get('tipo_telefono', '')}) {datos.get('telefono_contacto', '')}"
        ),
        linea_dos_columnas(
            f"Correo Electron.: {datos.get('correo_electronico', '')}",
            f"Direccion       : {direccion}"
        ),
        borde,
        linea_centrada("CLASIFICACION Y RESUMEN DE LA SOLICITUD"),
        borde,
        linea_dos_columnas(
            f"Tipo Solicitud  : {datos.get('tipo_solicitud', '')}",
            f"Canal Recepcion : {datos.get('canal_recepcion', '')}"
        ),
        linea_dos_columnas(
            f"Tipo de Mascota : {datos.get('tipo_mascota', '')}",
            f"Campus UdeA     : {datos.get('campus_relacionado', '')}"
        ),
        linea_izquierda(f"Asunto / Titulo : {datos.get('asunto_titulo', '')}"),
        borde,
    ]

    return "\n".join(lineas)


def imprimir_radicado_txt(datos, nombre_sistema="GESTOR DE PQRS - PQR Pets"):
    """Genera y guarda el archivo .txt del radicado de 120 caracteres y retorna (ruta, contenido)."""
    asegurar_existencia_archivos()
    contenido = generar_texto_radicado_120(datos, nombre_sistema=nombre_sistema)
    tipo_limpio = (
        str(datos.get('tipo_solicitud', 'PQRS'))
        .replace('ó', 'o')
        .replace('Ó', 'O')
        .strip()
    )
    nombre_archivo = f"Radicado_{tipo_limpio}_{datos.get('id', '0')}.txt"
    ruta_salida = os.path.join(CARPETA_RADICADOS, nombre_archivo)

    with open(ruta_salida, 'w', encoding='utf-8') as f:
        f.write(contenido + '\n')

    return ruta_salida, contenido
