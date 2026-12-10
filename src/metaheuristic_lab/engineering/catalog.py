# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-ENGINEERING-CATALOG-0100

from __future__ import annotations

import math
from typing import Mapping

from metaheuristic_lab.engineering.base import (
    ConstraintSpec, DesignVariable, EngineeringProblem,
)


class PressureVessel(EngineeringProblem):
    id = "pressure_vessel"
    name = "Pressure Vessel Design"
    category = "mechanical / pressure equipment"
    summary = "Minimize vessel fabrication cost subject to thickness, volume and length constraints."
    description = (
        "Four-variable pressure-vessel benchmark. Shell and head thicknesses are snapped "
        "to 0.0625-inch increments; radius and cylindrical length are continuous."
    )
    reference = "Kannan & Kramer (1994), Journal of Mechanical Design, 116(2), 405–411."
    objective_name = "fabrication_cost"
    reference_feasible_design = {
        "Ts": 0.8125, "Th": 0.4375, "R": 42.0984456, "L": 176.6365958,
    }
    reference_feasible_note = "Published-scale feasible regression point used by the v0.10 test suite."
    variables = (
        DesignVariable("Ts", 0.0625, 6.1875, "discrete", 0.0625, "in", "Shell thickness"),
        DesignVariable("Th", 0.0625, 6.1875, "discrete", 0.0625, "in", "Head thickness"),
        DesignVariable("R", 10.0, 200.0, "real", None, "in", "Inner radius"),
        DesignVariable("L", 10.0, 200.0, "real", None, "in", "Cylindrical section length"),
    )
    constraints = (
        ConstraintSpec("shell_thickness", "le", 1.0, "0.0193 R - Ts <= 0"),
        ConstraintSpec("head_thickness", "le", 1.0, "0.00954 R - Th <= 0"),
        ConstraintSpec("required_volume", "le", 1_296_000.0, "Required internal volume >= 1,296,000 in³"),
        ConstraintSpec("maximum_length", "le", 240.0, "L <= 240 in"),
    )

    def objective(self, x: Mapping[str, float]) -> float:
        ts, th, radius, length = x["Ts"], x["Th"], x["R"], x["L"]
        return (
            0.6224 * ts * radius * length
            + 1.7781 * th * radius**2
            + 3.1661 * ts**2 * length
            + 19.84 * ts**2 * radius
        )

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        ts, th, radius, length = x["Ts"], x["Th"], x["R"], x["L"]
        volume = math.pi * radius**2 * length + (4.0 / 3.0) * math.pi * radius**3
        return {
            "shell_thickness": 0.0193 * radius - ts,
            "head_thickness": 0.00954 * radius - th,
            "required_volume": 1_296_000.0 - volume,
            "maximum_length": length - 240.0,
        }


class TensionCompressionSpring(EngineeringProblem):
    id = "tension_compression_spring"
    name = "Tension / Compression Spring"
    category = "mechanical / spring design"
    summary = "Minimize spring weight while satisfying stress, surge frequency and geometry constraints."
    description = "Three-variable spring benchmark with an integer number of active coils."
    reference = "Arora (1989), Introduction to Optimum Design; standard spring design benchmark formulation."
    objective_name = "spring_weight"
    variables = (
        DesignVariable("d", 0.05, 2.0, "real", None, "in", "Wire diameter"),
        DesignVariable("D", 0.25, 1.3, "real", None, "in", "Mean coil diameter"),
        DesignVariable("N", 2, 15, "integer", None, "coils", "Number of active coils"),
    )
    constraints = (
        ConstraintSpec("shear_stress", "le", 1.0, "1 - D³N/(71785 d⁴) <= 0"),
        ConstraintSpec("deflection", "le", 1.0, "Spring deflection constraint"),
        ConstraintSpec("surge_frequency", "le", 1.0, "Surge frequency constraint"),
        ConstraintSpec("outside_diameter", "le", 1.0, "(D+d)/1.5 - 1 <= 0"),
        ConstraintSpec("coil_geometry", "le", 1.0, "d-D <= 0 (positive spring geometry)"),
    )

    def objective(self, x: Mapping[str, float]) -> float:
        return (x["N"] + 2.0) * x["D"] * x["d"]**2

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        d, diameter, coils = x["d"], x["D"], x["N"]
        denominator = 12566.0 * d**3 * (diameter - d)
        if denominator <= 1e-12:
            deflection = 1e6
        else:
            deflection = (
                (4.0 * diameter**2 - d * diameter) / denominator
                + 1.0 / (5108.0 * d**2) - 1.0
            )
        return {
            "shear_stress": 1.0 - (diameter**3 * coils) / (71785.0 * d**4),
            "deflection": deflection,
            "surge_frequency": 1.0 - (140.45 * d) / (diameter**2 * coils),
            "outside_diameter": (diameter + d) / 1.5 - 1.0,
            "coil_geometry": d - diameter,
        }


