# LOST::TRIAD

`TRIAD` (TRIaxial Attitude Determination) is an attitude determination algorithm.
 
This algorithm builds an orthonormal frame from two identified stars in the camera frame, and another from the same two stars in the catalog frame, then calculates the rotation between them.
LOST uses the first `StarIdentifier` and the one halfway through the list, and ignores `weight`. Since only two stars are used, `TRIAD` is fast but more sensitive to centroiding error than `LOST::DQM` or `LOST::QUEST`.
 
`TRIAD` receives the stars, the catalog, at least two star identifications, and a camera model, and outputs the camera's attitude.

## Inputs/Outputs

### Images
Instances of `TRIAD` do not require any images.

### Inputs
Instances of `TRIAD` take the following.

LOST runs centroiding, star identification, and attitude determination in one call, so it has no flags for passing `stars` or `starIds` in directly.

| Index | TypeEnum | Name |  Description | Optional | Flag |
|-------|----------|------|--------------|----------|------|
| 0 | `Camera` | camera | Camera model used to evaluate pixels | no | `--focal-length`, `--pixel-size`, `--fov` |
| 1 | `Stars` (`std::vector<Star>`) | stars | Stars from the centroiding stage (e.g. `LOST::CoG`) | no | |
| 2 | `Catalog` | catalog | `std::vector<CatalogStar>`: the star catalog (currently using the Yale Bright Star Catalog) stored in the database. Each `CatalogStar` has `spatial` (`Vec3`, point on the unit sphere where the star lies), `magnitude`, and `name` (unique catalog number) | no | `--database` |
| 3 | `StarIdentifiers` (`std::vector<StarIdentifier>`) | starIds | Star identifications from the star identification stage (e.g. `LOST::Pyramid`, `LOST::Tetra`). At least 2 are required, and only 2 are used | no | |


### Outputs
Instances of `TRIAD` return an `Attitude`.

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|-------------|----------|------|------------|
| 0 | `Attitude` | attitude | The camera's attitude, stored as a `Quaternion` (`real`, `i`, `j`, `k`). Unknown if there are fewer than 2 identified stars | no | - | - |


### Flags
Instances of `TRIAD` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--attitude-algo triad` | Selects `TRIAD` for the attitude determination stage | no |
| 1 | Focal Length | `--focal-length [Float]` | The focal length of the camera in millimeters. Used with Pixel Size instead of Field of View | yes |
| 2 | Pixel Size | `--pixel-size [Float]` | The width of one pixel in micrometers. Used with Focal Length instead of Field of View | yes |
| 3 | Field of View | `--fov [Float]` | The camera's horizontal field of view in degrees. Defaults to 20 | yes |

## Libraries
This algorithm uses the C++ standard library.

## References
An explanation of TRIAD can be found [here](https://en.wikipedia.org/wiki/Triad_method)

## Testing
This algorithm will be unit tested and is being tested for latency and accuracy against simulated images generated with LOST's image generation pipeline.