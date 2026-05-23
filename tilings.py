from polycube import *
import file_handling
from math import floor
import progressbar
import matplotlib.pyplot as plt
import matplotlib.colors as plt_colors
import numpy as np
from collections.abc import Callable

class Tiling_Symmetrical_Polycube():
    # A polycube with octahedral symmetry, in the context of a certain tiling.
    def __init__(self, basic_polycube:Pansymmetric_Polycube, center:Int3) -> None:
        self.name = f"{basic_polycube.name} at {center}"
        self.basic_polycube = basic_polycube
        self.center = center

    # def get_all_cubes(self) -> tuple:
    #     return (self.basic_polycube.get_all_cubes())
    
    def for_all_frontier_cubes(self):
        frontier = self.basic_polycube.get_frontier()
        for coords in frontier.for_all_cubes():
            yield coords + self.center
    
    def is_filled(self, coords:Int3) -> bool:
        return self.basic_polycube.is_filled(coords - self.center)

    def is_neighboring(self, test_tile:Self) -> bool:
        """Return whether the boundaries of self and test_tile intersect.
        Assumes that the tiles don't overlap.
        
        The check is done by seeing if the frontier of one tile overlaps the other tile."""
        if test_tile.basic_polycube is self.basic_polycube:
            return self.basic_polycube.neighbors_self_offset_by(self.center - test_tile.center)
        for frontier_cube in self.for_all_frontier_cubes():
            if test_tile.is_filled(frontier_cube):
                return True
        return False