class WeldedBeam(EngineeringProblem):
    id = "welded_beam"
    name = "Welded Beam Design"
    category = "mechanical / structural design"
    summary = "Minimize weld and beam cost subject to shear, normal stress, buckling and deflection constraints."
    description = (
        "Four-variable welded-beam benchmark. The multiobjective view additionally exposes "
        "the cost-versus-tip-deflection trade-off for Pareto analysis."
    )
    reference = "Deb (2000), Computer Methods in Applied Mechanics and Engineering, 186, 311–338."
    objective_name = "fabrication_cost"
    objective_labels = ("fabrication_cost", "tip_deflection")
    reference_feasible_design = {
        "h": 0.20573, "l": 3.47049, "t": 9.03662, "b": 0.20573,
    }
    reference_feasible_note = "Published-scale feasible regression point used by the v0.10 test suite."
    variables = (
        DesignVariable("h", 0.125, 2.0, "real", None, "in", "Weld thickness"),
        DesignVariable("l", 0.1, 10.0, "real", None, "in", "Weld length"),
        DesignVariable("t", 0.1, 10.0, "real", None, "in", "Beam thickness"),
        DesignVariable("b", 0.1, 2.0, "real", None, "in", "Beam width"),
    )
    constraints = (
        ConstraintSpec("shear_stress", "le", 13_600.0, "Calculated shear stress <= 13,600 psi"),
        ConstraintSpec("normal_stress", "le", 30_000.0, "Calculated normal stress <= 30,000 psi"),
        ConstraintSpec("weld_geometry", "le", 2.0, "h-b <= 0"),
        ConstraintSpec("tip_deflection", "le", 0.25, "Tip deflection <= 0.25 in"),
        ConstraintSpec("buckling_load", "le", 6_000.0, "Applied load must not exceed critical buckling load"),
    )

    @staticmethod
    def _response(x: Mapping[str, float]) -> tuple[float, float, float, float, float]:
        h, length, t, b = x["h"], x["l"], x["t"], x["b"]
        load, span, young, shear_modulus = 6000.0, 14.0, 30_000_000.0, 12_000_000.0
        moment = load * (span + length / 2.0)
        radius = math.sqrt(length**2 / 4.0 + ((h + t) / 2.0)**2)
        inertia = 2.0 * math.sqrt(2.0) * h * length * (
            length**2 / 12.0 + ((h + t) / 2.0)**2
        )
        tau_1 = load / (math.sqrt(2.0) * h * length)
        tau_2 = moment * radius / max(inertia, 1e-12)
        tau = math.sqrt(tau_1**2 + tau_2**2 + tau_1 * tau_2 * length / max(radius, 1e-12))
        sigma = 6.0 * load * span / (b * t**2)
        delta = 4.0 * load * span**3 / (young * b * t**3)
        critical = (
            4.013 * young * math.sqrt(t**2 * b**6 / 36.0) / span**2
            * (1.0 - t / (2.0 * span) * math.sqrt(young / (4.0 * shear_modulus)))
        )
        cost = 1.10471 * h**2 * length + 0.04811 * t * b * (14.0 + length)
        return cost, tau, sigma, delta, critical

    def objective(self, x: Mapping[str, float]) -> float:
        return self._response(x)[0]

    def objective_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        cost, _, _, delta, _ = self._response(x)
        return {"fabrication_cost": cost, "tip_deflection": delta}

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        _, tau, sigma, delta, critical = self._response(x)
        return {
            "shear_stress": tau - 13_600.0,
            "normal_stress": sigma - 30_000.0,
            "weld_geometry": x["h"] - x["b"],
            "tip_deflection": delta - 0.25,
            "buckling_load": 6_000.0 - critical,
        }


