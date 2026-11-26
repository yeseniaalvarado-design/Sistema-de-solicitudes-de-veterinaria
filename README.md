# PQRPet
## Sistema De Solicitudes De Veterinaria

<img src="images/logo_pqrpet.png" alt="Logo PQRPet" width="300px">

### - Descripción
El presente proyecto consiste en la creación de un sistema de gestión para la atención del servicio veterinario de la Universidad de Antioquia, el nombre PQRPet combina las siglas PQRS con la palabra Pet, haciendo referencia directa al propósito principal del sistema: gestionar Peticiones, Quejas, Reclamos y Sugerencias (PQRS) desarrollado para facilitar el registro, organización, consulta y seguimiento de las solicitudes relacionadas con la atención de perros y gatos.

El sistema permite registrar la información de los solicitantes y de cada PQRS, asignar un número de radicado consecutivo, controlar el estado de las solicitudes y generar información para el análisis y seguimiento de la gestión.

El proyecto se desarrolla como un programa de consola utilizando Python y archivos planos para el almacenamiento y gestión de la información. 

### - Nombre e imagen del proyecto
El software deja de llamarse **MEPEGA** (nombre del Movimiento Estudiantil de Perritos y Gaticos) y pasa a llamarse **PQRPet**, para diferenciar la herramienta del grupo estudiantil que la usa: el nombre une la sigla **PQR** (Peticiones, Quejas, Reclamos y Sugerencias) con **Pet** (mascota), y así indica en una sola palabra qué hace el sistema y a quién atiende. El logo (`images/logo_pqrpet.png`) acompaña este cambio con una imagen propia del servicio de atención de mascotas, en lugar de la identidad de MEPEGA.

### - Equipo desarrollador
Miguel Angel Guardia Vergara - 
Ingeniería industrial.

Diego Esteban Marín Mahecha - 
Ingeniería industrial.

Yesenia Paola Alvarado Arteaga - 
Ingeniería industrial.

### - Habilidades y fortalezas
### Miguel

Miguel se caracteriza por su responsabilidad, perseverancia y capacidad de adaptación. Se desenvuelve con facilidad ante los cambios y los nuevos desafíos, manteniendo una actitud orientada a encontrar soluciones. Además, cuenta con habilidades en el manejo de herramientas digitales y la resolución de problemas, especialmente en contextos de trabajo colaborativo, donde aporta ideas y contribuye al cumplimiento eficiente de los objetivos.

### Diego

Diego se destaca por la pasión y compromiso que demuestra en cada una de sus labores. Su responsabilidad y disposición para aprender le permiten asumir nuevos retos con entusiasmo y buscar constantemente oportunidades para mejorar. Asimismo, posee buenas habilidades para el trabajo colaborativo, aportando al equipo desde la comunicación, la cooperación y el compromiso con el cumplimiento de los objetivos.

### Yesenia

Yesenia se caracteriza por ser una persona responsable, disciplinada y observadora. Su capacidad de análisis y pensamiento crítico le permite identificar situaciones que requieren atención y proponer alternativas de solución. Además, tiene facilidad para potenciar las habilidades de sus compañeros, promoviendo un ambiente de colaboración y contribuyendo a que el trabajo en equipo sea más organizado, eficiente y orientado a resultados.

### - Licencia 
<a href="https://github.com/yeseniaalvarado-design">PQRPet</a> © 2026 by <a href="https://github.com/yeseniaalvarado-design/Sistema-de-solicitudes-de-veterinaria">Yesenia Alvarado, Miguel Guardia, Diego Marín</a> is licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a><img src="https://mirrors.creativecommons.org/presskit/icons/cc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/by.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/nc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/sa.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;">


---

## Visión Del Proyecto

### - Descripción General del Software
**PQRPet** es un sistema de gestión en consola desarrollado en Python, diseñado para optimizar el registro, seguimiento y control de las Peticiones, Quejas, Reclamos y Sugerencias (PQRS) de los servicios de atención veterinaria para perros y gatos en la Universidad de Antioquia. Reemplaza el proceso tradicional en papel de MEPEGA, garantizando persistencia mediante archivos planos independientes y comprobantes de radicado.

