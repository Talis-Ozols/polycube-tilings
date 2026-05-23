from polycube_generators import *

monocube = Pansymmetric_Polycube("monocube", [(0,0,0)])
cross = Pansymmetric_Polycube("cross", [(0,0,0), (0,0,1)])
hexacube = Pansymmetric_Polycube("hexacube", [(0,0,1)])
ex = Pansymmetric_Polycube("ex", [(0,0,0), (0,0,1), (1,1,1)])
long_cross = Pansymmetric_Polycube("long cross", [(0,0,0), (0,0,1), (0,0,2)])
cube2 = polycube_cube(2)
cube3 = polycube_cube(3)
frame = Vertex_Centered_Pansymmetric_Polycube("frame", [(1,1,0), (1,1,1)])
small_frame = Pansymmetric_Polycube("small frame", [(1,1,0), (1,1,1)])
thick_cross = Vertex_Centered_Pansymmetric_Polycube("thick cross", [(0,0,0), (1,0,0)])

repeated_cross = cross.replace_cubes_by_tile(cross)
repeated_repeated_cross = repeated_cross.replace_cubes_by_tile(cross)

max_radius = 2
all_up_to_radius:list[Pansymmetric_Polycube] = [Pansymmetric_Polycube("panpoly#0", [])]
normalized_coords_up_to_radius:list[Int3] = []
for x in range(0, max_radius+1):
    for y in range(0, x+1):
        for z in range(0, y+1):
            normalized_coords_up_to_radius.append(Int3(x,y,z))
for cube in normalized_coords_up_to_radius:
    for i in range(len(all_up_to_radius)):
        all_up_to_radius.append(
            all_up_to_radius[i].copy(f"panpoly#{len(all_up_to_radius)}").add_cube(cube)
        )
# print(all_up_to_radius)

random_polycube = random_pansymmetric()
# print(random_polycube.get_wolfram_command())
# print(random_polycube)
big_cross = generalized_cross(3)
# crosses_command = "{"
# for i in range(1, 4):
#     crosses_command += generalized_cross(i).get_wolfram_command()
#     crosses_command += ", "
# crosses_command = crosses_command[:-2]
# crosses_command += "}"
# print(crosses_command)

wireframe_grid_section = Pansymmetric_Polycube("wireframe grid section")
for x in range(4):
    for y in range(x+1):
        for z in range(y+1):
            if (x%2+2)%2 + (y%2+2)%2 + (z%2+2)%2 <= 1:
                wireframe_grid_section.add_cube(Int3(x, y, z))
