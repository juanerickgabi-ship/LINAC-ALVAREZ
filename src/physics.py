import numpy as np

# Constantes físicas fundamentales
C_LIGHT = 299792458.0  # Velocidad de la luz en m/s
M_PROTON_MEV = 938.27  # Masa en reposo del protón en MeV/c^2
M_ELECTRON_MEV = 0.511  # Masa en reposo del electrón en MeV/c^2


def get_gamma(T_MeV: float | np.ndarray, m_MeV: float = M_PROTON_MEV):
    """Calcula el factor de Lorentz gamma dada la energía cinética T en MeV."""
    # Evita energías negativas en partículas desfasadas
    T_safe = np.maximum(T_MeV, 0.0)
    return 1.0 + (T_safe / m_MeV) 


def get_beta(T_MeV: float | np.ndarray, m_MeV: float = M_PROTON_MEV):
    """Calcula la velocidad normalizada beta = v/c dada la energía cinética T en MeV."""
    gamma = get_gamma(T_MeV, m_MeV)
    arg = 1.0 - 1.0 / (gamma**2)
    arg_safe = np.maximum(arg, 0.0)

    # Cota inferior en 1e-7 para evitar beta = 0 y división por cero en dt = L / (beta * c)
    beta = np.sqrt(arg_safe)
    return np.maximum(beta, 1e-7)