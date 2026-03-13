import random
import unittest

from generator.param_space import DEFAULT_PARAMETER_SPACE, sample_bracket_parameters


class ParamSpaceTests(unittest.TestCase):
    def test_sampling_is_reproducible(self) -> None:
        left = sample_bracket_parameters(index=7, rng=random.Random(1234))
        right = sample_bracket_parameters(index=7, rng=random.Random(1234))
        self.assertEqual(left, right)

    def test_sampled_geometry_respects_constraints(self) -> None:
        params = sample_bracket_parameters(index=2, rng=random.Random(99), space=DEFAULT_PARAMETER_SPACE)

        edge_margin = max(DEFAULT_PARAMETER_SPACE.min_hole_edge_margin, params.thickness)
        self.assertGreaterEqual(params.hole_spacing, params.hole_diameter + DEFAULT_PARAMETER_SPACE.min_hole_gap)
        self.assertLessEqual(params.hole_spacing, params.width - params.hole_diameter - (2 * edge_margin))
        self.assertLessEqual(params.hole_diameter, params.height - (2 * edge_margin))


if __name__ == "__main__":
    unittest.main()
