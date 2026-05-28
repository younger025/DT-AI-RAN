from src.data_models import UserEquipment, RayPath, Scenario, BeamDecision
from src.ai.optimizer_base import BeamOptimizerBase
from src.config import (
    SCORE_WEIGHT_SINR,
    SCORE_WEIGHT_THROUGHPUT,
    SCORE_WEIGHT_PATH_LOSS,
    SCORE_WEIGHT_STABILITY,
    PATH_TYPE_STABILITY,
)


class DTRanBeamOptimizer(BeamOptimizerBase):
    name = "DT-RAN AI Optimizer"

    def score_path(self, path: RayPath) -> float:
        sinr_score = max(0.0, min(1.0, (path.sinr_db + 20.0) / 60.0))
        tput_score = min(1.0, path.throughput_mbps / 500.0)
        pl_score = max(0.0, 1.0 - path.path_loss_db / 200.0)
        stability = PATH_TYPE_STABILITY.get(path.path_type, 0.0)

        score = (
            SCORE_WEIGHT_SINR * sinr_score
            + SCORE_WEIGHT_THROUGHPUT * tput_score
            + SCORE_WEIGHT_PATH_LOSS * pl_score
            + SCORE_WEIGHT_STABILITY * stability
        )
        return score

    def select_best_path(
        self,
        ue: UserEquipment,
        candidate_paths: list[RayPath],
        scenario: Scenario,
        context: dict,
    ) -> BeamDecision:
        valid_paths = [p for p in candidate_paths if not p.is_blocked and p.path_type != "blocked"]

        if not valid_paths:
            los_paths = [p for p in candidate_paths if p.path_type in ("los", "blocked")]
            if los_paths:
                best = los_paths[0]
                best.selected = True
                return self._build_decision(
                    ue, best, scenario,
                    reason="DT-RAN: no usable NLoS path found, fallback to direct path",
                    expected_gain_db=0.0,
                )
            valid_paths = candidate_paths

        for p in valid_paths:
            p.score = self.score_path(p)

        valid_paths.sort(key=lambda p: p.score, reverse=True)
        best = valid_paths[0]

        best.selected = True

        los_path = next((p for p in candidate_paths if p.path_type == "los"), None)
        traditional_sinr = los_path.sinr_db if los_path else best.sinr_db
        gain_db = best.sinr_db - traditional_sinr

        path_type_names = {
            "los": "Direct LoS",
            "reflection": "Building Reflection",
            "diffraction": "Edge Diffraction",
            "scattering": "Surface Scattering",
            "blocked": "Blocked Direct",
        }
        path_type_label = path_type_names.get(best.path_type, best.path_type)

        if gain_db > 1.0:
            reason = (
                f"DT-RAN AI selected {path_type_label} (SINR={best.sinr_db:.1f}dB, "
                f"Score={best.score:.2f}) over traditional direct path "
                f"(gain: +{gain_db:.1f}dB)"
            )
        elif best.path_type == "los":
            reason = (
                f"DT-RAN AI verified {path_type_label} path is optimal "
                f"(SINR={best.sinr_db:.1f}dB, Score={best.score:.2f})"
            )
        else:
            reason = (
                f"DT-RAN AI selected {path_type_label} (SINR={best.sinr_db:.1f}dB, "
                f"Score={best.score:.2f})"
            )

        return self._build_decision(
            ue, best, scenario,
            reason=reason,
            expected_gain_db=max(0.0, gain_db),
        )
