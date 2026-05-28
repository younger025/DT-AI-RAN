from src.data_models import UserEquipment, RayPath, Scenario, BeamDecision
from src.ai.optimizer_base import BeamOptimizerBase


class TraditionalBeamOptimizer(BeamOptimizerBase):
    name = "Traditional RAN"

    def select_best_path(
        self,
        ue: UserEquipment,
        candidate_paths: list[RayPath],
        scenario: Scenario,
        context: dict,
    ) -> BeamDecision:
        los_paths = [p for p in candidate_paths if p.path_type in ("los", "blocked")]
        if not los_paths:
            los_paths = candidate_paths

        best = los_paths[0]
        for p in los_paths:
            if p.sinr_db > best.sinr_db:
                best = p

        best.selected = True
        return self._build_decision(
            ue, best, scenario,
            reason="Traditional RAN: direct-path beam only, no environmental awareness",
            expected_gain_db=0.0,
        )