### - Objetivos del Proyecto
* **Actualización del proceso:** Evitar el registro a papel y lápiz, automatizando la asignación de números de radicado consecutivos e independientes para cada tipo de PQRS.
* **Control de tiempos:** Monitorear los plazos de respuesta (plazo definido por el equipo: **20 días calendario**) para evitar vencimientos y generación de nuevas quejas o reclamos.
* **Análisis de datos:** Consolidar estadísticas clave sobre la atención de mascotas (perros y gatos) y sedes de la UdeA para la toma de decisiones.

### - Beneficios
* Optimización del tiempo de los estudiantes y funcionarios.
* Trazabilidad y transparencia en el estado de cada solicitud (`Registrada`, `En proceso`, `Solucionada`).
* Generación de comprobantes de radicado estandarizados de 120 caracteres.


## Especificaciones

### - Requisitos Funcionales
* **RF-01 (Módulo de Autenticación):** El acceso al menú principal exige iniciar sesión con usuario **o** correo institucional y contraseña, validados contra `data/Usuarios.txt` (solo usuarios en estado `Activo`). Tras 3 intentos fallidos la pantalla se bloquea **30 segundos** mostrando la cuenta regresiva.
* **RF-02 (Registro Consecutivo Independiente):** Cada PQRS recibe un ID entero auto-incremental que empieza en 1 y es independiente para cada uno de los 4 archivos planos (en pantalla se muestra con prefijo, por ejemplo `PET-000015`).
* **RF-03 (Validación de Datos del Solicitante):** Nombre (3 a 100 caracteres, sin números), tipo de documento (`CC`, `TI`, `CE`, `PP`, `NIT`), número de documento (3 a 15 dígitos), tipo y número de teléfono (10 dígitos), correo (`usuario@dominio.com`), dirección opcional (se guarda `N/A`) y perfil del solicitante (`Estudiante`, `Docente`, `Administrativo`, `Ciudadano`).
* **RF-04 (Validación de la PQRS):** Tipo de solicitud, fecha de radicación (no puede ser futura), canal de recepción, asunto (5 a 150 caracteres), descripción (20 a 2000 caracteres), tipo de mascota y campus se validan y, si hay error, el dato se vuelve a pedir.
* **RF-05 (Gestión de Tiempos y Plazos):** La fecha máxima de respuesta se calcula automáticamente: **fecha de radicación + 20 días calendario**.
* **RF-06 (Comprobante ASCII):** Al registrar una PQRS se imprime y se guarda en `data/radicados/` un comprobante en texto ASCII con un ancho fijo exacto de 120 caracteres (sin la descripción detallada).
* **RF-07 (Consulta y Actualización de Estado):** Se pueden consultar radicados, el estado general, los registros activos, las PQRS más antiguas y las próximas a vencer. El estado solo avanza en el orden `Registrada` → `En proceso` → `Solucionada`; al solucionar se guarda la fecha de respuesta.
* **RF-08 (Módulo de Estadísticas):** Muestra y exporta el promedio entero de días de respuesta (estadística obligatoria) y las estadísticas por tipo, mascota, canal, campus, estado, vencimiento, perfil del solicitante y funcionario que registra, y genera gráficas que se guardan en `images/`.

### - Requisitos No Funcionales
* **RNF-01 (Persistencia en Archivos Planos):** Toda la información se guarda en archivos planos separados por `|` dentro de `data/`: `Peticion.txt`, `Queja.txt`, `Reclamo.txt`, `Sugerencia.txt` y `Usuarios.txt`.
* **RNF-02 (Modularidad del Código):** El código está en `src/` y separado en `main.py`, `validaciones.py`, `archivos.py`, `radicado.py`, `reportes.py` y `graficas.py`.
* **RNF-03 (Usabilidad en Consola):** Menús numerados, listas de opciones para evitar errores de escritura y mensajes de error claros.
* **RNF-04 (Compatibilidad):** Funciona con Python 3 en Windows, Mac o Linux. Usa librerías estándar (`os`, `time`, `datetime`, `getpass`) y `matplotlib` para las gráficas.

