import random

# Symmetric distance matrix (in kilometres) for depot A and locations B-G
DISTANCE_MATRIX = {
    'A': {'A': 0, 'B': 4, 'C': 8, 'D': 6, 'E': 7, 'F': 9, 'G': 5},
    'B': {'A': 4, 'B': 0, 'C': 5, 'D': 7, 'E': 3, 'F': 8, 'G': 6},
    'C': {'A': 8, 'B': 5, 'C': 0, 'D': 4, 'E': 6, 'F': 3, 'G': 7},
    'D': {'A': 6, 'B': 7, 'C': 4, 'D': 0, 'E': 5, 'F': 6, 'G': 8},
    'E': {'A': 7, 'B': 3, 'C': 6, 'D': 5, 'E': 0, 'F': 4, 'G': 6},
    'F': {'A': 9, 'B': 8, 'C': 3, 'D': 6, 'E': 4, 'F': 0, 'G': 5},
    'G': {'A': 5, 'B': 6, 'C': 7, 'D': 8, 'E': 6, 'F': 5, 'G': 0},
}

DELIVERY_LOCATIONS = ['B', 'C', 'D', 'E', 'F', 'G']
DEPOT = 'A'


def calculate_route_distance(chromosome):
    """Calculate total round-trip distance starting and ending at depot A."""
    full_route = [DEPOT] + chromosome + [DEPOT]
    total_distance = 0
    for i in range(len(full_route) - 1):
        origin = full_route[i]
        destination = full_route[i + 1]
        total_distance += DISTANCE_MATRIX[origin][destination]
    return total_distance


def create_initial_population(pop_size):
    """Generate an initial population of valid random route permutations."""
    population = []
    for _ in range(pop_size):
        route = DELIVERY_LOCATIONS[:]
        random.shuffle(route)
        population.append(route)
    return population


def tournament_selection(population, tournament_size=3):
    """Select the best route from a random subset of the population."""
    candidates = random.sample(population, tournament_size)
    return min(candidates, key=calculate_route_distance)


def order_crossover(parent1, parent2):
    """Perform Order Crossover (OX1) to produce a valid child route."""
    size = len(parent1)
    start, end = sorted(random.sample(range(size), 2))
    child = [None] * size

    # Copy slice from parent1
    child[start:end + 1] = parent1[start:end + 1]

    # Fill remaining slots in order from parent2
    parent2_remaining = [loc for loc in parent2 if loc not in child]
    pointer = 0
    for i in range(size):
        if child[i] is None:
            child[i] = parent2_remaining[pointer]
            pointer += 1
    return child


def swap_mutation(chromosome, mutation_rate=0.15):
    """Randomly swap two delivery locations in the route."""
    mutated = chromosome[:]
    if random.random() < mutation_rate:
        idx1, idx2 = random.sample(range(len(mutated)), 2)
        mutated[idx1], mutated[idx2] = mutated[idx2], mutated[idx1]
    return mutated


def run_genetic_algorithm(
    pop_size=30,
    generations=60,
    crossover_rate=0.85,
    mutation_rate=0.15,
    elitism_count=2,
    seed=42,
):
    """Run the Genetic Algorithm to optimize the delivery route."""
    random.seed(seed)
    population = create_initial_population(pop_size)

    best_route = min(population, key=calculate_route_distance)
    best_distance = calculate_route_distance(best_route)

    for generation in range(1, generations + 1):
        # Sort population by shortest distance
        sorted_population = sorted(population, key=calculate_route_distance)

        # Update global best if improved
        current_best = sorted_population[0]
        current_distance = calculate_route_distance(current_best)
        if current_distance < best_distance:
            best_route = current_best[:]
            best_distance = current_distance

        # Elitism: carry top routes directly to the next generation
        next_population = [route[:] for route in sorted_population[:elitism_count]]

        # Generate offspring to fill the rest of the population
        while len(next_population) < pop_size:
            parent1 = tournament_selection(population)
            parent2 = tournament_selection(population)

            if random.random() < crossover_rate:
                child = order_crossover(parent1, parent2)
            else:
                child = parent1[:]

            child = swap_mutation(child, mutation_rate)
            next_population.append(child)

        population = next_population

    return best_route, best_distance


if __name__ == "__main__":
    optimal_route, min_distance = run_genetic_algorithm(
        pop_size=30,
        generations=60,
        crossover_rate=0.85,
        mutation_rate=0.15,
        elitism_count=2,
        seed=42,
    )

    formatted_route = " -> ".join([DEPOT] + optimal_route + [DEPOT])
    print("Genetic Algorithm Delivery Route Optimisation")
    print("-" * 45)
    print(f"Best Route     : {formatted_route}")
    print(f"Total Distance : {min_distance} km")