class ThreeBarTruss(EngineeringProblem):
    id = "three_bar_truss"
    name = "Three-Bar Truss"
    category = "structural / truss design"
    summary = "Minimize normalized truss volume subject to three stress constraints."
    description = "Two cross-sectional design variables under the classical symmetric three-bar truss formulation."
    reference = "Haftka & Gürdal (1992), Elements of Structural Optimization, 3rd edition."
    objective_name = "structural_weight"
    variables = (
        DesignVariable("A1", 0.01, 1.0, "real", None, "area", "Cross-sectional area of bars 1 and 3"),
        DesignVariable("A2", 0.01, 1.0, "real", None, "area", "Cross-sectional area of bar 2"),
    )
    constraints = (
        ConstraintSpec("stress_bar_1_3", "le", 2.0, "Symmetric outer-bar stress <= 2 (normalized units)"),
        ConstraintSpec("stress_bar_2", "le", 2.0, "Middle-bar stress <= 2 (normalized units)"),
        ConstraintSpec("displacement", "le", 2.0, "Displacement-derived stress bound <= 2 (normalized units)"),
    )

    def objective(self, x: Mapping[str, float]) -> float:
        return 100.0 * (2.0 * math.sqrt(2.0) * x["A1"] + x["A2"])

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        a1, a2 = x["A1"], x["A2"]
        denominator = max(math.sqrt(2.0) * a1**2 + 2.0 * a1 * a2, 1e-12)
        return {
            "stress_bar_1_3": 2.0 * (math.sqrt(2.0) * a1 + a2) / denominator - 2.0,
            "stress_bar_2": 2.0 * a2 / denominator - 2.0,
            "displacement": 2.0 / max(a1 + math.sqrt(2.0) * a2, 1e-12) - 2.0,
        }


class CantileverBeam(EngineeringProblem):
    id = "cantilever_beam"
    name = "Cantilever Beam"
    category = "structural / beam design"
    summary = "Minimize beam weight subject to a tip-deflection limit."
    description = "Five-segment cantilever benchmark with independent segment thicknesses."
    reference = "Classic five-segment cantilever beam benchmark; see Coello (2002), ACM Computing Surveys, 32(2), 109–143, for constraint-handling context."
    objective_name = "beam_weight"
    variables = tuple(
        DesignVariable(f"x{i}", 0.01, 100.0, "real", None, "in", f"Segment {i} thickness")
        for i in range(1, 6)
    )
    constraints = (
        ConstraintSpec("tip_deflection", "le", 1.0, "61/x1³ + 37/x2³ + 19/x3³ + 7/x4³ + 1/x5³ <= 1"),
    )

    def objective(self, x: Mapping[str, float]) -> float:
        return 0.0624 * sum(x[f"x{i}"] for i in range(1, 6))

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        value = (
            61.0 / x["x1"]**3 + 37.0 / x["x2"]**3 + 19.0 / x["x3"]**3
            + 7.0 / x["x4"]**3 + 1.0 / x["x5"]**3 - 1.0
        )
        return {"tip_deflection": value}


