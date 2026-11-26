"""Programa principal del gestor de PQRS PQRPet (MEPEGA - UdeA).

Para ejecutarlo, desde la carpeta del proyecto:  python src/main.py

Flujo del programa:
1. Inicio de sesión obligatorio (máximo 3 intentos, luego bloqueo temporal).
2. Menú principal: registrar, consultar, cambiar estado, estadísticas y salir.
"""

import os
import time
import datetime
from getpass import getpass

from validaciones import (
    TIPOS_DOCUMENTO, TIPOS_TELEFONO, TIPOS_SOLICITUD, CANALES_RECEPCION,
    TIPOS_MASCOTA, CAMPUS_UDEA, ESTADOS, PERFILES_SOLICITANTE,
    validar_nombre, validar_numero_documento, validar_telefono, validar_correo,
    validar_direccion, validar_asunto, validar_descripcion,
    validar_fecha_radicacion, validar_numero_id, validar_cambio_estado,
    pedir_dato, elegir_opcion,
)
from archivos import (
    PLAZO_RESPUESTA_DIAS, FORMATO_FECHA, CARPETA_REPORTES,
    asegurar_archivos, leer_usuarios, leer_pqrs, leer_todas_pqrs,
    siguiente_id, buscar_pqrs, guardar_pqrs, actualizar_pqrs,
    guardar_texto, exportar_consolidado,
)
from radicado import formatear_id, mostrar_radicado, guardar_radicado
from reportes import (por_estado, activas, mas_antiguas, proximas_a_vencer,
                      generar_reporte)
from graficas import generar_graficas


MAXIMO_INTENTOS = 3
SEGUNDOS_BLOQUEO = 30   # Tiempo de bloqueo elegido por el equipo

LOGO = r"""
          ____   ___  ____  ____      _
         |  _ \ / _ \|  _ \|  _ \ ___| |_
         | |_) | | | | |_) | |_) / _ \ __|
         |  __/| |_| |  _ <|  __/  __/ |_
         |_|    \__\_\_| \_\_|   \___|\__|
"""


# ---------------------------------------------------------------------------
# Funciones generales de pantalla
# ---------------------------------------------------------------------------

def limpiar_pantalla():
    """Limpia la consola ('cls' en Windows, 'clear' en Mac/Linux)."""
    if os.name == 'nt':
        os.system('cls')
    else:
        os.system('clear')


def encabezado(titulo):
    """Limpia la pantalla y muestra el logo con el título de la sección."""
    limpiar_pantalla()
    print(LOGO)
    print('    Bienvenido a PQRPet - Gestión de PQRS de MEPEGA')
    print('=' * 60)
    print(titulo.center(60))
    print('=' * 60)


def pausar():
    """Espera a que el usuario presione Enter."""
    input('\nPresione Enter para continuar...')


def confirmar(mensaje):
    """Pregunta S/N y retorna True si el usuario responde S."""
    respuesta = input(mensaje + ' (S/N): ').strip().upper()
    while respuesta not in ['S', 'N']:
        respuesta = input('   Escriba S o N: ').strip().upper()
    return respuesta == 'S'


def fecha_actual_texto():
    """Retorna la fecha y hora actual como texto AAAA-MM-DD HH:MM:SS."""
    return datetime.datetime.now().strftime(FORMATO_FECHA)


# ---------------------------------------------------------------------------
# Módulo de autenticación (login)
# ---------------------------------------------------------------------------

def bloquear_pantalla(segundos):
    """Bloquea el sistema mostrando la cuenta regresiva en pantalla."""
    for restante in range(segundos, 0, -1):
        encabezado('ACCESO BLOQUEADO')
        print(f'\n   [X] Se superaron los {MAXIMO_INTENTOS} intentos permitidos.')
        print(f'   Podrá intentar de nuevo en {restante} segundos...')
        time.sleep(1)


def iniciar_sesion():
    """Pide usuario (o correo) y contraseña. Retorna el usuario o None si cancela."""
    intentos = 0

    while True:
        encabezado('INICIO DE SESIÓN')
        print('Por favor ingrese sus credenciales (escriba 0 para cancelar)\n')
        dato = input('   1. Usuario o correo institucional: ').strip()
        if dato == '0':
            return None
        clave = getpass('   2. Contraseña (no se muestra al escribir): ')

        # Se buscan los usuarios activos que coincidan con los datos
        encontrados = [u for u in leer_usuarios()
                       if (u['usuario'] == dato or u['correo_institucional'] == dato.lower())
                       and u['contrasena'] == clave and u['estado'] == 'Activo']

        if len(encontrados) > 0:
            usuario = encontrados[0]
            print(f'\n   [OK] Bienvenido(a), {usuario["nombre_completo"]} ({usuario["rol"]}).')
            pausar()
            return usuario

        intentos = intentos + 1
        print(f'\n   [!] Credenciales incorrectas. Intentos restantes: '
              f'{MAXIMO_INTENTOS - intentos}')
        pausar()

        if intentos == MAXIMO_INTENTOS:
            bloquear_pantalla(SEGUNDOS_BLOQUEO)
            intentos = 0


