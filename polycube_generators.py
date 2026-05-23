import random
from polycube import *

def random_pansymmetric(max_coord=3, max_num_cubes=10):
    result = Pansymmetric_Polycube("random")
    for i in range(max_num_cubes):
        result.add_cube((random.randint(0, max_coord), random.randint(0, max_coord), random.randint(0, max_coord)))
    return result

def polycube_cube(size:int):
    name = f"{size}x{size}x{size} cube"
    if size%2 == 0:
        result = Vertex_Centered_Pansymmetric_Polycube(name)
        bound:int = int(size/2)
    else:
        result = Pansymmetric_Polycube(name)
        bound:int = int((size+1)/2)
    for x in range(bound):
        for y in range(bound):
            for z in range(bound):
                result.add_cube((x,y,z))
    return result

def cubic_polycube(size=2):
    result = Pansymmetric_Polycube(f"{size}x{size}x{size}")
    for x in range(size):
        for y in range(x, size):
            for z in range(y, size):
                result.add_cube((x,y,z))
    return result

def generalized_cross(iteration=1):
    result = cubic_polycube(iteration)
    result.name = f"cross #{iteration}"
    for x in range(iteration):
        for y in range(x, iteration, 2):
            result.add_cube((x,y,iteration))
    return result