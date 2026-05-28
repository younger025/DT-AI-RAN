import numpy as np
import plotly.graph_objects as go
from src.data_models import SimulationResult, Building, BaseStation, UserEquipment, RayPath, BeamDecision
from src.config import (
    COLOR_BUILDING,
    COLOR_BUILDING_TRANSPARENT,
    COLOR_BUILDING_LINE,
    COLOR_BS,
    COLOR_LOS,
    COLOR_BLOCKED,
    COLOR_REFLECTION,
    COLOR_DIFFRACTION,
    COLOR_SCATTERING,
    COLOR_SELECTED,
    COLOR_COVERAGE,
    COLOR_BEAM,
    COLOR_PLOT_BG,
    COLOR_PLOT_PAPER_BG,
    COLOR_PLOT_GRID,
    COLOR_PLOT_AXIS,
    COLOR_PLOT_FONT,
)
from src.ui.i18n import t


def create_building_meshes(buildings: list[Building], transparent: bool = False) -> list:
    traces = []
    color = COLOR_BUILDING_TRANSPARENT if transparent else COLOR_BUILDING

    for b in buildings:
        x0, x1 = b.min_x(), b.max_x()
        y0, y1 = b.min_y(), b.max_y()
        z0, z1 = 0, b.height

        x_verts = [x0, x1, x1, x0, x0, x1, x1, x0]
        y_verts = [y0, y0, y1, y1, y0, y0, y1, y1]
        z_verts = [z0, z0, z0, z0, z1, z1, z1, z1]

        i_faces = [0, 0, 4, 4, 0, 1, 2, 3, 4, 5, 6, 7]
        j_faces = [1, 2, 5, 6, 4, 5, 6, 7, 5, 6, 7, 4]
        k_faces = [2, 3, 6, 7, 1, 2, 3, 0, 1, 2, 3, 0]

        traces.append(
            go.Mesh3d(
                x=x_verts,
                y=y_verts,
                z=z_verts,
                i=i_faces,
                j=j_faces,
                k=k_faces,
                color=color,
                opacity=0.3 if transparent else 0.75,
                flatshading=True,
                hovertext=f"{b.id}<br>Material: {b.material}<br>Height: {b.height:.0f}m",
                hoverinfo="text",
                showlegend=False,
            )
        )
    return traces


def create_bs_trace(bs: BaseStation):
    return go.Scatter3d(
        x=[bs.position.x],
        y=[bs.position.y],
        z=[bs.position.z],
        mode="markers+text",
        marker=dict(
            size=14,
            color=COLOR_BS,
            symbol="diamond",
            line=dict(color="#FFFFFF", width=2),
        ),
        text="BS",
        textposition="top center",
        textfont=dict(color=COLOR_BS, size=14),
        name=t("kpi_bs_name"),
        hovertext=f"BS<br>Tx: {bs.tx_power_dbm} dBm<br>Freq: {bs.frequency_ghz} GHz",
        hoverinfo="text",
    )


def create_ue_traces(ues: list[UserEquipment]) -> list:
    traces = []
    for ue in ues:
        traces.append(
            go.Scatter3d(
                x=[ue.position.x],
                y=[ue.position.y],
                z=[ue.position.z],
                mode="markers+text",
                marker=dict(
                    size=9,
                    color=ue.color,
                    symbol="circle",
                    line=dict(color="#FFFFFF", width=1.5),
                ),
                text=ue.id,
                textposition="top center",
                textfont=dict(color=ue.color, size=11),
                name=ue.id,
                hovertext=t("scene_ue_hover").format(id=ue.id, type=ue.ue_type, x=ue.position.x, y=ue.position.y),
                hoverinfo="text",
            )
        )
    return traces


def _path_to_xyz(path: RayPath):
    xs = [pt.x for pt in path.points]
    ys = [pt.y for pt in path.points]
    zs = [pt.z for pt in path.points]
    return xs, ys, zs


def create_path_trace(path: RayPath):
    xs, ys, zs = _path_to_xyz(path)
    is_selected = path.selected

    color_map = {
        "los": COLOR_LOS,
        "blocked": COLOR_BLOCKED,
        "reflection": COLOR_REFLECTION,
        "diffraction": COLOR_DIFFRACTION,
        "scattering": COLOR_SCATTERING,
    }
    color = COLOR_SELECTED if is_selected else color_map.get(path.path_type, "#888888")

    dash_map = {"blocked": "dash"}
    line_dash = dash_map.get(path.path_type, "solid")

    width = 6 if is_selected else (3 if path.path_type == "los" else 2)
    opacity_val = 1.0 if is_selected else (0.85 if path.path_type in ("los", "blocked") else 0.55)

    path_type_names = {
        "los": "LoS直射",
        "blocked": "被遮挡",
        "reflection": "反射",
        "diffraction": "绕射",
        "scattering": "散射",
    }
    path_type_cn = path_type_names.get(path.path_type, path.path_type.upper())

    hover_text = (
        f"{path_type_cn}<br>"
        f"UE: {path.ue_id}<br>"
        f"距离: {path.distance_m:.1f}m<br>"
        f"路径损耗: {path.path_loss_db:.1f}dB<br>"
        f"RSRP: {path.rsrp_dbm:.1f}dBm<br>"
        f"SINR: {path.sinr_db:.1f}dB<br>"
        f"吞吐: {path.throughput_mbps:.1f}Mbps<br>"
        f"BLER: {path.bler:.2%}<br>"
        f"评分: {path.score:.3f}"
    )

    return go.Scatter3d(
        x=xs,
        y=ys,
        z=zs,
        mode="lines",
        line=dict(color=color, width=width, dash=line_dash),
        opacity=opacity_val,
        hovertext=hover_text,
        hoverinfo="text",
        name=f"{path.path_type}_{path.id}",
        showlegend=False,
    )


