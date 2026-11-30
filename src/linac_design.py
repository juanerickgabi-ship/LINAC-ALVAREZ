import numpy as np
from physics import C_LIGHT, M_PROTON_MEV, get_beta, get_gamma
import csv
import os


def design_linac(
    T_init: float = 3.0,
    T_final: float = 50.0,
    qV_gap: float = 1.0,
    phi_s_deg: float = -30.0,
    f_rf: float = 352.2e6,
    m_MeV: float = M_PROTON_MEV,
    max_cells: int = 100,
):
    """Calcula la geometría de celdas del LINAC Álvarez para la partícula síncrona.

    Parámetros:
        T_init: Energía cinética inicial en MeV.
        T_final: Energía cinética objetivo en MeV.
        qV_gap: Ganancia máxima de energía en el hueco en MeV.
        phi_s_deg: Fase síncrona en grados.
        f_rf: Frecuencia de radiofrecuencia en Hz.
        m_MeV: Masa en reposo de la partícula en MeV/c^2.
        max_cells: Límite de seguridad para el ciclo.

    Retorna:
        cell_lengths: Arreglo (N,) con las longitudes de cada celda en metros.
        T_sync: Arreglo (N+1,) con la evolución de la energía síncrona en
        MeV.
        z_positions: Arreglo (N+1,) con las posiciones longitudinales z de cada
        brecha en metros.
    """
    phi_s_rad = np.radians(phi_s_deg)  # Convertir fase a radianes
    wavelength = C_LIGHT / f_rf  # Longitud de onda lambda = c / f

    T_sync = [T_init]
    cell_lengths = []
    z_positions = [0.0]

    T_curr = T_init

    # Proceso iterativo de diseño
    for _ in range(max_cells):
        if T_curr >= T_final:
            break  # Condición de parada cuando se alcanza la energía final

        # 1. Ganancia de energía síncrona por brecha: Delta T_s = qV_gap * cos(phi_s)
        T_next = T_curr + qV_gap * np.cos(phi_s_rad)
        T_sync.append(T_next)

        # 2. Velocidad relativista beta tras recibir la ganancia de energía
        beta_next = get_beta(T_next, m_MeV)

        # 3. Condición de sincronización: L_n = beta_{n+1} * lambda
        L_n = beta_next * wavelength
        cell_lengths.append(L_n)

        # 4. Acumular posición z a lo largo del acelerador
        z_positions.append(z_positions[-1] + L_n)

        # Actualizar la energía para la siguiente iteración
        T_curr = T_next

    return np.array(cell_lengths), np.array(T_sync), np.array(z_positions)


if __name__ == "__main__":
    # Prueba del diseño con los parámetros de referencia del informe
    cell_lengths, T_sync, z_positions = design_linac(
        T_init=3.0,  
        T_final=50.0,  
        qV_gap=1.0,  
        phi_s_deg=-30.0,  
        f_rf=352.2e6,  
    )

    num_cells = len(cell_lengths)
    total_length = z_positions[-1]

    print("=========================================")
    print("   RESULTADOS DEL DISEÑO DE CELDAS")
    print("=========================================")
    print(f"Número total de celdas: {num_cells}")
    print(f"Longitud total del LINAC: {total_length:.2f} m")
    print(
        f"Energía final alcanzada: {T_sync[-1]:.3f} MeV (Objetivo: 50.0 MeV)"
    )
    print(f"Primera celda (L_1): {cell_lengths[0] * 100:.2f} cm")
    print(f"Última celda  (L_{num_cells}): {cell_lengths[-1] * 100:.2f} cm")
    print(
        f"Gradiente medio de aceleración: {T_sync[-1] / total_length:.2f} MeV/m"
    )
    print("=========================================")




def export_design_to_csv(
    cell_lengths: np.ndarray,
    T_sync: np.ndarray,
    z_positions: np.ndarray,
    phi_s_deg: float = -30.0,
    qV_gap: float = 1.0,
    filename: str = "resultados/diseno_celdas.csv",
):
  """Exporta geometría de celdas, ganancia de energía y campos eléctricos (MV/m) a CSV."""
  os.makedirs(os.path.dirname(filename), exist_ok=True)

  gamma_vals = get_gamma(T_sync[1:], M_PROTON_MEV)
  beta_vals = get_beta(T_sync[1:], M_PROTON_MEV)

  cos_phi_s = np.cos(np.radians(phi_s_deg))
  delta_T_cell = qV_gap * cos_phi_s

  with open(filename, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Numero_Celda",
        "Longitud_Ln_m",
        "Posicion_Z_m",
        "Cos_Phi_Sync",
        "Delta_T_MeV",
        "Energia_Sync_MeV",
        "Beta",
        "Gamma",
        "E_acc_MV_m",
        "E0_MV_m",
    ])

    for n in range(len(cell_lengths)):
      # Calcula el campo eléctrico promedio  que la partícula síncrona aprovecha eficazmente para ganar energía a lo largo de la celda de longitud $L_n$
      e_acc = delta_T_cell / cell_lengths[n] #Gradiente medio de aceleración en MV/m
      
      # Calcula el campo eléctrico máximo en el hueco de la celda, que es la relación entre la ganancia de energía máxima y la longitud de la celda
      e0 = qV_gap / cell_lengths[n] #Gradiente máximo de aceleración en MV/m

      writer.writerow([
          n + 1,
          f"{cell_lengths[n]:.6f}",
          f"{z_positions[n + 1]:.6f}",
          f"{cos_phi_s:.6f}",
          f"{delta_T_cell:.6f}",
          f"{T_sync[n + 1]:.6f}",
          f"{beta_vals[n]:.6f}",
          f"{gamma_vals[n]:.6f}",
          f"{e_acc:.6f}",
          f"{e0:.6f}",
      ])

  print(f"Datos de diseño y campos eléctricos exportados a '{filename}'")