class SpeedReducer(EngineeringProblem):
    id = "speed_reducer"
    name = "Speed Reducer"
    category = "mechanical / gear train"
    summary = "Minimize speed-reducer weight subject to gear, shaft, stress and geometric constraints."
    description = "Seven-variable classical speed-reducer design benchmark with eleven inequality constraints."
    reference = "Classic speed-reducer design benchmark; formulation reproduced in engineering design optimization literature."
    objective_name = "reducer_weight"
    variables = (
        DesignVariable("b", 2.6, 3.6, "real", None, "in", "Face width"),
        DesignVariable("m", 0.7, 0.8, "real", None, "in", "Module"),
        DesignVariable("z", 17.0, 28.0, "integer", None, "teeth", "Number of teeth"),
        DesignVariable("l1", 7.3, 8.3, "real", None, "in", "Shaft length 1"),
        DesignVariable("l2", 7.8, 8.3, "real", None, "in", "Shaft length 2"),
        DesignVariable("d1", 2.9, 3.9, "real", None, "in", "Shaft diameter 1"),
        DesignVariable("d2", 5.0, 5.5, "real", None, "in", "Shaft diameter 2"),
    )
    constraints = tuple(
        ConstraintSpec(name, "le", 1.0, description)
        for name, description in (
            ("gear_ratio", "Gear tooth geometry constraint"),
            ("gear_strength", "Gear strength constraint"),
            ("shaft_1_bending", "Shaft 1 bending constraint"),
            ("shaft_2_bending", "Shaft 2 bending constraint"),
            ("shaft_1_stress", "Shaft 1 stress constraint"),
            ("shaft_2_stress", "Shaft 2 stress constraint"),
            ("shaft_spacing", "Shaft spacing constraint"),
            ("face_width_ratio", "Face width to module constraint"),
            ("module_ratio", "Module to face width constraint"),
            ("shaft_1_geometry", "Shaft 1 length / diameter constraint"),
            ("shaft_2_geometry", "Shaft 2 length / diameter constraint"),
        )
    )

    def objective(self, x: Mapping[str, float]) -> float:
        b, m, z, l1, l2, d1, d2 = (x[k] for k in ("b", "m", "z", "l1", "l2", "d1", "d2"))
        return (
            0.7854 * b * m**2 * (3.3333 * z**2 + 14.9334 * z - 43.0934)
            - 1.508 * b * (d1**2 + d2**2)
            + 7.4777 * (d1**3 + d2**3)
            + 0.7854 * (l1 * d1**2 + l2 * d2**2)
        )

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        b, m, z, l1, l2, d1, d2 = (x[k] for k in ("b", "m", "z", "l1", "l2", "d1", "d2"))
        return {
            "gear_ratio": 27.0 / max(b * m**2 * z, 1e-12) - 1.0,
            "gear_strength": 397.5 / max(b * m**2 * z**2, 1e-12) - 1.0,
            "shaft_1_bending": 1.93 * l1**3 / max(m * z * d1**4, 1e-12) - 1.0,
            "shaft_2_bending": 1.93 * l2**3 / max(m * z * d2**4, 1e-12) - 1.0,
            "shaft_1_stress": math.sqrt((745.0 * l1 / max(m * z, 1e-12))**2 + 1.69e7) / (110.0 * d1**3) - 1.0,
            "shaft_2_stress": math.sqrt((745.0 * l2 / max(m * z, 1e-12))**2 + 1.575e8) / (85.0 * d2**3) - 1.0,
            "shaft_spacing": m * z / 40.0 - 1.0,
            "face_width_ratio": 5.0 * m / b - 1.0,
            "module_ratio": b / (12.0 * m) - 1.0,
            "shaft_1_geometry": (1.5 * d1 + 1.9) / l1 - 1.0,
            "shaft_2_geometry": (1.1 * d2 + 1.9) / l2 - 1.0,
        }


class GearTrainDesign(EngineeringProblem):
    id = "gear_train_design"
    name = "Gear Train Design"
    category = "mechanical / transmission design"
    summary = "Minimize gear-ratio error using four integer tooth-count variables."
    description = (
        "Classical unconstrained discrete gear-train benchmark. Each variable is an "
        "integer number of teeth in [12, 60]; the objective is the squared error "
        "from the target ratio 1/6.931."
    )
    reference = (
        "Sandgren (1990), Nonlinear integer and discrete programming in mechanical "
        "design optimization, Journal of Mechanical Design, 112(2), 223–229."
    )
    objective_name = "gear_ratio_error"
    variables = tuple(
        DesignVariable(name, 12, 60, "integer", None, "teeth", description)
        for name, description in (
            ("Td", "Tooth count of gear D"),
            ("Tb", "Tooth count of gear B"),
            ("Ta", "Tooth count of gear A"),
            ("Tf", "Tooth count of gear F"),
        )
    )
    reference_best_objective = 2.7008571488865134e-12
    reference_best_design = {"Td": 16, "Tb": 19, "Ta": 43, "Tf": 49}
    reference_best_note = (
        "Exact discrete-domain enumeration over all 49^4 integer designs; "
        "objective value is nonzero because the target ratio is not exactly attainable."
    )

    def objective(self, x: Mapping[str, float]) -> float:
        actual_ratio = (x["Td"] * x["Tb"]) / (x["Ta"] * x["Tf"])
        return (1.0 / 6.931 - actual_ratio) ** 2

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        return {}


