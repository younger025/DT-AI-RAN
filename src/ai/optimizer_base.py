import math
from src.data_models import UserEquipment, RayPath, Scenario, BeamDecision
from src.geometry.geometry_utils import azimuth_deg, elevation_deg


class BeamOptimizerBase:
    name: str = "Base Optimizer"

    def select_best_path(
        self,
        ue: UserEquipment,
        candidate_paths: list[RayPath],
        scenario: Scenario,
        context: dict,
    ) -> BeamDecision:
        raise NotImplementedError

    def compute_beam_id(
        self,
        azimuth_deg_val: float,
        elevation_deg_val: float,
        beam_width_deg: float,
    ) -> int:
        az_idx = int(azimuth_deg_val / beam_width_deg) % int(360 / beam_width_deg)
        el_idx = max(0, int((elevation_deg_val + 90) / beam_width_deg))
        return az_idx * 100 + el_idx

    def _build_decision(
        self,
        ue: UserEquipment,
        path: RayPath,
        scenario: Scenario,
        reason: str,
        expected_gain_db: float,
    ) -> BeamDecision:
        bs_pos = scenario.base_station.position
        if len(path.points) >= 3:
            target = path.points[1]
        elif len(path.points) >= 2:
            target = path.points[-1]
        else:
            target = ue.position

        az = azimuth_deg(bs_pos, target)
        el = elevation_deg(bs_pos, target)
        beam_id = self.compute_beam_id(az, el, scenario.base_station.beam_width_deg)

        return BeamDecision(
            ue_id=ue.id,
            selected_path_id=path.id,
            beam_azimuth_deg=az,
            beam_elevation_deg=el,
            beam_id=beam_id,
            reason=reason,
            expected_gain_db=expected_gain_db,
        )
