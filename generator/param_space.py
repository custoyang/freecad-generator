from __future__ import annotations

from dataclasses import asdict, dataclass, field
import random


@dataclass(frozen=True)
class NumericRange:
    minimum: float
    maximum: float

    def sample(self, rng: random.Random) -> float:
        return rng.uniform(self.minimum, self.maximum)


@dataclass(frozen=True)
class ParameterSpace:
    width: NumericRange = field(default_factory=lambda: NumericRange(40.0, 120.0))
    height: NumericRange = field(default_factory=lambda: NumericRange(20.0, 80.0))
    thickness: NumericRange = field(default_factory=lambda: NumericRange(4.0, 14.0))
    hole_diameter: NumericRange = field(default_factory=lambda: NumericRange(4.0, 18.0))
    hole_spacing: NumericRange = field(default_factory=lambda: NumericRange(18.0, 90.0))
    fillet_radius: NumericRange = field(default_factory=lambda: NumericRange(0.5, 5.0))
    min_hole_edge_margin: float = 6.0
    min_hole_gap: float = 8.0
    max_resamples: int = 100


DEFAULT_PARAMETER_SPACE = ParameterSpace()


@dataclass(frozen=True)
class BracketParameters:
    part_id: str
    width: float
    height: float
    thickness: float
    hole_diameter: float
    hole_spacing: float
    fillet_radius: float
    family: str = "mechanical_bracket"

    def to_metadata(self) -> dict[str, float | str]:
        payload = asdict(self)
        payload["id"] = payload.pop("part_id")
        return {key: round(value, 3) if isinstance(value, float) else value for key, value in payload.items()}


def _round(value: float) -> float:
    return round(value, 3)


def sample_bracket_parameters(
    index: int,
    rng: random.Random,
    space: ParameterSpace = DEFAULT_PARAMETER_SPACE,
) -> BracketParameters:
    for _ in range(space.max_resamples):
        width = space.width.sample(rng)
        height = space.height.sample(rng)
        thickness = space.thickness.sample(rng)

        hole_edge_margin = max(space.min_hole_edge_margin, thickness)
        max_hole_diameter = min(
            space.hole_diameter.maximum,
            height - (2.0 * hole_edge_margin),
            (width - (2.0 * hole_edge_margin) - space.min_hole_gap) / 2.0,
        )

        if max_hole_diameter <= space.hole_diameter.minimum:
            continue

        hole_diameter = rng.uniform(space.hole_diameter.minimum, max_hole_diameter)

        min_spacing = max(space.hole_spacing.minimum, hole_diameter + space.min_hole_gap)
        max_spacing = min(space.hole_spacing.maximum, width - hole_diameter - (2.0 * hole_edge_margin))

        if max_spacing <= min_spacing:
            continue

        hole_spacing = rng.uniform(min_spacing, max_spacing)

        max_fillet_radius = min(
            space.fillet_radius.maximum,
            max(0.0, (thickness / 2.0) - 0.2),
            width / 8.0,
            height / 8.0,
        )

        if max_fillet_radius <= space.fillet_radius.minimum:
            fillet_radius = 0.0
        else:
            fillet_radius = rng.uniform(space.fillet_radius.minimum, max_fillet_radius)

        return BracketParameters(
            part_id=f"part_{index:04d}",
            width=_round(width),
            height=_round(height),
            thickness=_round(thickness),
            hole_diameter=_round(hole_diameter),
            hole_spacing=_round(hole_spacing),
            fillet_radius=_round(fillet_radius),
        )

    raise ValueError("Unable to sample a valid bracket within the configured parameter space.")
