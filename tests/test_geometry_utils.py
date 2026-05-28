import math
from src.data_models import Point3D, Building
from src.geometry.geometry_utils import (
    distance_3d,
    distance_2d,
    azimuth_deg,
    elevation_deg,
    segments_intersect_2d,
    line_intersects_building_2d,
    is_los_blocked,
    path_distance,
)


class TestDistance3D:
    def test_simple_case(self):
        p1 = Point3D(0, 0, 0)
        p2 = Point3D(3, 4, 0)
        assert abs(distance_3d(p1, p2) - 5.0) < 1e-6

    def test_3d_case(self):
        p1 = Point3D(0, 0, 0)
        p2 = Point3D(1, 2, 2)
        assert abs(distance_3d(p1, p2) - 3.0) < 1e-6


class TestDistance2D:
    def test_simple_case(self):
        p1 = Point3D(0, 0, 5)
        p2 = Point3D(3, 4, 10)
        assert abs(distance_2d(p1, p2) - 5.0) < 1e-6


class TestAzimuth:
    def test_east(self):
        p1 = Point3D(0, 0, 0)
        p2 = Point3D(1, 0, 0)
        assert abs(azimuth_deg(p1, p2) - 0.0) < 1e-6

    def test_north(self):
        p1 = Point3D(0, 0, 0)
        p2 = Point3D(0, 1, 0)
        assert abs(azimuth_deg(p1, p2) - 90.0) < 1e-6


class TestElevation:
    def test_level(self):
        p1 = Point3D(0, 0, 10)
        p2 = Point3D(10, 0, 10)
        assert abs(elevation_deg(p1, p2)) < 1e-6

    def test_upward(self):
        p1 = Point3D(0, 0, 0)
        p2 = Point3D(10, 0, 10)
        assert elevation_deg(p1, p2) > 0


class TestSegmentsIntersect:
    def test_crossing(self):
        a = Point3D(0, 0, 0)
        b = Point3D(2, 2, 0)
        c = Point3D(0, 2, 0)
        d = Point3D(2, 0, 0)
        assert segments_intersect_2d(a, b, c, d) is True

    def test_parallel(self):
        a = Point3D(0, 0, 0)
        b = Point3D(2, 2, 0)
        c = Point3D(0, 1, 0)
        d = Point3D(2, 3, 0)
        assert segments_intersect_2d(a, b, c, d) is False


class TestLineIntersectsBuilding:
    def test_through_building(self):
        bld = Building("b1", 0, 0, 10, 10, 50)
        p1 = Point3D(-20, 0, 30)
        p2 = Point3D(20, 0, 30)
        assert line_intersects_building_2d(p1, p2, bld) is True

    def test_miss_building(self):
        bld = Building("b1", 0, 0, 10, 10, 50)
        p1 = Point3D(-20, 20, 30)
        p2 = Point3D(20, 20, 30)
        assert line_intersects_building_2d(p1, p2, bld) is False


class TestIsLosBlocked:
    def test_blocking_building(self):
        bld = Building("b1", 0, 0, 10, 10, 50)
        bld2 = Building("b2", 30, 30, 5, 5, 20)
        p1 = Point3D(-30, 0, 60)
        p2 = Point3D(30, 0, 1.5)
        blocked, blocking = is_los_blocked(p1, p2, [bld, bld2])
        assert blocked is True
        if blocking:
            assert blocking.id == "b1"

    def test_no_blocking(self):
        bld = Building("b1", 0, 0, 10, 10, 10)
        p1 = Point3D(-30, 0, 60)
        p2 = Point3D(30, 0, 60)
        blocked, blocking = is_los_blocked(p1, p2, [bld])
        assert blocked is False


class TestPathDistance:
    def test_two_points(self):
        pts = [Point3D(0, 0, 0), Point3D(3, 4, 0)]
        assert abs(path_distance(pts) - 5.0) < 1e-6

    def test_three_points(self):
        pts = [Point3D(0, 0, 0), Point3D(3, 0, 0), Point3D(3, 4, 0)]
        assert abs(path_distance(pts) - 7.0) < 1e-6
