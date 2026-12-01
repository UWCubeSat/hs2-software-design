# LOST::Tetra

`Tetra` is a star identification algorithm.

This algorithm takes groups of four stars, calculates their six pairwise angular distances, and normalizes them into scale-invariant edge ratios. Then, it looks them up in a precomputed hash table of catalog star patterns. Groups of the highest-`magnitude` stars are tried first.
Matching patterns are checked against the observed edge ratios, and a match is accepted only if exactly one catalog pattern passes.
The four observed stars are then paired with the four catalog stars. Only those four stars are returned; the rest are not identified.

`Tetra` receives a list of at least four stars, the catalog, and a camera model, and outputs the catalog star matched to each of four stars.

## Inputs/Outputs

### Images
Instances of `Tetra` do not require any images.

### Inputs
Instances of `Tetra` take the following.

LOST runs centroiding, star identification, and attitude determination in one call, so it has no flag for passing `stars` in directly.

| Index | TypeEnum | Name |  Description | Optional | Flag |
|-------|----------|------|--------------|----------|------|
| 0 | `const unsigned char*` | database | Database containing a Tetra pattern table, generated with `lost database --tetra`. Its `--tetra-max-fov` should be at least the camera's field of view | no | `database` |
| 1 | `Stars` (`std::vector<Star>`) | stars | Stars from the centroiding stage (e.g. `LOST::CoG`). At least 4 are required | no | |
| 2 | `Catalog` | catalog | `std::vector<CatalogStar>`: the star catalog (currently using the Yale Bright Star Catalog) stored in the database. Each `CatalogStar` has `spatial` (`Vec3`, point on the unit sphere where the star lies), `magnitude`, and `name` (unique catalog number) | no | `database` |
| 3 | `Camera` | camera | Camera model used to evaluate pixels | no | `--focal-length`, `--pixel-size`, `--fov` |


### Outputs
Instances of `Tetra` return a `StarIdentifiers` (`std::vector<StarIdentifier>`). It has 4 elements on success and none if identification failed.

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|-------------|----------|------|------------|
| 0 | `StarIdentifiers` | starIds | One `StarIdentifier` per identified star, with: `starIndex` (`int`, index into the input `stars`), `catalogIndex` (`int`, index into the input `catalog`), and `weight` (`decimal`, confidence, usually 1) | no | - | - |


### Flags
Instances of `Tetra` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--star-id-algo tetra` | Selects `Tetra` for the star identification stage | no |
| 1 | Database | `--database [path]` | The filepath to the database | no |
| 2 | Focal Length | `--focal-length [Float]` | The focal length of the camera in millimeters. Used with Pixel Size instead of Field of View | yes |
| 3 | Pixel Size | `--pixel-size [Float]` | The width of one pixel in micrometers. Used with Focal Length instead of Field of View | yes |
| 4 | Field of View | `--fov [Float]` | The camera's horizontal field of view in degrees. Defaults to 20 | yes |
| 5 | Pairing Mode | `--tetra-pairing [triad\|centroid-radius]` | How observed stars are paired with catalog stars after a match. Defaults to `triad` | yes |
| 6 | Pattern Search Range | `--tetra-pattern-search-range [Float]` | How far from the observed edge ratios to search the hash table. Larger values tolerate more centroiding error but are slower and give more false matches. Defaults to 0.001 | yes |
| 7 | Pattern Match Tolerance | `--tetra-pattern-match-tolerance [Float]` | Maximum allowed difference between observed and catalog edge ratios when checking a match. Defaults to 0.001 | yes |

## Libraries
This algorithm uses the C++ standard library.

## References
This algorithm is based on [TETRA: Star Identification with Hash Tables](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=3655&context=smallsat). Pseudocode for the algorithm is available on page 4 of the [LOST paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5531&context=smallsat). 

## Testing
This algorithm is being evaluated and tested for latency and accuracy against simulated images generated with LOST's image generation pipeline. 