---

## Plan De Proyecto

### - Cronograma de Actividades
El desarrollo del proyecto se divide en fases ágiles desde la semana 1 hasta la semana 16 del semestre académico:

| Fases / Semanas | S1-S3 | S4-S6 | S7 (Entrega 1) | S8 - S9 | S10-S13 | S14-S15 | S16 (Sustentación) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1. Análisis y Visión | X | | | | | | |
| 2. Estructura de Datos | | X | | | | | |
| 3. Entrega 1 | | | X | | | | |
| 4. Desarrollo Python | | | | X | X | | |
| 5. Comprobante | | | | | X | | |
| 6. Dashboard Power BI | | | | | X | X | |
| 7. Pruebas y Ajustes | | | | | | X | |
| 8. Entrega Final y Demo | | | | | | | X |

### - Diagrama de Gantt

```mermaid
gantt
    title Plan de proyecto PQRPet (semestre 2026-2)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Planeación
    Análisis y visión              :a1, 2026-08-03, 21d
    Estructura de datos            :a2, after a1, 21d
    Entrega 1 (documentación)      :milestone, m1, 2026-09-27, 0d
    section Desarrollo
    Desarrollo en Python           :d1, 2026-09-28, 28d
    Radicado y estadísticas        :d2, 2026-10-19, 18d
    Entrega del programa           :milestone, m2, 2026-11-11, 0d
    section Cierre
    Dashboard Power BI             :c1, 2026-10-26, 21d
    Pruebas y ajustes              :c2, 2026-11-02, 14d
    Entrega final y sustentación   :milestone, m3, 2026-11-18, 0d
```

### - Presupuesto del Proyecto (Valoración en Horas de Práctica / SMLV)

Según el enunciado, cada integrante dedica **50 horas** de práctica profesional, que equivalen a **1 SMLV**. Para 2026 el SMLV es de **$1.750.905** (fijado por decreto del Gobierno nacional en diciembre de 2025), así que el valor de una hora es $1.750.905 / 50 = **$35.018**.

| Integrante | Rol | Horas | Valor hora | Costo |
|---|---|:---:|---:|---:|
| Yesenia Paola Alvarado Arteaga | Líder / Análisis y documentación | 50 | $35.018 | $1.750.905 |
| Miguel Angel Guardia Vergara | Desarrollo en Python | 50 | $35.018 | $1.750.905 |
| Diego Esteban Marín Mahecha | Pruebas, reportes y Power BI | 50 | $35.018 | $1.750.905 |
| **Total** | | **150** | | **$5.252.715** |

Distribución de las horas por actividad (por integrante):

| Actividad | Horas |
|---|:---:|
| Análisis, visión y requisitos | 8 |
| Diseño de la estructura de datos | 6 |
| Desarrollo del código en Python | 18 |
| Radicado y estadísticas | 6 |
| Dashboard de Power BI | 5 |
| Pruebas, ajustes y documentación | 5 |
| Preparación de la sustentación | 2 |
| **Total** | **50** |

El software usa solo herramientas gratuitas (Python, Visual Studio Code, GitHub y Power BI Desktop), por lo que no hay costos adicionales de licencias.

---

## Plan De Versionado

Los días se cuentan desde el inicio del repositorio (19 de septiembre de 2026 = día 0).