# ---------------------------------------------------------------------------
# 1. Registrar PQRS
# ---------------------------------------------------------------------------

def pedir_fecha_radicacion():
    """Pide la fecha de radicación. Si se presiona Enter se usa la fecha de hoy."""
    hoy = datetime.date.today().strftime('%Y-%m-%d')
    texto = input(f'Fecha de radicación AAAA-MM-DD (Enter = hoy {hoy}): ').strip()
    if texto == '':
        return hoy
    while not validar_fecha_radicacion(texto):
        print('   [!] Fecha inválida o futura. Use el formato AAAA-MM-DD.')
        texto = input('Fecha de radicación AAAA-MM-DD: ').strip()
        if texto == '':
            return hoy
    return texto


def pedir_direccion():
    """Pide la dirección (opcional). Si se deja vacía se guarda N/A."""
    texto = input('Dirección (opcional, Enter para omitir): ').strip()
    while texto != '' and not validar_direccion(texto):
        print('   [!] Dirección inválida: 5 a 200 caracteres; letras, números y # - . /')
        texto = input('Dirección (opcional, Enter para omitir): ').strip()
    if texto == '':
        return 'N/A'
    return texto


def registrar_pqrs(usuario):
    """Pide y valida todos los datos de una PQRS, la guarda y genera el radicado."""
    encabezado('1. REGISTRAR PQRS')

    print('\n--- TIPO DE SOLICITUD ---')
    tipo = elegir_opcion('Tipo de solicitud:', TIPOS_SOLICITUD)

    print('\n--- DATOS DEL SOLICITANTE ---')
    nombre = pedir_dato('Nombre completo: ', validar_nombre,
                        'Solo letras, espacios, apóstrofes o guiones (3 a 100 caracteres).')
    tipo_documento = elegir_opcion('Tipo de documento:', TIPOS_DOCUMENTO)
    numero_documento = pedir_dato('Número de documento: ', validar_numero_documento,
                                  'Solo números, entre 3 y 15 dígitos.')
    tipo_telefono = elegir_opcion('Tipo de teléfono:', TIPOS_TELEFONO)
    telefono = pedir_dato('Teléfono de contacto: ', validar_telefono,
                          'Deben ser exactamente 10 dígitos.')
    correo = pedir_dato('Correo electrónico: ', validar_correo,
                        'Formato inválido. Ejemplo: usuario@correo.com')
    direccion = pedir_direccion()
    perfil = elegir_opcion('Perfil del solicitante:', PERFILES_SOLICITANTE)

    print('\n--- INFORMACIÓN DE LA PQRS ---')
    fecha_radicacion = pedir_fecha_radicacion()
    canal = elegir_opcion('Canal de recepción:', CANALES_RECEPCION)
    asunto = pedir_dato('Asunto o título: ', validar_asunto,
                        'Entre 5 y 150 caracteres (letras, números y puntuación básica).')
    descripcion = pedir_dato('Descripción detallada: ', validar_descripcion,
                             'Entre 20 y 2000 caracteres, sin el símbolo |')

    print('\n--- INFORMACIÓN RELACIONADA ---')
    mascota = elegir_opcion('Tipo de mascota:', TIPOS_MASCOTA)
    campus = elegir_opcion('Campus relacionado:', CAMPUS_UDEA)

    if not confirmar('\n¿Desea guardar la PQRS?'):
        print('   Registro cancelado. No se guardó nada.')
        pausar()
        return

    # Gestión de tiempos: fecha máxima = fecha de radicación + plazo
    ahora = datetime.datetime.now()
    fecha_rad_dt = datetime.datetime.strptime(
        fecha_radicacion + ahora.strftime(' %H:%M:%S'), FORMATO_FECHA
    )
    fecha_maxima = fecha_rad_dt + datetime.timedelta(days=PLAZO_RESPUESTA_DIAS)

    registro = {
        'id': siguiente_id(tipo),
        'nombre_completo': nombre,
        'tipo_documento': tipo_documento,
        'numero_documento': numero_documento,
        'tipo_telefono': tipo_telefono,
        'telefono_contacto': telefono,
        'correo_electronico': correo,
        'direccion': direccion,
        'tipo_solicitud': tipo,
        'fecha_radicacion': fecha_rad_dt.strftime(FORMATO_FECHA),
        'canal_recepcion': canal,
        'asunto_titulo': asunto,
        'descripcion_detallada': descripcion,
        'tipo_mascota': mascota,
        'campus_relacionado': campus,
        'fecha_maxima_respuesta': fecha_maxima.strftime(FORMATO_FECHA),
        'estado_peticion': 'Registrada',          # Valor inicial obligatorio
        'usuario_registro': usuario['usuario'],    # Usuario de la sesión
        'perfil_solicitante': perfil,
        'fecha_respuesta': 'N/A',
    }

    guardar_pqrs(registro)
    ruta = guardar_radicado(registro)

    print('\n   [OK] PQRS registrada con el número '
          + formatear_id(tipo, registro['id']))
    mostrar_radicado(registro)
    print('   Radicado guardado en: ' + os.path.abspath(ruta))
    pausar()


