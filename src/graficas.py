"""Módulo de gráficas estadísticas del gestor de PQRS PQRPet.

Genera y guarda las gráficas en la carpeta images/ usando matplotlib,
a partir de los cálculos de reportes.py.
"""

import os
import datetime
import matplotlib.pyplot as plt

from archivos import CARPETA_SRC, DIAS_ALERTA
from reportes import (
    promedio_dias_respuesta,
    por_mascota,
    por_canal,
    por_campus,
    por_estado,
    alertas_vencimiento,
    por_perfil,
    por_usuario_registro,
)

CARPETA_IMAGES = os.path.join(CARPETA_SRC, '..', 'images')


def asegurar_carpeta_images():
    """Crea la carpeta images/ si no existe."""
    if not os.path.exists(CARPETA_IMAGES):
        os.makedirs(CARPETA_IMAGES)


def desglose_oportunidad(lista_pqrs):
    """Calcula solucionadas a tiempo, fuera de plazo, en proceso y registradas."""
    estados = por_estado(lista_pqrs)
    alertas = alertas_vencimiento(lista_pqrs)
    fuera_plazo = alertas['solucionadas_fuera_de_plazo']
    a_tiempo = estados['Solucionada'] - fuera_plazo
    return {
        'Solucionadas\na tiempo': a_tiempo,
        'Solucionadas\nfuera de plazo': fuera_plazo,
        'En proceso': estados['En proceso'],
        'Registradas': estados['Registrada'],
    }


def generar_graficas(lista_pqrs, mostrar=True):
    """Genera un tablero con las gráficas principales y guarda los PNG en images/."""
    if len(lista_pqrs) == 0:
        print('\n   [!] No hay PQRS registradas para generar gráficas.')
        return []

    asegurar_carpeta_images()
    marca_tiempo = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    rutas_guardadas = []

    prom_dias = promedio_dias_respuesta(lista_pqrs)
    total = len(lista_pqrs)

    # -----------------------------------------------------------------------
    # Figura 1: Resumen de oportunidad, vencimientos, mascotas y canales
    # -----------------------------------------------------------------------
    fig1, axs = plt.subplots(2, 2, figsize=(14, 9))
    fig1.suptitle(
        f'PQRPet (MEPEGA) - Análisis General de PQRS | Total: {total} | '
        f'Promedio respuesta: {prom_dias} días',
        fontsize=13,
        fontweight='bold',
    )

    # 1. Oportunidad y estado de resolución
    oportunidad = desglose_oportunidad(lista_pqrs)
    colores_op = ['#2e7d32', '#c62828', '#ef6c00', '#1565c0']
    barras1 = axs[0, 0].bar(oportunidad.keys(), oportunidad.values(), color=colores_op)
    axs[0, 0].set_title('Estado y Oportunidad de Resolución')
    axs[0, 0].set_ylabel('Cantidad de PQRS')
    axs[0, 0].bar_label(barras1, padding=3)

    # 2. Alertas de vencimiento (solo PQRS activas)
    alertas = alertas_vencimiento(lista_pqrs)
    datos_alerta = {
        'Vencidas': alertas['vencidas'],
        f'Próximas (<= {DIAS_ALERTA}d)': alertas['proximas'],
        'A tiempo': alertas['a_tiempo'],
    }
    datos_alerta_filtrados = {k: v for k, v in datos_alerta.items() if v > 0}
    if len(datos_alerta_filtrados) > 0:
        axs[0, 1].pie(
            datos_alerta_filtrados.values(),
            labels=datos_alerta_filtrados.keys(),
            autopct='%1.1f%%',
            colors=['#d32f2f', '#fbc02d', '#388e3c'],
            startangle=90,
        )
    else:
        axs[0, 1].text(0.5, 0.5, 'Sin PQRS activas', ha='center', va='center')
    axs[0, 1].set_title('Control de Plazo (PQRS Activas)')

    # 3. Distribución por tipo de mascota
    mascotas = por_mascota(lista_pqrs)
    barras3 = axs[1, 0].bar(mascotas.keys(), mascotas.values(),
                            color=['#5c6bc0', '#26a69a', '#8d6e63'])
    axs[1, 0].set_title('Solicitudes por Tipo de Mascota')
    axs[1, 0].set_ylabel('Cantidad de PQRS')
    axs[1, 0].bar_label(barras3, padding=3)

    # 4. Proporción por canal de recepción
    canales = por_canal(lista_pqrs)
    barras4 = axs[1, 1].barh(list(canales.keys()), list(canales.values()), color='#00838f')
    axs[1, 1].set_title('Solicitudes por Canal de Recepción')
    axs[1, 1].set_xlabel('Cantidad de PQRS')
    axs[1, 1].bar_label(barras4, padding=3)

    plt.tight_layout()
    ruta1 = os.path.join(CARPETA_IMAGES, f'dashboard_general_{marca_tiempo}.png')
    fig1.savefig(ruta1, dpi=150)
    rutas_guardadas.append(ruta1)

    # -----------------------------------------------------------------------
    # Figura 2: Campus UdeA, Perfil de solicitante y Carga por funcionario
    # -----------------------------------------------------------------------
    fig2, axs2 = plt.subplots(1, 3, figsize=(16, 5.5))
    fig2.suptitle('PQRPet (MEPEGA) - Distribución por Campus y Perfiles',
                  fontsize=13, fontweight='bold')

    # 5. Campus UdeA (nombres cortos para mejor lectura)
    campus = por_campus(lista_pqrs)
    etiquetas_campus = [c.replace('Campus Medellín - ', '') for c in campus.keys()]
    barras5 = axs2[0].barh(etiquetas_campus, list(campus.values()), color='#3949ab')
    axs2[0].set_title('Por Campus UdeA')
    axs2[0].bar_label(barras5, padding=3)

    # 6a. Perfil del solicitante
    perfiles = por_perfil(lista_pqrs)
    barras6a = axs2[1].bar(perfiles.keys(), perfiles.values(), color='#00897b')
    axs2[1].set_title('Por Perfil del Solicitante')
    axs2[1].tick_params(axis='x', rotation=20)
    axs2[1].bar_label(barras6a, padding=3)

    # 6b. Carga operativa por funcionario
    usuarios = por_usuario_registro(lista_pqrs)
    barras6b = axs2[2].bar(usuarios.keys(), usuarios.values(), color='#6d4c41')
    axs2[2].set_title('Registros por Funcionario')
    axs2[2].tick_params(axis='x', rotation=20)
    axs2[2].bar_label(barras6b, padding=3)

    plt.tight_layout()
    ruta2 = os.path.join(CARPETA_IMAGES, f'dashboard_campus_perfiles_{marca_tiempo}.png')
    fig2.savefig(ruta2, dpi=150)
    rutas_guardadas.append(ruta2)

    if mostrar:
        plt.show()
    else:
        plt.close(fig1)
        plt.close(fig2)

    return rutas_guardadas