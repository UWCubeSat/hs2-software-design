# LOST::Pyramid

`Pyramid` is a star identification algorithm.

This algorithm searches groups of four stars ("pyramids") for a unique match in a database of catalog star-pair angular distances.
For each group, it first skips triangles likely to match the catalog by chance, based on the expected number of false stars and the angular tolerance. It then looks up catalog pairs matching all six inter-star angles within tolerance and rejects possible false matches. 
Once exactly one catalog pyramid matches, the remaining stars are identified one at a time from their angles to two already identified stars.
The algorithm gives up after a cutoff number of pyramids.

`Pyramid` receives a list of at least four stars, the catalog, and a camera model, and outputs the catalog star matched to each identified star.

## Inputs/Outputs

### Images
Instances of `Pyramid` do not require any images.

### Inputs
Instances of `Pyramid` take the following.

LOST runs centroiding, star identification, and attitude determination in one call, so it has no flag for passing `stars` in directly.

| Index | TypeEnum | Name |  Description | Optional | Flag |
|-------|----------|------|--------------|----------|------|
| 0 | `const unsigned char*` | database | Database containing a k-vector pair-distance table, generated with `lost database --kvector` | no | `database` |
| 1 | `Stars` (`std::vector<Star>`) | stars | Stars from the centroiding stage (e.g. `LOST::CoG`). At least 4 are required | no | |
| 2 | `Catalog` | catalog | `std::vector<CatalogStar>`: the star catalog (currently using the Yale Bright Star Catalog) stored in the database. Each `CatalogStar` has `spatial` (`Vec3`, point on the unit sphere where the star lies), `magnitude`, and `name` (unique catalog number) | no | `database` |
| 3 | `Camera` | camera | Camera model used to evaluate pixels | no | `--focal-length`, `--pixel-size`, `--fov` |


### Outputs
Instances of `Pyramid` return a `StarIdentifiers` (`std::vector<StarIdentifier>`). Empty if identification failed.

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|-------------|----------|------|------------|
| 0 | `StarIdentifiers` | starIds | One `StarIdentifier` per identified star, with: `starIndex` (`int`, index into the input `stars`), `catalogIndex` (`int`, index into the input `catalog`), and `weight` (`decimal`, confidence, usually 1) | no | - | - |


### Flags
Instances of `Pyramid` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--star-id-algo py` | Selects `Pyramid` for the star identification stage | no |
| 1 | Database | `--database [path]` | The filepath to the database | no |
| 2 | Focal Length | `--focal-length [Float]` | The focal length of the camera in millimeters. Used with Pixel Size instead of Field of View | yes |
| 3 | Pixel Size | `--pixel-size [Float]` | The width of one pixel in micrometers. Used with Focal Length instead of Field of View | yes |
| 4 | Field of View | `--fov [Float]` | The camera's horizontal field of view in degrees. Defaults to 20 | yes |
| 5 | Angular Tolerance | `--angular-tolerance [Float]` | How far apart in degrees two inter-star angles can be and still count as a match. Defaults to 0.04 | yes |
| 6 | False Stars | `--false-stars-estimate [Int]` | The estimated number of false stars over the whole celestial sphere, not just one image. Defaults to 500 | yes |
| 7 | Max Mismatch Probability | `--max-mismatch-probability [Float]` | The highest allowed probability of misidentifying a star. Defaults to 0.001 | yes |

## Libraries
This algorithm uses the C++ standard library.

## References
This algorithm is based on [The Pyramid Star Identification Technique](https://onlinelibrary.wiley.com/doi/10.1002/j.2161-4296.2004.tb00349.x). Pseudocode for the algorithm is available on page 4 of the [LOST paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5531&context=smallsat). 

## Testing
This algorithm is being evaluated and tested for latency and accuracy against simulated images generated with LOST's image generation pipeline. 