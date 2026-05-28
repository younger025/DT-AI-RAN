from src.data_models import Scenario
from src.scenario.city_generator import (
    generate_grid_city,
    select_bs_building,
    create_base_station_on_building,
    create_demo_ues,
)
from src.config import (
    DEFAULT_CITY_SIZE_M,
    DEFAULT_COVERAGE_RADIUS_M,
    DEFAULT_RANDOM_SEED,
)

_SCENARIO_CONFIGS = {
    "shanghai_cbd_demo": {
        "name": "Shanghai CBD Style",
        "description": "High-density urban center with skyscrapers and glass buildings - ideal for LoS/NLoS demonstration",
        "density": "high",
        "seed": 42,
    },
    "shenzhen_canyon_demo": {
        "name": "Shenzhen Street Canyon",
        "description": "Dense street canyons with strong multipath reflection - ideal for reflection/diffraction demonstration",
        "density": "medium",
        "seed": 88,
    },
    "beijing_dense_demo": {
        "name": "Beijing CBD Style",
        "description": "Dense high-rise blocks with severe blockage - ideal for DT-RAN advantage demonstration",
        "density": "high",
        "seed": 123,
    },
}


def create_scenario(
    scenario_id: str,
    frequency_ghz: float,
    tx_power_dbm: float,
    seed: int = DEFAULT_RANDOM_SEED,
) -> Scenario:
    cfg = _SCENARIO_CONFIGS.get(scenario_id)
    if cfg is None:
        cfg = _SCENARIO_CONFIGS["shanghai_cbd_demo"]

    effective_seed = seed if seed != DEFAULT_RANDOM_SEED else cfg["seed"]

    buildings = generate_grid_city(
        city_size_m=DEFAULT_CITY_SIZE_M,
        seed=effective_seed,
        density=cfg["density"],
    )

    bs_building = select_bs_building(buildings)
    base_station = create_base_station_on_building(
        bs_building, frequency_ghz, tx_power_dbm
    )

    ues = create_demo_ues(base_station)

    return Scenario(
        id=scenario_id,
        name=cfg["name"],
        description=cfg["description"],
        buildings=buildings,
        base_station=base_station,
        ues=ues,
        coverage_radius_m=DEFAULT_COVERAGE_RADIUS_M,
    )


def list_available_scenarios() -> list[dict]:
    return [
        {"id": sid, "name": cfg["name"], "description": cfg["description"]}
        for sid, cfg in _SCENARIO_CONFIGS.items()
    ]
