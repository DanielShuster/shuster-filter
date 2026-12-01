import re, sys

SRC = sys.argv[1]
OUT = sys.argv[2]
s = open(SRC, encoding="utf-8-sig").read()

head, rest = s.split("<rules>", 1)
body, tail = rest.rsplit("</rules>", 1)
blocks = re.findall(r"    <Rule>.*?</Rule>\n", body, re.S)
raxx = []
for b in blocks:
    o = int(re.search(r"<Order>(\d+)</Order>", b).group(1))
    raxx.append([o, b])

# ---------- helpers ----------
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def c_affix(ids, cmp="ANY", cmpv=0, minsame=1, comb="ANY", combv=1, adv=False):
    ints = "".join(f"\n            <int>{i}</int>" for i in ids)
    return f"""        <Condition i:type="AffixCondition">
          <affixes>{ints}
          </affixes>
          <comparsion>{cmp}</comparsion>
          <comparsionValue>{cmpv}</comparsionValue>
          <minOnTheSameItem>{minsame}</minOnTheSameItem>
          <combinedComparsion>{comb}</combinedComparsion>
          <combinedComparsionValue>{combv}</combinedComparsionValue>
          <advanced>{str(adv).lower()}</advanced>
        </Condition>
"""

def c_sub(types, subs=()):
    t = "".join(f"\n            <EquipmentType>{x}</EquipmentType>" for x in types)
    st = ("<subTypes>" + "".join(f"\n            <int>{i}</int>" for i in subs) + "\n          </subTypes>") if subs else "<subTypes />"
    return f"""        <Condition i:type="SubTypeCondition">
          <type>{t}
          </type>
          {st}
        </Condition>
"""

def c_uniq(ids):
    u = "".join(f"\n          <Uniques>\n            <UniqueId>{i}</UniqueId>\n            <Rolls />\n          </Uniques>" for i in ids)
    return f"""        <Condition i:type="UniqueModifiersCondition">{u}
        </Condition>
"""

def c_rarity(r):
    return f"""        <Condition i:type="RarityCondition">
          <rarity>{r}</rarity>
        </Condition>
"""

def rule(name, conds, typ="SHOW", color=0, recolor=True, emph=False, sound=0,
         beam=False, beamsize="NONE", beamcolor=0, enabled=True):
    return f"""    <Rule>
      <type>{typ}</type>
      <conditions>
{''.join(conds)}      </conditions>
      <recolor>{str(recolor).lower()}</recolor>
      <color>{color}</color>
      <isEnabled>{str(enabled).lower()}</isEnabled>
      <levelDependent_deprecated>false</levelDependent_deprecated>
      <minLvl_deprecated>0</minLvl_deprecated>
      <maxLvl_deprecated>0</maxLvl_deprecated>
      <emphasized>{str(emph).lower()}</emphasized>
      <nameOverride>{esc(name)}</nameOverride>
      <SoundId>{sound}</SoundId>
      <MapIconId>0</MapIconId>
      <BeamOverride>{str(beam).lower()}</BeamOverride>
      <BeamSizeOverride>{beamsize}</BeamSizeOverride>
      <BeamColorOverride>{beamcolor}</BeamColorOverride>
      <Order>__ORDER__</Order>
    </Rule>
"""

# ---------- build data (IDs from lastepochtools, Season 5 / 1.5) ----------
SUNWREATH = [150]
CHEAP_UNIQ = [6, 153, 333, 416, 443, 216, 177, 465, 466, 464, 211]   # Boneclamor, Wings of Argentus, Falcon Fists, Brewmaster's Buckle, Army of Skin, Twisted Heart, Siphon of Anguish, Jormun set x3, Throne of Ambition
STRONG_UNIQ = [358, 442, 35, 415, 477, 175, 413, 473, 112, 92, 104, 13]  # Null Portent, Velocyn's Jaw, Eye of Reen, Immortal Vise, Unsated Rage, Omnis, Shattered Worlds, Eternal Font, Strands of Souls, Jungle Queen, Suloron's Step, Titan Heart

