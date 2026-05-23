from vectors import *
from typing import Self

class Pansymmetric_Polycube:
    """A polycube with octahedral symmetry, centered on the center of a cube."""
    def __init__(self, name:str, cubes:list=[]) -> None:
        self.name = name
        self.__cubes = []
        for cube in cubes:
            self.add_cube(cube)
        self.outdate_cached_values()

    def outdate_cached_values(self):
        self.__max_coord_is_outdated = True
        self.__neighbor_offset_matrix_is_outdated = True
        self.__overlap_offset_matrix_is_outdated = True
        self.__fill_matrix_is_outdated = True

    def update_cached_values(self):
        self.get_max_coordinate()
        self.update_neighbor_offset_matrix()
        self.update_intersection_offset_matrix()
        self.update_fill_matrix()

    def add_cube(self, cube) -> Self:
        cube = self.__import_coords(cube)
        if cube not in self.__cubes: self.__cubes.append(cube)
        self.outdate_cached_values()
        return self
    
    def remove_cube(self, cube) -> Self:
        cube = self.__import_coords(cube)
        if cube in self.__cubes: self.__cubes.remove(cube)
        self.outdate_cached_values()
        return self

    def __import_coords(self, coords) -> Int3:
        return self._normalize_coords(Int3(coords))

    def _normalize_coords(self, coords:Int3) -> Int3:
        return coords.normalize_pansymmetric()
    def _get_symmetrical_cubes(self, coords:Int3) -> list[Int3]:
        return coords.pansymmetric()

    def get_cubes(self) -> list:
        "Returns a copy of the normalized cube coordinates."
        return self.__cubes[:]
    def get_all_cubes(self) -> list:
        "Returns coordinates of all cubes in the polycube."
        res = []
        for cube in self.get_cubes():
            res += self._get_symmetrical_cubes(cube)
        return res
    
    # The terms "contour" and "frontier" are from https://doi.dorg/10.1016/0304-3975(94)00201-S
    def get_frontier(self) -> Pansymmetric_Polycube:
        "Return a polycube consisting of cells that are outside this polycube but which have a neighbor that is inside."
        "In a tiling there need to be polycubes that fill each of the frontier's cells."
        frontier = Pansymmetric_Polycube(f"frontier of {self.name}")
        # for cube in self.for_all_cubes():
        for coords in self.get_cubes():
            for neighbor in coords.neighbors():
                if not self.is_filled(neighbor):
                    frontier.add_cube(neighbor)
        return frontier
    def get_contour(self) -> Pansymmetric_Polycube:
        "Return a polycube consisting of the cells that are in this polycube but which have a neighbor that is outside."
        contour = Pansymmetric_Polycube(f"contour of {self.name}")
        for coords in self.get_cubes():
            for neighbor in coords.neighbors():
                if not self.is_filled(neighbor):
                    contour.add_cube(coords)
                    break
        return contour

    _fill_matrix:list
    __fill_matrix_is_outdated:bool
    def update_fill_matrix(self) -> None:
        matrix_size = 1 + self.get_max_coordinate()
        self._fill_matrix = []
        for x in range(matrix_size):
            self._fill_matrix.append([])
            for y in range(matrix_size):
                self._fill_matrix[x].append([])
                for z in range(matrix_size):
                    self._fill_matrix[x][y].append(
                        self.is_filled(Int3(x,y,z),
                                       optimize_for_further_use=False)
                        )
        self.__fill_matrix_is_outdated = False

    def is_filled(self, coords:Int3, optimize_for_further_use:bool=True) -> bool:
        "Returns whether this polycube has a cube at coords. If optimize_for_further_use, a matrix will be made that contains True only if there is a cube at coords."
        coords = self._normalize_coords(coords)
        if coords[2] > self.get_max_coordinate(): # If the cube has a coordinate greater than this polycube's max coordinate, the coords are not filled.
            return False
        
        if optimize_for_further_use:
            if self.__fill_matrix_is_outdated:
                self.update_fill_matrix()
            return self._fill_matrix[coords[0]][coords[1]][coords[2]]
        else:
            return coords in self.get_cubes()

    _max_coord:int
    __max_coord_is_outdated:bool
    def get_max_coordinate(self) -> int:
        "Return the largest coordinate of all the cubes. Used for finding a bounding cube."
        if self.__max_coord_is_outdated:
            self._max_coord = max((max(c) for c in self.get_cubes()), default=0)
            self.__max_coord_is_outdated = False
        return self._max_coord
    def get_min_coordinate(self) -> int:
        return -self.get_max_coordinate()
    
    def get_bounding_cuboid(self) -> Cuboid:
        return Origin_Cube(self.get_max_coordinate())
    
    def get_coord_range(self) -> range:
        size = self.get_max_coordinate()
        return range(-size, size+1)

    def for_all_cubes(self, f = lambda x: x):
        "Yields f applied to each of the cells of this polycube."
        total_range = self.get_coord_range()
        for z in total_range:
            for y in total_range:
                for x in total_range:
                    coords = Int3(x, y, z)
                    if self.is_filled(coords):
                        yield f(coords)

    _neighbor_offset_matrix:list
    __neighbor_offset_matrix_is_outdated:bool
    def update_neighbor_offset_matrix(self) -> None:
        # TODO: could be optimized 8x by taking y in range(x, matrix_size) and z in range(y, matrix_size) (and maybe copying the values over to fill the rest of the matrix)
        matrix_size = 2 + 2*self.get_max_coordinate()
        self._neighbor_offset_matrix = []
        for x in range(matrix_size):
            self._neighbor_offset_matrix.append([])
            for y in range(matrix_size):
                self._neighbor_offset_matrix[x].append([])
                for z in range(matrix_size):
                    self._neighbor_offset_matrix[x][y].append(
                        self.neighbors_self_offset_by(Int3(x,y,z),
                                                      optimize_for_further_use=False)
                        )
        self.__neighbor_offset_matrix_is_outdated = False

    def neighbors_self_offset_by(self, coords:Int3, optimize_for_further_use=True) -> bool:
        """If this tile is copied and shifted by coords, will it neighbor its copy?
        Assumes that the tiles don't overlap."""
        coords = coords.normalize_pansymmetric()
        if coords[2] > 1 + 2*self.get_max_coordinate(): # Even the bounding cubes don't neighbor eachother
            return False
        
        if optimize_for_further_use:
            if self.__neighbor_offset_matrix_is_outdated:
                self.update_neighbor_offset_matrix()
            return self._neighbor_offset_matrix[coords[0]][coords[1]][coords[2]]
        else:
            for frontier_cube in self.get_frontier().for_all_cubes():
                if self.is_filled(frontier_cube + coords):
                    return True
            return False
    def intersection_with_frontier_at_offset(self, coords:Int3) -> list:
        """If this tile is copied and shifted by coords, at what coordinates will it overlap with the original's frontier? If empty, it means there's no overlap and the tiles aren't neighbors."""
        return self.intersection_with_shifted_pan(self.get_frontier(), coords)
    def intersection_with_shifted_pan(self, polycube:Pansymmetric_Polycube, coords:Int3) -> list:
        """If a given pansymmetric polycube is shifted by coords, at what coordinates will it overlap this polycube? If empty, it means there's no overlap."""
        res = []
        for cube in polycube.get_all_cubes():
            if self.is_filled(cube + coords):
               res.append(-cube)
        return res
        
    def get_potential_neighbor_offsets(self) -> list:
        "Return the ways a copy of this polycube can be shifted to become its neighbor."
        neighbors = []
        matrix_size = 2 + 2*self.get_max_coordinate()
        for x in range(-matrix_size, matrix_size):
            for y in range(-matrix_size, matrix_size):
                for z in range(-matrix_size, matrix_size):
                    coords = Int3(x, y, z)
                    if (not self.intersects_self_offset_by(coords)) and self.neighbors_self_offset_by(coords): neighbors.append(coords)
        return neighbors
    

    _overlap_offset_matrix:list
    __overlap_offset_matrix_is_outdated:bool
    def update_intersection_offset_matrix(self) -> None:
        # TODO: could be optimized 8x by taking y in range(x, matrix_size) and z in range(y, matrix_size) (and maybe copying the values over to fill the rest of the matrix)
        matrix_size = 1 + 2*self.get_max_coordinate()
        self._overlap_offset_matrix = []
        for x in range(matrix_size):
            self._overlap_offset_matrix.append([])
            for y in range(matrix_size):
                self._overlap_offset_matrix[x].append([])
                for z in range(matrix_size):
                    self._overlap_offset_matrix[x][y].append(
                        self.intersects_self_offset_by(Int3(x,y,z),
                                                      optimize_for_further_use=False)
                        )
        self.__overlap_offset_matrix_is_outdated = False

    def intersects_self_offset_by(self, coords:Int3, optimize_for_further_use=True) -> bool:
        """If this tile is copied and shifted by coords, will it overlap its copy at any cell?"""
        coords = coords.normalize_pansymmetric()
        if coords[2] > 2*self.get_max_coordinate(): # Even the bounding cubes don't overlap
            return False
        
        if optimize_for_further_use:
            if self.__overlap_offset_matrix_is_outdated:
                self.update_intersection_offset_matrix()
            return self._overlap_offset_matrix[coords[0]][coords[1]][coords[2]]
        else:
            for cube in self.for_all_cubes():
                if self.is_filled(cube + coords):
                    return True
            return False
        

    def replace_cubes_by_tile(self, tile: Pansymmetric_Polycube) -> Pansymmetric_Polycube:
        "Creates a larger polycube where `tile` is placed in the position of each of this polycube's cells."
        name = f"{self.name} replaced with {tile.name}"
        if isinstance(tile, Vertex_Centered_Pansymmetric_Polycube):
            res = Vertex_Centered_Pansymmetric_Polycube(name)
        else:
            res = Pansymmetric_Polycube(name)
        min_coord = tile.get_min_coordinate()
        max_coord = tile.get_max_coordinate()
        size = max_coord-min_coord+1
        all_mini_cubes = tile.get_all_cubes()
        for cube in self.get_cubes():
            for mini in all_mini_cubes:
                res.add_cube(Int3(
                    mini[0] + size*cube[0],
                    mini[1] + size*cube[1],
                    mini[2] + size*cube[2]
                ))
        return res


    def get_ascii_string(self, fill_char:str="#", empty_char:str=" ") -> str:
        total_range = self.get_coord_range()
        result = ""
        for z in total_range:
            result += "-"*len(total_range)+"\n"
            for y in total_range:
                for x in total_range:
                    result += fill_char if self.is_filled(Int3(x,y,z)) else empty_char
                result += "\n"
        return result
    def get_wolfram_command(self) -> str:
        total_range = self.get_coord_range()
        result = "ArrayMesh[{"
        for z in total_range:
            result += "{"
            for y in total_range:
                result += "{"
                for x in total_range:
                    result += "1" if self.is_filled(Int3(x,y,z)) else "0"
                    result += ","
                result = result[:-1]
                result += "},"
            result = result[:-1]
            result += "},"
        result = result[:-1]
        result += "}]"
        return result
    
    def copy(self, name = None) -> Pansymmetric_Polycube:
        if not name: name = f"copy of {self.name}"
        return Pansymmetric_Polycube(name, self.get_cubes())
    
    def __str__(self) -> str:
        result = f"{self.name}:\n"
        result += self.get_ascii_string()
        return result
    
    def __len__(self):
        return len(self.get_all_cubes())
    
