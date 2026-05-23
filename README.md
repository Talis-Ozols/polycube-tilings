# Polycube tiling finder

The terms "contour" and "frontier" are from https://doi.org/10.1016/0304-3975(94)00201-S

* frontier — the cells of a tile that are on the outside, that is, have a face in common with its boundary.
* contour — set of segments making up the boundary of a tile. In ℝ² may be represented with boundary words.

* corona — the tiles that surround a given tile from all sides. A tile may have multiple possible coronas.
* translationally tilable corona — a corona which, if repeated by translation, will give a tiling. Some coronas will have tiles A|B|C|D such that A and B translated to A' and B'=D will have A' and C intersecting. (Is this true for any invalid coronas?). A corona may be tilable via translation and rotation (see monohedral tilings).