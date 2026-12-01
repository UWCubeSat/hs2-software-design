# LOST::QUEST

`QUEST` (QUaternion ESTimator) is an attitude determination algorithm.
 
This algorithm solves the same problem as `LOST::DQM` (Wahba's problem), but finds the largest eigenvalue of the K-matrix with the Newton-Raphson method on its characteristic polynomial instead of a full eigen-decomposition, then computes the quaternion in closed form.
It is faster than `LOST::DQM` and as accurate, but slightly less robust. If Newton-Raphson does not converge within 20 iterations, an unknown `Attitude` is returned.
 
`QUEST` receives the stars, the catalog, at least two star identifications, and a camera model, and outputs the camera's attitude.
 
## Inputs/Outputs

### Images
Instances of `QUEST` do not require any images.

### Inputs
Instances of `QUEST` take the following.

LOST runs centroiding, star identification, and attitude determination in one call, so it has no flags for passing `stars` or `starIds` in directly.

| Index | TypeEnum | Name |  Description | Optional | Flag |
|-------|----------|------|--------------|----------|------|
| 0 | `Camera` | camera | Camera model used to evaluate pixels | no | `--focal-length`, `--pixel-size`, `--fov` |
| 1 | `Stars` (`std::vector<Star>`) | stars | Stars from the centroiding stage (e.g. `LOST::CoG`) | no | |
| 2 | `Catalog` | catalog | `std::vector<CatalogStar>`: the star catalog (currently using the Yale Bright Star Catalog) stored in the database. Each `CatalogStar` has `spatial` (`Vec3`, point on the unit sphere where the star lies), `magnitude`, and `name` (unique catalog number) | no | `--database` |
| 3 | `StarIdentifiers` (`std::vector<StarIdentifier>`) | starIds | Star identifications from the star identification stage (e.g. `LOST::Pyramid`, `LOST::Tetra`). At least 2 are required | no | |


### Outputs
Instances of `QUEST` return an `Attitude`.

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|-------------|----------|------|------------|
| 0 | `Attitude` | attitude | The camera's attitude, stored as a `Quaternion` (`real`, `i`, `j`, `k`). Unknown if there are fewer than 2 identified stars, or Newton-Raphson does not converge | no | - | - |


### Flags
Instances of `QUEST` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--attitude-algo quest` | Selects `QUEST` for the attitude determination stage | no |
| 1 | Focal Length | `--focal-length [Float]` | The focal length of the camera in millimeters. Used with Pixel Size instead of Field of View | yes |
| 2 | Pixel Size | `--pixel-size [Float]` | The width of one pixel in micrometers. Used with Focal Length instead of Field of View | yes |
| 3 | Field of View | `--fov [Float]` | The camera's horizontal field of view in degrees. Defaults to 20 | yes |

## Libraries
This algorithm uses the C++ standard library.

## References
An explanation of QUEST can be found [here](https://en.wikipedia.org/wiki/Quaternion_estimator_algorithm)

## Testing
This algorithm will be unit tested and is being tested for latency and accuracy against simulated images generated with LOST's image generation pipeline.