class TubularColumn(EngineeringProblem):
    id = "tubular_column"
    name = "Tubular Column Design"
    category = "structural / column design"
    summary = "Minimize tubular-column material cost under yield, buckling and dimensional constraints."
    description = (
        "Two-variable constrained benchmark. The declared model uses P=2500 kgf, "
        "yield stress=500 kgf/cm², E=0.85×10⁶ kgf/cm² and L=250 cm. The objective "
        "is a literature cost proxy, not a currency-denominated manufacturing quote."
    )
    reference = (
        "Published tubular-column design benchmark; see A Comparative Study of "
        "Metaheuristic Algorithms for Solving Real-World Engineering Design Problems, "
        "Computer Modeling in Engineering & Sciences, 139(1), 2023."
    )
    objective_name = "material_cost_proxy"
    variables = (
        DesignVariable("d", 2.0, 14.0, "real", None, "cm", "Mean column diameter"),
        DesignVariable("t", 0.2, 0.8, "real", None, "cm", "Tube wall thickness"),
    )
    constraints = tuple(
        ConstraintSpec(name, "le", 1.0, description)
        for name, description in (
            ("yield_stress", "P / (π d t σ_y) - 1 <= 0"),
            ("buckling_stress", "8 P L² / (π³ E d t (d²+t²)) - 1 <= 0"),
            ("minimum_diameter", "2 / d - 1 <= 0"),
            ("maximum_diameter", "d / 14 - 1 <= 0"),
            ("minimum_thickness", "0.2 / t - 1 <= 0"),
            ("maximum_thickness", "t / 0.8 - 1 <= 0"),
        )
    )
    reference_best_objective = 26.499496891514767
    reference_best_design = {"d": 5.451156234254511, "t": 0.29196547714369636}
    reference_best_note = (
        "Analytical active-constraint solution for the exact constants and equations "
        "declared in this implementation; literature variants may use different constants."
    )

    @staticmethod
    def _constants() -> tuple[float, float, float, float]:
        return 2500.0, 500.0, 0.85e6, 250.0

    def objective(self, x: Mapping[str, float]) -> float:
        return 9.8 * x["d"] * x["t"] + 2.0 * x["d"]

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        load, yield_stress, young_modulus, length = self._constants()
        diameter, thickness = x["d"], x["t"]
        return {
            "yield_stress": load / (math.pi * diameter * thickness * yield_stress) - 1.0,
            "buckling_stress": (
                8.0 * load * length**2
                / (
                    math.pi**3 * young_modulus * diameter * thickness
                    * (diameter**2 + thickness**2)
                )
                - 1.0
            ),
            "minimum_diameter": 2.0 / diameter - 1.0,
            "maximum_diameter": diameter / 14.0 - 1.0,
            "minimum_thickness": 0.2 / thickness - 1.0,
            "maximum_thickness": thickness / 0.8 - 1.0,
        }



class IBeamDesign(EngineeringProblem):
    id = "i_beam_design"
    name = "I-Beam Design"
    category = "structural / beam design"
    summary = "Minimize vertical deflection subject to cross-sectional-area and stress constraints."
    description = (
        "Four-variable I-beam sizing benchmark. The model uses the published deflection "
        "surrogate 5000/I, an upper cross-sectional-area limit, and a combined stress "
        "constraint. This is a benchmark formulation, not a complete code-compliant "
        "structural design calculation."
    )
    reference = (
        "I-beam benchmark formulation reproduced in Novel Hybrid Crayfish Optimization "
        "Algorithm and Self-Adaptive Differential Evolution for Solving Complex "
        "Optimization Problems, Symmetry, 2024, 16(7), 927; see also Gold & Krishnamurty."
    )
    objective_name = "vertical_deflection"
    objective_labels = ("vertical_deflection", "cross_sectional_area")
    variables = (
        DesignVariable("b", 10.0, 50.0, "real", None, "cm", "Flange width"),
        DesignVariable("h", 10.0, 80.0, "real", None, "cm", "Overall section height"),
        DesignVariable("tw", 0.9, 5.0, "real", None, "cm", "Web thickness"),
        DesignVariable("tf", 0.9, 5.0, "real", None, "cm", "Flange thickness"),
    )
    constraints = (
        ConstraintSpec(
            "cross_sectional_area", "le", 300.0,
            "2 b tf + tw (h - 2 tf) <= 300 cm²",
        ),
        ConstraintSpec(
            "combined_stress", "le", 56.0,
            "Published combined-stress surrogate <= 56",
        ),
    )
    reference_feasible_design = {
        "b": 50.0, "h": 80.0, "tw": 0.9, "tf": 2.321675,
    }
    reference_feasible_note = (
        "Published feasible regression point for the stated area/stress formulation; "
        "not claimed as a globally optimal design."
    )

    @staticmethod
    def _section(x: Mapping[str, float]) -> tuple[float, float, float]:
        b, h, tw, tf = x["b"], x["h"], x["tw"], x["tf"]
        web_height = h - 2.0 * tf
        inertia = (
            tw * web_height**3 / 12.0
            + b * tf**3 / 6.0
            + 2.0 * b * tf * ((h - tf) / 2.0)**2
        )
        area = 2.0 * b * tf + tw * web_height
        first_denominator = (
            tw * web_height**3
            + 2.0 * b * tw * (4.0 * tf**2 + 3.0 * h * web_height)
        )
        second_denominator = web_height * tw**3 + 2.0 * tw * b**3
        stress = (
            180_000.0 * h / max(first_denominator, 1e-12)
            + 15_000.0 * b / max(second_denominator, 1e-12)
        )
        return inertia, area, stress

    def objective(self, x: Mapping[str, float]) -> float:
        inertia, _, _ = self._section(x)
        return 5000.0 / max(inertia, 1e-12)

    def objective_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        inertia, area, _ = self._section(x)
        return {
            "vertical_deflection": 5000.0 / max(inertia, 1e-12),
            "cross_sectional_area": area,
        }

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        _, area, stress = self._section(x)
        return {
            "cross_sectional_area": area - 300.0,
            "combined_stress": stress - 56.0,
        }


