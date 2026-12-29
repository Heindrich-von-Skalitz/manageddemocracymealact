#!/usr/bin/env python3
"""Audit the Managed Democracy Meal Act source tree.

Standard library only. Run from anywhere:
    python Tools/validate.py manifest   # rewrite SOURCE_MANIFEST.sha256
    python Tools/validate.py verify     # verify content, translations, evidence, manifest
"""

from __future__ import annotations

import hashlib
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "SOURCE_MANIFEST.sha256"
LANGUAGES = ["English", "ChineseSimplified", "ChineseTraditional", "French", "German", "Russian"]

TARGET_MEALS = ["MealFine", "MealFine_Veg", "MealFine_Meat", "MealLavish", "MealLavish_Veg", "MealLavish_Meat"]
TARGET_RECIPES = [
    "CookMealFine", "CookMealFine_Veg", "CookMealFine_Meat",
    "CookMealLavish", "CookMealLavish_Veg", "CookMealLavish_Meat",
    "CookMealFineBulk", "CookMealFineBulk_Veg", "CookMealFineBulk_Meat",
    "CookMealLavishBulk", "CookMealLavishBulk_Veg", "CookMealLavishBulk_Meat",
]

RECIPE_DESCRIPTIONS = TARGET_RECIPES
CUSTOM_SUMMARY_RECIPES = ["CookMealFine", "CookMealFineBulk", "CookMealLavish", "CookMealLavishBulk"]
RECIPE_KEYS = {k + ".description" for k in RECIPE_DESCRIPTIONS} | {k + ".ingredients.0.filter.customSummary" for k in CUSTOM_SUMMARY_RECIPES}
THING_KEYS = {"MealFine.description"}

EXPECTED_RAW_SUMMARY = {
    "English": "raw food",
    "ChineseSimplified": "生食",
    "ChineseTraditional": "生食",
    "French": "aliments crus",
    "German": "rohe Nahrung",
    "Russian": "продукты",
}

OLD_WASTE_PHRASES = {
    "English": ["Some of the ingredients are wasted", "Much of the ingredients are wasted", "are wasted in order"],
    "ChineseSimplified": ["有部分食材会被浪费掉", "有许多食材会被浪费掉", "食材会被浪费掉"],
    "ChineseTraditional": ["會被浪費掉", "會被浪費", "有許多食材會被浪費"],
    "French": ["sont gaspillés", "sont gaspillées", "gaspillés afin"],
    "German": ["wird verschwendet", "werden verschwendet", "verschwendet, um"],
    "Russian": ["уйдёт впустую", "уйдут впустую", "дополнительному расходу"],
}

FORBIDDEN_DIR_NAMES = {"Assemblies", "bin", "obj", "__pycache__", "MealLiveTest"}
FORBIDDEN_SUFFIXES = {".dll", ".pdb", ".exe", ".zip", ".7z", ".rar", ".nupkg", ".cs", ".csproj", ".sln", ".pyc"}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def source_files() -> list[Path]:
    files: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if rel.parts[0] == ".git" or "__pycache__" in rel.parts:
            continue
        files.append(p)
    return sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())


def parse_xml(path: Path, errors: list[str]) -> ET.Element | None:
    try:
        return ET.parse(path).getroot()
    except Exception as exc:  # noqa: BLE001 - report any parser failure as audit failure
        fail(errors, f"XML parse failure {path.relative_to(ROOT)}: {exc}")
        return None


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as f:
        header = f.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError("not a PNG")
    return struct.unpack(">II", header[16:24])


def check_manifest(errors: list[str]) -> None:
    if not MANIFEST.exists():
        fail(errors, "SOURCE_MANIFEST.sha256 is missing (run: python Tools/validate.py manifest)")
        return
    entries: dict[str, str] = {}
    for no, line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not m:
            fail(errors, f"malformed manifest line {no}: {line!r}")
            continue
        entries[m.group(2)] = m.group(1)
    expected = {p.relative_to(ROOT).as_posix(): p for p in source_files() if p != MANIFEST}
    before = len(errors)
    missing = sorted(set(expected) - set(entries))
    extra = sorted(set(entries) - set(expected))
    if missing:
        fail(errors, f"manifest misses: {missing}")
    if extra:
        fail(errors, f"manifest lists non-existent/excluded files: {extra}")
    mismatches = []
    for rel in sorted(set(expected) & set(entries)):
        if sha256(expected[rel]) != entries[rel]:
            mismatches.append(rel)
    if mismatches:
        fail(errors, f"manifest hash mismatch: {mismatches}")
    if len(errors) == before:
        print(f"SOURCE_MANIFEST: {len(entries)} / {len(expected)} files match")