| Versión | Fecha | Día | Avance |
|---|---|:---:|---|
| v0.1 | 2026-09-19 | 0 | Creación del repositorio, README inicial y logo del proyecto. |
| v0.2 | 2026-09-25 | 6 | Estructura de carpetas y primeras pruebas de código. |
| v0.3 | 2026-09-27 | 8 | Actas, visión, requisitos, cronograma, presupuesto y datos de prueba (Entrega 1). |
| v0.4 | 2026-10-31 | 42 | Primera versión de `main.py`, `archivos.py` y `reportes.py`. |
| v0.5 | 2026-11-05 | 47 | Validaciones completas según el enunciado (`validaciones.py`). |
| v1.0 | 2026-11-05 | 47 | Versión funcional completa: login con bloqueo, registro, radicado de 120 caracteres, consultas, cambio de estado, estadísticas, exportación y reorganización del repositorio (`src`, `docs`, `images`, `data`). |
| v1.1 | 2026-11-11 | 53 | Entrega del programa al docente y dashboard de Power BI. |
| v2.0 | 2026-11-18 | 60 | Entrega final y sustentación. |

---

## Estructura del Repositorio

```
/
├── src/                       # Código fuente en Python
│   ├── main.py                # Login, menús y flujo del programa
│   ├── validaciones.py        # Validación de cada dato y funciones para pedir datos
│   ├── archivos.py            # Lectura y escritura de los archivos planos
│   ├── radicado.py            # Comprobante ASCII de 120 caracteres
│   ├── reportes.py            # Estadísticas (promedio de días de respuesta y demás)
│   └── graficas.py            # Gráficas estadísticas con matplotlib
├── docs/                      # Documentación
│   ├── manual_usuario.md      # Manual de uso del programa
│   └── actas/                 # Actas de entendimiento, colaboración y responsabilidad
├── images/                    # Logo y gráficas generadas por el programa
└── data/                      # Archivos planos
    ├── Peticion.txt  Queja.txt  Reclamo.txt  Sugerencia.txt
    ├── Usuarios.txt           # Usuarios autorizados
    ├── radicados/             # Radicados generados (.txt)
    └── reportes/              # Estadísticas exportadas y base consolidada para Power BI
```

### - Campos de cada registro

Los cuatro archivos tienen la misma estructura (la primera línea es el encabezado):

`id | nombre_completo | tipo_documento | numero_documento | tipo_telefono | telefono_contacto | correo_electronico | direccion | tipo_solicitud | fecha_radicacion | canal_recepcion | asunto_titulo | descripcion_detallada | tipo_mascota | campus_relacionado | fecha_maxima_respuesta | estado_peticion | usuario_registro | perfil_solicitante | fecha_respuesta`

Los campos `perfil_solicitante` y `fecha_respuesta` se agregaron para poder calcular la estadística 6 y el promedio de días de respuesta. `fecha_respuesta` vale `N/A` mientras la PQRS no esté solucionada.

---

## Cómo ejecutar

1. Tener instalado Python 3.
2. Instalar matplotlib (solo la primera vez): `pip install matplotlib`
3. Abrir una terminal en la carpeta del proyecto y ejecutar:

```
python src/main.py
```

Usuario de prueba: `admin_udea` (o `admin_udea@udea.edu.co`) con la contraseña que está en `data/Usuarios.txt`. El manual completo está en [`docs/manual_usuario.md`](docs/manual_usuario.md).

---

## Librerías utilizadas

* **`datetime`:** fechas de radicación, fecha máxima de respuesta (`timedelta`), días restantes y días de respuesta.
* **`os`:** rutas de los archivos (`os.path`), creación de carpetas y limpieza de pantalla.
* **`time`:** cuenta regresiva del bloqueo de pantalla (`time.sleep`).
* **`getpass`:** oculta la contraseña mientras se escribe.
* **`matplotlib`:** gráficas del módulo de estadísticas (`graficas.py`).

## Estadísticas, gráficas y Power BI

En el menú **4. Estadísticas** el programa muestra el reporte, genera las gráficas (se guardan en `images/`) y permite exportar `data/reportes/consolidado_pqrs.txt`, que une los cuatro archivos en uno solo (separado por `|`). Ese archivo se carga en Power BI (*Obtener datos → Texto/CSV*, delimitador `|`).

![Análisis general de PQRS](images/dashboard_general_20261123_091324.png)

![Distribución por campus, perfiles y funcionarios](images/dashboard_campus_perfiles_20261123_091324.png)
