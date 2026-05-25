import subprocess
from tilings import *
from standard_polycubes import *
import warnings

# Lai programma strādātu, jānomaina uz īsto 
INKSCAPE_PATH = "C:\\Program Files\\Inkscape\\bin\\inkscape.exe"

def plot_tiling(tiling: Partial_Monotiling, show=False, view:tuple|None=None):
  print(f"plotting {tiling.name}")
  ax = plt.figure(figsize=(5, 5)).add_subplot(projection='3d')
  ax.set_axis_off()
  ax.set_box_aspect((1, 1, 1))
  for i, set_lim in enumerate([ax.set_xlim, ax.set_ylim, ax.set_zlim]):
    set_lim([0, tiling.get_max_cube_coordinates()[i]-tiling.get_min_cube_coordinates()[i]+1])
  tiling.plot_matplotlib_voxels(ax, default_alpha=1)
  if view != None: ax.view_init(*view)
  plt.subplots_adjust(left=0, bottom=0, right=1, top=1, wspace=0, hspace=0)
  plt.savefig(f"figures/{tiling.name}.svg", transparent=True)
  try:
    subprocess.run([
      INKSCAPE_PATH,
      f"figures\\{tiling.name}.svg",
      "--actions",
      f"select-by-id: patch_1; delete; select-by-id: patch_2; delete; select-by-id: axes_1; fit-canvas-to-selection; export-filename: figures\\{tiling.name}.svg; export-do; export-dpi: 300; export-filename: figures\\{tiling.name}.png; export-do; "])
  except:
    warnings.warn("WARNING: Nestrādā Inkscape. Iespējams, jānomaina INKSCAPE_PATH, lai varētu programmai piekļūt.")
  # plt.savefig(f"figures/{tiling.name}.png", transparent=True, dpi=300)
  if show: plt.show()
  plt.close()

def plot_tile(tile: Pansymmetric_Polycube, show=False, view:tuple|None=None):
  tiling = Partial_Monotiling(
      f"{tile.name}", tile, [(0,0,0)]
  )
  plot_tiling(tiling, show, view)

my_view = (10, 280)

simple_bump = thick_cross.replace_cubes_by_tile(polycube_cube(5), name="tilable with simple bump").add_cube((5, 3, 8)).remove_cube((4, 1, 6))
a = 4 # arbitrary polycube (bump) size
o = 1 # outer padding (1 in bachelor's text, can also take a or 0)
i = 1 # inner padding (1 in bachelor's text, can also take a or 0)
leg = 1 # height of the bridge (1 in bachelor's text, can also take 0)
oaiao = o+a+i+a+o
bump = [
  (0, 0, 0), # long leg
  (0, 0, 1), (0, 1, 1), (0, 2, 1), (1, 0, 1), (1, 1, 1), (1, 2, 1), (2, 0, 1), (2, 1, 1), (2, 2, 1), (3, 0, 1), (3, 1, 1), (3, 2, 1), # back & head
  (2, 0, 0), (0, 2, 0), (2, 2, 0), # legs
  (0, 1, 2), # tail
  (3, 0, 2), (3, 2, 2), # ears
]
arbitrary_bump = thick_cross.replace_cubes_by_tile(polycube_cube(oaiao), name="tilable with arbitrary bump")
if leg == 1: arbitrary_bump.add_cube((oaiao+o+a+i, o+a+i, oaiao)).remove_cube((oaiao+o+a-1, o+a-1, oaiao-1))
for c in bump:
  arbitrary_bump.add_cube((oaiao+o+a+i+c[0], o+a+i+c[1], oaiao+leg+c[2]))
  arbitrary_bump.remove_cube((oaiao+o+a-1-c[0], o+a-1-c[1], oaiao-1-leg-c[2]))

for tile in [
  monocube, cross, thick_cross, cube2, cube3, simple_bump, arbitrary_bump,
  cross.replace_cubes_by_tile(thick_cross), cross.replace_cubes_by_tile(thick_cross).replace_cubes_by_tile(thick_cross),
  cross.replace_cubes_by_tile(cross), cross.replace_cubes_by_tile(cross).replace_cubes_by_tile(cross),
  small_frame, small_frame.replace_cubes_by_tile(small_frame), small_frame.replace_cubes_by_tile(small_frame).replace_cubes_by_tile(small_frame),
  frame, frame.replace_cubes_by_tile(frame), frame.replace_cubes_by_tile(frame).replace_cubes_by_tile(frame),
]:
  plot_tile(tile)
plot_tile(wireframe_grid_section, view=my_view)

tiling = Partial_Monotiling("thick crosses forming grid", thick_cross)
for x in [0,4]:
  for y in [0,4]:
    for z in [0,4]:
      tiling.add(Int3(x, y, z))
plot_tiling(tiling, view=my_view)

tiling = Partial_Monotiling("colored cross", monocube, [(0,0,0), (0,0,1), (0,1,0), (1,0,0), (0,0,-1), (0,-1,0), (-1,0,0)])
plot_tiling(tiling)

tiling = Partial_Monotiling("colored cross replacement", thick_cross, [(0,0,0), (0,0,4), (0,4,0), (4,0,0), (0,0,-4), (0,-4,0), (-4,0,0)])
plot_tiling(tiling)

tiling = Partial_Monotiling("colored cross metareplacement", thick_cross.replace_cubes_by_tile(thick_cross), [(0,0,0), (0,0,16), (0,16,0), (16,0,0), (0,0,-16), (0,-16,0), (-16,0,0)])
plot_tiling(tiling)

tiling = Partial_Monotiling("across tiling", cross.replace_cubes_by_tile(thick_cross), [(0,0,0), (4,4,4), (-4,-4,-4), (2,2,-2), (-2,-2,2)])
plot_tiling(tiling)
tiling = Partial_Monotiling("straight tiling", cross.replace_cubes_by_tile(thick_cross), [(0,0,0), (4,4,4), (-4,-4,-4), (2,2,2), (-2,-2,-2)])
plot_tiling(tiling)