# ---------------------------------------------------------------------------
# 2. Consultar PQRS
# ---------------------------------------------------------------------------

def pedir_tipo_e_id():
    """Pide el tipo y el número de ID. Retorna la PQRS encontrada o None."""
    tipo = elegir_opcion('Tipo de solicitud:', TIPOS_SOLICITUD)
    numero = pedir_dato(f'Número de ID (ejemplo: 15 para {formatear_id(tipo, 15)}): ',
                        validar_numero_id, 'Debe ser un número entero mayor que 0.')
    registro = buscar_pqrs(tipo, numero)
    if registro is None:
        print(f'\n   [!] No existe la PQRS {formatear_id(tipo, numero)}.')
    return registro


def mostrar_tabla(lista_pqrs):
    """Muestra una tabla corta con las PQRS de la lista."""
    print(f'\n   {"Radicado":<12}{"Fecha radicación":<21}{"Estado":<13}'
          f'{"Fecha máxima":<21}Asunto')
    print('   ' + '-' * 110)
    for p in lista_pqrs:
        print(f'   {formatear_id(p["tipo_solicitud"], p["id"]):<12}'
              f'{p["fecha_radicacion"]:<21}{p["estado_peticion"]:<13}'
              f'{p["fecha_maxima_respuesta"]:<21}{p["asunto_titulo"][:45]}')


def consultar_radicado():
    """Busca una PQRS y la muestra como radicado."""
    encabezado('CONSULTAR UN RADICADO')
    registro = pedir_tipo_e_id()
    if registro is not None:
        mostrar_radicado(registro)
        if confirmar('¿Desea guardar el radicado en un archivo .txt?'):
            ruta = guardar_radicado(registro)
            print('   Guardado en: ' + os.path.abspath(ruta))
    pausar()


def estado_general():
    """Muestra cuántas PQRS hay de cada tipo en cada estado."""
    encabezado('ESTADO GENERAL DE LAS PQRS')
    print(f'\n   {"Tipo":<14}' + ''.join([f'{e:>14}' for e in ESTADOS]) + f'{"Total":>10}')
    print('   ' + '-' * 66)
    for tipo in TIPOS_SOLICITUD:
        lista = leer_pqrs(tipo)
        conteo = por_estado(lista)
        print(f'   {tipo:<14}' + ''.join([f'{conteo[e]:>14}' for e in ESTADOS])
              + f'{len(lista):>10}')
    pausar()


def registros_activos():
    """Muestra los registros activos (no solucionados) de un tipo."""
    encabezado('REGISTROS ACTIVOS')
    tipo = elegir_opcion('Tipo de solicitud:', TIPOS_SOLICITUD)
    lista_activas = activas(leer_pqrs(tipo))
    print(f'\n   Hay {len(lista_activas)} {tipo}(s) activas. Últimas 15 registradas:')
    mostrar_tabla(lista_activas[-15:])
    pausar()


def mas_antiguas_activas():
    """Muestra las 10 PQRS activas más antiguas de todos los tipos."""
    encabezado('PQRS ACTIVAS MÁS ANTIGUAS')
    mostrar_tabla(mas_antiguas(leer_todas_pqrs(), 10))
    pausar()


def a_punto_de_vencer():
    """Muestra las PQRS activas que están próximas a vencer."""
    encabezado('PQRS PRÓXIMAS A VENCER')
    lista = proximas_a_vencer(leer_todas_pqrs())
    if len(lista) == 0:
        print('\n   No hay PQRS próximas a vencer.')
    else:
        print(f'\n   Hay {len(lista)} PQRS próximas a vencer (se muestran máximo 20):')
        mostrar_tabla(lista[:20])
    pausar()


