"""Make a new character WITHOUT Roblox installed, by combining parts of existing characters.
(new_character.py needs Roblox on Windows; this works anywhere because every R6 body.png uses the same layout.)

    python tools/agent/assemble_character.py leo_adult --body principal --skin-from remy --acc remy:139952763739095 --height 1.15 --role "Leo grown up"
    python tools/agent/assemble_character.py keeper --body mayor --skin 0.86,0.82,0.78 --acc mayor:90827338006970 --acc gary:74671705389941 --height 1.12

--body      character whose clothes (body.png) and face you take
--skin-from character whose head colour you take  |  --skin r,g,b (0-1)
--acc       who:accessory_id (repeatable). See the ids:  python tools/agent/assemble_character.py --list remy
Then look at it:  python tools/cast_picture.py <name>
"""
import argparse, json, os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(R, "assets", "avatars_classic")
ap = argparse.ArgumentParser()
ap.add_argument("name", nargs="?"); ap.add_argument("--body"); ap.add_argument("--skin-from"); ap.add_argument("--skin")
ap.add_argument("--acc", action="append", default=[]); ap.add_argument("--height", type=float, default=1.0)
ap.add_argument("--role", default=""); ap.add_argument("--list")
a = ap.parse_args()
if a.list:
    for ac in json.load(open(os.path.join(A, a.list, "avatar.json")))["accessories"]:
        print(ac["id"], ac["name"])
    sys.exit()
d = os.path.join(A, a.name)
if os.path.exists(d): shutil.rmtree(d)
os.makedirs(d)
base = json.load(open(os.path.join(A, a.body, "avatar.json")))
for f in ("body.png", "face.png"):
    shutil.copy(os.path.join(A, a.body, f), d)
base.update(name=a.name, height=a.height)
if a.skin:
    base["parts"]["Head"]["color"] = [float(v) for v in a.skin.split(",")]
elif a.skin_from:
    base["parts"]["Head"]["color"] = json.load(open(os.path.join(A, a.skin_from, "avatar.json")))["parts"]["Head"]["color"]
accs = []
for spec in a.acc:
    who, aid = spec.split(":")
    for ac in json.load(open(os.path.join(A, who, "avatar.json")))["accessories"]:
        if str(ac["id"]) == aid:
            accs.append(ac); shutil.copy(os.path.join(A, who, ac["texture"]), d)
base["accessories"] = accs
json.dump(base, open(os.path.join(d, "avatar.json"), "w"))
rec = json.load(open(os.path.join(R, "avatars_classic", a.body + ".json")))
rec.update(name=a.name, role=a.role, height=a.height)
json.dump(rec, open(os.path.join(R, "avatars_classic", a.name + ".json"), "w"), indent=2)
print("made", a.name, "with", [x["name"] for x in accs])
