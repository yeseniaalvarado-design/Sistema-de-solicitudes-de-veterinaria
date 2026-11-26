# Manual de Usuario - PQRPet

<img src="../images/logo_pqrpet.png" alt="Logo PQRPet" width="200px">

PQRPet es el gestor de PQRS (Peticiones, Quejas, Reclamos y Sugerencias) de MEPEGA para la atención de perros y gatos en la Universidad de Antioquia. Funciona en la consola (terminal) y guarda la información en archivos de texto dentro de la carpeta `data/`.

---

## 1. Requisitos

* Python 3 instalado.
* La librería matplotlib para las gráficas (se instala una sola vez con `pip install matplotlib`).
* La carpeta del proyecto completa, con las carpetas `src/` y `data/`.

## 2. Cómo iniciar el programa

1. Abra una terminal en la carpeta del proyecto (en Visual Studio Code: *Terminal → Nueva terminal*).
2. Escriba:

```
python src/main.py
```

> Si en Windows `python` no funciona, pruebe con `py src/main.py`.

---

## 3. Inicio de sesión

El inicio de sesión es obligatorio antes de ver el menú.

1. **Usuario o correo institucional:** escriba su usuario (por ejemplo `admin_udea`) o su correo (por ejemplo `admin_udea@udea.edu.co`).
2. **Contraseña:** escríbala y presione Enter. Por seguridad **no se ve mientras se escribe**.
3. Si quiere cancelar, escriba `0` en el usuario.

**Intentos fallidos:** después de **3 intentos incorrectos** la pantalla se bloquea **30 segundos** y muestra la cuenta regresiva. Al terminar, puede intentar de nuevo.

Los usuarios autorizados están en `data/Usuarios.txt` con el formato:

```
usuario|nombre_completo|correo_institucional|contrasena|rol|estado
```

Solo pueden entrar los usuarios con estado `Activo`. Para agregar un usuario, agregue una línea nueva en ese archivo.

---

## 4. Menú principal

```
   1. Registrar PQRS
   2. Consultar PQRS
   3. Registrar cambio en PQRS
   4. Estadísticas
   5. Salir
```

Escriba el número de la opción y presione Enter.

---

## 5. Registrar PQRS (opción 1)

El programa pide los datos uno por uno. **Si un dato está mal, muestra el error y lo vuelve a pedir**, así que no se pierde lo que ya escribió.

En los campos con opciones fijas (tipo de solicitud, tipo de documento, canal, mascota, campus, etc.) aparece una lista numerada: solo escriba el número.

