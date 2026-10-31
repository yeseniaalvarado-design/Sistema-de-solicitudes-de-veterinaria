import os
import sys
from datetime import datetime, timedelta
from validaciones import (
    validar_nombre, validar_tipo_documento, validar_numero_documento,
    validar_tipo_telefono, validar_telefono, validar_correo,
    validar_direccion, validar_tipo_solicitud, validar_canal_recepcion,
    validar_asunto, validar_descripcion, validar_tipo_mascota, validar_campus
)
from archivos import asegurar_existencia_archivos, obtener_siguiente_id, guardar_pqrs, obtener_todas_pqrs
from reportes import (
    calcular_promedio_dias_respuesta, estadisticas_por_mascota,
    estadisticas_por_canal, estadisticas_por_campus,
    estadisticas_efectividad_estados, alertas_vencimiento_plazo
)

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def autenticar_usuario():
    """Módulo de Autenticación (Login) con bloqueo tras 3 intentos fallidos."""
    asegurar_existencia_archivos()
    ruta_usuarios = os.path.join(os.path.dirname(__file__), '..', 'Data', 'Usuarios.txt')

    intentos = 3
    while intentos > 0:
        limpiar_pantalla()
        print("==========================================================")
        print("          PQRPet - GESTIÓN DE PQRS (VETERINARIA)          ")
        print("==========================================================")
        print("Por favor ingrese sus credenciales de acceso:")

        usuario = input("1. Ingrese Usuario: ").strip()
        password = input("2. Ingrese Clave   : ").strip()

        encontrado = False
        if os.path.exists(ruta_usuarios):
            with open(ruta_usuarios, 'r', encoding='utf-8') as f:
                for linea in f:
                    partes = linea.strip().split('|')
                    if len(partes) >= 2 and partes[0] == usuario and partes[1] == password:
                        encontrado = True
                        break

        if encontrado:
            print("\n¡Autenticación exitosa! Bienvenido al sistema.")
            input("Presione Enter para continuar...")
            return usuario
        else:
            intentos -= 1
            print(f"\n[!] Credenciales incorrectas. Te quedan {intentos} intentos.")
            input("Presione Enter para intentar de nuevo...")

        if intentos == 0:
            print("\n[X] Acceso bloqueado temporalmente por seguridad (3 intentos fallidos).")
            print("Saliendo del sistema...")
            sys.exit()

def imprimir_comprobante_ascii(datos):
    """Genera e imprime el comprobante de radicado en formato ASCII de ancho fijo de 120 caracteres."""
    borde = "+" + "-" * 118 + "+"

    print("\n" + borde)
    print(f"| {'COMPROBANTE DE RADICACIÓN DE PQRS - MEPEGA UDEA'.center(116)} |")
    print(borde)
    print(f"| ID de Registro   : {datos['id']:<97} |")
    print(f"| Tipo de Solicitud: {datos['tipo_solicitud']:<97} |")
    print(f"| Fecha Radicación : {datos['fecha_radicacion']:<97} |")
    print(f"| Fecha Máx Resp.  : {datos['fecha_maxima_respuesta']:<97} |")
    print(f"| Estado Inicial   : {datos['estado_peticion']:<97} |")
    print(f"| Usuario Registra : {datos['usuario_registra']:<97} |")
    print("|" + "-" * 118 + "|")
    print(f"| {'DATOS DEL SOLICITANTE'.ljust(116)} |")
    print(f"| Nombre Completo  : {datos['nombre_completo']:<97} |")
    print(f"| Documento        : {datos['tipo_documento']} - {datos['numero_documento']:<89} |")
    print(f"| Teléfono         : [{datos['tipo_telefono']}] {datos['telefono_contacto']:<82} |")
    print(f"| Correo Electrónico: {datos['correo_electronico']:<95} |")
    print(f"| Dirección        : {datos.get('direccion', 'N/A'):<97} |")
    print("|" + "-" * 118 + "|")
    print(f"| {'CLASIFICACIÓN Y DETALLES'.ljust(116)} |")
    print(f"| Canal Recepción  : {datos['canal_recepcion']:<97} |")
    print(f"| Tipo de Mascota  : {datos['tipo_mascota']:<97} |")
    print(f"| Campus UdeA      : {datos['campus_relacionado']:<97} |")
    print(f"| Asunto           : {datos['asunto_titulo']:<97} |")
    print(borde + "\n")