RES = [13, 17, 24, 45, 7, 10, 19, 80]             # resistances
HP = [25, 52, 36]                                  # health variants
DEF = [92, 425, 97, 505, 1010, 1019, 996, 75]      # endurance, crit avoid, vitality, hybrid defensive
OFF = [503, 502, 50, 5, 134, 6, 62, 77, 186, 89, 2, 32, 86, 101]  # dex, int, all attr, crit, crit multi, melee fire, melee dmg, atk spd, fire pen, shred, area
UTIL = [28, 27, 34]                                # movespeed, CDR, mana
SKILL_LVLS = [584, 598, 628, 645, 547]             # Flame Reave, Enchant Weapon, Flame Ward, Surge, Mana Strike

ALL_SUBS = {
    "RELIC": [3,4,5,20,21,22,23,24,25,26,27,28,64,66],
    "RING": [0,1,2,3,4,6,7,8,9,10,11,12,14,15],
    "AMULET": [0,1,2,3,4,5,6,7,8,9,10,11,16,17],
    "GLOVES": [0,1,2,3,4,5,6,7,10,11,12,13,14,15],
    "BOOTS": [0,1,2,3,4,5,6,8,9,10,11,12,13,14,15],
    "BELT": [0,1,2,4,5,6,7,8,9,10,11,12,13,14,15],
    "BODY_ARMOR": [16,17,18,19,20,21,22,23,41,56,57,58],
    "HELMET": [16,17,18,19,20,21,22,23,40,57,58],
}
# key (non-resistance) affixes that matter per slot, from the video
KEY = {
    "HELMET":     HP + [97, 92, 505, 1019, 598, 503, 502, 34],
    "BODY_ARMOR": HP + [584, 12, 505, 1010, 1019, 97, 34],
    "GLOVES":     HP + [86, 101, 2, 62, 503, 97, 92],
    "BOOTS":      HP + [28, 27, 503, 97, 505],
    "BELT":       HP + [27, 92, 425, 996, 75, 34, 97],
    "RING":       HP + [503, 502, 50, 5, 6, 34, 92, 97],
    "AMULET":     HP + [101, 86, 5, 6, 62, 34, 503, 502],
    "RELIC":      HP + [6, 50, 503, 502, 34, 92],
}
WEAPON_TYPES = ["ONE_HANDED_SWORD", "ONE_HANDED_AXE", "ONE_HANDED_DAGGER"]
WEAPON_KEY = [77, 186, 6, 86, 32, 89, 2, 62, 5, 101] + SKILL_LVLS

IDOLS = {  # union of cheap + strong planner idol affixes
    "IDOL_2x2": ([1,5,6,8,12], [238, 256, 912, 897, 112]),
    "IDOL_4x1": ([1,6], [689, 256, 912, 897]),
    "IDOL_1x3": ([1,6,11], [253, 238, 175, 897]),
    "IDOL_1x2": ([0,1], [880, 885, 891]),
    "IDOL_1x1_LAGON": ([0,1], [848, 850, 851, 109, 112]),
}
ALL_IDOL_TYPES = ["IDOL_1x1_ETERRA","IDOL_1x1_LAGON","IDOL_2x1","IDOL_1x2","IDOL_3x1","IDOL_1x3","IDOL_4x1","IDOL_1x4","IDOL_2x2"]
ALTAR_AFFIX = [1089, 1094, 1095, 1097, 1100, 1101]
DEF_IDOL_AFFIX = [837, 835, 828, 108, 843, 851, 842, 854, 110, 105, 862, 124, 870, 886, 107]
UNUSED_TYPES = ["ONE_HANDED_MACES","ONE_HANDED_SCEPTRE","WAND","TWO_HANDED_AXE","TWO_HANDED_MACE",
                "TWO_HANDED_SPEAR","TWO_HANDED_STAFF","TWO_HANDED_SWORD","QUIVER","SHIELD","CATALYST","BOW"]

