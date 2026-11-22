import os
import re
import sys
import time
from datetime import datetime, timedelta

try:
    from .archivos import (
        ARCHIVOS_PQRS,
        CAMPOS_PQRS,
        RUTA_DATA,
        asegurar_existencia_archivos,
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
    patron = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    while True:
        correo = input("Correo electrónico: ").strip()
        if len(correo) <= 254 and correo.count("@") == 1 and patron.match(correo):
            return correo
        print("[!] Correo inválido. Debe tener un único '@' y un dominio válido.")


def _solicitar_direccion():
    patron = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ#\-./ ]+$")
    while True:
        dir_txt = input("Dirección (opcional, Enter para omitir): ").strip()
        if dir_txt == "":
            return "N/A"
        if 5 <= len(dir_txt) <= 200 and patron.match(dir_txt):
            return dir_txt
        print("[!] Dirección inválida. Use entre 5 y 200 caracteres permitidos (#, -, ., /).")


def _solicitar_asunto():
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


def _obtener_codigo_radicado(pqrs):
    """Genera un código visible tipo PET-001 a partir del tipo y el ID numérico."""
    tipo = str(pqrs.get("tipo_solicitud", "PQR")).strip()
    prefijo = tipo[:3].upper() if tipo else "PQR"
    raw_id = str(pqrs.get("id", "")).strip()
    if raw_id.isdigit():
        return f"{prefijo}-{int(raw_id):03d}"
    return raw_id


def _coincide_id_pqrs(pqrs, criterio_busqueda):
    """Permite buscar por ID entero ('1', '001') o por código ('PET-001')."""
    criterio = str(criterio_busqueda).strip().upper()
    raw_id = str(pqrs.get("id", "")).strip().upper()
    codigo = _obtener_codigo_radicado(pqrs).upper()
    if criterio == raw_id or criterio == codigo:
        return True
    if raw_id.isdigit() and criterio.isdigit():
        return int(raw_id) == int(criterio)
    return False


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
    codigo_visible = _obtener_codigo_radicado(datos)

    lineas = [
        borde,
        _formatear_centrada_120("COMPROBANTE DE RADICACIÓN DE PQRS - PQR Pets UdeA"),
        separador,
        _formatear_centrada_120("DATOS DEL RADICADO"),
        borde,
        _formatear_linea_120(f"ID Radicado      : {codigo_visible} (Consecutivo #{datos['id']})"),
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
        nombre_limpio = str(codigo_visible).replace("/", "-")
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

    ahora = datetime.now()
    fecha_hoy = ahora.strftime("%Y-%m-%d %H:%M:%S")
    fecha_maxima = (ahora + timedelta(days=PLAZO_MAXIMO_DIAS)).strftime("%Y-%m-%d")

    datos_pqrs = {
        "id": id_consecutivo,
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
    print("1. Buscar por ID o código de radicado (ej: PET-001 o 1)")
    print("2. Listar todas las PQRS registradas")
    opcion = ValidarEnteroRango("Seleccione una opción (1-2): ", 1, 2)

    todas = obtener_todas_pqrs()
    if opcion == 1:
        id_buscar = ValidarTexto("Ingrese el ID o código del radicado a buscar: ").upper()
        encontrada = next((p for p in todas if _coincide_id_pqrs(p, id_buscar)), None)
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
                codigo = _obtener_codigo_radicado(p)
                print(
                    f"  - [{codigo} | ID {p['id']}] {p['tipo_solicitud']} | Estado: {p['estado_peticion']} | "
                    f"Mascota: {p['tipo_mascota']} | Campus: {p['campus_relacionado']}"
                )
            ver = ValidarEnteroRango("\n¿Desea ver el comprobante de algún registro? (1. Sí / 2. No): ", 1, 2)
            if ver == 1:
                id_buscar = ValidarTexto("Ingrese el ID o código del radicado: ").upper()
                encontrada = next((p for p in todas if _coincide_id_pqrs(p, id_buscar)), None)
                if encontrada:
                    imprimir_comprobante_ascii(encontrada)
                else:
                    print(f"\n[!] No se encontró el radicado '{id_buscar}'.")

    input("Presione Enter para continuar...")


def actualizar_estado_pqrs():
    limpiar_pantalla()
    print("--- ACTUALIZAR ESTADO DE PQRS (PQR Pets) ---")
    id_buscar = ValidarTexto("Ingrese el ID o código del radicado a actualizar (ej: QJA-001 o 1): ").upper()

    todas = obtener_todas_pqrs()
    encontrada = next((p for p in todas if _coincide_id_pqrs(p, id_buscar)), None)

    if not encontrada:
        print(f"\n[!] Radicado '{id_buscar}' no encontrado.")
        input("Presione Enter para continuar...")
        return

    actual = encontrada["estado_peticion"].strip()
    codigo_visible = _obtener_codigo_radicado(encontrada)
    print(f"\nRegistro: {codigo_visible} (ID {encontrada['id']})")
    print(f"Estado actual: {actual}")
    print("Flujo permitido: Registrada -> En proceso -> Solucionada")

    transiciones = {
        "Registrada": "En proceso",
        "En proceso": "Solucionada",
    }
    siguiente_estado = transiciones.get(actual)

    if not siguiente_estado:
        print("[!] Esta PQRS ya está en estado 'Solucionada' y no admite más cambios.")
        input("Presione Enter para continuar...")
        return

    confirmar = ValidarEnteroRango(
        f"¿Desea cambiar el estado de '{actual}' a '{siguiente_estado}'? (1. Sí / 2. No): ",
        1,
        2,
    )
    if confirmar != 1:
        print("Cambio cancelado.")
        input("Presione Enter para continuar...")
        return

    tipo_sol = encontrada["tipo_solicitud"]
    archivo_ruta = ARCHIVOS_PQRS.get(tipo_sol)
    if not archivo_ruta or not os.path.exists(archivo_ruta):
        print("[!] No se encontró el archivo de datos correspondiente.")
        input("Presione Enter para continuar...")
        return

    id_real = str(encontrada["id"]).strip()
    fecha_cierre = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    actualizado = False
    nuevas_lineas = []

    with open(archivo_ruta, "r", encoding="utf-8") as f:
        for linea in f:
            limpia = linea.strip()
            if not limpia:
                continue
            partes = limpia.split("|")
            if len(partes) >= len(CAMPOS_PQRS) and partes[0].strip() == id_real:
                partes[16] = siguiente_estado
                if siguiente_estado == "Solucionada":
                    if len(partes) > len(CAMPOS_PQRS):
                        partes[len(CAMPOS_PQRS)] = fecha_cierre
                    else:
                        partes.append(fecha_cierre)
                nuevas_lineas.append("|".join(partes))
                actualizado = True
            else:
                nuevas_lineas.append(limpia)

    if actualizado:
        with open(archivo_ruta, "w", encoding="utf-8") as f:
            for item in nuevas_lineas:
                f.write(item + "\n")
        print(f"\n[OK] Estado actualizado exitosamente a '{siguiente_estado}'.")
    else:
        print("\n[!] No fue posible actualizar el registro.")

    input("Presione Enter para continuar...")


def mostrar_estadisticas():
    limpiar_pantalla()
    print("==========================================================")
    print("              MÓDULO DE ESTADÍSTICAS PQR Pets             ")
    print("==========================================================")

    promedio_dias = calcular_promedio_dias_respuesta()
    print(f"\n1. Promedio de días de respuesta (valor entero): {promedio_dias} días")

    print("\n2. Distribución por tipo de mascota:")
    for mascota, cant in estadisticas_por_mascota().items():
        print(f"   - {mascota}: {cant}")

    print("\n3. Proporción por canal de recepción:")
    canales = estadisticas_por_canal()
    if not canales:
        print("   - Sin registros.")
    else:
        for canal, datos in canales.items():
            print(f"   - {canal}: {datos['cantidad']} ({datos['porcentaje']}%)")

    print("\n4. Distribución por Campus UdeA:")
    campus_stats = estadisticas_por_campus()
    if not campus_stats:
        print("   - Sin registros.")
    else:
        for campus, cant in campus_stats.items():
            print(f"   - {campus}: {cant}")

    print("\n5. Efectividad y resolución por estado:")
    for estado, datos in estadisticas_efectividad_estados().items():
        print(f"   - {estado}: {datos['cantidad']} ({datos['porcentaje']}%)")

    print("\n6. Alertas de Vencimiento:")
    alertas = alertas_vencimiento_plazo()
    print(f"   - Vencidas: {alertas['Vencidas']['cantidad']} ({alertas['Vencidas']['porcentaje']}%)")
    print(f"   - Próximas a vencer: {alertas['Proximas_a_vencer']['cantidad']} ({alertas['Proximas_a_vencer']['porcentaje']}%)")

    antiguas = obtener_pqrs_mas_antiguas()
    if antiguas:
        print("\n7. PQRS más antigua(s) registrada(s):")
        for item in antiguas:
            codigo = _obtener_codigo_radicado(item)
            print(f"   - [{codigo}] Fecha: {item['fecha_radicacion']} | Asunto: {item['asunto_titulo']}")

    input("\nPresione Enter para volver al menú principal...")


def main():
    usuario_activo = autenticar_usuario()

    while True:
        limpiar_pantalla()
        print("==========================================================")
        print("        PQR Pets - GESTIÓN DE SOLICITUDES VETERINARIAS    ")
        print("==========================================================")
        print(f"Usuario activo: {usuario_activo}")
        print("----------------------------------------------------------")
        print("1. Registrar PQRS")
        print("2. Consultar PQRS")
        print("3. Registrar Cambio en PQRS (Actualizar Estado)")
        print("4. Estadísticas")
        print("5. Salir")
        print("==========================================================")

        opcion = ValidarEnteroRango("Seleccione una opción (1-5): ", 1, 5)

        if opcion == 1:
            registrar_nueva_pqrs(usuario_activo)
        elif opcion == 2:
            consultar_pqrs()
        elif opcion == 3:
            actualizar_estado_pqrs()
        elif opcion == 4:
            mostrar_estadisticas()
        elif opcion == 5:
            print("\n¡Gracias por utilizar el sistema PQR Pets! Saliendo...")
            sys.exit()


if __name__ == "__main__":
    main()
