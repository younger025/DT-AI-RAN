import random
from src.data_models import Building, BaseStation, UserEquipment, Point3D
from src.config import (
    DEFAULT_CITY_SIZE_M,
    DEFAULT_COVERAGE_RADIUS_M,
    DEFAULT_BS_GAIN_DBI,
    COLOR_UE_LOS,
    COLOR_UE_NLOS,
    COLOR_UE_CANYON,
    COLOR_UE_MOBILE,
    COLOR_UE_EDGE,
)


def generate_grid_city(
    city_size_m: int = DEFAULT_CITY_SIZE_M,
    seed: int = 42,
    density: str = "high",
) -> list[Building]:
    rng = random.Random(seed)

    density_config = {
        "low": {"grid_spacing": 240, "road_width": 80, "height_range": (20, 60)},
        "medium": {"grid_spacing": 180, "road_width": 60, "height_range": (30, 120)},
        "high": {"grid_spacing": 140, "road_width": 50, "height_range": (40, 200)},
    }
    cfg = density_config.get(density, density_config["high"])

    grid_spacing = cfg["grid_spacing"]
    road_width = cfg["road_width"]
    h_min, h_max = cfg["height_range"]

    block_size = grid_spacing - road_width

    buildings = []
    building_id = 0

    margin = 40
    x_start = -city_size_m // 2 + margin
    y_start = -city_size_m // 2 + margin

    skyscraper_bonus = [False, False, False, True]
    materials = ["concrete", "concrete", "concrete", "glass", "metal"]

    x = x_start
    while x + block_size < city_size_m // 2 - margin:
        y = y_start
        while y + block_size < city_size_m // 2 - margin:
            is_skyscraper = rng.choice(skyscraper_bonus)
            width = block_size * rng.uniform(0.6, 0.95)
            depth = block_size * rng.uniform(0.6, 0.95)

            if is_skyscraper:
                height = rng.uniform(200, 320)
            else:
                height = rng.uniform(h_min, h_max)

            cx = x + block_size / 2
            cy = y + block_size / 2

            material = rng.choice(materials)
            reflectivity = 0.5
            if material == "glass":
                reflectivity = 0.8
            elif material == "metal":
                reflectivity = 0.9
            elif material == "concrete":
                reflectivity = 0.4

            buildings.append(
                Building(
                    id=f"bld_{building_id}",
                    center_x=cx,
                    center_y=cy,
                    width=width,
                    depth=depth,
                    height=height,
                    material=material,
                    reflectivity=reflectivity,
                )
            )
            building_id += 1
            y += grid_spacing
        x += grid_spacing

    return buildings


def select_bs_building(buildings: list[Building]) -> Building:
    sorted_bld = sorted(buildings, key=lambda b: b.height)
    n = len(sorted_bld)
    median_idx = n // 2
    return sorted_bld[median_idx]


def create_base_station_on_building(
    building: Building,
    frequency_ghz: float,
    tx_power_dbm: float,
    antenna_gain_dbi: float = DEFAULT_BS_GAIN_DBI,
) -> BaseStation:
    return BaseStation(
        id="BS-1",
        position=Point3D(building.center_x, building.center_y, building.height + 0.5),
        tx_power_dbm=tx_power_dbm,
        antenna_gain_dbi=antenna_gain_dbi,
        beam_width_deg=15.0,
        frequency_ghz=frequency_ghz,
    )


def create_demo_ues(bs: BaseStation) -> list[UserEquipment]:
    ues = []

    bs_x, bs_y, bs_z = bs.position.x, bs.position.y, bs.position.z

    ue1_x = bs_x + 80
    ue1_y = bs_y - 40
    ues.append(
        UserEquipment(
            id="UE-1",
            position=Point3D(ue1_x, ue1_y, 1.5),
            velocity=Point3D(0, 0, 0),
            ue_type="pedestrian",
            color=COLOR_UE_LOS,
        )
    )

    ue2_x = bs_x - 120
    ue2_y = bs_y - 20
    ues.append(
        UserEquipment(
            id="UE-2",
            position=Point3D(ue2_x, ue2_y, 1.5),
            velocity=Point3D(0, 0, 0),
            ue_type="pedestrian",
            color=COLOR_UE_NLOS,
        )
    )

    ue3_x = bs_x + 20
    ue3_y = bs_y - 180
    ues.append(
        UserEquipment(
            id="UE-3",
            position=Point3D(ue3_x, ue3_y, 1.5),
            velocity=Point3D(0, 0, 0),
            ue_type="pedestrian",
            color=COLOR_UE_CANYON,
        )
    )

    ue4_x = bs_x + 160
    ue4_y = bs_y + 30
    ues.append(
        UserEquipment(
            id="UE-4",
            position=Point3D(ue4_x, ue4_y, 1.5),
            velocity=Point3D(2.0, 1.5, 0),
            ue_type="vehicle",
            color=COLOR_UE_MOBILE,
        )
    )

    ue5_x = bs_x - 50
    ue5_y = bs_y - 260
    ues.append(
        UserEquipment(
            id="UE-5",
            position=Point3D(ue5_x, ue5_y, 1.5),
            velocity=Point3D(0, 0, 0),
            ue_type="pedestrian",
            color=COLOR_UE_EDGE,
        )
    )

    return ues