def menu_consultas():
    """Submenú de consultas."""
    opcion = ''
    while opcion != '6':
        encabezado('2. CONSULTAR PQRS')
        print('   1. Consultar un radicado')
        print('   2. Estado general de las PQRS')
        print('   3. Registros activos por tipo')
        print('   4. PQRS activas más antiguas')
        print('   5. PQRS próximas a vencer')
        print('   6. Volver al menú principal')
        opcion = input('\n   Seleccione una opción: ').strip()

        if opcion == '1':
            consultar_radicado()
        elif opcion == '2':
            estado_general()
        elif opcion == '3':
            registros_activos()
        elif opcion == '4':
            mas_antiguas_activas()
        elif opcion == '5':
            a_punto_de_vencer()
        elif opcion != '6':
            print('   [!] Opción inválida.')
            pausar()


# ---------------------------------------------------------------------------
# 3. Registrar cambio en PQRS (estado)
# ---------------------------------------------------------------------------

def cambiar_estado():
    """Avanza el estado de una PQRS: Registrada -> En proceso -> Solucionada."""
    encabezado('3. REGISTRAR CAMBIO EN PQRS')
    registro = pedir_tipo_e_id()
    if registro is None:
        pausar()
        return

    estado_actual = registro['estado_peticion']
    print(f'\n   PQRS {formatear_id(registro["tipo_solicitud"], registro["id"])}'
          f' - {registro["asunto_titulo"]}')
    print(f'   Estado actual: {estado_actual}')

    if estado_actual == 'Solucionada':
        print('   [!] Esta PQRS ya está solucionada y no puede cambiar de estado.')
        pausar()
        return

    # El nuevo estado es siempre el siguiente en la lista ESTADOS
    estado_nuevo = ESTADOS[ESTADOS.index(estado_actual) + 1]

    if validar_cambio_estado(estado_actual, estado_nuevo) and \
            confirmar(f'   ¿Cambiar el estado a "{estado_nuevo}"?'):
        registro['estado_peticion'] = estado_nuevo
        if estado_nuevo == 'Solucionada':
            registro['fecha_respuesta'] = fecha_actual_texto()
        actualizar_pqrs(registro)
        guardar_radicado(registro)
        print(f'\n   [OK] Estado actualizado a "{estado_nuevo}".')
        mostrar_radicado(registro)
    else:
        print('   No se realizó ningún cambio.')
    pausar()


# ---------------------------------------------------------------------------
# 4. Estadísticas y gráficas
# ---------------------------------------------------------------------------

def estadisticas():
    """Muestra el reporte de estadísticas, genera gráficas y permite exportar."""
    encabezado('4. ESTADÍSTICAS')
    print('   Calculando...')
    todas = leer_todas_pqrs()
    lineas = generar_reporte(todas)
    for linea in lineas:
        print(linea)

    if confirmar('\n¿Desea ver y guardar las gráficas estadísticas?'):
        rutas = generar_graficas(todas, mostrar=True)
        for r in rutas:
            print('   Gráfica guardada en: ' + os.path.abspath(r))

    if confirmar('\n¿Desea exportar el reporte y la base consolidada a archivos .txt?'):
        fecha = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        ruta_reporte = os.path.join(CARPETA_REPORTES, f'estadisticas_{fecha}.txt')
        guardar_texto(ruta_reporte, lineas)
        ruta_consolidado, cantidad = exportar_consolidado()
        print('   Reporte guardado en: ' + os.path.abspath(ruta_reporte))
        print(f'   Base consolidada ({cantidad} registros) en: '
              + os.path.abspath(ruta_consolidado))
    pausar()


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main():
    """Inicia sesión y muestra el menú principal hasta que el usuario salga."""
    asegurar_archivos()
    usuario = iniciar_sesion()
    if usuario is None:
        print('\nInicio de sesión cancelado. ¡Hasta pronto!')
        return

    opcion = ''
    while opcion != '5':
        encabezado('MENÚ PRINCIPAL')
        print(f'   Usuario activo: {usuario["nombre_completo"]} ({usuario["usuario"]})\n')
        print('   1. Registrar PQRS')
        print('   2. Consultar PQRS')
        print('   3. Registrar cambio en PQRS')
        print('   4. Estadísticas')
        print('   5. Salir')
        opcion = input('\n   Seleccione una opción: ').strip()

        if opcion == '1':
            registrar_pqrs(usuario)
        elif opcion == '2':
            menu_consultas()
        elif opcion == '3':
            cambiar_estado()
        elif opcion == '4':
            estadisticas()
        elif opcion == '5':
            print('\n¡Gracias por usar PQRPet! Sesión cerrada.')
        else:
            print('   [!] Opción inválida. Seleccione un número del 1 al 5.')
            pausar()


# Esta línea hace que main() solo se ejecute cuando se corre este archivo
if __name__ == '__main__':
    main()
