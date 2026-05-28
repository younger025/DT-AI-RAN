import math
import random
from src.data_models import BaseStation, UserEquipment, Building, Point3D, RayPath
from src.geometry.geometry_utils import (
    distance_3d,
    distance_2d,
    azimuth_deg,
    elevation_deg,
    is_los_blocked,
    path_distance,
)
from src.propagation.channel_models import (
    path_loss_db,
    rsrp_dbm,
    sinr_db,
    throughput_mbps,
    bler_from_sinr,
    material_reflection_loss_db,
)
from src.config import (
    DIFFRACTION_LOSS_DB,
    SCATTERING_LOSS_DB,
    DEFAULT_NOISE_DBM,
    DEFAULT_UE_GAIN_DBI,
    DEFAULT_BANDWIDTH_MHZ,
    DEFAULT_INTERFERENCE_TRADITIONAL_DB,
    DEFAULT_INTERFERENCE_DT_RAN_DB,
)


def build_los_path(
    bs: BaseStation,
    ue: UserEquipment,
    buildings: list[Building],
    config: dict,
) -> RayPath:
    blocked, blocking_bld = is_los_blocked(bs.position, ue.position, buildings)
    dist = distance_3d(bs.position, ue.position)
    path_type = "blocked" if blocked else "los"

    path = RayPath(
        id=f"los_{ue.id}",
        ue_id=ue.id,
        path_type=path_type,
        points=[bs.position, ue.position],
        distance_m=dist,
        interactions=0,
        is_blocked=blocked,
    )

    if not blocked:
        return evaluate_path_kpis(path, bs, config, interference_db=config.get("interference_db", DEFAULT_INTERFERENCE_TRADITIONAL_DB))
    else:
        penalty_db = 30.0
        pl = path_loss_db(dist, bs.frequency_ghz, "los", 0) + penalty_db
        path.path_loss_db = pl
        path.rsrp_dbm = rsrp_dbm(bs.tx_power_dbm, bs.antenna_gain_dbi, DEFAULT_UE_GAIN_DBI, pl)
        path.sinr_db = sinr_db(path.rsrp_dbm, config.get("noise_dbm", DEFAULT_NOISE_DBM), config.get("interference_db", DEFAULT_INTERFERENCE_TRADITIONAL_DB))
        path.throughput_mbps = throughput_mbps(path.sinr_db, config.get("bandwidth_mhz", DEFAULT_BANDWIDTH_MHZ))
        path.bler = bler_from_sinr(path.sinr_db)
        return path


def generate_reflection_paths(
    bs: BaseStation,
    ue: UserEquipment,
    buildings: list[Building],
    config: dict,
    max_paths: int = 3,
) -> list[RayPath]:
    paths = []
    bs_pos = bs.position

    candidates = []
    for bld in buildings:
        for mp in bld.wall_midpoints():
            d1 = distance_2d(bs_pos, mp)
            d2 = distance_2d(mp, ue.position)
            if d1 < 2 or d2 < 2:
                continue
            total_dist = d1 + d2
            candidates.append((total_dist, bld, mp))

    candidates.sort(key=lambda x: x[0])

    path_index = 0
    for total_dist, bld, mp in candidates[:max_paths * 3]:
        if len(paths) >= max_paths:
            break

        blocked_bs_to_mp, _ = is_los_blocked(bs_pos, mp, buildings, ignore_building_id=bld.id)
        blocked_mp_to_ue, _ = is_los_blocked(mp, ue.position, buildings, ignore_building_id=bld.id)

        if blocked_bs_to_mp or blocked_mp_to_ue:
            continue

        actual_dist = distance_3d(bs_pos, mp) + distance_3d(mp, ue.position)
        path_obj = RayPath(
            id=f"ref{path_index}_{ue.id}",
            ue_id=ue.id,
            path_type="reflection",
            points=[bs_pos, mp, ue.position],
            distance_m=actual_dist,
            interactions=1,
        )
        path_obj = evaluate_path_kpis(path_obj, bs, config, path_material=bld.material, interference_db=config.get("interference_db", DEFAULT_INTERFERENCE_TRADITIONAL_DB))
        paths.append(path_obj)
        path_index += 1

    return paths