def registrar_nueva_pqrs(usuario_activo):
    limpiar_pantalla()
    print("--- REGISTRO DE NUEVA PQRS ---")

    ## Tipos de solicitud.  ##
    print("\nTipos permitidos: Petición, Queja, Reclamo, Sugerencia")
    tipo_solicitud = input("Ingrese tipo de solicitud: ").strip().capitalize()
    if not validar_tipo_solicitud(tipo_solicitud):
        print("[!] Tipo de solicitud no válido.")
        input("Presione Enter para volver...")
        return

    ## Datos del solicitante.  ##
    nombre = input("Nombre completo: ").strip()
    if not validar_nombre(nombre):
        print("[!] Nombre inválido (debe tener entre 3 y 100 caracteres y solo letras).")
        input("Presione Enter...")
        return

    t_doc = input("Tipo de documento (CC, TI, CE, PP, NIT): ").strip().upper()
    if not validar_tipo_documento(t_doc):
        print("[!] Tipo de documento no válido.")
        input("Presione Enter...")
        return

    n_doc = input("Número de documento (3 a 15 dígitos): ").strip()
    if not validar_numero_documento(n_doc):
        print("[!] Número de documento inválido.")
        input("Presione Enter...")
        return

    t_tel = input("Tipo de teléfono (Celular, Fijo, Corporativo, Otro): ").strip().capitalize()
    if not validar_tipo_telefono(t_tel):
        print("[!] Tipo de teléfono no válido.")
        input("Presione Enter...")
        return

    tel = input("Teléfono de contacto (10 dígitos): ").strip()
    if not validar_telefono(tel):
        print("[!] Teléfono inválido (deben ser exactamente 10 dígitos).")
        input("Presione Enter...")
        return

    correo = input("Correo electrónico: ").strip()
    if not validar_correo(correo):
        print("[!] Correo electrónico inválido.")
        input("Presione Enter...")
        return

    direccion = input("Dirección (Opcional, Enter para omitir): ").strip()
    if not direccion:
        direccion = "N/A"
    elif not validar_direccion(direccion):
        print("[!] Dirección inválida.")
        input("Presione Enter...")
        return

    ## Información de la PQRS.  ##
    canal = input("Canal de recepción (Presencial, Correo electrónico, Página web, Teléfono, Redes sociales, Otro): ").strip()
    if not validar_canal_recepcion(canal):
        print("[!] Canal de recepción no válido.")
        input("Presione Enter...")
        return

    asunto = input("Asunto o título (5 a 150 caracteres): ").strip()
    if not validar_asunto(asunto):
        print("[!] Asunto inválido.")
        input("Presione Enter...")
        return

    descripcion = input("Descripción detallada (mínimo 20 caracteres): ").strip()
    if not validar_descripcion(descripcion):
        print("[!] Descripción muy corta o vacía.")
        input("Presione Enter...")
        return

    mascota = input("Tipo de mascota (Perro, Gato, Otro): ").strip().capitalize()
    if not validar_tipo_mascota(mascota):
        print("[!] Tipo de mascota inválido.")
        input("Presione Enter...")
        return

    campus = input("Campus relacionado UdeA: ").strip()
    if not validar_campus(campus):
        print("[!] Campus no válido.")
        input("Presione Enter...")
        return

    id_consecutivo = obtener_siguiente_id(tipo_solicitud)
    prefijo = tipo_solicitud[:3].upper()
    id_formateado = f"{prefijo}-{id_consecutivo:03d}"

    fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fecha_maxima = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

    datos_pqrs = {
        'id': id_formateado,
        'nombre_completo': nombre,
        'tipo_documento': t_doc,
        'numero_documento': n_doc,
        'tipo_telefono': t_tel,
        'telefono_contacto': tel,
        'correo_electronico': correo,
        'direccion': direccion,
        'tipo_solicitud': tipo_solicitud,
        'fecha_radicacion': fecha_hoy,
        'canal_recepcion': canal,
        'asunto_titulo': asunto,
        'descripcion_detallada': descripcion,
        'tipo_mascota': mascota,
        'campus_relacionado': campus,
        'fecha_maxima_respuesta': fecha_maxima,
        'estado_peticion': 'Registrada',
        'usuario_registra': usuario_activo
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
    print("--- CONSULTAR REGISTROS DE PQRS ---")
    id_buscar = input("Ingrese el ID del radicado a buscar (ej: PET-001): ").strip().upper()

    todas = obtener_todas_pqrs()
    encontrada = None
    for p in todas:
        if p['id'] == id_buscar:
            encontrada = p
            break

    if encontrada:
        imprimir_comprobante_ascii(encontrada)
    else:
        print(f"\n[!] No se encontró ningún registro con el ID '{id_buscar}'.")

    input("Presione Enter para continuar...")

def actualizar_estado_pqrs():
    limpiar_pantalla()
    print("--- ACTUALIZAR ESTADO DE PQRS ---")
    id_buscar = input("Ingrese el ID del radicado a actualizar (ej: QJA-001): ").strip().upper()

    todas = obtener_todas_pqrs()
    encontrada = None
    for p in todas:
        if p['id'] == id_buscar:
            encontrada = p
            break

    if not encontrada:
        print(f"\n[!] Radicado '{id_buscar}' no encontrado.")
        input("Presione Enter...")
        return

    print(f"\nEstado actual: {encontrada['estado_peticion']}")
    print("Flujo permitido: Registrada -> En proceso -> Solucionada")
    nuevo_estado = input("Ingrese el nuevo estado: ").strip().capitalize()

    if nuevo_estado not in ['Registrada', 'En proceso', 'Solucionada']:
        print("[!] Estado no válido.")
        input("Presione Enter...")
        return

    actual = encontrada['estado_peticion']
    if actual == 'Solucionada':
        print("[!] Una PQRS 'Solucionada' no puede cambiar de estado.")
        input("Presione Enter...")
        return
    if actual == 'En proceso' and nuevo_estado == 'Registrada':
        print("[!] Una solicitud 'En proceso' no puede devolverse a 'Registrada'.")
        input("Presione Enter...")
        return

    archivo_ruta = os.path.join(os.path.dirname(__file__), '..', 'Data', f"{encontrada['tipo_solicitud']}.txt")
    if os.path.exists(archivo_ruta):
        with open(archivo_ruta, 'r', encoding='utf-8') as f:
            lineas = f.readlines()

        with open(archivo_ruta, 'w', encoding='utf-8') as f:
            for linea in lineas:
                partes = linea.strip().split('|')
                if partes[0] == id_buscar:
                    partes[16] = nuevo_estado  
                    linea = "|".join(partes) + "\n"
                f.write(linea)

        print(f"\n[OK] Estado actualizado exitosamente a '{nuevo_estado}'.")
    else:
        print("[!] No se encontró el archivo de datos.")

    input("Presione Enter para continuar...")

def mostrar_estadisticas():
    limpiar_pantalla()
    print("==========================================================")
    print("               MÓDULO DE ESTADÍSTICAS PQRPet              ")
    print("==========================================================")

    promedio_dias = calcular_promedio_dias_respuesta()
    print(f"\n1. Promedio de días de respuesta (Estadística Obligatoria): {promedio_dias} días")

    print("\n2. Distribución por tipo de mascota:")
    for mascota, cant in estadisticas_por_mascota().items():
        print(f"   - {mascota}: {cant}")

    print("\n3. Proporción por canal de recepción:")
    for canal, cant in estadisticas_por_canal().items():
        print(f"   - {canal}: {cant}")

    print("\n4. Distribución por Campus UdeA:")
    for campus, cant in estadisticas_por_campus().items():
        print(f"   - {campus}: {cant}")

    print("\n5. Efectividad por estado:")
    for estado, cant in estadisticas_efectividad_estados().items():
        print(f"   - {estado}: {cant}")

    alertas = alertas_vencimiento_plazo()
    print("\n6. Alertas de Vencimiento:")
    print(f"   - Vencidas (> 30 días): {alertas['Vencidas']}")
    print(f"   - Próximas a vencer (<= 5 días): {alertas['Proximas_a_vencer']}")

    input("\nPresione Enter para volver al menú principal...")

def main():
    usuario_activo = autenticar_usuario()

    while True:
        limpiar_pantalla()
        print("==========================================================")
        print("        PQRPet - GESTIÓN DE SOLICITUDES VETERINARIAS       ")
        print("==========================================================")
        print(f"Usuario activo: {usuario_activo}")
        print("----------------------------------------------------------")
        print("1. Registrar PQRS")
        print("2. Consultar PQRS")
        print("3. Registrar Cambio en PQRS (Actualizar Estado)")
        print("4. Estadísticas")
        print("5. Salir")
        print("==========================================================")

        opcion = input("Seleccione una opción (1-5): ").strip()

        if opcion == '1':
            registrar_nueva_pqrs(usuario_activo)
        elif opcion == '2':
            consultar_pqrs()
        elif opcion == '3':
            actualizar_estado_pqrs()
        elif opcion == '4':
            mostrar_estadisticas()
        elif opcion == '5':
            print("\n¡Gracias por utilizar el sistema PQRPet! Saliendo...")
            sys.exit()
        else:
            print("\n[!] Opción inválida. Seleccione entre 1 y 5.")
            input("Presione Enter para continuar...")

if __name__ == "__main__":
    main()
  