class Vertex_Centered_Pansymmetric_Polycube(Pansymmetric_Polycube):
    """A polycube with octahedral symmetry, centered on a vertex of a cube."""

    def __init__(self, name:str, cubes:list=[]) -> None:
        super().__init__(name, cubes)

    def _normalize_coords(self, coords:Int3) -> Int3:
        return coords.normalize_pansymmetric_vertex_centered()
    def _get_symmetrical_cubes(self, coords:Int3) -> list[Int3]:
        return coords.pansymmetric_vertex_centered()

    def get_min_coordinate(self) -> int:
        return -1-self.get_max_coordinate()
    
    def get_bounding_cuboid(self) -> Cuboid:
        return Vertex_Centered_Cube(self.get_max_coordinate())
    
    def get_coord_range(self) -> range:
        size = self.get_max_coordinate()
        return range(-size-1, size+1)
    
    _fill_matrix:list
    __fill_matrix_is_outdated:bool

    def update_neighbor_offset_matrix(self) -> None:
        # TODO: could be optimized 8x by taking y in range(x, matrix_size) and z in range(y, matrix_size) (and maybe copying the values over to fill the rest of the matrix)
        matrix_size = 3 + 2*self.get_max_coordinate()
        self._neighbor_offset_matrix = []
        for x in range(matrix_size):
            self._neighbor_offset_matrix.append([])
            for y in range(matrix_size):
                self._neighbor_offset_matrix[x].append([])
                for z in range(matrix_size):
                    self._neighbor_offset_matrix[x][y].append(
                        self.neighbors_self_offset_by(Int3(x,y,z),
                                                      optimize_for_further_use=False)
                        )
        self.__neighbor_offset_matrix_is_outdated = False

    def neighbors_self_offset_by(self, coords:Int3, optimize_for_further_use=True) -> bool:
        """If this tile is copied and shifted by coords, will it neighbor its copy?
        Assumes that the tiles don't overlap."""
        coords = coords.normalize_pansymmetric()
        if coords[2] > 2 + 2*self.get_max_coordinate(): # Even the bounding cubes don't neighbor eachother
            return False
        
        if optimize_for_further_use:
            if self.__neighbor_offset_matrix_is_outdated:
                self.update_neighbor_offset_matrix()
            return self._neighbor_offset_matrix[coords[0]][coords[1]][coords[2]]
        else:
            for frontier_cube in self.get_frontier().for_all_cubes():
                if self.is_filled(frontier_cube + coords):
                    return True
            return False
    
    def get_potential_neighbor_offsets(self) -> list:
        "Return the ways a copy of this polycube can be shifted to become its neighbor."
        neighbors = []
        matrix_size = 3 + 2*self.get_max_coordinate()
        for x in range(-matrix_size, matrix_size):
            for y in range(-matrix_size, matrix_size):
                for z in range(-matrix_size, matrix_size):
                    coords = Int3(x, y, z)
                    if (not self.intersects_self_offset_by(coords)) and self.neighbors_self_offset_by(coords): neighbors.append(coords)
        return neighbors
    

    def update_intersection_offset_matrix(self) -> None:
        matrix_size = 2 + 2*self.get_max_coordinate()
        self._overlap_offset_matrix = []
        for x in range(matrix_size):
            self._overlap_offset_matrix.append([])
            for y in range(matrix_size):
                self._overlap_offset_matrix[x].append([])
                for z in range(matrix_size):
                    self._overlap_offset_matrix[x][y].append(
                        self.intersects_self_offset_by(Int3(x,y,z),
                                                      optimize_for_further_use=False)
                        )
        self.__overlap_offset_matrix_is_outdated = False

    def intersects_self_offset_by(self, coords:Int3, optimize_for_further_use=True) -> bool:
        """If this tile is copied and shifted by coords, will it overlap its copy at any cell?"""
        coords = coords.normalize_pansymmetric()
        if coords[2] > 1 + 2*self.get_max_coordinate(): # Even the bounding cubes don't overlap
            return False
        
        if optimize_for_further_use:
            if self.__overlap_offset_matrix_is_outdated:
                self.update_intersection_offset_matrix()
            return self._overlap_offset_matrix[coords[0]][coords[1]][coords[2]]
        else:
            for cube in self.for_all_cubes():
                if self.is_filled(cube + coords):
                    return True
            return False
    
    def replace_cubes_by_tile(self, tile: Pansymmetric_Polycube, name:str|None=None) -> Vertex_Centered_Pansymmetric_Polycube:
        if name is None: name = f"{self.name} replaced with {tile.name}"
        res = Vertex_Centered_Pansymmetric_Polycube(name)
        min_coord = tile.get_min_coordinate()
        max_coord = tile.get_max_coordinate()
        size = max_coord-min_coord+1
        all_mini_cubes = tile.get_all_cubes()
        for cube in self.get_cubes():
            for mini in all_mini_cubes:
                res.add_cube(Int3(
                    mini[0]-min_coord + size*cube[0],
                    mini[1]-min_coord + size*cube[1],
                    mini[2]-min_coord + size*cube[2]
                ))
        return res

    def copy(self, name = None) -> Vertex_Centered_Pansymmetric_Polycube:
        if not name: name = f"copy of {self.name}"
        return Vertex_Centered_Pansymmetric_Polycube(name, self.get_cubes())
