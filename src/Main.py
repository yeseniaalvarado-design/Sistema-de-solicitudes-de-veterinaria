import os
import sys
import time
from datetime import datetime, timedelta

try:
    from .archivos import (
        ARCHIVOS_PQRS,
        CAMPOS_PQRS,
        RUTA_DATA,
        asegurar_existencia_archivos,
        buscar_pqrs_por_tipo_y_id,
        guardar_pqrs,
        obtener_siguiente_id,
        obtener_todas_pqrs,
        validar_credenciales_usuario,
    )
    from .reportes import (
        alertas_vencimiento_plazo,
        calcular_promedio_dias_respuesta,
        estadisticas_efectividad_estados,
        estadisticas_por_canal,
        estadisticas_por_campus,
        estadisticas_por_mascota,
        obtener_pqrs_mas_antiguas,
    )
    from .validaciones import (
        CANALES_RECEPCION,
        CAMPUS_UDEA,
        TIPOS_DOCUMENTO,
        TIPOS_MASCOTA,
        TIPOS_SOLICITUD,
        TIPOS_TELEFONO,
        ValidarEntero,
        ValidarEnteroRango,
        ValidarOpcionTexto,
        ValidarTexto,
    )
except ImportError:
    from archivos import (
        ARCHIVOS_PQRS,
        CAMPOS_PQRS,
        RUTA_DATA,
        asegurar_existencia_archivos,
        buscar_pqrs_por_tipo_y_id,
        guardar_pqrs,
        obtener_siguiente_id,
        obtener_todas_pqrs,
        validar_credenciales_usuario,
    )
    from reportes import (
        alertas_vencimiento_plazo,
        calcular_promedio_dias_respuesta,
        estadisticas_efectividad_estados,
        estadisticas_por_canal,
        estadisticas_por_campus,
        estadisticas_por_mascota,
        obtener_pqrs_mas_antiguas,
    )
    from validaciones import (
        CANALES_RECEPCION,
        CAMPUS_UDEA,
        TIPOS_DOCUMENTO,
        TIPOS_MASCOTA,
        TIPOS_SOLICITUD,
        TIPOS_TELEFONO,
        ValidarEntero,
        ValidarEnteroRango,
        ValidarOpcionTexto,
        ValidarTexto,
    )


MAX_INTENTOS_LOGIN = 3
SEGUNDOS_BLOQUEO = 15
PLAZO_MAXIMO_DIAS = 30
ANCHO_RADICADO = 120


def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


def _solicitar_nombre():
    import re
    patron = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ'\- ]+$")
    while True:
        nombre = input("Nombre completo (3 a 100 caracteres): ").strip()
        if 3 <= len(nombre) <= 100 and patron.match(nombre):
            return nombre
        print("[!] Nombre inválido. Use de 3 a 100 caracteres (letras, tildes, ñ, espacios, ' o -).")


def _solicitar_tipo_documento():
    while True:
        print("Tipos de documento: CC, TI, CE, PP, NIT")
        entrada = input("Tipo de documento: ").strip().upper()
        if entrada in TIPOS_DOCUMENTO:
            return TIPOS_DOCUMENTO[entrada][1]
        print("[!] Tipo de documento no válido.")


def _solicitar_numero_documento():
    while True:
        doc = input("Número de documento (3 a 15 dígitos): ").strip()
        if doc.isdigit() and 3 <= len(doc) <= 15:
            return doc
        print("[!] Número de documento inválido. Solo dígitos entre 3 y 15 caracteres.")


def _solicitar_telefono():
    while True:
        tel = input("Teléfono de contacto (10 dígitos): ").strip()
        if tel.isdigit() and len(tel) == 10:
            return tel
        print("[!] Teléfono inválido. Debe contener exactamente 10 dígitos numéricos.")


