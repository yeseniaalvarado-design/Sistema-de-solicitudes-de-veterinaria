import os
from datetime import datetime

RUTA_DATA = os.path.join(os.path.dirname(__file__), '..', 'Data')

ARCHIVOS_PQRS = {
    'Petición': os.path.join(RUTA_DATA, 'Peticion.txt'),
    'Queja': os.path.join(RUTA_DATA, 'Queja.txt'),
    'Reclamo': os.path.join(RUTA_DATA, 'Reclamo.txt'),
    'Sugerencia': os.path.join(RUTA_DATA, 'Sugerencia.txt')
}

ARCHIVO_USUARIOS = os.path.join(RUTA_DATA, 'Usuarios.txt')

def asegurar_existencia_archivos():
    """Garantiza que la carpeta Data y sus archivos planos existan."""
    if not os.path.exists(RUTA_DATA):
        os.makedirs(RUTA_DATA)

    for ruta in ARCHIVOS_PQRS.values():
        if not os.path.exists(ruta):
            with open(ruta, 'w', encoding='utf-8') as f:
                pass  

    if not os.path.exists(ARCHIVO_USUARIOS):
        with open(ARCHIVO_USUARIOS, 'w', encoding='utf-8') as f:
            f.write("admin_udea|123456|Admin General\n")

def obtener_siguiente_id(tipo_solicitud):
    """Calcula el ID consecutivo independiente para el tipo de PQRS especificado."""
    asegurar_existencia_archivos()
    archivo = ARCHIVOS_PQRS.get(tipo_solicitud)
    if not archivo or not os.path.exists(archivo):
        return 1

    with open(archivo, 'r', encoding='utf-8') as f:
        lineas = [linea.strip() for linea in f if linea.strip()]
        return len(lineas) + 1

def guardar_pqrs(datos):
    """Guarda una nueva PQRS en su correspondiente archivo plano."""
    asegurar_existencia_archivos()
    tipo = datos['tipo_solicitud']
    archivo = ARCHIVOS_PQRS.get(tipo)

    if not archivo:
        return False, "Tipo de solicitud no válido."

    registro = (
        f"{datos['id']}|{datos['nombre_completo']}|{datos['tipo_documento']}|"
        f"{datos['numero_documento']}|{datos['tipo_telefono']}|{datos['telefono_contacto']}|"
        f"{datos['correo_electronico']}|{datos.get('direccion', 'N/A')}|{datos['tipo_solicitud']}|"
        f"{datos['fecha_radicacion']}|{datos['canal_recepcion']}|{datos['asunto_titulo']}|"
        f"{datos['descripcion_detallada']}|{datos['tipo_mascota']}|{datos['campus_relacionado']}|"
        f"{datos['fecha_maxima_respuesta']}|{datos['estado_peticion']}|{datos['usuario_registra']}\n"
    )

    with open(archivo, 'a', encoding='utf-8') as f:
        f.write(registro)

    return True, "Registro guardado exitosamente."

def obtener_todas_pqrs():
    """Lee y consolida todas las PQRS de los 4 archivos planos."""
    asegurar_existencia_archivos()
    lista_pqrs = []

    campos = [
        'id', 'nombre_completo', 'tipo_documento', 'numero_documento', 'tipo_telefono',
        'telefono_contacto', 'correo_electronico', 'direccion', 'tipo_solicitud',
        'fecha_radicacion', 'canal_recepcion', 'asunto_titulo', 'descripcion_detallada',
        'tipo_mascota', 'campus_relacionado', 'fecha_maxima_respuesta', 'estado_peticion',
        'usuario_registra'
    ]

    for tipo, ruta in ARCHIVOS_PQRS.items():
        if os.path.exists(ruta):
            with open(ruta, 'r', encoding='utf-8') as f:
                for linea in f:
                    partes = linea.strip().split('|')
                    if len(partes) == len(campos):
                        pqrs_dict = dict(zip(campos, partes))
                        lista_pqrs.append(pqrs_dict)

    return lista_pqrs