class MultiDiscClutchBrake(EngineeringProblem):
    id = "multi_disc_clutch_brake"
    name = "Multi-Disc Clutch Brake"
    category = "mechanical / friction systems"
    summary = "Minimize brake mass subject to pressure, speed, stack-height, torque and stopping-time limits."
    description = (
        "Five-variable mixed-integer multi-disc clutch-brake benchmark. Radii, disc "
        "thickness and actuator force are continuous; the number of friction interfaces "
        "is integer. The optional second objective exposes stopping time for Pareto study."
    )
    reference = (
        "Improved Coati Optimization Algorithm for Solving Constrained Engineering "
        "Optimization Problems, Journal of Computational Design and Engineering, "
        "10(6), 2023, 2223–2250; cross-checked against the published multi-disc clutch "
        "brake formulation in Mathematics, 2025, 13(9), 1500."
    )
    objective_name = "brake_mass"
    objective_labels = ("brake_mass", "stopping_time")
    variables = (
        DesignVariable("ri", 60.0, 80.0, "real", None, "mm", "Inner friction radius"),
        DesignVariable("ro", 90.0, 110.0, "real", None, "mm", "Outer friction radius"),
        DesignVariable("t", 1.0, 3.0, "real", None, "mm", "Disc thickness"),
        DesignVariable("F", 600.0, 1000.0, "real", None, "N", "Actuator force"),
        DesignVariable("Z", 2.0, 9.0, "integer", None, "count", "Number of friction interfaces"),
    )
    constraints = (
        ConstraintSpec("radial_clearance", "le", 20.0, "20 + ri - ro <= 0 mm"),
        ConstraintSpec("stack_height", "le", 30.0, "(Z + 1)(t + 0.5) - 30 <= 0 mm"),
        ConstraintSpec("contact_pressure", "le", 1.0, "F / A - 1 <= 0 MPa"),
        ConstraintSpec("pressure_velocity", "le", 10_000.0, "p × V - 10,000 <= 0"),
        ConstraintSpec("surface_speed", "le", 10_000.0, "V - 10,000 <= 0 mm/s"),
        ConstraintSpec("stopping_time", "le", 15.0, "T - 15 <= 0 s"),
        ConstraintSpec("torque_capacity", "le", 60_000.0, "60,000 - Mh <= 0 N·mm"),
        ConstraintSpec("nonnegative_time", "le", 15.0, "-T <= 0 s"),
    )
    reference_best_objective = 0.2352424579008037
    reference_best_design = {"ri": 70.0, "ro": 90.0, "t": 1.0, "F": 1000.0, "Z": 2.0}
    reference_best_note = (
        "Published best-known feasible point for the stated benchmark constants; "
        "the stored design is re-evaluated by MORP and is not an independent global-optimality proof."
    )

    @staticmethod
    def _responses(x: Mapping[str, float]) -> tuple[float, float, float, float, float, float]:
        ri, ro, thickness, force, interfaces = (
            x["ri"], x["ro"], x["t"], x["F"], x["Z"]
        )
        area = math.pi * (ro**2 - ri**2)
        radial_ratio = (ro**3 - ri**3) / max(ro**2 - ri**2, 1e-12)
        mean_radius = (2.0 / 3.0) * radial_ratio
        pressure = force / max(area, 1e-12)
        speed = math.pi * mean_radius * 250.0 / 30.0
        torque_n_mm = (2.0 / 3.0) * 0.6 * force * interfaces * radial_ratio
        angular_speed = math.pi * 250.0 / 30.0
        stopping_time = 55.0 * angular_speed / (torque_n_mm / 1000.0 + 3.0)
        mass = math.pi * (ro**2 - ri**2) * thickness * (interfaces + 1.0) * 0.0000078
        return mass, stopping_time, pressure, speed, torque_n_mm, area

    def objective(self, x: Mapping[str, float]) -> float:
        return self._responses(x)[0]

    def objective_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        mass, stopping_time, _, _, _, _ = self._responses(x)
        return {"brake_mass": mass, "stopping_time": stopping_time}

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        mass, stopping_time, pressure, speed, torque_n_mm, _ = self._responses(x)
        del mass
        return {
            "radial_clearance": 20.0 + x["ri"] - x["ro"],
            "stack_height": (x["Z"] + 1.0) * (x["t"] + 0.5) - 30.0,
            "contact_pressure": pressure - 1.0,
            "pressure_velocity": pressure * speed - 10_000.0,
            "surface_speed": speed - 10_000.0,
            "stopping_time": stopping_time - 15.0,
            "torque_capacity": 60_000.0 - torque_n_mm,
            "nonnegative_time": -stopping_time,
        }


