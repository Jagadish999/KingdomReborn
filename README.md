# The Fallen King

A Blueprint-only Unreal Engine 5.8 demo. Install Git LFS before cloning, or run `git lfs pull` in an existing checkout. Open `KingdomReborn.uproject` and press **Play**.

The opening hands control to the king after the armour fitting. Use **WASD** to reach the horse and **E** to mount. Hold **W** to lead the march. At the battlefield, use **left click** to strike and **right click** to guard. For gameplay iteration, open `Content/FallenKing/Maps/L_FallenKing_Ride.umap` directly.

## Project layout

| Directory | Contents |
|---|---|
| `Config/` | Engine, input, startup map and packaging settings |
| `Content/FallenKing/` | Playable maps, gameplay Blueprints, cinematics, materials, custom animations and retargeting assets |
| `Content/Characters/` | UE mannequin meshes, skeletons and supporting assets |
| `Content/Recovered/` and `Content/StudyAnimations/` | Imported riding-study dependencies at the package paths used by the gameplay assets |
| `Tools/Build/` | Original cinematic authoring scripts, controls and build notes |
| `ReferenceProjects/` | Local reference projects and optional source downloads |

See the [build and gameplay notes](Tools/Build/README.md) and [reference project layout](ReferenceProjects/README.md).
