# LOST::CoG

`CoG` (Center of Gravity) is a centroiding algorithm.

This algorithm marks each pixel as part of a star if it is at or above a threshold of the mean pixel brightness plus 5 standard deviations (currently using `BasicThresholdOnePass`). It then groups neighboring star pixels (up, down, left, right; not diagonal) into stars and centroids them.
Each star's centroid is the brightness-weighted average of its pixel coordinates. Stars that touch the edge of the image are discarded, since part of the star may be cut off.

`CoG` receives an image of the stars and outputs a list of stars, each with its centroid, size, and pixel count.

## Inputs/Outputs

### Images
Instances of `CoG` require one image from the LOST camera.

| Index | ImageType | Name |  Description | Optional |
|-------|----|---------|-------------|----------|
| 0 | `STARS` | image | 8-bit grayscale image of the star field (`unsigned char*`, row-major, with its width and height) | no |


### Inputs
Instances of `CoG` do not require any inputs.


### Outputs
Instances of `CoG` return a vector of `Star`s, in the order stars are found when scanning the image top to bottom (not sorted by brightness).

| Index | TypeEnum | Name | Description | Optional | Flag | Flag Value |
|-------|----------|------|------------------|----------|------|------------|
| 0 | `std::vector<Star>` | stars | One `Star` per centroid, with: `position` (`Vec2`, x and y in pixels), `radiusX` and `radiusY` (`decimal`, half the width and height of the star's bounding box in pixels), and `magnitude` (`decimal`, arbitrary units; larger is brighter) | no | - | - |


### Flags
Instances of `CoG` may be passed the following flags when run from the command line.

| Index | Name | Format | Description | Optional |
|-------|------|--------|-------------|----------|
| 0 | Algorithm | `--centroid-algo cog` | Selects `CoG` for the centroiding stage | no |
| 1 | Image | `--png [path]` | The filepath to the image | no |
| 2 | Magnitude Filter | `--centroid-mag-filter [Float]` | Discard stars with a `magnitude` below this value. For `CoG` this is pixel count | yes |
| 3 | Filter Brightest | `--centroid-filter-brightest [Int]` | Keep only this many of the highest-`magnitude` stars. If used with Magnitude Filter, only stars passing both are kept | yes |

## Libraries
This algorithm uses the C++ standard library. LOST loads the image with Cairo https://www.cairographics.org/

## References
A description of the algorithm is available on page 3 of the [LOST paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5531&context=smallsat). 

## Testing
This algorithm is tested in `centroiders.cpp` through unit tests for various simple image inputs.