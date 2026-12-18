import random
import copy
import numpy as np

from config import (
    GRID_SIZE,
    NUM_TOWERS,
    POPULATION_SIZE,
    MAX_ITERATIONS
)

from network.tower import Tower
from network.tower_selector import TowerSelector


class ParticleSwarmOptimization:

    def __init__(
        self,
        coverage,
        fitness,
        radius
    ):

        self.coverage = coverage
        self.fitness = fitness
        self.radius = radius

        # PSO Parameters
        self.w = 0.7
        self.c1 = 1.5
        self.c2 = 1.5

    # --------------------------------------------------
    # Random Tower
    # --------------------------------------------------

    def random_tower(self):

        row = random.randint(0, GRID_SIZE - 1)
        col = random.randint(0, GRID_SIZE - 1)

        population = self.coverage.population[row, col]
        traffic = self.coverage.traffic[row, col]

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
    # Initialize Swarm
    # --------------------------------------------------

    def initialize_swarm(self):

        swarm = []
        velocities = []

        for _ in range(POPULATION_SIZE):

            particle = [
                self.random_tower()
                for _ in range(NUM_TOWERS)
            ]

            velocity = [
                np.array([0.0, 0.0], dtype=float)
                for _ in range(NUM_TOWERS)
            ]

            swarm.append(particle)
            velocities.append(velocity)

        return swarm, velocities

    # --------------------------------------------------
    # Evaluate Particle
    # --------------------------------------------------

    def evaluate(self, particle):

        report = self.coverage.evaluate(
            particle
        )

        return self.fitness.compute(
            report
        )

    # --------------------------------------------------
    # Update Velocity
    # --------------------------------------------------

    def update_velocity(
        self,
        particle,
        velocity,
        personal_best,
        global_best
    ):

        for i in range(NUM_TOWERS):

            r1 = random.random()
            r2 = random.random()

            current = np.array(
                [
                    particle[i].row,
                    particle[i].col
                ],
                dtype=float
            )

            pbest = np.array(
                [
                    personal_best[i].row,
                    personal_best[i].col
                ],
                dtype=float
            )

            gbest = np.array(
                [
                    global_best[i].row,
                    global_best[i].col
                ],
                dtype=float
            )

            velocity[i] = (

                self.w * velocity[i]

                + self.c1 * r1 * (pbest - current)

                + self.c2 * r2 * (gbest - current)

            )

        return velocity

    # --------------------------------------------------
    # Update Position
    # --------------------------------------------------

    def update_position(
        self,
        particle,
        velocity
    ):

        for i in range(NUM_TOWERS):

            row = int(round(
                particle[i].row + velocity[i][0]
            ))

            col = int(round(
                particle[i].col + velocity[i][1]
            ))

            row = max(
                0,
                min(GRID_SIZE - 1, row)
            )

            col = max(
                0,
                min(GRID_SIZE - 1, col)
            )

            particle[i].row = row
            particle[i].col = col

            population = self.coverage.population[
                row,
                col
            ]

            traffic = self.coverage.traffic[
                row,
                col
            ]

            tower_type = TowerSelector.select(
                population,
                traffic,
                self.coverage.population,
                self.coverage.traffic
            )
            

            particle[i].tower_type = tower_type

            particle[i].radius = self.radius.get_radius_for_location(
                row,
                col,
                tower_type
            )

            if tower_type == "Macro":

                particle[i].capacity = 500
                particle[i].power = 1000
                particle[i].cost = 100

            elif tower_type == "Micro":

                particle[i].capacity = 200
                particle[i].power = 450
                particle[i].cost = 45

            else:

                particle[i].capacity = 80
                particle[i].power = 120
                particle[i].cost = 18

        return particle
        # --------------------------------------------------
    # Main Optimization
    # --------------------------------------------------

    def optimize(self):

        swarm, velocities = self.initialize_swarm()

        personal_best = copy.deepcopy(swarm)

        personal_best_scores = [
            self.evaluate(particle)
            for particle in swarm
        ]

        best_index = np.argmax(personal_best_scores)

        global_best = copy.deepcopy(
            personal_best[best_index]
        )

        global_best_score = personal_best_scores[
            best_index
        ]

        history = []

        for iteration in range(MAX_ITERATIONS):

            # ----------------------------
            # Evaluate Swarm
            # ----------------------------

            for i in range(POPULATION_SIZE):

                score = self.evaluate(
                    swarm[i]
                )

                if score > personal_best_scores[i]:

                    personal_best_scores[i] = score

                    personal_best[i] = copy.deepcopy(
                        swarm[i]
                    )

                if score > global_best_score:

                    global_best_score = score

                    global_best = copy.deepcopy(
                        swarm[i]
                    )

            history.append(global_best_score)

            # ----------------------------
            # Move Particles
            # ----------------------------

            for i in range(POPULATION_SIZE):

                velocities[i] = self.update_velocity(

                    swarm[i],

                    velocities[i],

                    personal_best[i],

                    global_best

                )

                swarm[i] = self.update_position(

                    swarm[i],

                    velocities[i]

                )

        return (

            global_best,

            global_best_score,

            history

        )