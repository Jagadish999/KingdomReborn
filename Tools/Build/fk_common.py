"""Shared helpers for The Fallen King build scripts."""
import unreal

ROOT = "/Game/FallenKing"
FOLDERS = [
    "Characters/King", "Characters/EnemyKing", "Characters/Soldiers", "Characters/Civilians",
    "Materials", "Environment/Greybox", "Animations/Custom", "Animations/Quaternius",
    "Horse", "Weapons", "Props/Banners", "VFX/Fire", "Audio", "Cinematics", "Maps",
]

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def log(msg):
    unreal.log("FK> " + str(msg))


def p(sub):
    return ROOT + "/" + sub


def ensure_folders():
    for f in FOLDERS:
        eal.make_directory(p(f))


def load(path):
    a = eal.load_asset(path) if eal.does_asset_exist(path) else None
    return a


def delete_if_exists(path):
    if eal.does_asset_exist(path):
        eal.delete_asset(path)


def create_asset(name, folder, cls, factory):
    path = folder + "/" + name
    existing = load(path)
    if existing:
        return existing
    return asset_tools.create_asset(name, folder, cls, factory)


def save_dir(folder):
    eal.save_directory(folder, only_if_is_dirty=False, recursive=True)
