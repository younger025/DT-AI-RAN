from src.data_models import UserEquipment


def update_ue_positions(
    ues: list[UserEquipment],
    dt: float,
    city_size_m: float,
) -> None:
    half = city_size_m / 2 - 20

    for ue in ues:
        ue.move(dt)

        if ue.position.x < -half:
            ue.position.x = -half
            ue.velocity.x = abs(ue.velocity.x)
        elif ue.position.x > half:
            ue.position.x = half
            ue.velocity.x = -abs(ue.velocity.x)

        if ue.position.y < -half:
            ue.position.y = -half
            ue.velocity.y = abs(ue.velocity.y)
        elif ue.position.y > half:
            ue.position.y = half
            ue.velocity.y = -abs(ue.velocity.y)


def reset_mobile_ue_path(ues: list[UserEquipment]) -> None:
    pass