def create_beam_trace(
    bs: BaseStation,
    decision: BeamDecision,
    length_m: float = 120.0,
):
    import math
    az_rad = math.radians(decision.beam_azimuth_deg)
    el_rad = math.radians(decision.beam_elevation_deg)

    dx = length_m * math.cos(el_rad) * math.cos(az_rad)
    dy = length_m * math.cos(el_rad) * math.sin(az_rad)
    dz = length_m * math.sin(el_rad)

    xs = [bs.position.x, bs.position.x + dx]
    ys = [bs.position.y, bs.position.y + dy]
    zs = [bs.position.z, bs.position.z + dz]

    hover_text = t("kpi_beam_hover").format(
        bid=decision.beam_id,
        az=decision.beam_azimuth_deg,
        el=decision.beam_elevation_deg,
        reason=decision.reason,
    )

    return go.Scatter3d(
        x=xs,
        y=ys,
        z=zs,
        mode="lines",
        line=dict(color=COLOR_BEAM, width=8),
        opacity=0.55,
        hovertext=hover_text,
        hoverinfo="text",
        name=t("kpi_beam_name"),
        showlegend=False,
    )


def create_coverage_circle_trace(bs: BaseStation, radius_m: float):
    n = 64
    angles = np.linspace(0, 2 * np.pi, n)
    xs = bs.position.x + radius_m * np.cos(angles)
    ys = bs.position.y + radius_m * np.sin(angles)
    zs = np.full(n, bs.position.z)

    return go.Scatter3d(
        x=xs,
        y=ys,
        z=zs,
        mode="lines",
        line=dict(color=COLOR_BS, width=1.5, dash="dot"),
        opacity=0.4,
        name=t("kpi_coverage_name"),
        hovertext=f"覆盖半径: {radius_m}m",
        hoverinfo="text",
        showlegend=False,
    )


def build_scene_figure(
    result: SimulationResult,
    show_all_paths: bool,
    show_selected_only: bool,
    show_coverage: bool,
    title: str,
):
    fig = go.Figure()
    scenario = result.scenario

    is_dt_ran = result.mode == "dt_ran"
    building_traces = create_building_meshes(scenario.buildings, transparent=is_dt_ran)
    for tr in building_traces:
        fig.add_trace(tr)

    bs_trace = create_bs_trace(scenario.base_station)
    fig.add_trace(bs_trace)

    if show_coverage:
        cov_trace = create_coverage_circle_trace(
            scenario.base_station, scenario.coverage_radius_m
        )
        fig.add_trace(cov_trace)

    ue_traces = create_ue_traces(scenario.ues)
    for tr in ue_traces:
        fig.add_trace(tr)

    for ue_id, paths in result.paths_by_ue.items():
        for path in paths:
            should_show = False
            if show_all_paths:
                should_show = True
            if show_selected_only and path.selected:
                should_show = True
            if path.path_type == "los" and not show_selected_only:
                should_show = True
            if path.path_type == "blocked" and not show_selected_only:
                should_show = True

            if should_show:
                path_trace = create_path_trace(path)
                fig.add_trace(path_trace)

    for ue_id, decision in result.decisions_by_ue.items():
        beam_trace = create_beam_trace(scenario.base_station, decision)
        fig.add_trace(beam_trace)

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(color=COLOR_PLOT_FONT, size=16),
            x=0.5,
        ) if title else None,
        scene=dict(
            xaxis=dict(
                title="X (m)",
                backgroundcolor=COLOR_PLOT_BG,
                gridcolor=COLOR_PLOT_GRID,
                showbackground=True,
                color=COLOR_PLOT_AXIS,
            ),
            yaxis=dict(
                title="Y (m)",
                backgroundcolor=COLOR_PLOT_BG,
                gridcolor=COLOR_PLOT_GRID,
                showbackground=True,
                color=COLOR_PLOT_AXIS,
            ),
            zaxis=dict(
                title="Z (m)",
                backgroundcolor=COLOR_PLOT_BG,
                gridcolor=COLOR_PLOT_GRID,
                showbackground=True,
                color=COLOR_PLOT_AXIS,
            ),
            aspectmode="data",
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.0),
                up=dict(x=0, y=0, z=1),
            ),
        ),
        paper_bgcolor=COLOR_PLOT_PAPER_BG,
        plot_bgcolor=COLOR_PLOT_BG,
        margin=dict(l=0, r=0, t=40, b=0),
        height=650,
        showlegend=False,
        hovermode="closest",
    )

    return fig