def check_tree(errors: list[str]) -> None:
    files = source_files()
    for p in files:
        rel = p.relative_to(ROOT)
        if any(part in FORBIDDEN_DIR_NAMES for part in rel.parts):
            fail(errors, f"forbidden directory artifact in source: {rel}")
        if p.suffix.lower() in FORBIDDEN_SUFFIXES:
            fail(errors, f"forbidden compiled/test/release artifact in source: {rel}")
        if p.suffix.lower() == ".xml":
            parse_xml(p, errors)
    required = [
        "About/About.xml", "About/ModIcon.png", "About/Preview.png",
        "README.md", "CHANGELOG.md", "LICENSE",
        "Patches/MealAct_MealStats.xml", "Patches/MealAct_RecipeValues.xml", "Patches/MealAct_Descriptions.xml",
        "Tools/generate_art.py", "Tools/package.py", "Tools/validate.py",
    ]
    for rel in required:
        if not (ROOT / rel).is_file():
            fail(errors, f"missing required source file: {rel}")
    for path, size in [(ROOT / "About/ModIcon.png", (512, 512)), (ROOT / "About/Preview.png", (1024, 1024))]:
        try:
            got = png_size(path)
            if got != size:
                fail(errors, f"{path.name} size {got} != {size}")
        except Exception as exc:  # noqa: BLE001
            fail(errors, f"{path.name} is not a valid PNG: {exc}")


def check_about(errors: list[str]) -> None:
    root = parse_xml(ROOT / "About/About.xml", errors)
    if root is None:
        return
    if root.tag != "ModMetaData":
        fail(errors, "About.xml root must be ModMetaData")
    fields = {c.tag: (c.text or "").strip() for c in root}
    if fields.get("packageId") != "eruth.manageddemocracymealact":
        fail(errors, f"unexpected packageId: {fields.get('packageId')!r}")
    if fields.get("modVersion") != "1.0.0":
        fail(errors, "modVersion must be 1.0.0")
    versions = [x.text for x in root.findall("supportedVersions/li")]
    if versions != ["1.7"]:
        fail(errors, f"supportedVersions must be exactly [1.7], got {versions}")
    for forbidden_tag in ["modDependencies", "loadAfter", "loadBefore", "incompatibleWith", "forceLoadAfter"]:
        if root.find(forbidden_tag) is not None:
            fail(errors, f"About.xml unexpectedly declares <{forbidden_tag}> (pure XML, no dependency/order claim)")
    desc = fields.get("description", "")
    parts = re.split(r"\n={20,}\n", desc)
    if len(parts) != 2:
        fail(errors, "About description must be exactly two blocks separated by a line of '='")
        return
    zh, en = parts
    if not all(term in zh for term in ["管理式民主", "超级地球", "自由", "绝地潜兵"]):
        fail(errors, "Chinese About block misses democracy/freedom lexicon")
    if not all(term in en.lower() for term in ["managed democracy", "super earth", "liberty", "democracy", "helldivers"]):
        fail(errors, "English About block misses democracy/freedom lexicon")
    if re.search(r"[\u3400-\u9fff]", en):
        fail(errors, "English About block contains CJK characters")
    if not zh.lstrip().startswith("【管理式民主配餐法") or not en.lstrip().startswith("[Managed Democracy Meal Act"):
        fail(errors, "About block headings/order are wrong")
    if "非官方" not in zh or "Unofficial fan parody" not in en:
        fail(errors, "About must identify itself as unofficial fan parody")


def read_language_data(path: Path, errors: list[str]) -> dict[str, str]:
    root = parse_xml(path, errors)
    if root is None:
        return {}
    if root.tag != "LanguageData":
        fail(errors, f"{path.relative_to(ROOT)} root is not LanguageData")
    data: dict[str, str] = {}
    for child in root:
        if child.tag in data:
            fail(errors, f"duplicate language key {child.tag} in {path.relative_to(ROOT)}")
        data[child.tag] = (child.text or "").strip()
    return data