def generate_diffraction_paths(
    bs: BaseStation,
    ue: UserEquipment,
    buildings: list[Building],
    config: dict,
    max_paths: int = 2,
) -> list[RayPath]:
    paths = []
    bs_pos = bs.position

    candidates = []
    for bld in buildings:
        corners_2d = [
            Point3D(bld.min_x(), bld.min_y(), bld.height),
            Point3D(bld.max_x(), bld.min_y(), bld.height),
            Point3D(bld.max_x(), bld.max_y(), bld.height),
            Point3D(bld.min_x(), bld.max_y(), bld.height),
        ]
        for c in corners_2d:
            d1 = distance_3d(bs_pos, c)
            d2 = distance_3d(c, ue.position)
            if d1 < 1 or d2 < 1:
                continue
            candidates.append((d1 + d2, bld, c))

    candidates.sort(key=lambda x: x[0])

    path_index = 0
    for _, bld, cp in candidates[:max_paths * 2]:
        if len(paths) >= max_paths:
            break

        blocked_bs_to_cp, _ = is_los_blocked(bs_pos, cp, buildings, ignore_building_id=bld.id)
        blocked_cp_to_ue, _ = is_los_blocked(cp, ue.position, buildings, ignore_building_id=bld.id)

        if blocked_bs_to_cp or blocked_cp_to_ue:
            continue

        actual_dist = distance_3d(bs_pos, cp) + distance_3d(cp, ue.position)
        path_obj = RayPath(
            id=f"diff{path_index}_{ue.id}",
            ue_id=ue.id,
            path_type="diffraction",
            points=[bs_pos, cp, ue.position],
            distance_m=actual_dist,
            interactions=1,
        )
        path_obj = evaluate_path_kpis(path_obj, bs, config, interference_db=config.get("interference_db", DEFAULT_INTERFERENCE_TRADITIONAL_DB))
        paths.append(path_obj)
        path_index += 1

    return paths


def generate_scattering_paths(
    bs: BaseStation,
    ue: UserEquipment,
    buildings: list[Building],
    config: dict,
    max_paths: int = 4,
) -> list[RayPath]:
    paths = []
    bs_pos = bs.position
    rng = random.Random(hash(ue.id) % 10000)

    for i in range(max_paths):
        bld = rng.choice(buildings) if buildings else None
        if bld is None:
            continue

        sx = rng.uniform(bld.min_x(), bld.max_x())
        sy = rng.uniform(bld.min_y(), bld.max_y())
        sz = rng.uniform(0, bld.height)
        scatter_point = Point3D(sx, sy, sz)

        d1 = distance_3d(bs_pos, scatter_point)
        d2 = distance_3d(scatter_point, ue.position)

        if d1 < 1 or d2 < 1:
            continue

        actual_dist = d1 + d2
        path_obj = RayPath(
            id=f"scat{i}_{ue.id}",
            ue_id=ue.id,
            path_type="scattering",
            points=[bs_pos, scatter_point, ue.position],
            distance_m=actual_dist,
            interactions=1,
        )
        path_obj = evaluate_path_kpis(path_obj, bs, config, interference_db=config.get("interference_db", DEFAULT_INTERFERENCE_TRADITIONAL_DB))
        paths.append(path_obj)

    return paths


def evaluate_path_kpis(
    path: RayPath,
    bs: BaseStation,
    config: dict,
    path_material: str | None = None,
    interference_db: float = DEFAULT_INTERFERENCE_TRADITIONAL_DB,
) -> RayPath:
    path.distance_m = path_distance(path.points)
    noise_dbm = config.get("noise_dbm", DEFAULT_NOISE_DBM)
    bandwidth_mhz = config.get("bandwidth_mhz", DEFAULT_BANDWIDTH_MHZ)

    path.path_loss_db = path_loss_db(
        path.distance_m,
        bs.frequency_ghz,
        path.path_type,
        path.interactions,
        path_material,
    )
    path.rsrp_dbm = rsrp_dbm(
        bs.tx_power_dbm,
        bs.antenna_gain_dbi,
        DEFAULT_UE_GAIN_DBI,
        path.path_loss_db,
    )
    path.sinr_db = sinr_db(path.rsrp_dbm, noise_dbm, interference_db)
    path.throughput_mbps = throughput_mbps(path.sinr_db, bandwidth_mhz)
    path.bler = bler_from_sinr(path.sinr_db)
    return path


def trace_paths_for_ue(
    bs: BaseStation,
    ue: UserEquipment,
    buildings: list[Building],
    config: dict,
) -> list[RayPath]:
    all_paths = []

    los_path = build_los_path(bs, ue, buildings, config)
    all_paths.append(los_path)

    reflection_paths = generate_reflection_paths(bs, ue, buildings, config)
    all_paths.extend(reflection_paths)

    diffraction_paths = generate_diffraction_paths(bs, ue, buildings, config)
    all_paths.extend(diffraction_paths)

    scattering_paths = generate_scattering_paths(bs, ue, buildings, config)
    all_paths.extend(scattering_paths)

    return all_paths


def trace_paths_for_all_ues(
    scenario,
    config: dict,
) -> dict[str, list[RayPath]]:
    result = {}
    for ue in scenario.ues:
        paths = trace_paths_for_ue(
            scenario.base_station, ue, scenario.buildings, config
        )
        result[ue.id] = paths
    return result