class PistonLeverDesign(EngineeringProblem):
    id = "piston_lever_design"
    name = "Piston Lever Design"
    category = "mechanical / hydraulic mechanisms"
    summary = "Minimize required hydraulic oil volume while satisfying force, moment and geometric constraints."
    description = (
        "Four-variable piston-lever benchmark for a lever moving from 0° to 45°. "
        "The model uses the published geometric and force-balance surrogate; it is "
        "not a substitute for detailed hydraulic or fatigue design."
    )
    reference = (
        "Vanderplaats piston-lever benchmark, reproduced in A Comparative Study of "
        "Metaheuristic Optimization Algorithms for Solving Real-World Engineering "
        "Design Problems, Computer Modeling in Engineering & Sciences, 139(1), 2023."
    )
    objective_name = "oil_volume"
    variables = (
        DesignVariable("H", 0.05, 500.0, "real", None, "in", "Installation height"),
        DesignVariable("B", 0.05, 500.0, "real", None, "in", "Horizontal cylinder hinge offset"),
        DesignVariable("D", 0.05, 120.0, "real", None, "in", "Piston diameter"),
        DesignVariable("X", 0.05, 500.0, "real", None, "in", "Horizontal lever position"),
    )
    constraints = (
        ConstraintSpec("force_balance", "le", 1_697_056.0, "Q L cos(45°) - R F <= 0"),
        ConstraintSpec("maximum_moment", "le", 1_800_000.0, "Q (L - X) - Mmax <= 0"),
        ConstraintSpec("minimum_stroke", "le", 500.0, "1.2 (L2 - L1) - L1 <= 0"),
        ConstraintSpec("piston_geometry", "le", 60.0, "D / 2 - B <= 0"),
    )
    reference_best_objective = 8.412698348490734
    reference_best_design = {
        "H": 0.05, "B": 2.041513592, "D": 4.083027184, "X": 120.0,
    }
    reference_best_note = (
        "Published best-known feasible design for the 45-degree benchmark; rounded "
        "coordinates are adjusted only to satisfy the active D/2 <= B constraint."
    )

    @staticmethod
    def _responses(x: Mapping[str, float]) -> tuple[float, float, float, float, float, float]:
        height, offset, diameter, position = x["H"], x["B"], x["D"], x["X"]
        theta = math.pi / 4.0
        q_load, oil_pressure, lever_length = 10_000.0, 1500.0, 240.0
        l1 = math.sqrt((position - offset)**2 + height**2)
        l2 = math.sqrt(
            (position * math.sin(theta) + height)**2
            + (offset - position * math.cos(theta))**2
        )
        moment_arm = abs(
            -position * (position * math.sin(theta) + height)
            + height * (offset - position * math.cos(theta))
        ) / max(l1, 1e-12)
        piston_force = math.pi * oil_pressure * diameter**2 / 4.0
        volume = 0.25 * math.pi * diameter**2 * (l2 - l1)
        return volume, l1, l2, moment_arm, piston_force, q_load * lever_length * math.cos(theta)

    def objective(self, x: Mapping[str, float]) -> float:
        return self._responses(x)[0]

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        _, l1, l2, moment_arm, piston_force, load_moment = self._responses(x)
        max_moment = 1.8e6
        return {
            "force_balance": load_moment - moment_arm * piston_force,
            "maximum_moment": 10_000.0 * (240.0 - x["X"]) - max_moment,
            "minimum_stroke": 1.2 * (l2 - l1) - l1,
            "piston_geometry": x["D"] / 2.0 - x["B"],
        }


