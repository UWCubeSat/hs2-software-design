# LOST::DQM

`DQM` (Davenport Q Method) is an attitude determination algorithm.

This algorithm finds the attitude that best fits all identified stars at once (Wahba's problem).
It builds the attitude profile matrix from each star's camera-frame and catalog vectors, weighted by each `StarIdentifier`'s `weight`, builds Davenport's 4x4 K-matrix, and returns the eigenvector with the largest eigenvalue as the attitude quaternion.
It is slower than `LOST::QUEST` but gives the optimal answer.

`DQM` receives the stars, the catalog, at least two star identifications, and a camera model, and outputs the camera's attitude.

## Inputs/Outputs

### Images
Instances of `DQM` do not require any images.

### Inputs
Instances of `DQM` take the following.

LOST runs centroiding, star identification, and attitude determination in one call, so it has no flags for passing `stars` or `starIds` in directly.

| Index | TypeEnum | Name |  Description | Optional | Flag |
|-------|----------|------|--------------|----------|------|
| 0 | `Camera` | camera | Camera model used to evaluate pixels | no | `--focal-length`, `--pixel-size`, `--fov` |
| 1 | `Stars` (`std::vector<Star>`) | stars | Stars from the centroiding stage (e.g. `LOST::CoG`) | no | |
| 2 | `Catalog` | catalog | `std::vector<CatalogStar>`: the star catalog (currently using the Yale Bright Star Catalog) stored in the database. Each `CatalogStar` has `spatial` (`Vec3`, point on the unit sphere where the star lies), `magnitude`, and `name` (unique catalog number) | no | `--database` |
| 3 | `StarIdentifiers` (`std::vector<StarIdentifier>`) | starIds | Star identifications from the star identification stage (e.g. `LOST::Pyramid`, `LOST::Tetra`). At least 2 are required | no | |


### Outputs
Instances of `DQM` return an `Attitude`.

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|-------------|----------|------|------------|
| 0 | `Attitude` | attitude | The camera's attitude, stored as a `Quaternion` (`real`, `i`, `j`, `k`). Unknown if there are fewer than 2 identified stars | no | - | - |


### Flags
Instances of `DQM` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--attitude-algo dqm` | Selects `DQM` for the attitude determination stage | no |
| 1 | Focal Length | `--focal-length [Float]` | The focal length of the camera in millimeters. Used with Pixel Size instead of Field of View | yes |
| 2 | Pixel Size | `--pixel-size [Float]` | The width of one pixel in micrometers. Used with Focal Length instead of Field of View | yes |
| 3 | Field of View | `--fov [Float]` | The camera's horizontal field of view in degrees. Defaults to 20 | yes |

## Libraries
This algorithm uses the C++ standard library and [Eigen](https://eigen.tuxfamily.org/) to find the eigenvectors of the K-matrix.

## References
An explanation of DQM can be found [here](https://ahrs.readthedocs.io/en/latest/filters/davenport.html)

## Testing
This algorithm will be unit tested and is being tested for latency and accuracy against simulated images generated with LOST's image generation pipeline.