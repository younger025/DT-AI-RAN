from src.data_models import BaseStation, UserEquipment, Point3D, Building
from src.propagation.ray_tracer import (
    build_los_path,
    generate_reflection_paths,
    generate_diffraction_paths,
    trace_paths_for_ue,
    trace_paths_for_all_ues,
    evaluate_path_kpis,
)
from src.scenario.city_generator import generate_grid_city


def _make_config():
    return {
        "frequency_ghz": 28.0,
        "tx_power_dbm": 30.0,
        "bandwidth_mhz": 100.0,
        "noise_dbm": -94.0,
        "interference_db": 8.0,
    }


def _make_bs():
    return BaseStation(
        id="BS-1",
        position=Point3D(0, 0, 200),
        tx_power_dbm=30.0,
        antenna_gain_dbi=24.0,
        beam_width_deg=15.0,
        frequency_ghz=28.0,
    )


def _make_ue(x, y, z=1.5):
    return UserEquipment(
        id="UE-T",
        position=Point3D(x, y, z),
        velocity=Point3D(0, 0, 0),
        ue_type="pedestrian",
        color="#FF0000",
    )


class TestBuildLosPath:
    def test_los_no_blocking(self):
        bs = _make_bs()
        ue = _make_ue(100, 0)
        buildings = []
        cfg = _make_config()
        path = build_los_path(bs, ue, buildings, cfg)
        assert path.path_type == "los"
        assert not path.is_blocked
        assert path.path_loss_db > 0

    def test_los_blocked(self):
        bs = _make_bs()
        ue = _make_ue(100, 0)
        buildings = [Building("b1", 50, 0, 20, 20, 150)]
        cfg = _make_config()
        path = build_los_path(bs, ue, buildings, cfg)
        assert path.path_type == "blocked"
        assert path.is_blocked


class TestReflectionPaths:
    def test_generates_paths(self):
        bs = _make_bs()
        ue = _make_ue(80, 60)
        buildings = generate_grid_city(city_size_m=300, seed=42, density="medium")
        cfg = _make_config()
        paths = generate_reflection_paths(bs, ue, buildings, cfg, max_paths=5)
        assert isinstance(paths, list)


class TestDiffractionPaths:
    def test_generates_paths(self):
        bs = _make_bs()
        ue = _make_ue(80, 60)
        buildings = generate_grid_city(city_size_m=300, seed=42, density="medium")
        cfg = _make_config()
        paths = generate_diffraction_paths(bs, ue, buildings, cfg, max_paths=5)
        assert isinstance(paths, list)


class TestTracePathsForUE:
    def test_returns_all_path_types(self):
        bs = _make_bs()
        ue = _make_ue(80, 50)
        buildings = generate_grid_city(city_size_m=300, seed=42, density="medium")
        cfg = _make_config()
        paths = trace_paths_for_ue(bs, ue, buildings, cfg)
        assert len(paths) > 0
        path_types = {p.path_type for p in paths}
        assert "los" in path_types or "blocked" in path_types


class TestEvaluatePathKPIs:
    def test_sets_all_fields(self):
        from src.data_models import RayPath
        path = RayPath(
            id="test",
            ue_id="UE-T",
            path_type="los",
            points=[Point3D(0, 0, 200), Point3D(100, 0, 1.5)],
        )
        bs = _make_bs()
        cfg = _make_config()
        path = evaluate_path_kpis(path, bs, cfg)
        assert path.path_loss_db > 0
        assert path.rsrp_dbm < 0
        assert path.throughput_mbps > 0