def check_localization(errors: list[str]) -> None:
    recipe_sets: dict[str, set[str]] = {}
    thing_sets: dict[str, set[str]] = {}
    for lang in LANGUAGES:
        recipe_path = ROOT / f"Languages/{lang}/DefInjected/RecipeDef/Recipes_Meals.xml"
        thing_path = ROOT / f"Languages/{lang}/DefInjected/ThingDef/Items_Food.xml"
        if not recipe_path.exists() or not thing_path.exists():
            fail(errors, f"missing language files for {lang}")
            continue
        recipes = read_language_data(recipe_path, errors)
        things = read_language_data(thing_path, errors)
        recipe_sets[lang] = set(recipes)
        thing_sets[lang] = set(things)
        if set(recipes) != RECIPE_KEYS:
            fail(errors, f"{lang} recipe key set differs: missing={sorted(RECIPE_KEYS - set(recipes))} extra={sorted(set(recipes) - RECIPE_KEYS)}")
        if set(things) != THING_KEYS:
            fail(errors, f"{lang} ThingDef key set differs: {sorted(things)}")
        summary = recipes.get("CookMealFine.ingredients.0.filter.customSummary")
        if summary != EXPECTED_RAW_SUMMARY[lang]:
            fail(errors, f"{lang} raw-food summary {summary!r} != {EXPECTED_RAW_SUMMARY[lang]!r}")
        for k in CUSTOM_SUMMARY_RECIPES:
            if recipes.get(k + ".ingredients.0.filter.customSummary") != summary:
                fail(errors, f"{lang} {k} summary override differs from CookMealFine")
        for key, text in recipes.items():
            if not text:
                fail(errors, f"{lang} empty text for {key}")
            if key.endswith(".description"):
                for phrase in OLD_WASTE_PHRASES[lang]:
                    if phrase.casefold() in text.casefold():
                        fail(errors, f"{lang} {key} still claims old waste: {phrase!r}")
                if lang in {"English", "ChineseSimplified", "ChineseTraditional"}:
                    # Bulk descriptions legitimately quote 2.0 and 3.6 only.
                    if "Bulk" not in key and "0.5" not in text:
                        fail(errors, f"{lang} {key} does not state 0.5")
                else:
                    if "Bulk" not in key and "0,5" not in text:
                        fail(errors, f"{lang} {key} does not state 0,5")
                if "Bulk" not in key and lang not in {"English", "ChineseSimplified", "ChineseTraditional"} and "0,9" not in text:
                    fail(errors, f"{lang} {key} does not state 0,9")
                if lang in {"English", "ChineseSimplified", "ChineseTraditional"} and "Bulk" not in key and "0.9" not in text:
                    fail(errors, f"{lang} {key} does not state 0.9")
        if "Bulk" in " ".join(recipes) and not all(("2.0" in v or "2,0" in v) and ("3.6" in v or "3,6" in v) for k, v in recipes.items() if k.endswith(".description") and "Bulk" in k):
            fail(errors, f"{lang} bulk descriptions do not state 2.0 -> 3.6")
    if len(set(map(frozenset, recipe_sets.values()))) != 1:
        fail(errors, "six recipe key sets are not identical")
    if len(set(map(frozenset, thing_sets.values()))) != 1:
        fail(errors, "six ThingDef key sets are not identical")
    print(f"localization: {len(LANGUAGES)} languages x ({len(RECIPE_KEYS)} recipe + {len(THING_KEYS)} thing) keys, key sets equal")


def check_patches(errors: list[str]) -> None:
    allowed_targets = set(TARGET_MEALS) | set(TARGET_RECIPES) | {"MealFine"}
    allowed_classes = {"PatchOperationAdd", "PatchOperationReplace", "PatchOperationRemove"}
    total = 0
    for name in ["MealAct_MealStats.xml", "MealAct_RecipeValues.xml", "MealAct_Descriptions.xml"]:
        path = ROOT / "Patches" / name
        root = parse_xml(path, errors)
        if root is None:
            continue
        if root.tag != "Patch":
            fail(errors, f"{name}: root must be Patch")
        for op in list(root):
            if op.tag != "Operation":
                continue
            total += 1
            cls = op.attrib.get("Class", "")
            if cls not in allowed_classes:
                fail(errors, f"{name}: unexpected patch operation class {cls!r}")
            xpath = (op.findtext("xpath") or "").strip()
            if not xpath or "//" in xpath:
                fail(errors, f"{name}: broad/empty xpath {xpath!r}")
            targets = re.findall(r'defName="([^"]+)"', xpath)
            if len(targets) != 1:
                fail(errors, f"{name}: xpath must target exactly one explicit defName: {xpath!r}")
            elif targets[0] not in allowed_targets:
                fail(errors, f"{name}: xpath targets non-whitelisted def {targets[0]}")
            if "CookMealSimple" in xpath or "MealSimple" in xpath:
                fail(errors, f"{name}: simple meal control must remain untouched: {xpath}")
            if cls != "PatchOperationRemove" and op.find("value") is None:
                fail(errors, f"{name}: operation missing value: {xpath}")
            if cls == "PatchOperationRemove" and not (targets and targets[0] in CUSTOM_SUMMARY_RECIPES and xpath.endswith('/ingredients/li[2]')):
                fail(errors, f"{name}: Remove is only permitted for the plain recipes' redundant second ingredient slot: {xpath}")
    if total < 20:
        fail(errors, f"unexpectedly few patch operations: {total}")
    print(f"patches: {total} operations, only explicit target defNames, only Add/Replace/Remove of a plain recipe's second slot")


