from collections.abc import Iterable
from typing import Self

class Int3(list):
    """A list of 3 integers"""
    def __init__(self, x, y=None, z=None) -> None:
        if isinstance(x, Iterable):
            # assert len(x) == 3
            for coord in x:
                self.append(coord)
        else:
            self.append(x)
            self.append(y)
            self.append(z)
            assert all(type(coord) == int for coord in self)
    
    def normalize_pansymmetric(self):
        n = list(self)
        if n[0] < 0: n[0] *= -1
        if n[1] < 0: n[1] *= -1
        if n[2] < 0: n[2] *= -1
        n.sort()
        return Int3(n)
    def normalize_pansymmetric_vertex_centered(self):
        n = list(self)
        if n[0] < 0: n[0] = -1 - n[0]
        if n[1] < 0: n[1] = -1 - n[1]
        if n[2] < 0: n[2] = -1 - n[2]
        n.sort()
        return Int3(n)
    def pansymmetric(self) -> list:
        "Returns a list of all coords that the given coords are equivalent to under a pansymmetric tile's symmetries."
        c = self.normalize_pansymmetric()
        reordered = [c]
        if c[0] != c[1]:
            reordered.append(Int3(c[1], c[0], c[2]))
            reordered.append(Int3(c[1], c[2], c[0]))
            if c[1] != c[2]:
                reordered.append(Int3(c[2], c[0], c[1]))
                reordered.append(Int3(c[2], c[1], c[0]))
                reordered.append(Int3(c[0], c[2], c[1]))
        elif c[1] != c[2]:
            reordered.append(Int3(c[0], c[2], c[0]))
            reordered.append(Int3(c[2], c[0], c[0]))

        res = []
        for c in reordered:
            for s in [[1, 1, 1], [1, 1, -1], [1, -1, 1], [1, -1, -1], [-1, 1, 1], [-1, 1, -1], [-1, -1, 1], [-1, -1, -1]]:
                if (c[0]!=0 or s[0]==1) and (c[1]!=0 or s[1]==1) and (c[2]!=0 or s[2]==1):
                    res.append(Int3(c[0]*s[0], c[1]*s[1], c[2]*s[2]))
        return res
    def pansymmetric_vertex_centered(self) -> list:
        "Returns a list of all coords that the given coords are equivalent to under a pansymmetric tile's symmetries."
        c = self.normalize_pansymmetric()
        reordered = [c]
        if c[0] != c[1]:
            reordered.append(Int3(c[1], c[0], c[2]))
            reordered.append(Int3(c[1], c[2], c[0]))
            if c[1] != c[2]:
                reordered.append(Int3(c[2], c[0], c[1]))
                reordered.append(Int3(c[2], c[1], c[0]))
                reordered.append(Int3(c[0], c[2], c[1]))
        elif c[1] != c[2]:
            reordered.append(Int3(c[0], c[2], c[0]))
            reordered.append(Int3(c[2], c[0], c[0]))

        res = []
        for c in reordered:
            for n0 in [c[0], -c[0]-1]:
                for n1 in [c[1], -c[1]-1]:
                    for n2 in [c[2], -c[2]-1]:
                        res.append(Int3(n0, n1, n2))
        return res
    
    def neighbors(self):
        for dimension in range(3):
            for sign in (-1, 1):
                neighbor = self.copy()
                neighbor[dimension] += sign
                yield neighbor

    def copy(self) -> Int3:
        return Int3(self)

    def __add__(self, value):
        return Int3([self[i]+value[i] for i in range(3)])
    def __sub__(self, value):
        return Int3([self[i]-value[i] for i in range(3)])
    def __neg__(self):
        return Int3([-coord for coord in self])
    
    def __str__(self) -> str:
        return "Int3" + super().__str__()

class Cuboid():
    """An orthogonal cuboid whose vertices have integer coodinates"""
    def __init__(self, min_coords: Int3, max_coords: Int3) -> None:
        self.min_coords: Int3 = min_coords
        self.max_coords: Int3 = max_coords
    
    def ranges(self) -> list:
        result = []
        for i in range(3):
            result.append(range(self.min_coords[i], self.max_coords[i] + 1))
        return result

    def generator(self):
        ranges = self.ranges()
        for z in ranges[2]:
            for y in ranges[1]:
                for x in ranges[0]:
                    yield(Int3(x, y, z))
    
    def contains(self, coords: Int3) -> bool:
        return self.min_coords <= coords <= self.max_coords
    
    def expand(self) -> Cuboid:
        return Cuboid(self.min_coords - (1, 1, 1), self.max_coords + (1, 1, 1))
    
    @property
    def size(self):
        "The (length, width, height) of the cuboid. Useful for `for` loops."
        return self.max_coords - self.min_coords + Int3(1,1,1)

class Origin_Cuboid(Cuboid):
    def __init__(self, max_coords: Int3) -> None:
        super().__init__(-max_coords, max_coords)

class Origin_Cube(Origin_Cuboid):
    def __init__(self, max_coord: int) -> None:
        super().__init__(Int3(max_coord, max_coord, max_coord))

class Vertex_Centered_Cube(Cuboid):
    def __init__(self, size: int, center = Int3(0,0,0)) -> None:
        super().__init__(Int3(-size-center[0]-1, -size-center[1]-1, -size-center[2]-1), Int3(size+center[0], size+center[1], size+center[2]))