"""
=========================================================
Genetic Algorithm
Cellular Tower Placement Optimization
=========================================================
"""

import random
import copy

from network.tower import Tower
from network.tower_selector import TowerSelector

from config import (
    GRID_SIZE,
    NUM_TOWERS,
    POPULATION_SIZE,
    MAX_ITERATIONS
)


class GeneticAlgorithm:

    def __init__(
        self,
        coverage_model,
        fitness_function,
        radius_model
    ):

        self.coverage = coverage_model
        self.fitness = fitness_function
        self.radius = radius_model

    def random_tower(self):

        row = random.randint(0, GRID_SIZE - 1)
        col = random.randint(0, GRID_SIZE - 1)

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

    def create_individual(self):

        towers = []

        for _ in range(NUM_TOWERS):
            towers.append(self.random_tower())

        return towers

    def initialize_population(self):

        population = []

        for _ in range(POPULATION_SIZE):
            population.append(self.create_individual())

        return population

    def evaluate(self, individual):

        report = self.coverage.evaluate(individual)
        return self.fitness.compute(report)

    def tournament_selection(self, population):

        tournament_size = 3

        candidates = random.sample(population, tournament_size)

        best = candidates[0]
        best_score = self.evaluate(best)

        for individual in candidates[1:]:
            score = self.evaluate(individual)
            if score > best_score:
                best = individual
                best_score = score

        return copy.deepcopy(best)

    def crossover(self, parent1, parent2):

        point = random.randint(1, NUM_TOWERS - 1)

        child1 = copy.deepcopy(parent1[:point]) + copy.deepcopy(parent2[point:])
        child2 = copy.deepcopy(parent2[:point]) + copy.deepcopy(parent1[point:])

        return child1, child2

    def mutate(self, individual, mutation_rate=0.10):

        for tower in individual:

            if random.random() < mutation_rate:

                if random.random() < 0.5:
                    tower.row = random.randint(0, GRID_SIZE - 1)
                    tower.col = random.randint(0, GRID_SIZE - 1)

                population = self.coverage.population[tower.row][tower.col]
                traffic = self.coverage.traffic[tower.row][tower.col]

                tower.tower_type = TowerSelector.select(
                    population,
                    traffic,
                    self.coverage.population,
                    self.coverage.traffic
                )

                tower.radius = self.radius.get_radius_for_location(
                    tower.row,
                    tower.col,
                    tower.tower_type
                )

                if tower.tower_type == "Macro":
                    tower.capacity = 500
                    tower.power = 1000
                    tower.cost = 100
                elif tower.tower_type == "Micro":
                    tower.capacity = 200
                    tower.power = 450
                    tower.cost = 45
                else:
                    tower.capacity = 80
                    tower.power = 120
                    tower.cost = 18

        return individual

    def optimize(self):

        population = self.initialize_population()

        best_solution = None
        best_score = float("-inf")

        history = []

        for iteration in range(MAX_ITERATIONS):

            for individual in population:

                score = self.evaluate(individual)

                if score > best_score:
                    best_score = score
                    best_solution = copy.deepcopy(individual)

            history.append(best_score)

            new_population = [copy.deepcopy(best_solution)]

            while len(new_population) < POPULATION_SIZE:

                parent1 = self.tournament_selection(population)
                parent2 = self.tournament_selection(population)

                child1, child2 = self.crossover(parent1, parent2)

                child1 = self.mutate(child1)
                child2 = self.mutate(child2)

                new_population.append(child1)

                if len(new_population) < POPULATION_SIZE:
                    new_population.append(child2)

            population = new_population

        return (
            best_solution,
            best_score,
            history
        )
