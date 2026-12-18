"""
========================================================
Mountain Gazelle Optimizer (MGO)
Digital Twin Cellular Network Planning Framework
========================================================

High-performance Mountain Gazelle Optimizer featuring:
1. Smart population-aware initialization
2. Adaptive exploration/exploitation herd dynamics
3. Elite preservation & archive
4. Local search (greedy 8-neighborhood micro-refinement)
5. Diversity preservation & Cauchy stagnation recovery
6. Duplicate tower repair
7. Dynamic tower type updates
8. Adaptive radius recalculation

Author : Jyothika Project
"""

import random
import copy
import numpy as np

from network.tower import Tower
from network.tower_selector import TowerSelector

from config import (
    GRID_SIZE,
    NUM_TOWERS,
    POPULATION_SIZE,
    MAX_ITERATIONS
)


class MountainGazelleOptimizer:

    def __init__(
        self,
        coverage_model,
        fitness_function,
        radius_model
    ):
        self.coverage = coverage_model
        self.fitness = fitness_function
        self.radius = radius_model

    # --------------------------------------------------
    # Helper: Create Tower with adaptive radius
    # --------------------------------------------------

    def create_tower(self, row, col, tower_type=None):

        row = max(0, min(GRID_SIZE - 1, int(row)))
        col = max(0, min(GRID_SIZE - 1, int(col)))

        if tower_type is None:
            population = self.coverage.population[row][col]
            traffic = self.coverage.traffic[row][col]

            tower_type = TowerSelector.select(
                population,
                traffic,
                self.coverage.population,
                self.coverage.traffic
            )

        radius = self.radius.get_radius_for_location(
            row,
            col,
            tower_type
        )

        if tower_type == "Macro":
            capacity = 500
            power = 1000
            cost = 100
        elif tower_type == "Micro":
            capacity = 200
            power = 450
            cost = 45
        else:
            capacity = 80
            power = 120
            cost = 18

        return Tower(
            row=row,
            col=col,
            tower_type=tower_type,
            radius=radius,
            capacity=capacity,
            power=power,
            cost=cost
        )

    # --------------------------------------------------
    # Evaluate Solution
    # --------------------------------------------------

    def evaluate(self, towers):
        report = self.coverage.evaluate(towers)
        return self.fitness.compute(report)

    # --------------------------------------------------
    # Duplicate Tower Repair & Constraint Enforcement
    # --------------------------------------------------

    def repair_solution(self, towers):

        repaired = copy.deepcopy(towers)

        # Enforce valid tower type mix (2 Macro, 2 Micro, 1 SmallCell)
        desired_types = ["Macro", "Macro", "Micro", "Micro", "SmallCell"]
        current_types = [t.tower_type for t in repaired]

        if (
            current_types.count("Macro") > 2 or
            current_types.count("Micro") == 0 or
            current_types.count("SmallCell") == 0
        ):
            for i in range(len(repaired)):
                repaired[i] = self.create_tower(
                    repaired[i].row,
                    repaired[i].col,
                    desired_types[i]
                )

        # Duplicate & near-duplicate tower relocation
        for i in range(len(repaired)):
            for j in range(i + 1, len(repaired)):

                dist = np.sqrt(
                    (repaired[i].row - repaired[j].row) ** 2 +
                    (repaired[i].col - repaired[j].col) ** 2
                )

                if dist < 3.0:

                    cov_rep = self.coverage.evaluate(repaired)
                    cov_grid = cov_rep["covered_grid"]

                    best_r, best_c = repaired[j].row, repaired[j].col
                    max_demand = -1.0

                    # Find cell with highest uncovered population & traffic
                    for r in range(GRID_SIZE):
                        for c in range(GRID_SIZE):
                            if not cov_grid[r][c]:
                                dem = (
                                    self.coverage.population[r][c] +
                                    self.coverage.traffic[r][c]
                                )
                                if dem > max_demand:
                                    max_demand = dem
                                    best_r, best_c = r, c

                    repaired[j] = self.create_tower(
                        best_r,
                        best_c,
                        repaired[j].tower_type
                    )

        return repaired

    # --------------------------------------------------
    # Smart Population-Aware Initialization
    # --------------------------------------------------

    def initialize_population(self):

        gazelles = []

        combined_demand = (
            self.coverage.population +
            self.coverage.traffic
        )

        flat_indices = np.argsort(combined_demand.ravel())[::-1]
        top_cells = [
            (int(idx // GRID_SIZE), int(idx % GRID_SIZE))
            for idx in flat_indices[:25]
        ]

        for g_idx in range(POPULATION_SIZE):

            towers = []
            desired_types = ["Macro", "Macro", "Micro", "Micro", "SmallCell"]
            random.shuffle(desired_types)

            if g_idx < POPULATION_SIZE // 2:

                # Targeted smart seeding around demand hubs
                hubs = random.sample(
                    top_cells,
                    min(NUM_TOWERS, len(top_cells))
                )

                for i in range(NUM_TOWERS):
                    r, c = hubs[i]
                    pr = max(0, min(GRID_SIZE - 1, r + random.randint(-2, 2)))
                    pc = max(0, min(GRID_SIZE - 1, c + random.randint(-2, 2)))

                    towers.append(
                        self.create_tower(pr, pc, desired_types[i])
                    )

            else:

                # Space-filling and random exploration seeding
                for i in range(NUM_TOWERS):
                    r = random.randint(0, GRID_SIZE - 1)
                    c = random.randint(0, GRID_SIZE - 1)

                    towers.append(
                        self.create_tower(r, c, desired_types[i])
                    )

            towers = self.repair_solution(towers)
            gazelles.append(towers)

        return gazelles

    # --------------------------------------------------
    # Main MGO Optimization
    # --------------------------------------------------

    def optimize(self):

        gazelles = self.initialize_population()
        scores = [self.evaluate(g) for g in gazelles]

        best_idx = int(np.argmax(scores))
        best_solution = copy.deepcopy(gazelles[best_idx])
        best_score = scores[best_idx]

        history = []
        stagnation_counter = 0

        for iteration in range(MAX_ITERATIONS):

            # Adaptive search parameters
            a = 2.0 * ((1.0 - iteration / MAX_ITERATIONS) ** 1.5)
            exploration_prob = max(
                0.05,
                1.0 - (iteration / MAX_ITERATIONS) ** 1.2
            )

            # Sort population to preserve elites
            sorted_indices = np.argsort(scores)[::-1]
            elites = [
                copy.deepcopy(gazelles[idx])
                for idx in sorted_indices[:3]
            ]

            new_population = []

            # Elite Preservation Archive
            new_population.append(copy.deepcopy(best_solution))
            new_population.append(copy.deepcopy(elites[1]))

            for i in range(POPULATION_SIZE - 2):

                curr = copy.deepcopy(gazelles[sorted_indices[i]])

                # MGO Herd Movement Phases
                phase = random.random()

                if phase < 0.35:

                    # Solitary Male / Elite Guidance with Levy-style steps
                    ref_elite = random.choice(elites)

                    for t_idx in range(NUM_TOWERS):

                        if random.random() < exploration_prob:
                            step_r = random.randint(-3, 3)
                            step_c = random.randint(-3, 3)
                        else:
                            step_r = int(round(
                                0.7 * (ref_elite[t_idx].row - curr[t_idx].row)
                                + random.gauss(0, max(0.1, a))
                            ))
                            step_c = int(round(
                                0.7 * (ref_elite[t_idx].col - curr[t_idx].col)
                                + random.gauss(0, max(0.1, a))
                            ))

                        nr = max(0, min(GRID_SIZE - 1, curr[t_idx].row + step_r))
                        nc = max(0, min(GRID_SIZE - 1, curr[t_idx].col + step_c))

                        curr[t_idx] = self.create_tower(
                            nr, nc, curr[t_idx].tower_type
                        )

                elif phase < 0.70:

                    # Bachelor Herd Social Movement
                    peer = gazelles[random.choice(sorted_indices[:10])]

                    for t_idx in range(NUM_TOWERS):

                        nr = int(round(
                            0.5 * curr[t_idx].row +
                            0.5 * peer[t_idx].row +
                            random.randint(-1, 1)
                        ))

                        nc = int(round(
                            0.5 * curr[t_idx].col +
                            0.5 * peer[t_idx].col +
                            random.randint(-1, 1)
                        ))

                        nr = max(0, min(GRID_SIZE - 1, nr))
                        nc = max(0, min(GRID_SIZE - 1, nc))

                        curr[t_idx] = self.create_tower(
                            nr, nc, curr[t_idx].tower_type
                        )

                else:

                    # Female Group Resource Foraging & Uncovered Migration
                    cov_rep = self.coverage.evaluate(curr)
                    cov_grid = cov_rep["covered_grid"]

                    uncovered = []

                    for r in range(GRID_SIZE):
                        for c in range(GRID_SIZE):
                            if not cov_grid[r][c]:
                                dem = (
                                    self.coverage.population[r][c] +
                                    self.coverage.traffic[r][c]
                                )
                                uncovered.append((r, c, dem))

                    if uncovered:
                        uncovered.sort(key=lambda x: x[2], reverse=True)
                        target_r, target_c, _ = uncovered[0]

                        weakest_t = random.randint(0, NUM_TOWERS - 1)
                        curr[weakest_t] = self.create_tower(
                            target_r, target_c, curr[weakest_t].tower_type
                        )

                # Repair solution
                curr = self.repair_solution(curr)
                score_curr = self.evaluate(curr)

                # Greedy Local Search (8-neighborhood refinement) on promising solutions
                if score_curr > best_score * 0.85:

                    for t_idx in range(NUM_TOWERS):

                        best_local_sol = copy.deepcopy(curr)
                        best_local_score = score_curr

                        for dr in [-1, 0, 1]:
                            for dc in [-1, 0, 1]:
                                if dr == 0 and dc == 0:
                                    continue

                                test_sol = copy.deepcopy(curr)
                                tr = max(0, min(GRID_SIZE - 1, test_sol[t_idx].row + dr))
                                tc = max(0, min(GRID_SIZE - 1, test_sol[t_idx].col + dc))

                                test_sol[t_idx] = self.create_tower(
                                    tr, tc, test_sol[t_idx].tower_type
                                )
                                test_sol = self.repair_solution(test_sol)

                                test_score = self.evaluate(test_sol)

                                if test_score > best_local_score:
                                    best_local_score = test_score
                                    best_local_sol = test_sol

                        curr = best_local_sol
                        score_curr = best_local_score

                new_population.append(curr)

            # Evaluate new population
            gazelles = new_population
            scores = [self.evaluate(g) for g in gazelles]
            max_idx = int(np.argmax(scores))

            if scores[max_idx] > best_score:
                best_score = scores[max_idx]
                best_solution = copy.deepcopy(gazelles[max_idx])
                stagnation_counter = 0
            else:
                stagnation_counter += 1

            # Diversity Preservation & Stagnation Cauchy Perturbation
            if stagnation_counter >= 8:
                stagnation_counter = 0

                for s_idx in range(POPULATION_SIZE // 2, POPULATION_SIZE):
                    for t_idx in range(NUM_TOWERS):
                        cr = max(0, min(GRID_SIZE - 1, gazelles[s_idx][t_idx].row + random.randint(-4, 4)))
                        cc = max(0, min(GRID_SIZE - 1, gazelles[s_idx][t_idx].col + random.randint(-4, 4)))

                        gazelles[s_idx][t_idx] = self.create_tower(
                            cr, cc, gazelles[s_idx][t_idx].tower_type
                        )

                    gazelles[s_idx] = self.repair_solution(gazelles[s_idx])

                scores = [self.evaluate(g) for g in gazelles]

            history.append(best_score)

        return (
            best_solution,
            best_score,
            history
        )