import math
from src.utils.math_utils import db_to_linear
from src.config import (
    MATERIAL_REFLECTION_LOSS,
    DIFFRACTION_LOSS_DB,
    SCATTERING_LOSS_DB,
    SHANNON_EFFICIENCY,
    BLER_SINR_THRESHOLD_DB,
    BLER_K,
)


def fspl_db(distance_m: float, frequency_ghz: float) -> float:
    if distance_m < 0.1:
        distance_m = 0.1
    return 32.4 + 20.0 * math.log10(frequency_ghz) + 20.0 * math.log10(distance_m)


def material_reflection_loss_db(material: str) -> float:
    return MATERIAL_REFLECTION_LOSS.get(material, 8.0)


def path_loss_db(
    distance_m: float,
    frequency_ghz: float,
    path_type: str,
    interactions: int,
    material: str | None = None,
) -> float:
    loss = fspl_db(distance_m, frequency_ghz)

    if path_type == "reflection":
        if material:
            loss += material_reflection_loss_db(material) * interactions
        else:
            loss += 8.0 * interactions
    elif path_type == "diffraction":
        loss += DIFFRACTION_LOSS_DB * interactions
    elif path_type == "scattering":
        loss += SCATTERING_LOSS_DB * interactions

    return loss


def rsrp_dbm(
    tx_power_dbm: float,
    bs_gain_dbi: float,
    ue_gain_dbi: float,
    path_loss_db_value: float,
) -> float:
    return tx_power_dbm + bs_gain_dbi + ue_gain_dbi - path_loss_db_value


def sinr_db(
    rsrp_dbm_value: float,
    noise_dbm: float,
    interference_db: float,
) -> float:
    noise_linear = db_to_linear(noise_dbm)
    interference_linear = db_to_linear(interference_db) if interference_db > -900 else 0
    rsrp_linear = db_to_linear(rsrp_dbm_value)
    sinr_linear = rsrp_linear / (noise_linear + interference_linear + 1e-15)
    return 10.0 * math.log10(sinr_linear + 1e-15)


def throughput_mbps(
    sinr_db_value: float,
    bandwidth_mhz: float,
    efficiency: float = SHANNON_EFFICIENCY,
) -> float:
    sinr_linear = db_to_linear(sinr_db_value)
    return bandwidth_mhz * efficiency * math.log2(1.0 + sinr_linear)


def bler_from_sinr(
    sinr_db_value: float,
    threshold_db: float = BLER_SINR_THRESHOLD_DB,
    k: float = BLER_K,
) -> float:
    return 1.0 / (1.0 + math.exp((sinr_db_value - threshold_db) / k))
