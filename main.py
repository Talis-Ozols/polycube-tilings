from tilings import *
from standard_polycubes import *
from exact_cover_py import exact_covers
import numpy as np
import matplotlib.pyplot as plt

# # progressbar experiments
# from time import sleep
# from progressbar import ProgressBar

# # profiling
# import cProfile
# import pstats

basic_tile = repeated_repeated_cross
tiling = Partial_Monotiling(
    f"my {basic_tile.name} tiling", basic_tile, [
        # (0,0,0),
        (0,0,0),(1,1,1),(2,2,2),
        # (4,0,1),(5,1,2),(3,-1,0),
        # (3,0,4),(2,-1,3),(4,1,5),
        # (0,0,0),(2,2,2),
    ])

# print(basic_tile)
# print(tiling)

ax = plt.figure().add_subplot(projection='3d')
# ax.voxels(np.array(basic_tile._fill_matrix))
tiling.plot_matplotlib_voxels(ax)
plt.savefig(f"all small tiles/ex.svg")
plt.show()

tiling = Partial_Monotiling(
    f"my {basic_tile.name} tiling", basic_tile, [
        (0,0,0),(1,1,1),(2,2,2),
        (9,-9,9),(10,-8,10),(11,-7,11),
        (-3,3,3),(-2,4,4),(-1,5,5),
    ])

ax = plt.figure().add_subplot(projection='3d')
# ax.voxels(np.array(basic_tile._fill_matrix))
tiling.plot_matplotlib_voxels(ax, fill_colors=["white"]*3+["orange"]*3+["blue"]*3, default_alpha=1)
plt.savefig(f"all small tiles/ex.svg")
plt.show()


def is_in_good_half(c)-> bool:
    "Splits all coords into two parts so that coords gives True iff -coords gives False. Also gives True for (0,0,0)."
    if c[2] < 0: return False
    if c[2] == 0 and c[1] < 0: return False
    if c[2] == 0 and c[1] == 0 and c[0] < 0: return False
    return True

def exact_cover_with_additional_information(problem, used_offsets):
    solution_generator = exact_covers(problem)
    
    solution = next(solution_generator, None)
    while solution is not None:
        found_centers = [Int3(0,0,0)]
        for index in solution:
            if index < len(used_offsets): # Ignoring "artificial" constraints which come later (the first indexes correspond to tiles, but some can correspond to "if you haven't used any of the tiles that fill a certain cube, you can just ignore it (~ fill it with a single cube)". At time of writing no such constraints have been implemented.)
                found_centers.append(used_offsets[index])
                # found_centers.append(-used_offsets[index])
        yield found_centers
        solution = next(solution_generator, None)

def get_tiling_generator(problem, tile, used_offsets):
    solution_generator = exact_cover_with_additional_information(problem, used_offsets)
    all_solutions_so_far:list[Partial_Monotiling] = []
    
    solution = next(solution_generator, None)
    while solution is not None:
        tiling = Partial_Monotiling(f"tile {tile.name} tiling #{len(all_solutions_so_far)}", tile)
        for center in solution:
            if tiling.can_add_at_coords(center) and tiling.can_add_at_coords(-center):
                tiling.add(center)
            else: # there are tiles in the solution which cannot actually coexist
                break
        else: # all tiles of the solution can exist in the same tiling
            all_solutions_so_far.append(tiling) # TODO: use all_solutions_so_far to find whether the new tiling is symmetrical to some existing tiling
            yield tiling
        solution = next(solution_generator, None)


def get_translationally_isohedral_tiling_generator(tile:Pansymmetric_Polycube):
    offsets = tile.get_potential_neighbor_offsets()

    frontier = tile.get_frontier()
    half_frontier = [] # Half of the cubes of the frontier
    for cube in frontier.get_all_cubes():
        if is_in_good_half(cube): half_frontier.append(cube)

    used_offsets = []
    problem = []
    for i in range(len(offsets)):
        offset = offsets[i]
        # Get rid of duplicates (due to the tiling being translationally isohedral)
        if not is_in_good_half(offset): continue
        # Make sure the tile doesn't intersect its own centrally symmetrical copy
        if tile.intersects_self_offset_by(offset+offset): continue
        
        # Create the constraints corresponding to this tile
        option = []

        hits = tile.intersection_with_frontier_at_offset(offset)
        # Look at all cubes that need to be filled
        for cube in half_frontier:
            option.append(1 if (cube in hits or -cube in hits) else 0)
        # TODO: take into account tile in opposite direction too
        # print(option)
        problem.append(option)
        used_offsets.append(offset)

    problem = np.array(problem)
    solution_generator = get_tiling_generator(problem, tile, used_offsets)
    return solution_generator

# tiling_generator = get_translationally_isohedral_tiling_generator(basic_tile)
# tiling = next(tiling_generator, None)
# while tiling is not None:
#     print(tiling)

#     ax = plt.figure().add_subplot(projection='3d')
#     # ax.voxels(np.array(basic_tile._fill_matrix))
#     tiling.plot_matplotlib_voxels(ax)
#     plt.savefig(f"all small tiles/ex.svg")
#     plt.show()

#     tiling = next(tiling_generator, None)


# TILING_NUM_LIMIT = 10 # If there are many tilings of a single tile, show only this many of them in result files

# with open(f"stored tilings up to radius {max_radius}.txt", mode="w", encoding="utf-8") as file:
#     file.write(f"All tilings of each pansymmetric polycube with radius at most {max_radius}\n")
#     for index, tile in enumerate(all_up_to_radius):
#         print(f"Checking tile #{index}")
        
#         if index == 0: continue # Skip empty polycube
#         tiling_generator = get_translationally_isohedral_tiling_generator(tile)
#         tilings = list(tiling_generator)
#         total_num_tilings = len(tilings)
#         tilings = tilings[:TILING_NUM_LIMIT] # limit to 10 solutions per tile
#         center_list_2d = [[tile.center for tile in s.tiles] for s in tilings]
#         file.write(f"#{index}: {center_list_2d}{' ... ('+str(total_num_tilings)+' in total)' if total_num_tilings > TILING_NUM_LIMIT else ''}\n")
#         file.flush() # Makes sure the data we've gotten is saved even if we abort the program

#         if len(tilings) != 0:
#             tiling_index = 0
#             plot_tiling = tilings[tiling_index]
#             ax = plt.figure().add_subplot(projection='3d')
#             plot_tiling.plot_matplotlib_voxels(ax)
#             name = f"all small tiles/#{index} tiling #{tiling_index}"
#             plt.savefig(name+".png")
#             plt.savefig(name+".svg")
#             # plt.show()


# print(basic_tile.get_frontier())
# print(basic_tile.get_contour())

# all_coronas = tiling.get_possible_coronas(Int3(0,0,0))

# basic_tile.update_cached_values()
# profile = cProfile.run(
#     'tiling.get_coronas_in_translationally_isochoral_tilings(Int3(0,0,0))',
#     'profiling/profile'
#     )
# profile = pstats.Stats('profiling/profile')
# profile.sort_stats(pstats.SortKey.CUMULATIVE).print_stats(20)

# FIXME: will find "coronas" where some tiles overlap
# coronas = tiling.get_coronas_in_translationally_isochoral_tilings(Int3(0,0,0))
# # print(coronas)
# supp_tilings = tiling.get_supplemented_tilings(coronas)
# for s in supp_tilings:
#     print(s)

# # print("|all_coronas| = ", len(all_coronas))
# print("|coronas| = ", len(coronas))