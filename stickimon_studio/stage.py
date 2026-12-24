"""Seeded original scene art, independent of the narrative and camera."""
import random

STYLES = {
    "alpine": ("#22394A", "#45606B", "#A9D1CE", "#304C56"),
    "foundry": ("#382A3B", "#69494A", "#F0B077", "#503B45"),
    "city": ("#222C4B", "#3C5275", "#9DB8EC", "#334866"),
    "desert": ("#463042", "#77534B", "#F6CC99", "#70524A"),
}

def validate_stage(data):
    stage = data.get("stage")
    if stage is None:
        return
    if data["version"] not in (2, 3) or not isinstance(stage, dict):
        raise ValueError("Stage requires a version 2 or 3 manifest")
    if stage.get("style") not in STYLES or type(stage.get("seed")) is not int or not 0 <= stage["seed"] < 2**32:
        raise ValueError("Invalid stage style or seed")
    if data["version"] == 2:
        gap = stage.get("gap")
        if gap is not None and (not isinstance(gap, list) or len(gap) != 2 or
                any(type(x) is not int for x in gap) or not 210 <= gap[0] < gap[1] <= 380):
            raise ValueError("Invalid stage gap")
        if "gap" not in stage:
            raise ValueError("Stage gap must be explicit")
    elif "gap" in stage:
        raise ValueError("Combat stage must have a solid floor")

def gap_for(data):
    return data["stage"]["gap"] if "stage" in data else (250., 345.)

def scenery(stage, poly, line, ellipse, ground):
    """Draw distant scenery only; collision surfaces remain renderer-owned."""
    rng = random.Random(stage["seed"])
    style = stage["style"]
    dark, mid, light, near = STYLES[style]
    sx = rng.randint(280, 480)
    ellipse((sx, 425), 69, 69, mid, .13)
    ellipse((sx, 425), 46, 46, light, .13)
    for depth, col, y in ((.23, dark, 510), (.47, near, 590)):
        if style in ("alpine", "desert"):
            points = [(-900, ground+80)]
            for x in range(-900, 1451, 83):
                points.append((x, y-rng.randint(15, 150)))
            poly(points+[(1500, ground+500), (-900, ground+500)], col, depth)
            if style == "alpine":
                for x, yy in points[1::3]:
                    poly([(x-22,yy+35),(x,yy),(x+26,yy+38),(x,yy+25)],mid,depth)
        else:
            for x in range(-900, 1451, 82):
                top = y-rng.randint(30,175); width = rng.randint(34,76)
                poly([(x,ground+35),(x,top),(x+width,top),(x+width,ground+35)],col,depth)
                if style == "city":
                    for yy in range(top+15,int(ground)-20,32):
                        line([(x+9,yy),(x+width-8,yy)],mid,2,depth)
                else:
                    line([(x+7,top),(x+7,ground)],mid,3,depth)
                    poly([(x-5,top),(x+width+5,top),(x+width+5,top+8),(x-5,top+8)],mid,depth)
    for i in range(22):
        x=rng.randint(-500,1100); y=rng.randint(320,int(ground)-25)
        ellipse((x,y),1.1,1.1,light,.65)
