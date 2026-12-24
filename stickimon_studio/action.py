"""Original phase-two action pilot and rig inspection, no external assets."""
from __future__ import annotations

import math
from .motion import root_sample,timeline_pose
from .rig import articulate,ARM,LEG
from .spec import sample
from .stage import gap_for

GROUND=686.0
GAP=(250.0,345.0)


def action_pilot():
    return {
        "version":2,"id":"action-one-more-step","title":"One More Step — Action Study",
        "duration":8,"environment":"ravine","audio":"silent",
        "motion":[
            {"t":0,"x":67,"lift":0},{"t":.5,"x":111,"lift":0},{"t":1.1,"x":184,"lift":0},
            {"t":1.5,"x":222,"lift":0},{"t":1.8,"x":236,"lift":0},
            {"t":2.1,"x":272,"lift":73},{"t":2.45,"x":312,"lift":112},
            {"t":2.8,"x":352,"lift":74},{"t":3.15,"x":391,"lift":0},
            {"t":3.55,"x":405,"lift":0},{"t":4.2,"x":430,"lift":0},
            {"t":4.75,"x":438,"lift":0},{"t":5.7,"x":505,"lift":0},
            {"t":6.1,"x":528,"lift":0},{"t":8,"x":528,"lift":0}
        ],
        "clips":[
            {"start":0,"end":1.5,"name":"run","blend":0},
            {"start":1.5,"end":1.8,"name":"brace","blend":.13},
            {"start":1.8,"end":3.15,"name":"jump","blend":.10},
            {"start":3.15,"end":3.55,"name":"land","blend":.08},
            {"start":3.55,"end":4.2,"name":"stumble","blend":.14},
            {"start":4.2,"end":4.75,"name":"recover","blend":.13},
            {"start":4.75,"end":6.1,"name":"walk","blend":.20},
            {"start":6.1,"end":8,"name":"victory","blend":.23}
        ],
        "camera":[
            {"t":0,"x":135,"y":608,"zoom":1.65,"ease":"smooth"},
            {"t":1.5,"x":240,"y":608,"zoom":1.58,"ease":"smooth"},
            {"t":2.45,"x":312,"y":551,"zoom":1.45,"ease":"smooth"},
            {"t":3.15,"x":373,"y":606,"zoom":1.65,"ease":"smooth"},
            {"t":4.2,"x":422,"y":612,"zoom":1.82,"ease":"smooth"},
            {"t":6.1,"x":518,"y":607,"zoom":2.12,"ease":"smooth"},
            {"t":8,"x":528,"y":599,"zoom":2.40}
        ],
        "beats":[
            {"t":0,"description":"The runner approaches the broken ledge."},
            {"t":1.5,"description":"He compresses his body in preparation."},
            {"t":1.8,"description":"A decisive leap."},
            {"t":3.15,"description":"The landing knocks him off balance."},
            {"t":4.2,"description":"He finds his balance and gets back up."},
            {"t":6.1,"description":"He makes it safely across and celebrates."}
        ]
    }


def state(data,t):
    root=root_sample(data["motion"],t)
    pose=timeline_pose(data["clips"],t,root["x"])
    return root,articulate(root["x"],GROUND-root["lift"],pose)


def rig_report(data,fps):
    """Frame-wise joint lengths, target-clamp and contact diagnostics.

    These are engineering measurements, not creative review results.
    """
    frames=round(data["duration"]*fps)
    gap=gap_for(data); clipped=0; below=0
    max_error=0.;adjusted=0;unsupported=[];nonfinite=0
    for i in range(frames):
        root,s=state(data,i/fps)
        for chain,lengths in [(s.far_leg,LEG),(s.near_leg,LEG),(s.far_arm,ARM),(s.near_arm,ARM)]:
            max_error=max(max_error,abs(math.dist(chain.root,chain.joint)-lengths[0]),abs(math.dist(chain.joint,chain.tip)-lengths[1]))
            adjusted+=int(chain.clamped)
            nonfinite+=sum(not math.isfinite(v) for p in (chain.root,chain.joint,chain.tip) for v in p)
        if gap and root["lift"]<.5 and gap[0]+1<root["x"]<gap[1]-1:
            unsupported.append(i)
        if "stage" in data:
            cam=sample(data["camera"],i/fps); z=cam["zoom"]
            joints=[s.head,s.hip,s.shoulder]+[p for c in (s.far_leg,s.near_leg,s.far_arm,s.near_arm) for p in (c.joint,c.tip)]
            clipped+=int(any(not (0<=(x-cam["x"])*z+270<=540 and 0<=(y-cam["y"])*z+489.6<=960) for x,y in joints))
            below+=int(max(s.far_leg.tip[1],s.near_leg.tip[1])>GROUND+1)
    return {"frames_sampled":frames,"max_bone_error":max_error,"clamped_limb_targets":adjusted,
            "nonfinite_coordinates":nonfinite,"grounded_root_over_gap_frames":unsupported,
            "body_joint_out_of_frame_frames":clipped,"below_floor_frames":below,
            "pass":max_error<1e-5 and not nonfinite and not unsupported and not clipped and not below}