class Partial_Monotiling():
    def __init__(self, name:str, basic_tile:Pansymmetric_Polycube, centers:list=[]) -> None:
        self.name = name
        self.basic_tile = basic_tile
        self.tiles:list[Tiling_Symmetrical_Polycube] = []
        self.add_multiple(centers)
    
    def _get_extreme_center_coordinates(self, f) -> Int3:
        if len(self) == 0:
            return Int3(0,0,0)
        return Int3(f(tile.center[i] for tile in self.tiles) for i in range(3))
    def get_max_center_coordinates(self) -> Int3:
        return self._get_extreme_center_coordinates(max)
    def get_min_center_coordinates(self) -> Int3:
        return self._get_extreme_center_coordinates(min)

    def get_max_cube_coordinates(self) -> Int3:
        if len(self) == 0:
            return Int3(0,0,0)
        max_tile_coord = self.basic_tile.get_max_coordinate()
        return Int3(max_center_coord + max_tile_coord for max_center_coord in self.get_max_center_coordinates())
    def get_min_cube_coordinates(self) -> Int3:
        if len(self) == 0:
            return Int3(0,0,0)
        min_tile_coord = self.basic_tile.get_min_coordinate()
        return Int3(min_center_coord + min_tile_coord for min_center_coord in self.get_min_center_coordinates())
    def get_bounding_cuboid(self) -> Cuboid:
        return Cuboid(self.get_min_cube_coordinates(), self.get_max_cube_coordinates())

    def get_cube_range_along_dimension(self, dimension:int) -> range:
        if len(self) == 0:
            return range(0)
        return range(self.get_min_cube_coordinates()[dimension], self.get_max_cube_coordinates()[dimension]+1)

    def has_tile_center_at(self, coords:Int3) -> int:
        for tile in self.tiles:
            if tile.center == coords:
                return True
        return False
    def get_tile_index(self, coords:Int3) -> int | None:
        for i in range(len(self)):
            center = self.tiles[i].center
            if self.basic_tile.is_filled(Int3(coords) - center):
                return i
        return None
    def get_tile_indexes(self, coords:Int3) -> list:
        indexes = []
        for i in range(len(self)):
            center = self.tiles[i].center
            tile_relative_coords = coords - center
            if self.basic_tile.is_filled(tile_relative_coords):
                indexes.append(i)
        return indexes
    def is_filled(self, coords:Int3) -> bool:
        return self.get_tile_index(coords) is not None

    def get_ascii_string(self, fill_chars:str="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ", empty_char:str=" ") -> str:
        result = ""
        x_range = self.get_cube_range_along_dimension(0)
        for z in self.get_cube_range_along_dimension(2):
            result += "-"*len(x_range)+"\n"
            for y in self.get_cube_range_along_dimension(1):
                for x in x_range:
                    tile_index = self.get_tile_index(Int3(x,y,z))
                    if tile_index is None:
                        result += empty_char
                    else:
                        char_index = tile_index % len(fill_chars)
                        result += fill_chars[char_index]
                result += "\n"
        return result
    def plot_matplotlib_voxels(self, axes, fill_colors:list=["white", "orange", "blue", "magenta", "green", "red", "yellow", "cyan", "gray"], default_alpha=0.7):
        min_coords = self.get_min_cube_coordinates()
        dims = self.get_bounding_cuboid().size
        result = np.full([len(self), dims[0], dims[1], dims[2]], False)
        for xi in range(dims[0]):
            for yi in range(dims[1]):
                for zi in range(dims[2]):
                    coords = Int3(xi+min_coords[0], yi+min_coords[1], zi+min_coords[2])
                    tile_index = self.get_tile_index(coords)
                    if tile_index is not None:
                        result[tile_index][xi][yi][zi] = True
        colors = np.empty([dims[0], dims[1], dims[2], 4], dtype=object)
        for i in range(len(self)):
            tile_array = result[i]
            color_index = i % len(fill_colors)
            color = plt_colors.to_rgb(fill_colors[color_index])
            alpha = 0 if i==0 else default_alpha
            colors[tile_array] = [color[0], color[1], color[2], alpha]
        reduced = np.any(result, axis=0) # Reduce to 3d array that has True wherever there is a cube of any tile
        axes.voxels(reduced, facecolors=colors, edgecolors='#0006')
        axes.voxels(result[0], facecolors="white", edgecolors='#0006')
        return result
    
    def __str__(self) -> str:
        result = f"{self.name}:\n"
        result += self.get_ascii_string()
        return result
    

    def get_ways_to_fill_with_contour(self, filled_coords:Int3) -> list:
        result = []
        tile = self.basic_tile
        contour = tile.get_contour()
        for filler_relative_coords in contour.for_all_cubes():
            tile_center = filled_coords - filler_relative_coords
            if self.can_add_at_coords(tile_center):
                result.append(tile_center)
        return result
    

    def __wrapper_for_get_corona(self, inner_function:Callable[..., list], center_coords:Int3, use_progress_bar=True, write_to_file=True) -> list:
        """Run inner_function with necessary setup.
        May include adding a tile at center_coords, making a progressbar, writing the result to a file"""
        result_name = f"coronas of {self.name}"

        if not self.has_tile_center_at(center_coords):
            supplemented_tiling = self.copy()
            supplemented_tiling.add(center_coords)
        else:
            supplemented_tiling = self
        
        # if use_progress_bar:
        #     progress_bar = progressbar.ProgressBar(widgets=[
        #         result_name, " ",
        #         progressbar.SimpleProgress(format='%(value_s)s'), " ",
        #         progressbar.Bar(fill="·"), " ",
        #         progressbar.Timer("%(elapsed)s")
        #     ],
        #     max_value=100000)                
        #     # progress_bar = progressbar.ProgressBar(prefix=f"coronas of {self.name}", max_value=1)                
        
        result = inner_function(center_coords, progress_bar=None, progress_increment=0)
        
        # if use_progress_bar:
        #     progress_bar.finish()
        
        if write_to_file:
            file_handling.store_list_of_printable_objects(self.get_supplemented_tilings(result), result_name)

        return result
    
    def __get_possible_coronas(self, center_coords:Int3, progress_bar=None, start_progress=0.0, progress_increment=1.0) -> list:        
        if progress_bar is not None:
            progress_bar.update(floor(start_progress))
            # progress_bar.update(round(start_progress, 3))
        
        result = []
        tiling_polycube_to_surround = Tiling_Symmetrical_Polycube(self.basic_tile, center_coords)
        for next_cube_to_fill in tiling_polycube_to_surround.for_all_frontier_cubes():
            if not self.is_filled(next_cube_to_fill):
                break
        else: # There was no unfilled cell, so the recursion succesfully ends here
            return [[]]
        
        ways = self.get_ways_to_fill_with_contour(next_cube_to_fill)
        for i in range(len(ways)):
            next_progress_increment = progress_increment / (len(ways)+1)
            next_start_progress = start_progress + next_progress_increment * i
            filler_center_coords = ways[i]
            supplemented_tiling = self.copy()
            supplemented_tiling.add(filler_center_coords)
            sub_coronas = supplemented_tiling.__get_possible_coronas(center_coords, progress_bar=progress_bar, start_progress=next_start_progress, progress_increment=next_progress_increment)
            for corona in sub_coronas:
                corona.append(filler_center_coords)
                result.append(corona)
        return result
    def get_possible_coronas(self, center_coords:Int3, use_progress_bar=True, write_to_file=True) -> list | None:
        self.__wrapper_for_get_corona(self.__get_possible_coronas, center_coords=center_coords, use_progress_bar=use_progress_bar, write_to_file=write_to_file)

    # def get_coronas_in_translationally_isochoral_tilings(self, center_coords:Int3, use_progress_bar=True, write_to_file=True):
    #     result_name = f"translationally isochoral coronas of {self.name}"
    #     result = []
    #     # TODO: use progress bar
    #     coronas = self.get_possible_coronas(center_coords, use_progress_bar=use_progress_bar)
    #     for corona in coronas:
    #         neighbor_offsets = [neighbor_center - center_coords for neighbor_center in corona]
    #         corona_is_valid = True
    #         for neighbor_center in corona:
    #             supplemented_tiling = self.get_supplemented_tiling(corona)
    #             for metaneighbor in supplemented_tiling.get_neighbors(Tiling_Symmetrical_Polycube(self.basic_tile, neighbor_center)):
    #                 metaneighbor_offset = metaneighbor.center - neighbor_center
    #                 if metaneighbor_offset not in neighbor_offsets:
    #                     corona_is_valid = False
    #                     break
    #             if not corona_is_valid:
    #                 break
    #         if corona_is_valid:
    #             result.append(corona)
        
    #     if write_to_file:
    #         file_handling.store_list_of_printable_objects(self.get_supplemented_tilings(result), result_name)

    #     return result
    
    def __get_coronas_in_translationally_isochoral_tilings(self, center_coords:Int3, progress_bar=None, start_progress=0.0, progress_increment=1.0) -> list:
        if progress_bar is not None:
            progress_bar.update(floor(start_progress))
            # progress_bar.update(round(start_progress, 3))
        
        result = []
        tiling_polycube_to_surround = Tiling_Symmetrical_Polycube(self.basic_tile, center_coords)
        for next_cube_to_fill in tiling_polycube_to_surround.for_all_frontier_cubes():
            if not self.is_filled(next_cube_to_fill):
                break
        else: # There was no unfilled cell, so the recursion succesfully ends here
            return [[]]
        
        ways = self.get_ways_to_fill_with_contour(next_cube_to_fill)
        for i in range(len(ways)):
            next_progress_increment = progress_increment / (len(ways)+1)
            next_start_progress = start_progress + next_progress_increment * i
            filler_center_coords = ways[i]
            # TODO: check if the coronas are tilable? see readme. maybe this would be a check to do afterwards
            supplemented_tiling = self.copy()
            supplemented_tiling.add(filler_center_coords)
            supplemented_tiling.add(center_coords + (center_coords - filler_center_coords)) # Make the corona centrally symmetrical
            sub_coronas = supplemented_tiling.__get_coronas_in_translationally_isochoral_tilings(center_coords, progress_bar=progress_bar, start_progress=next_start_progress, progress_increment=next_progress_increment)
            for corona in sub_coronas:
                corona.append(filler_center_coords)
                result.append(corona)
        return result
    def get_coronas_in_translationally_isochoral_tilings(self, center_coords:Int3, use_progress_bar=True, write_to_file=True) -> list:
        return self.__wrapper_for_get_corona(self.__get_coronas_in_translationally_isochoral_tilings, center_coords=center_coords, use_progress_bar=use_progress_bar, write_to_file=write_to_file)


    def get_supplemented_tilings(self, supplementations:list):
        """Given a list of lists of center positions, returns a list of tilings that have the corresponding added tiles."""
        result = []
        for i in range(len(supplementations)):
            name = f"{i}-th supplementation of {self.name}"
            corona_tiling = self.get_supplemented_tiling(supplementations[i], name=name)
            result.append(corona_tiling)
        return result

    def get_supplemented_tiling(self, supplementation:list, name=None):
        """Given a list of center positions, returns a tiling that has the tiles added."""
        if not name: name = f"supplementation of {self.name}"
        corona_tiling = self.copy(name=name)
        corona_tiling.add_multiple(supplementation)
        return corona_tiling


    def get_neighbors(self, tile:Tiling_Symmetrical_Polycube):
        neighbors = []
        for test_tile in self.tiles:
            if tile.is_neighboring(test_tile):
                neighbors.append(test_tile)
        return neighbors


    def for_all_cubes_of_tile_centered_at(self, center, f):
        return self.basic_tile.for_all_cubes(lambda cube_coords: f(Int3(center) + cube_coords))

    def can_add_at_coords(self, center_coords:Int3) -> bool:
        for tile in self.tiles:
            offset = tile.center - center_coords
            if self.basic_tile.intersects_self_offset_by(offset):
                return False
        return True
    def is_overlap_free(self) -> bool:
        for i in range(len(self.tiles)):
            for j in range(i, len(self.tiles)):
                center1 = self.tiles[i].center
                center2 = self.tiles[j].center
                offset = center1 - center2
                if self.basic_tile.intersects_self_offset_by(offset):
                    return False
        return True

    def add(self, center:Int3) -> None:
        self.tiles.append(Tiling_Symmetrical_Polycube(self.basic_tile, Int3(center)))
    def add_multiple(self, centers:list) -> None:
        for center in centers:
            self.add(center)
    
    def copy(self, name = None) -> Partial_Monotiling:
        if not name: name = f"copy of {self.name}"
        return Partial_Monotiling(name, self.basic_tile, [tile.center for tile in self.tiles])

    def __len__(self):
        return len(self.tiles)