class EconomicLoadDispatch3Unit(EngineeringProblem):
    id = "economic_load_dispatch_3unit"
    name = "Economic Load Dispatch — 3 Unit"
    category = "power systems / generation scheduling"
    summary = "Minimize quadratic fuel cost for an 850 MW demand subject to generator output limits."
    description = (
        "Smooth convex three-generator economic dispatch benchmark without transmission "
        "losses or prohibited operating zones. Power balance is represented as a lower-bound "
        "constraint so positive marginal costs drive the optimum to exact demand equality."
    )
    reference = (
        "Wood & Wollenberg, Power Generation, Operation, and Control, 2nd ed., Wiley, 1996; "
        "three-unit 850 MW benchmark values reproduced in the cited ELD literature."
    )
    objective_name = "fuel_cost"
    variables = (
        DesignVariable("P1", 100.0, 600.0, "real", None, "MW", "Generator 1 active power"),
        DesignVariable("P2", 100.0, 400.0, "real", None, "MW", "Generator 2 active power"),
        DesignVariable("P3", 50.0, 200.0, "real", None, "MW", "Generator 3 active power"),
    )
    constraints = (
        ConstraintSpec("power_balance", "ge", 850.0, "P1 + P2 + P3 >= 850 MW"),
    )
    reference_best_objective = 8194.3561212702
    reference_best_design = {
        "P1": 393.16983695, "P2": 334.60375531, "P3": 122.22640774,
    }
    reference_best_note = (
        "KKT equal-incremental-cost solution of the stated convex quadratic no-loss model; "
        "not a claim about a different loss-aware or valve-point ELD variant."
    )
    _COSTS = ((561.0, 7.92, 0.001562), (310.0, 7.85, 0.00194), (78.0, 7.97, 0.00482))

    def objective(self, x: Mapping[str, float]) -> float:
        return sum(
            a + b * x[f"P{i}"] + c * x[f"P{i}"]**2
            for i, (a, b, c) in enumerate(self._COSTS, start=1)
        )

    def constraint_values(self, x: Mapping[str, float]) -> Mapping[str, float]:
        return {"power_balance": x["P1"] + x["P2"] + x["P3"] - 850.0}


class ValvePointEconomicLoadDispatch3Unit(EconomicLoadDispatch3Unit):
    id = "economic_load_dispatch_3unit_valve_point"
    name = "Economic Load Dispatch — 3 Unit (Valve-Point)"
    summary = "Minimize non-convex valve-point fuel cost for an 850 MW demand."
    description = (
        "Non-convex extension of the three-unit 850 MW ELD model. Each quadratic fuel "
        "cost includes an absolute sinusoidal valve-point ripple. This variant has no "
        "declared global optimum in MORP and is intended for comparative heuristic studies."
    )
    reference = (
        "Wood & Wollenberg, Power Generation, Operation, and Control, 2nd ed., Wiley, 1996; "
        "valve-point loading extension coefficients as reproduced in the cited ELD literature."
    )
    reference_best_objective = None
    reference_best_design = None
    reference_best_note = ""
    reference_feasible_design = {
        "P1": 393.16983695, "P2": 334.60375531, "P3": 122.22640774,
    }
    reference_feasible_note = (
        "Feasible 850 MW dispatch inherited from the smooth quadratic case; "
        "not claimed as optimal for the non-convex valve-point objective."
    )
    _VALVE = ((300.0, 0.0315), (200.0, 0.042), (150.0, 0.042))
    _MINIMUMS = (100.0, 100.0, 50.0)

    def objective(self, x: Mapping[str, float]) -> float:
        total = 0.0
        for i, ((a, b, c), (amplitude, frequency), minimum) in enumerate(
            zip(self._COSTS, self._VALVE, self._MINIMUMS), start=1
        ):
            power = x[f"P{i}"]
            total += (
                a + b * power + c * power**2
                + abs(amplitude * math.sin(frequency * (minimum - power)))
            )
        return total



BUILTIN_ENGINEERING_PROBLEMS = (
    PressureVessel, TensionCompressionSpring, WeldedBeam,
    ThreeBarTruss, CantileverBeam, SpeedReducer, GearTrainDesign, TubularColumn,
    IBeamDesign, MultiDiscClutchBrake, PistonLeverDesign,
    EconomicLoadDispatch3Unit, ValvePointEconomicLoadDispatch3Unit,
)
