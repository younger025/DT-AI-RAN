from src.data_models import (
    BaseStation, UserEquipment, Point3D, Building,
    RayPath, Scenario, BeamDecision,
)
from src.ai.traditional_optimizer import TraditionalBeamOptimizer
from src.ai.dt_ran_optimizer import DTRanBeamOptimizer


def _make_bs():
    return BaseStation(
        id="BS-1",
        position=Point3D(0, 0, 200),
        tx_power_dbm=30.0,
        antenna_gain_dbi=24.0,
        beam_width_deg=15.0,
        frequency_ghz=28.0,
    )


def _make_ue():
    return UserEquipment(
        id="UE-1",
        position=Point3D(100, 0, 1.5),
        velocity=Point3D(0, 0, 0),
        ue_type="pedestrian",
        color="#FF0000",
    )


def _make_scenario():
    bs = _make_bs()
    ue = _make_ue()
    buildings = [Building("b1", 50, 0, 20, 20, 100)]
    return Scenario(
        id="test",
        name="Test",
        description="Test scenario",
        buildings=buildings,
        base_station=bs,
        ues=[ue],
    )


def _make_paths():
    paths = [
        RayPath(
            id="los",
            ue_id="UE-1",
            path_type="los",
            points=[Point3D(0, 0, 200), Point3D(100, 0, 1.5)],
            distance_m=100,
            path_loss_db=100,
            rsrp_dbm=-41,
            sinr_db=20,
            throughput_mbps=200,
            bler=0.01,
            score=0.0,
        ),
        RayPath(
            id="blocked",
            ue_id="UE-1",
            path_type="blocked",
            points=[Point3D(0, 0, 200), Point3D(100, 0, 1.5)],
            distance_m=100,
            is_blocked=True,
            path_loss_db=130,
            rsrp_dbm=-71,
            sinr_db=-5,
            throughput_mbps=10,
            bler=0.8,
            score=0.0,
        ),
        RayPath(
            id="reflection",
            ue_id="UE-1",
            path_type="reflection",
            points=[Point3D(0, 0, 200), Point3D(40, 10, 100), Point3D(100, 0, 1.5)],
            distance_m=150,
            interactions=1,
            path_loss_db=115,
            rsrp_dbm=-56,
            sinr_db=8,
            throughput_mbps=80,
            bler=0.15,
            score=0.0,
        ),
        RayPath(
            id="diffraction",
            ue_id="UE-1",
            path_type="diffraction",
            points=[Point3D(0, 0, 200), Point3D(45, 5, 100), Point3D(100, 0, 1.5)],
            distance_m=155,
            interactions=1,
            path_loss_db=125,
            rsrp_dbm=-66,
            sinr_db=0,
            throughput_mbps=30,
            bler=0.5,
            score=0.0,
        ),
    ]
    return paths


class TestTraditionalOptimizer:
    def test_selects_direct_path(self):
        opt = TraditionalBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert decision.selected_path_id in ("los", "blocked")

    def test_returns_beam_decision(self):
        opt = TraditionalBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert isinstance(decision, BeamDecision)

    def test_beam_id_is_integer(self):
        opt = TraditionalBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert isinstance(decision.beam_id, int)

    def test_reason_is_non_empty(self):
        opt = TraditionalBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert len(decision.reason) > 0


class TestDTRanOptimizer:
    def test_excludes_blocked(self):
        opt = DTRanBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert decision.selected_path_id != "blocked"

    def test_selects_highest_score_path(self):
        opt = DTRanBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()

        paths[0].sinr_db = 20
        paths[2].sinr_db = 8
        paths[3].sinr_db = 0

        decision = opt.select_best_path(ue, paths, scenario, {})
        assert decision.selected_path_id == "los"

    def test_scores_are_set(self):
        opt = DTRanBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})

        for p in paths:
            if p.id != "blocked":
                assert p.score > 0

    def test_reason_is_non_empty(self):
        opt = DTRanBeamOptimizer()
        ue = _make_ue()
        scenario = _make_scenario()
        paths = _make_paths()
        decision = opt.select_best_path(ue, paths, scenario, {})
        assert len(decision.reason) > 0
