from src.propagation.channel_models import (
    fspl_db,
    material_reflection_loss_db,
    path_loss_db,
    rsrp_dbm,
    sinr_db,
    throughput_mbps,
    bler_from_sinr,
)


class TestFSPL:
    def test_distance_increases_loss(self):
        pl1 = fspl_db(10, 28)
        pl2 = fspl_db(100, 28)
        assert pl2 > pl1

    def test_frequency_increases_loss(self):
        pl1 = fspl_db(100, 28)
        pl2 = fspl_db(100, 60)
        assert pl2 > pl1


class TestMaterialReflectionLoss:
    def test_glass_less_than_concrete(self):
        glass_loss = material_reflection_loss_db("glass")
        concrete_loss = material_reflection_loss_db("concrete")
        assert glass_loss < concrete_loss


class TestPathLoss:
    def test_reflection_adds_loss(self):
        los_pl = path_loss_db(100, 28, "los", 0)
        ref_pl = path_loss_db(100, 28, "reflection", 1, "concrete")
        assert ref_pl > los_pl

    def test_diffraction_adds_loss(self):
        los_pl = path_loss_db(100, 28, "los", 0)
        diff_pl = path_loss_db(100, 28, "diffraction", 1)
        assert diff_pl > los_pl


class TestRSRP:
    def test_basic_calculation(self):
        result = rsrp_dbm(30, 24, 5, 100)
        assert result == 30 + 24 + 5 - 100


class TestSINR:
    def test_positive_sinr(self):
        result = sinr_db(-70, -94, -90)
        assert result > 0

    def test_sinr_decreases_with_interference(self):
        r1 = sinr_db(-70, -94, -90)
        r2 = sinr_db(-70, -94, 5)
        assert r1 > r2


class TestThroughput:
    def test_higher_sinr_more_throughput(self):
        t1 = throughput_mbps(10, 100)
        t2 = throughput_mbps(20, 100)
        assert t2 > t1

    def test_wider_bandwidth_more_throughput(self):
        t1 = throughput_mbps(15, 50)
        t2 = throughput_mbps(15, 100)
        assert t2 > t1


class TestBLER:
    def test_higher_sinr_lower_bler(self):
        b1 = bler_from_sinr(20)
        b2 = bler_from_sinr(-5)
        assert b1 < b2

    def test_threshold_behavior(self):
        b = bler_from_sinr(5.0)
        assert abs(b - 0.5) < 0.01
