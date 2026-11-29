# The Fallen King – demo build scripts

## Playing the demo

Open `KingdomReborn.uproject` and press **Play** in the opening map. The armour fitting lasts 13 seconds. The camera then follows the gold king.

| Beat | Controls |
|---|---|
| Courtyard | Walk with **WASD**. Approach the white horse and press **E** when the mount prompt appears. |
| March | Hold **W** to ride and release to halt. Hold the **right mouse button** and move the mouse to look around. Four of the eight accompanying riders leave the formation. |
| Duel | The king dismounts at the enemy line. Close the distance with **WASD**, click the **left mouse button** to strike, and hold the **right mouse button** to guard. Three unblocked hits restart the duel. |
| Fall | Landing the fourth blow triggers the general's backstab and the fall of the kingdom. **Enter** replays the opening. |

For a shorter iteration cycle, open `/Game/FallenKing/Maps/L_FallenKing_Ride` directly. Edit `BP_PlayableKing` for input, mounting and combat, `BP_MarchHorse` for gait and tack, and the placed cavalry actors for formation spacing. The horse and its animations use the riding study's native asset paths under `/Game/Recovered` and `/Game/StudyAnimations`. The retargeted mount and seated pose are in `/Game/FallenKing/Animations/Custom`.

## Original cinematic build

The scripts below rebuild the original cinematic and its source assets with the editor closed. The playable maps and gameplay Blueprints are separate editor assets.

| Step | Script | What it builds |
|---|---|---|
| 1 | `s1_materials.py` | GDD folder structure, `M_FK_Master` (Base Color / Metallic / Roughness / Emissive), one material instance per character group, greybox, fire and smoke materials |
| 2 | `s2c_retarget.py` | Imports Quaternius Universal Animation Library 1+2 (GLB, CC0), auto IK Rigs, IK Retargeter, batch-retargets 85 clips onto the UE5 Mannequin → `Animations/Quaternius/A_*`; imports the CC0 horse → `Horse/` |
| 3 | `s3_build_demo.py` | `Maps/L_FallenKing_Demo` (palace, courtyard, gate, battlefield, burning city), the cast, and the master cinematic `Cinematics/LS_FallenKing_Demo` (auto-plays on Play) |
| – | `render_preview.ps1` | Renders the cinematic to JPG frames in `Saved/PreviewRender` |

Run a step:

```powershell
powershell -ExecutionPolicy Bypass -File Tools\Build\run.ps1 s3_build_demo.py
```

Source downloads (CC0, Quaternius) live in `ReferenceProjects/SourceDownloads`.

## Timeline of `LS_FallenKing_Demo` (118 s)

| Time | Scene | Shots |
|---|---|---|
| 0–34 s | Opening: armour fitting, walk out, mount, ride through the gate | CAM_01 – CAM_05 |
| 34–52 s | Beat 1 – The betrayal: half the army turns away | CAM_06 – CAM_09 |
| 52–80 s | Beat 2 – Charge, melee, duel with the enemy king | CAM_10 – CAM_13 |
| 80–96 s | Beat 3 – The backstab, the loyal soldiers fall | CAM_14 – CAM_16 |
| 96–118 s | Beat 4 – The kingdom burns | CAM_17 – CAM_19 |

## Material groups (GDD)
King `MI_King_Gold` · Enemy king `MI_EnemyKing_DarkRed` · Loyal `MI_Loyal_Blue` · Traitors `MI_Traitor_Blue`
(identical to loyal; `MI_Traitor_Revealed` ready if you want a colour switch) · General `MI_General_DarkBlue` ·
Enemy `MI_Enemy_Red` · Servants `MI_Servant_Grey` · Civilians `MI_Civilian_Brown`.

## Original cinematic placeholders
- No mount/dismount animation: the cut hides it (king jumps, cut to the king seated on the horse).
- Swords, banners, crowns, fire and smoke are greybox shapes; swap them for Fab assets later.
- No audio yet (war horns, drums, steel, crowd, music): add to `Audio/` and drop Audio tracks into the sequence.