| Dato | Regla |
|---|---|
| Tipo de solicitud | Petición, Queja, Reclamo o Sugerencia |
| Nombre completo | 3 a 100 caracteres. Solo letras, espacios, tildes, ñ, apóstrofe (') o guion (-) |
| Tipo de documento | CC, TI, CE, PP o NIT |
| Número de documento | Solo números, de 3 a 15 dígitos |
| Tipo de teléfono | Celular, Fijo, Corporativo u Otro |
| Teléfono | Exactamente 10 dígitos |
| Correo electrónico | Formato `usuario@dominio.com`, un solo @ |
| Dirección | Opcional (Enter para omitir). 5 a 200 caracteres; letras, números y `# - . /` |
| Perfil del solicitante | Estudiante, Docente, Administrativo o Ciudadano |
| Fecha de radicación | Formato `AAAA-MM-DD`, no puede ser futura. Enter = hoy |
| Canal de recepción | Presencial, Correo electrónico, Página web, Teléfono, Redes sociales u Otro |
| Asunto | 5 a 150 caracteres |
| Descripción detallada | 20 a 2000 caracteres (no se permite el símbolo `\|`) |
| Tipo de mascota | Perro, Gato u Otro |
| Campus | Uno de los 9 campus de la UdeA de la lista |

Al final el programa pregunta **¿Desea guardar la PQRS? (S/N)**.

Al guardar, el sistema automáticamente:

* Asigna el **ID consecutivo** del tipo de solicitud (cada tipo tiene su propia numeración).
* Pone el estado **Registrada**.
* Calcula la **fecha máxima de respuesta = fecha de radicación + 20 días**.
* Guarda el **usuario que inició sesión** como el que hizo el registro.
* Muestra el **radicado** y lo guarda en `data/radicados/`, por ejemplo `PET-003001.txt`.

### El radicado

Es un comprobante de texto de exactamente **120 caracteres de ancho**, con marco de `+`, `-` y `|`. Incluye los datos del radicado, del solicitante, la clasificación y el asunto. **No incluye la descripción detallada.** Si no se ingresó dirección aparece `N/A`.

Los prefijos de los radicados son: `PET` (Petición), `QUE` (Queja), `REC` (Reclamo) y `SUG` (Sugerencia).

---

## 6. Consultar PQRS (opción 2)

| Opción | Qué hace |
|---|---|
| 1. Consultar un radicado | Elija el tipo y escriba el número de ID (por ejemplo `15` para `PET-000015`). Muestra el radicado con el estado actual y permite guardarlo en `.txt`. |
| 2. Estado general | Tabla con la cantidad de PQRS de cada tipo en cada estado. |
| 3. Registros activos por tipo | Cantidad de PQRS no solucionadas de un tipo y las últimas 15. |
| 4. PQRS activas más antiguas | Las 10 PQRS sin solucionar con fecha de radicación más antigua. |
| 5. PQRS próximas a vencer | PQRS activas a las que les quedan 5 días o menos. |
| 6. Volver | Regresa al menú principal. |

---

## 7. Registrar cambio en PQRS (opción 3)

1. Elija el tipo y escriba el número de ID.
2. El programa muestra el estado actual y propone el **siguiente estado**.
3. Confirme con `S`.

El estado solo puede avanzar en este orden:

```
Registrada  ->  En proceso  ->  Solucionada
```

No se puede saltar un paso ni devolverse. Una PQRS **Solucionada** ya no se puede cambiar. Cuando pasa a Solucionada se guarda la **fecha de respuesta**, que se usa para calcular el promedio de días de respuesta.

---

## 8. Estadísticas (opción 4)

Muestra:

0. **Promedio de días de respuesta** (estadística obligatoria, en número entero).
1. Distribución por tipo de mascota.
2. Proporción por canal de recepción.
3. Distribución por campus de la UdeA.
4. Efectividad por estado (porcentaje de solucionadas).
5. Alerta de vencimiento: activas vencidas, próximas a vencer (5 días o menos) y a tiempo.
6. PQRS por perfil del solicitante y por funcionario que registró.

Además muestra la cantidad por tipo de documento y las PQRS activas más antiguas.

Luego pregunta si desea **ver y guardar las gráficas**: si responde `S`, se muestran y se guardan en `images/`.

Al final pregunta si desea **exportar**. Si responde `S` se crean en `data/reportes/`:

* `estadisticas_AAAAMMDD_HHMMSS.txt`: el reporte que se vio en pantalla.
* `consolidado_pqrs.txt`: todas las PQRS en un solo archivo, para cargarlo en **Power BI** (*Obtener datos → Texto/CSV*, delimitador `|`).

---

## 9. Salir (opción 5)

Cierra la sesión y termina el programa. Toda la información ya queda guardada en los archivos de `data/`.

---

## 10. Problemas frecuentes

| Problema | Solución |
|---|---|
| `python` no se reconoce | Use `py src/main.py` o instale Python marcando *Add Python to PATH*. |
| No me deja entrar | Revise el usuario o correo y la contraseña en `data/Usuarios.txt` y que el estado sea `Activo`. |
| Se ven símbolos raros en las tildes | Use la terminal de Visual Studio Code o ejecute `chcp 65001` antes del programa. |
| "No existe la PQRS" | Verifique el tipo elegido: cada tipo tiene su propia numeración. |