def _solicitar_correo():
    import re
    patron = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    while True:
        correo = input("Correo electrónico: ").strip()
        if len(correo) <= 254 and correo.count("@") == 1 and patron.match(correo):
            return correo
        print("[!] Correo inválido. Debe tener un único '@' y un dominio válido.")


def _solicitar_direccion():
    import re
    patron = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ#\-./ ]+$")
    while True:
        dir_txt = input("Dirección (opcional, Enter para omitir): ").strip()
        if dir_txt == "":
            return "N/A"
        if 5 <= len(dir_txt) <= 200 and patron.match(dir_txt):
            return dir_txt
        print("[!] Dirección inválida. Use entre 5 y 200 caracteres permitidos (#, -, ., /).")


def _solicitar_asunto():
    import re
    patron = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ.,;:¿?¡!()\"'\- ]+$")
    while True:
        asunto = input("Asunto o título (5 a 150 caracteres): ").strip()
        if 5 <= len(asunto) <= 150 and patron.match(asunto):
            return asunto
        print("[!] Asunto inválido. Debe tener entre 5 y 150 caracteres.")


def _solicitar_descripcion():
    while True:
        desc = input("Descripción detallada (20 a 2000 caracteres): ").strip()
        if 20 <= len(desc) <= 2000:
            return desc
        print("[!] Descripción inválida. Debe tener entre 20 y 2000 caracteres.")


def _solicitar_campus():
    while True:
        print("\nCampus UdeA disponibles:")
        for idx, sede in enumerate(CAMPUS_UDEA, start=1):
            print(f"  {idx}. {sede}")
        seleccion = input("Seleccione el número o nombre del campus: ").strip()
        if seleccion.isdigit():
            pos = int(seleccion) - 1
            if 0 <= pos < len(CAMPUS_UDEA):
                return CAMPUS_UDEA[pos]
        for sede in CAMPUS_UDEA:
            if seleccion.lower() == sede.lower():
                return sede
        print("[!] Campus no válido.")


def autenticar_usuario():
    """Módulo de autenticación previo al menú principal con bloqueo tras 3 intentos fallidos."""
    asegurar_existencia_archivos()
    while True:
        intentos_fallidos = 0
        while intentos_fallidos < MAX_INTENTOS_LOGIN:
            limpiar_pantalla()
            print("==========================================================")
            print("            PQR Pets - GESTIÓN DE PQRS (UdeA)             ")
            print("==========================================================")
            print("Por favor ingrese sus credenciales de acceso:")
            usuario = ValidarTexto("1. Ingrese Usuario o Correo: ")
            password = ValidarTexto("2. Ingrese Clave: ")

            usuario_valido = validar_credenciales_usuario(usuario, password)
            if usuario_valido:
                print(f"\n[OK] Autenticación exitosa. Sesión activa: {usuario_valido['nombre']}")
                input("Presione Enter para continuar...")
                return usuario_valido["usuario"]

            intentos_fallidos += 1
            restantes = MAX_INTENTOS_LOGIN - intentos_fallidos
            print(f"\n[!] Credenciales incorrectas. Intentos restantes: {restantes}")
            input("Presione Enter para intentar de nuevo...")

        print(f"\n[X] Se alcanzaron {MAX_INTENTOS_LOGIN} intentos fallidos.")
        print(f"Pantalla bloqueada temporalmente por {SEGUNDOS_BLOQUEO} segundos...")
        for seg in range(SEGUNDOS_BLOQUEO, 0, -1):
            print(f"\rTiempo restante de bloqueo: {seg:2d} s", end="", flush=True)
            time.sleep(1)
        print("\nBloqueo finalizado. Puede intentar nuevamente.")
        input("Presione Enter para continuar...")


def _formatear_linea_120(contenido_interno):
    """Garantiza que cada línea tenga exactamente 120 caracteres: '| ' + 116 chars + ' |'."""
    ancho_util = ANCHO_RADICADO - 4
    texto = str(contenido_interno)[:ancho_util].ljust(ancho_util)
    return f"| {texto} |"


