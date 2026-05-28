import math
from src.data_models import Point3D, Building


def distance_3d(p1: Point3D, p2: Point3D) -> float:
    return math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2 + (p2.z - p1.z) ** 2)


def distance_2d(p1: Point3D, p2: Point3D) -> float:
    return math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2)


def azimuth_deg(p1: Point3D, p2: Point3D) -> float:
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    angle = math.degrees(math.atan2(dy, dx))
    if angle < 0:
        angle += 360.0
    return angle


def elevation_deg(p1: Point3D, p2: Point3D) -> float:
    d2d = distance_2d(p1, p2)
    if d2d < 1e-6:
        return 90.0 if p2.z > p1.z else -90.0
    dz = p2.z - p1.z
    return math.degrees(math.atan2(dz, d2d))


def _orientation_2d(a: Point3D, b: Point3D, c: Point3D) -> float:
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _on_segment(a: Point3D, b: Point3D, c: Point3D) -> bool:
    return (
        min(a.x, b.x) <= c.x <= max(a.x, b.x)
        and min(a.y, b.y) <= c.y <= max(a.y, b.y)
    )


def segments_intersect_2d(
    a: Point3D, b: Point3D, c: Point3D, d: Point3D
) -> bool:
    o1 = _orientation_2d(a, b, c)
    o2 = _orientation_2d(a, b, d)
    o3 = _orientation_2d(c, d, a)
    o4 = _orientation_2d(c, d, b)

    if o1 * o2 < 0 and o3 * o4 < 0:
        return True

    if o1 == 0 and _on_segment(a, b, c):
        return True
    if o2 == 0 and _on_segment(a, b, d):
        return True
    if o3 == 0 and _on_segment(c, d, a):
        return True
    if o4 == 0 and _on_segment(c, d, b):
        return True

    return False


def line_intersects_building_2d(
    p1: Point3D, p2: Point3D, building: Building
) -> bool:
    bx_min = building.min_x()
    bx_max = building.max_x()
    by_min = building.min_y()
    by_max = building.max_y()

    corners_2d = [
        (bx_min, by_min),
        (bx_max, by_min),
        (bx_max, by_max),
        (bx_min, by_max),
    ]

    for i in range(4):
        c1_pt = Point3D(corners_2d[i][0], corners_2d[i][1], 0)
        c2_pt = Point3D(corners_2d[(i + 1) % 4][0], corners_2d[(i + 1) % 4][1], 0)
        if segments_intersect_2d(p1, p2, c1_pt, c2_pt):
            return True

    return False


def is_los_blocked(
    p1: Point3D,
    p2: Point3D,
    buildings: list[Building],
    ignore_building_id: str | None = None,
) -> tuple[bool, Building | None]:
    for b in buildings:
        if ignore_building_id is not None and b.id == ignore_building_id:
            continue
        if line_intersects_building_2d(p1, p2, b):
            z_at_intersect = b.height
            p1_z = p1.z
            p2_z = p2.z
            d_total = distance_2d(p1, p2)
            if d_total < 1e-6:
                continue
            d_to_b = distance_2d(p1, Point3D(b.center_x, b.center_y, 0))
            if d_to_b > d_total:
                z_at_path = p1_z
            else:
                t = d_to_b / d_total
                z_at_path = p1_z + t * (p2_z - p1_z)

            if z_at_path < z_at_intersect:
                return True, b
    return False, None


def path_distance(points: list[Point3D]) -> float:
    total = 0.0
    for i in range(len(points) - 1):
        total += distance_3d(points[i], points[i + 1])
    return total
