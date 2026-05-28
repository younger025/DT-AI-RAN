import math
from dataclasses import dataclass, field


@dataclass
class Point3D:
    x: float
    y: float
    z: float

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def to_dict(self) -> dict:
        return {"x": self.x, "y": self.y, "z": self.z}


@dataclass
class Building:
    id: str
    center_x: float
    center_y: float
    width: float
    depth: float
    height: float
    material: str = "concrete"
    reflectivity: float = 0.5

    def min_x(self) -> float:
        return self.center_x - self.width / 2

    def max_x(self) -> float:
        return self.center_x + self.width / 2

    def min_y(self) -> float:
        return self.center_y - self.depth / 2

    def max_y(self) -> float:
        return self.center_y + self.depth / 2

    def contains_xy(self, x: float, y: float) -> bool:
        return (
            self.min_x() <= x <= self.max_x()
            and self.min_y() <= y <= self.max_y()
        )

    def corners(self) -> list["Point3D"]:
        h = self.height
        return [
            Point3D(self.min_x(), self.min_y(), 0),
            Point3D(self.max_x(), self.min_y(), 0),
            Point3D(self.max_x(), self.max_y(), 0),
            Point3D(self.min_x(), self.max_y(), 0),
            Point3D(self.min_x(), self.min_y(), h),
            Point3D(self.max_x(), self.min_y(), h),
            Point3D(self.max_x(), self.max_y(), h),
            Point3D(self.min_x(), self.max_y(), h),
        ]

    def wall_midpoints(self) -> list["Point3D"]:
        h_half = self.height / 2
        return [
            Point3D(self.center_x, self.min_y(), h_half),
            Point3D(self.max_x(), self.center_y, h_half),
            Point3D(self.center_x, self.max_y(), h_half),
            Point3D(self.min_x(), self.center_y, h_half),
        ]

    def top_center(self) -> "Point3D":
        return Point3D(self.center_x, self.center_y, self.height)


@dataclass
class BaseStation:
    id: str
    position: Point3D
    tx_power_dbm: float
    antenna_gain_dbi: float
    beam_width_deg: float
    frequency_ghz: float


@dataclass
class UserEquipment:
    id: str
    position: Point3D
    velocity: Point3D
    ue_type: str
    color: str

    def move(self, dt: float) -> None:
        self.position.x += self.velocity.x * dt
        self.position.y += self.velocity.y * dt
        self.position.z += self.velocity.z * dt


@dataclass
class RayPath:
    id: str
    ue_id: str
    path_type: str
    points: list[Point3D] = field(default_factory=list)
    distance_m: float = 0.0
    interactions: int = 0
    is_blocked: bool = False
    path_loss_db: float = 0.0
    rsrp_dbm: float = -999.0
    sinr_db: float = -999.0
    throughput_mbps: float = 0.0
    bler: float = 1.0
    score: float = 0.0
    selected: bool = False


@dataclass
class BeamDecision:
    ue_id: str
    selected_path_id: str
    beam_azimuth_deg: float
    beam_elevation_deg: float
    beam_id: int
    reason: str
    expected_gain_db: float


@dataclass
class Scenario:
    id: str
    name: str
    description: str
    buildings: list[Building] = field(default_factory=list)
    base_station: BaseStation = None
    ues: list[UserEquipment] = field(default_factory=list)
    coverage_radius_m: float = 300.0


@dataclass
class SimulationResult:
    mode: str
    scenario: Scenario
    paths_by_ue: dict = field(default_factory=dict)
    decisions_by_ue: dict = field(default_factory=dict)
    global_kpis: dict = field(default_factory=dict)