# ---------- new rules, highest priority first ----------
TOP = [
    rule("FR: SUNWREATH (must have)", [c_uniq(SUNWREATH)], color=7, emph=True, sound=12,
         beam=True, beamsize="LARGEST", beamcolor=20),
    rule("FR: Build uniques (cheap version)", [c_uniq(CHEAP_UNIQ)], color=3, emph=True, sound=8,
         beam=True, beamsize="LARGE", beamcolor=4),
    rule("FR: Endgame upgrades (strong version)", [c_uniq(STRONG_UNIQ)], color=9, emph=True, sound=9,
         beam=True, beamsize="LARGE", beamcolor=8),
]

AFTER_CLASS_HIDE = [
    rule("FR: Hide weapon/offhand types the build never uses", [c_sub(UNUSED_TYPES)], typ="HIDE", recolor=False),
    rule("FR: +Levels to build skills (Flame Reave, Enchant Weapon...)", [c_affix(SKILL_LVLS)],
         color=16, emph=True, sound=4, beam=True, beamsize="MEDIUM", beamcolor=19),
    rule("FR: Idols - 2 build affixes", [], color=15, emph=True, sound=5, beam=True, beamsize="MEDIUM", beamcolor=19),  # placeholder replaced below
]
AFTER_CLASS_HIDE.pop()  # idol rules are generated per size below

idol2 = [rule(f"FR: Idol {t} - 2 build affixes", [c_sub([t], subs), c_affix(aff, minsame=2)],
              color=15, emph=True, sound=5, beam=True, beamsize="MEDIUM", beamcolor=19)
         for t, (subs, aff) in IDOLS.items()]
idol1 = [rule(f"FR: Idol {t} - 1 build affix", [c_sub([t], subs), c_affix(aff, minsame=1)], color=15)
         for t, (subs, aff) in IDOLS.items()]
altar = [rule("FR: Idol altars with build affixes", [c_sub(["IDOL_ALTAR"], list(range(13))), c_affix(ALTAR_AFFIX)], color=17, emph=True)]
defidol = [rule("FR: Idols with 2 defensive affixes", [c_sub(ALL_IDOL_TYPES[:4]), c_affix(DEF_IDOL_AFFIX, minsame=2)], color=15)]

key_rares, ok_rares = [], []
for slot, subs in ALL_SUBS.items():
    key_rares.append(rule(f"FR: {slot} - 2+ KEY build affixes",
        [c_sub([slot], subs), c_affix(KEY[slot], minsame=2), c_rarity("RARE EXALTED")],
        color=8, emph=True, sound=4))
    ok_rares.append(rule(f"FR: {slot} - 2+ build affixes (incl. resists, total tier 10+)",
        [c_sub([slot], subs), c_affix(sorted(set(KEY[slot] + RES + UTIL)), minsame=2,
                                      comb="MORE_OR_EQUAL", combv=10, adv=True), c_rarity("RARE EXALTED")],
        color=3, emph=False))
weap = [
    rule("FR: Weapons - 2+ KEY affixes (melee fire / crit multi / shred / +levels)",
         [c_sub(WEAPON_TYPES), c_affix(WEAPON_KEY, minsame=2), c_rarity("RARE EXALTED")],
         color=8, emph=True, sound=4),
]
# Exalted items with a T6+ affix that the planner's legendaries use (for Temporal Sanctum crafting)
LEGENDARY_SLAMS = {
    "HELMET": [25, 52],          # Boneclamor: increased Health
    "BODY_ARMOR": [12],          # Wings of Argentus: increased Fire Damage
    "RING": [503, 502],          # Sunwreath / Siphon: Dexterity (Int later)
    "BELT": [27],                # Brewmaster: CDR
    "GLOVES": [101, 86],         # Falcon Fists / Immortal Vise: Area, Armor Shred
    "BOOTS": [28],               # Army of Skin: Movement Speed
    "AMULET": [101, 6],
    "RELIC": [6, 50],            # Shattered Worlds: crit multi / all attributes
}
exalt = [rule(f"FR: {slot} - Exalted T6+ for legendary craft",
              [c_sub([slot], ALL_SUBS[slot]), c_affix(aff, cmp="MORE_OR_EQUAL", cmpv=6, adv=True), c_rarity("EXALTED")],
              color=6, emph=True, sound=9, beam=True, beamsize="MEDIUM", beamcolor=19)
         for slot, aff in LEGENDARY_SLAMS.items()]