def _formatear_centrada_120(titulo):
    ancho_util = ANCHO_RADICADO - 4
    texto = str(titulo)[:ancho_util].center(ancho_util)
    return f"| {texto} |"


def imprimir_comprobante_ascii(datos, guardar_archivo=True):
    """Genera e imprime el comprobante ASCII de 120 caracteres exactos por línea."""
    borde = "+" + "-" * (ANCHO_RADICADO - 2) + "+"
    separador = "+" + "=" * (ANCHO_RADICADO - 2) + "+"
    direccion = str(datos.get("direccion", "")).strip() or "N/A"

    lineas = [
        borde,
        _formatear_centrada_120("COMPROBANTE DE RADICACIÓN DE PQRS - PQR Pets UdeA"),
        separador,
        _formatear_centrada_120("DATOS DEL RADICADO"),
        borde,
        _formatear_linea_120(f"ID de Registro   : {datos['id']}"),
        _formatear_linea_120(f"Tipo de Solicitud: {datos['tipo_solicitud']}"),
        _formatear_linea_120(f"Fecha Radicación : {datos['fecha_radicacion']}"),
        _formatear_linea_120(f"Fecha Máx Resp.  : {datos['fecha_maxima_respuesta']}"),
        _formatear_linea_120(f"Estado Actual    : {datos['estado_peticion']}"),
        _formatear_linea_120(f"Usuario Registra : {datos['usuario_registra']}"),
        borde,
        _formatear_centrada_120("DATOS DEL SOLICITANTE"),
        borde,
        _formatear_linea_120(f"Nombre Completo  : {datos['nombre_completo']}"),
        _formatear_linea_120(f"Documento        : {datos['tipo_documento']} - {datos['numero_documento']}"),
        _formatear_linea_120(f"Teléfono         : [{datos['tipo_telefono']}] {datos['telefono_contacto']}"),
        _formatear_linea_120(f"Correo Electrón. : {datos['correo_electronico']}"),
        _formatear_linea_120(f"Dirección        : {direccion}"),
        borde,
        _formatear_centrada_120("CLASIFICACIÓN Y RESUMEN"),
        borde,
        _formatear_linea_120(f"Canal Recepción  : {datos['canal_recepcion']}"),
        _formatear_linea_120(f"Tipo de Mascota  : {datos['tipo_mascota']}"),
        _formatear_linea_120(f"Campus UdeA      : {datos['campus_relacionado']}"),
        _formatear_linea_120(f"Asunto / Título  : {datos['asunto_titulo']}"),
        borde,
    ]

    comprobante = "\n".join(lineas)
    print("\n" + comprobante + "\n")

    if guardar_archivo:
        carpeta_radicados = os.path.join(RUTA_DATA, "radicados")
        os.makedirs(carpeta_radicados, exist_ok=True)
        nombre_limpio = str(datos["id"]).replace("/", "-")
        ruta_txt = os.path.join(carpeta_radicados, f"Radicado_{nombre_limpio}.txt")
        with open(ruta_txt, "w", encoding="utf-8") as f:
            f.write(comprobante + "\n")
        print(f"[OK] Comprobante guardado en: {ruta_txt}")