def check_evidence(errors: list[str]) -> None:
    val = ROOT / "docs" / "validation"
    baseline = val / "baseline_snapshot_zh_1.7.5041.txt"
    zh = val / "live_report_zh_1.7.5041.txt"
    en = val / "live_report_en_1.7.5041.txt"
    for p in [baseline, zh, en, val / "showcase_state_zh.txt"]:
        if not p.is_file():
            fail(errors, f"missing raw evidence: {p.relative_to(ROOT)}")
    if baseline.is_file():
        text = baseline.read_text(encoding="utf-8")
        for expected in [
            "version=1.7.5041 rev1065", "language=ChineseSimplified (简体中文)",
            "MEAL\tMealFine\tnutrition=0.9\twork=450", "MEAL\tMealLavish\tnutrition=1\twork=800",
            "RECIPE\tCookMealFine\tworkTotal=450", "RECIPE\tCookMealFine_Meat\tworkTotal=450\tworkAmountField=-1\tingredientsTotal=0.75",
            "RECIPE\tCookMealLavish\tworkTotal=800\tworkAmountField=-1\tingredientsTotal=1",
            "RECIPE\tCookMealLavishBulk_Meat\tworkTotal=3200\tworkAmountField=3200\tingredientsTotal=5",
        ]:
            if expected not in text:
                fail(errors, f"baseline snapshot missing expected original value: {expected}")
        if "eruth.manageddemocracymealact" in text.split("META\tmods=")[1].splitlines()[0]:
            fail(errors, "baseline snapshot unexpectedly contains subject mod")
    for p, lang, n in [(zh, "ChineseSimplified (简体中文)", 190), (en, "English", 190)]:
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8")
        if f"META\tversion=1.7.5041 rev1065" not in text or f"META\tlanguage={lang}" not in text:
            fail(errors, f"{p.name}: wrong version/language metadata")
        if "eruth.manageddemocracymealact" not in text or "eruth.meallivetest" not in text:
            fail(errors, f"{p.name}: missing subject or test-harness package id")
        passed = len(re.findall(r"^PASS\t", text, flags=re.M))
        failed = len(re.findall(r"^FAIL\t", text, flags=re.M))
        if passed != n or failed != 0 or f"SUMMARY\tpass={n}\tfail=0" not in text:
            fail(errors, f"{p.name}: expected {n}/0, got PASS={passed} FAIL={failed}")
        if len(re.findall(r"^INFO\tCASE_DONE\t", text, flags=re.M)) != 7:
            fail(errors, f"{p.name}: expected 7 completed real cooking cases")
        for expected in [
            "meal MealLavish has expected values", "work amount CookMealLavish\tactual=900",
            "ingredient nutrition target CookMealLavish\t", "CASE_DONE\tCookMealLavish_Meat\tmeal=MealLavish_Meat\trawConsumed=10\tmealGained=1",
        ]:
            if expected not in text:
                fail(errors, f"{p.name}: missing live evidence: {expected}")
        print(f"live report {p.name}: {passed} PASS / {failed} FAIL, 7 CASE_DONE")
    shots = [
        "zh_MealFine.png", "zh_MealFine_Meat.png", "zh_MealFine_Veg.png",
        "zh_MealLavish.png", "zh_MealLavish_Meat.png", "zh_MealLavish_Veg.png",
    ]
    for name in shots:
        p = ROOT / "docs" / "screenshots" / name
        if not p.is_file():
            fail(errors, f"missing screenshot {name}")
            continue
        try:
            if png_size(p) != (1666, 1001):
                fail(errors, f"screenshot {name} unexpected dimensions {png_size(p)}")
        except Exception as exc:  # noqa: BLE001
            fail(errors, f"screenshot {name} invalid: {exc}")
    print(f"screenshots: {len(shots)} full-window PNG evidence files")


def write_manifest() -> None:
    files = [p for p in source_files() if p != MANIFEST]
    lines = [f"{sha256(p)}  {p.relative_to(ROOT).as_posix()}" for p in files]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {MANIFEST.name}: {len(files)} files")


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if mode == "manifest":
        write_manifest()
        return 0
    if mode != "verify":
        print(__doc__)
        return 2
    errors: list[str] = []
    check_tree(errors)
    check_about(errors)
    check_localization(errors)
    check_patches(errors)
    check_evidence(errors)
    check_manifest(errors)
    if errors:
        print(f"FAIL: {len(errors)} audit error(s)")
        for e in errors:
            print(" -", e)
        return 1
    print("PASS: source tree, About, six-language key sets, scoped patches, live evidence and manifest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