exalt.append(rule("FR: Weapons - Exalted T6+ melee fire / crit multi / shred",
                  [c_sub(WEAPON_TYPES), c_affix([77, 186, 6, 86], cmp="MORE_OR_EQUAL", cmpv=6, adv=True), c_rarity("EXALTED")],
                  color=6, emph=True, sound=9, beam=True, beamsize="MEDIUM", beamcolor=19))

all_idols = [rule("FR: All other idols (plain)", [c_sub(ALL_IDOL_TYPES)], recolor=False)]

MID = AFTER_CLASS_HIDE + idol2 + altar + exalt + key_rares + weap + idol1 + defidol + ok_rares + all_idols

# ---------- enable Raxx class-hide rule (Order 28) for Mage only ----------
for r in raxx:
    if "All items from classes you'll never play" in r[1]:
        r[1] = r[1].replace("<req>None</req>", "<req>Primalist Sentinel Acolyte Rogue</req>")
        r[1] = r[1].replace("<isEnabled>false</isEnabled>", "<isEnabled>true</isEnabled>", 1)
        r[1] = r[1].replace("(SELECT CLASSES).", "- set to Mage only")
        CLASS_ORDER = r[0]

# ---------- assemble priority list (index 0 = highest priority) ----------
# disable Raxx template rules left empty ("ADD ..."): with no subtypes/affixes they match every item
for r in raxx:
    if any(k in r[1] for k in ["Item Bases (ADD BASE TYPES TO TARGET)",
                                "Items to Ascend (CHOOSE THE ITEM TYPE)",
                                "Highly Needed Affixes (ADD AFFIXES"]):
        r[1] = r[1].replace("<isEnabled>true</isEnabled>", "<isEnabled>false</isEnabled>", 1)
    empty_affix = re.search(r'i:type="AffixCondition">\s*<affixes />', r[1])
    empty_sub = re.search(r'i:type="SubTypeCondition">\s*<type />', r[1]) or re.search(r'i:type="SubTypeCondition">\s*<type>\s*</type>', r[1])
    if (empty_affix or empty_sub) and "All Tier 8 Items" not in r[1]:
        r[1] = r[1].replace("<isEnabled>true</isEnabled>", "<isEnabled>false</isEnabled>", 1)

# drop Raxx's disabled blue "instruction" rules (text only) to stay well under the rule limit
raxx = [r for r in raxx if not ("<isEnabled>false</isEnabled>" in r[1] and "<color>12</color>" in r[1])]
raxx.sort(key=lambda r: r[0])
prio = [b for b in TOP]
for o, b in raxx:
    prio.append(b)
    if o == CLASS_ORDER:
        prio.extend(MID)

n = len(prio)
out_blocks = []
for i, b in enumerate(prio):
    out_blocks.append(re.sub(r"<Order>(?:\d+|__ORDER__)</Order>", f"<Order>{i}</Order>", b))
out_blocks.reverse()  # file lists lowest priority first, like Raxx

head = head.replace("<name>Raxx's S5 Universal Filter</name>", "<name>FR Spellblade (Raxx base)</name>")
head = re.sub(r"<description>.*?</description>",
              "<description>Raxx S5 + Bigdaddy Flame Reave Spellblade (cheap+endgame)</description>", head, flags=re.S)
res = head + "<rules>\n" + "".join(out_blocks) + "  </rules>" + tail
open(OUT, "w", encoding="utf-8").write(res)
print("rules:", n, "new:", len(TOP) + len(MID))
