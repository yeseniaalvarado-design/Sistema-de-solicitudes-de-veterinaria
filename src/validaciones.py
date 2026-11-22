import re
from datetime import datetime, timedelta


# ==========================================
# FUNCIONES GENERALES (MENÚS Y ENTRADAS)
# ==========================================

def ValidarEntero(mensaje):
    """Valida el ingreso de un número entero sin generar errores por texto."""
    while True:
        try:
            return int(input(mensaje))
        except ValueError:
            print("Debe ingresar un numero entero, no aceptamos Caracteres!!!")


def ValidarFlotante(mensaje):
    """Valida el ingreso de un número decimal o entero."""
    while True:
        try:
            return float(input(mensaje))
        except ValueError:
            print("Debe ingresar un numero decimal o entero, no aceptamos Caracteres!!!")


def ValidarTexto(mensaje):
    """Valida que el texto no esté vacío ni compuesto solo por espacios."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("El campo no puede estar vacio. Por favor ingrese el texto!")


def ValidarEnteroRango(mensaje, minimo, maximo):
    """Valida un número entero dentro de un rango inclusivo [minimo, maximo]."""
    while True:
        try:
            valor = int(input(mensaje))
            if minimo <= valor <= maximo:
                return valor
            print(f"Opcion fuera de rango. Debe ingresar un numero entre {minimo} y {maximo}!")
        except ValueError:
            print("Debe ingresar un numero entero, no aceptamos Caracteres!!!")


def ValidarOpcionTexto(mensaje, opciones_validas):
    """
    Valida que la entrada corresponda a una opción permitida (sin importar mayúsculas/minúsculas)
    y retorna el valor canónico tal como está definido en opciones_validas.
    """
    mapa_opciones = {opc.lower(): opc for opc in opciones_validas}
    while True:
        entrada = input(mensaje).strip().lower()
        if entrada in mapa_opciones:
            return mapa_opciones[entrada]
        print(f"Opcion no valida. Las opciones permitidas son: {', '.join(opciones_validas)}")


# ==========================================
# CONSTANTES DE DOMINIO DEL SISTEMA
# ==========================================

TIPOS_DOCUMENTO = {
    "1": ("Cédula de ciudadanía", "CC"),
    "2": ("Tarjeta de identidad", "TI"),
    "3": ("Cédula de extranjería", "CE"),
    "4": ("Pasaporte", "PP"),
    "5": ("NIT", "NIT"),
    "CC": ("Cédula de ciudadanía", "CC"),
    "TI": ("Tarjeta de identidad", "TI"),
    "CE": ("Cédula de extranjería", "CE"),
    "PP": ("Pasaporte", "PP"),
    "NIT": ("NIT", "NIT"),
}

TIPOS_TELEFONO = ["Celular", "Fijo", "Corporativo", "Otro"]
TIPOS_SOLICITUD = ["Petición", "Queja", "Reclamo", "Sugerencia"]
CANALES_RECEPCION = [
    "Presencial",
    "Correo electrónico",
    "Página web",
    "Teléfono",
    "Redes sociales",
    "Otro",
]
TIPOS_MASCOTA = ["Perro", "Gato", "Otro"]

CAMPUS_UDEA = [
    "Campus Medellín - Ciudad Universitaria",
    "Campus Medellín - Ciudadela Robledo",
    "Campus en el Área de la salud",
    "Campus Medellín - Sede de Posgrado",
    "Campus Medellín - Edificio San Ignacio",
    "Campus Medellín - Antigua Escuela de Derecho",
    "Campus Medellín - Edificio Antioquia",
    "Campus Medellín - Casas Patrimoniales",
    "Campus Medellín - Edificio de Extensión",
]

ESTADOS_PQRS = ["Registrada", "En proceso", "Solucionada"]
TRANSICIONES_ESTADO = {
    "Registrada": ["En proceso"],
    "En proceso": ["Solucionada"],
    "Solucionada": [],
}


# ==========================================
# VALIDACIONES DEL SOLICITANTE
# ==========================================

def ValidarNombreCompleto(mensaje="Ingrese el nombre completo: "):
    """
    3 a 100 caracteres; solo letras, espacios, tildes (á, é, í, ó, ú, ñ),
    apóstrofes (') y guiones (-). No permite números ni otros símbolos.
    """
    patron = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ'\- ]+$")
    while True:
        nombre = input(mensaje).strip()
        if not nombre:
            print("El nombre completo es obligatorio.")
            continue
        if not (3 <= len(nombre) <= 100):
            print("El nombre completo debe tener entre 3 y 100 caracteres.")
            continue
        if not patron.match(nombre):
            print("El nombre solo permite letras, espacios, tildes, ñ, apóstrofes (') o guiones (-). No se permiten números.")
            continue
        return nombre


def ValidarTipoDocumento(mensaje="Seleccione el tipo de documento (CC, TI, CE, PP, NIT): "):
    """Retorna el código normalizado ('CC', 'TI', 'CE', 'PP', 'NIT')."""
    while True:
        print("Tipos de documento: 1. CC | 2. TI | 3. CE | 4. PP | 5. NIT")
        entrada = input(mensaje).strip().upper()
        if entrada in TIPOS_DOCUMENTO:
            return TIPOS_DOCUMENTO[entrada][1]
        print("Tipo de documento no válido. Use CC, TI, CE, PP o NIT.")


def ValidarNumeroDocumento(mensaje="Ingrese el número de documento: "):
    """Entre 3 y 15 dígitos, solo números."""
    while True:
        doc = input(mensaje).strip()
        if not doc:
            print("El número de documento es obligatorio.")
            continue
        if not doc.isdigit():
            print("El número de documento solo debe contener números.")
            continue
        if not (3 <= len(doc) <= 15):
            print("El número de documento debe tener entre 3 y 15 dígitos.")
            continue
        return doc


def ValidarTipoTelefono(mensaje="Seleccione el tipo de teléfono: "):
    """Celular, Fijo, Corporativo, Otro."""
    return ValidarOpcionTexto(mensaje, TIPOS_TELEFONO)


def ValidarTelefonoContacto(mensaje="Ingrese el teléfono de contacto (10 dígitos): "):
    """Exactamente 10 dígitos numéricos, sin letras ni caracteres especiales."""
    while True:
        telefono = input(mensaje).strip()
        if not telefono:
            print("El teléfono de contacto es obligatorio.")
            continue
        if not telefono.isdigit() or len(telefono) != 10:
            print("El teléfono de contacto debe tener exactamente 10 dígitos numéricos.")
            continue
        return telefono


def ValidarCorreoElectronico(mensaje="Ingrese el correo electrónico: "):
    """
    Máximo 254 caracteres, estructura correo@dominio.com, un único '@'
    y dominio válido con extensión.
    """
    patron = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    while True:
        correo = input(mensaje).strip()
        if not correo:
            print("El correo electrónico es obligatorio.")
            continue
        if len(correo) > 254:
            print("El correo electrónico no puede superar los 254 caracteres.")
            continue
        if correo.count("@") != 1 or not patron.match(correo):
            print("Formato de correo inválido. Debe tener un único '@' y un dominio válido (ej. usuario@correo.com).")
            continue
        return correo


def ValidarDireccion(mensaje="Ingrese la dirección (opcional, Enter para omitir): "):
    """
    Opcional. Si se ingresa, longitud entre 5 y 200 caracteres; permite letras,
    números y caracteres comunes de dirección (#, -, ., / y espacios).
    """
    patron = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ#\-./ ]+$")
    while True:
        direccion = input(mensaje).strip()
        if direccion == "":
            return ""
        if not (5 <= len(direccion) <= 200):
            print("La dirección debe tener entre 5 y 200 caracteres.")
            continue
        if not patron.match(direccion):
            print("La dirección contiene caracteres no permitidos. Solo se admiten letras, números, espacios y #, -, ., /.")
            continue
        return direccion


# ==========================================
# VALIDACIONES DE LA PQRS, FECHAS Y ESTADOS
# ==========================================

def ValidarTipoSolicitud(mensaje="Ingrese el tipo de solicitud (Petición, Queja, Reclamo, Sugerencia): "):
    return ValidarOpcionTexto(mensaje, TIPOS_SOLICITUD)


def ValidarFechaRadicacion(mensaje="Ingrese la fecha de radicación (YYYY-MM-DD o YYYY-MM-DD HH:MM, Enter para fecha/hora actual): "):
    """
    Retorna un objeto datetime válido y que no sea futuro respecto al momento actual.
    """
    formatos = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]
    while True:
        entrada = input(mensaje).strip()
        ahora = datetime.now()
        if entrada == "":
            return ahora

        fecha_dt = None
        for fmt in formatos:
            try:
                fecha_dt = datetime.strptime(entrada, fmt)
                break
            except ValueError:
                continue

        if fecha_dt is None:
            print("Formato de fecha inválido. Use AAAA-MM-DD o AAAA-MM-DD HH:MM.")
            continue

        if fecha_dt > ahora:
            print("La fecha de radicación no puede ser una fecha futura.")
            continue

        return fecha_dt


def CalcularFechaMaximaRespuesta(fecha_registro, dias_plazo=30):
    """Calcula la fecha máxima de respuesta: fecha de registro + días calendario (30 por defecto)."""
    return fecha_registro + timedelta(days=dias_plazo)


def ValidarCanalRecepcion(mensaje="Ingrese el canal de recepción: "):
    return ValidarOpcionTexto(mensaje, CANALES_RECEPCION)


def ValidarAsuntoTitulo(mensaje="Ingrese el asunto o título de la PQRS: "):
    """Entre 5 y 150 caracteres; letras, números y puntuación básica."""
    patron = re.compile(r"^[A-Za-z0-9ÁÉÍÓÚáéíóúÑñ.,;:¿?¡!()\"'\- ]+$")
    while True:
        asunto = input(mensaje).strip()
        if not asunto:
            print("El asunto o título es obligatorio.")
            continue
        if not (5 <= len(asunto) <= 150):
            print("El asunto o título debe tener entre 5 y 150 caracteres.")
            continue
        if not patron.match(asunto):
            print("El asunto contiene caracteres no permitidos.")
            continue
        return asunto


def ValidarDescripcionDetallada(mensaje="Ingrese la descripción detallada de la solicitud: "):
    """Obligatoria, entre 20 y 2000 caracteres, sin quedar vacía ni solo con espacios."""
    while True:
        descripcion = input(mensaje).strip()
        if not descripcion:
            print("La descripción detallada es obligatoria y no puede estar vacía.")
            continue
        if not (20 <= len(descripcion) <= 2000):
            print("La descripción detallada debe tener entre 20 y 2000 caracteres.")
            continue
        return descripcion


def ValidarTipoMascota(mensaje="Ingrese el tipo de mascota (Perro, Gato, Otro): "):
    return ValidarOpcionTexto(mensaje, TIPOS_MASCOTA)


def ValidarCampusRelacionado(mensaje="Seleccione el campus relacionado: "):
    while True:
        print("\nCampus UdeA disponibles:")
        for idx, campus in enumerate(CAMPUS_UDEA, start=1):
            print(f"  {idx}. {campus}")
        opcion = input(mensaje).strip()

        if opcion.isdigit():
            indice = int(opcion) - 1
            if 0 <= indice < len(CAMPUS_UDEA):
                return CAMPUS_UDEA[indice]

        for campus in CAMPUS_UDEA:
            if opcion.lower() == campus.lower():
                return campus

        print("Campus no válido. Seleccione un número de la lista o el nombre exacto del campus.")


def ValidarTransicionEstado(estado_actual, nuevo_estado):
    """
    Valida que el cambio de estado siga el flujo permitido:
    Registrada -> En proceso -> Solucionada.
    """
    permitidos = TRANSICIONES_ESTADO.get(estado_actual, [])
    return nuevo_estado in permitidos
```[cite: 6, 7, 8, 9, 12]

### Ajustes que se hicieron en este archivo
* **Nombre completo:** Se valida longitud de 3 a 100 caracteres y se restringe a letras, tildes, `ñ`, espacios, `'` y `-` (bloqueando números y otros símbolos)[cite: 6].
* **Documento y teléfono:** Se normalizan los tipos de documento a `"CC"`, `"TI"`, `"CE"`, `"PP"` y `"NIT"`[cite: 7]; se valida documento numérico de 3 a 15 dígitos[cite: 7]; se valida tipo de teléfono (`Celular`, `Fijo`, `Corporativo`, `Otro`)[cite: 7] y teléfono de 10 dígitos numéricos[cite: 7].
* **Correo y dirección:** Correo con límite de 254 caracteres, un único `@` y dominio válido[cite: 7]; dirección opcional que, si se escribe, exige entre 5 y 200 caracteres y caracteres comunes de dirección (`#`, `-`, `.`, `/`)[cite: 7].
* **Fecha, plazo y estados:** Se valida que la fecha de radicación use `datetime` y no sea futura[cite: 8], se incluye `CalcularFechaMaximaRespuesta` con el plazo de 30 días[cite: 9] y se restringen los cambios de estado al flujo `Registrada` -> `En proceso` -> `Solucionada`[cite: 9].
