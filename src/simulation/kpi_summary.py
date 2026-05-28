from src.data_models import RayPath, BeamDecision, SimulationResult


def summarize_global_kpis(
    paths_by_ue: dict[str, list[RayPath]],
    decisions_by_ue: dict[str, BeamDecision],
) -> dict:
    selected_sinrs = []
    selected_throughputs = []
    selected_path_losses = []
    selected_blers = []

    for ue_id, decision in decisions_by_ue.items():
        paths = paths_by_ue.get(ue_id, [])
        selected_path = None
        for p in paths:
            if p.id == decision.selected_path_id:
                selected_path = p
                break

        if selected_path:
            selected_sinrs.append(selected_path.sinr_db)
            selected_throughputs.append(selected_path.throughput_mbps)
            selected_path_losses.append(selected_path.path_loss_db)
            selected_blers.append(selected_path.bler)

    n = len(selected_sinrs)
    if n == 0:
        return {
            "avg_sinr_db": 0,
            "avg_throughput_mbps": 0,
            "avg_path_loss_db": 0,
            "avg_bler": 1.0,
            "outage_probability": 1.0,
        }

    avg_sinr = sum(selected_sinrs) / n
    avg_throughput = sum(selected_throughputs) / n
    avg_path_loss = sum(selected_path_losses) / n
    avg_bler = sum(selected_blers) / n
    outage_count = sum(1 for s in selected_sinrs if s < 0)
    outage_prob = outage_count / n

    return {
        "avg_sinr_db": avg_sinr,
        "avg_throughput_mbps": avg_throughput,
        "avg_path_loss_db": avg_path_loss,
        "avg_bler": avg_bler,
        "outage_probability": outage_prob,
    }


def compare_results(
    traditional_result: SimulationResult,
    dt_result: SimulationResult,
) -> dict:
    trad_kpis = traditional_result.global_kpis
    dt_kpis = dt_result.global_kpis

    sinr_gain = dt_kpis["avg_sinr_db"] - trad_kpis["avg_sinr_db"]
    tput_ratio = (
        dt_kpis["avg_throughput_mbps"] / max(trad_kpis["avg_throughput_mbps"], 0.01)
    )
    pl_reduction = trad_kpis["avg_path_loss_db"] - dt_kpis["avg_path_loss_db"]
    bler_reduction = trad_kpis["avg_bler"] - dt_kpis["avg_bler"]
    outage_reduction = (
        trad_kpis["outage_probability"] - dt_kpis["outage_probability"]
    )

    return {
        "sinr_gain_db": sinr_gain,
        "throughput_gain_ratio": tput_ratio,
        "path_loss_reduction_db": pl_reduction,
        "bler_reduction": bler_reduction,
        "outage_reduction": outage_reduction,
        "traditional_kpis": trad_kpis,
        "dt_ran_kpis": dt_kpis,
    }