def registrar_nueva_pqrs(usuario_activo):
    limpiar_pantalla()
    print("--- REGISTRO DE NUEVA PQRS (PQR Pets) ---")

    tipo_solicitud = ValidarOpcionTexto(
        f"Tipo de solicitud ({', '.join(TIPOS_SOLICITUD)}): ",
        TIPOS_SOLICITUD,
    )
    nombre = _solicitar_nombre()
    t_doc = _solicitar_tipo_documento()
    n_doc = _solicitar_numero_documento()
    t_tel = ValidarOpcionTexto(
        f"Tipo de teléfono ({', '.join(TIPOS_TELEFONO)}): ",
        TIPOS_TELEFONO,
    )
    tel = _solicitar_telefono()
    correo = _solicitar_correo()
    direccion = _solicitar_direccion()

    canal = ValidarOpcionTexto(
        f"Canal de recepción ({', '.join(CANALES_RECEPCION)}): ",
        CANALES_RECEPCION,
    )
    asunto = _solicitar_asunto()
    descripcion = _solicitar_descripcion()
    mascota = ValidarOpcionTexto(
        f"Tipo de mascota ({', '.join(TIPOS_MASCOTA)}): ",
        TIPOS_MASCOTA,
    )
    campus = _solicitar_campus()

    id_consecutivo = obtener_siguiente_id(tipo_solicitud)
    prefijo = tipo_solicitud[:3].upper()
    id_formateado = f"{prefijo}-{id_consecutivo:03d}"

    ahora = datetime.now()
    fecha_hoy = ahora.strftime("%Y-%m-%d %H:%M:%S")
    fecha_maxima = (ahora + timedelta(days=PLAZO_MAXIMO_DIAS)).strftime("%Y-%m-%d")

    datos_pqrs = {
        "id": id_formateado,
        "nombre_completo": nombre,
        "tipo_documento": t_doc,
        "numero_documento": n_doc,
        "tipo_telefono": t_tel,
        "telefono_contacto": tel,
        "correo_electronico": correo,
        "direccion": direccion,
        "tipo_solicitud": tipo_solicitud,
        "fecha_radicacion": fecha_hoy,
        "canal_recepcion": canal,
        "asunto_titulo": asunto,
        "descripcion_detallada": descripcion,
        "tipo_mascota": mascota,
        "campus_relacionado": campus,
        "fecha_maxima_respuesta": fecha_maxima,
        "estado_peticion": "Registrada",
        "usuario_registra": usuario_activo,
    }

    exito, mensaje = guardar_pqrs(datos_pqrs)
    if exito:
        print(f"\n[OK] {mensaje}")
        imprimir_comprobante_ascii(datos_pqrs)
    else:
        print(f"\n[!] Error: {mensaje}")

    input("Presione Enter para regresar al menú...")


def consultar_pqrs():
    limpiar_pantalla()
    print("--- CONSULTAR REGISTROS DE PQRS (PQR Pets) ---")
    print("1. Buscar por ID de radicado (ej: PET-001)")
    print("2. Listar todas las PQRS registradas")
    opcion = ValidarEnteroRango("Seleccione una opción (1-2): ", 1, 2)

    todas = obtener_todas_pqrs()
    if opcion == 1:
        id_buscar = ValidarTexto("Ingrese el ID del radicado a buscar: ").upper()
        encontrada = next((p for p in todas if str(p.get("id", "")).strip().upper() == id_buscar), None)
        if encontrada:
            imprimir_comprobante_ascii(encontrada)
        else:
            print(f"\n[!] No se encontró ningún registro con el ID '{id_buscar}'.")
    else:
        if not todas:
            print("\nNo hay PQRS registradas aún.")
        else:
            print(f"\nTotal de PQRS encontradas: {len(todas)}")
            for p in todas:
                print(
                    f"  - [{p['id']}] {p['tipo_solicitud']} | Estado: {p['estado_peticion']} | "
                    f"Mascota: {p['tipo_mascota']} | Campus: {p['campus_relacionado']}"
                )
            ver = ValidarEnteroRango("\n¿Desea ver el comprobante de algún ID? (1. Sí / 2. No): ", 1, 2)
            if ver == 1:
                id_buscar = ValidarTexto("Ingrese el ID del radicado: ").upper()
                encontrada = next((p for p in todas if str(p.get("id", "")).strip().upper() == id_buscar), None)
                if encontrada:
                    imprimir_comprobante_ascii(encontrada)
                else:
                    print(f"\n[!] No se encontró el radicado '{id_buscar}'.")

    input("Presione Enter para continuar...")


def actualizar_estado_pqrs():
    limpiar_pantalla
    
