"""Enable or undo Studio Blue on the current user's darktable 5.8.0 profile.
No photo, history, workflow, export preset or program file is a deployment target.
"""
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "theme"
EXE_SHA = "5abb341648f8a73129d559de1aee9a5da33f086048893087a695c03824a78b04"
PREFS = ("darktablerc", "darktablerc-common", "shortcutsrc")
THEME = "themes/Studio-Blue.css"
ICON_DIR = "themes/StudioBlue"
GLYPHS = ("brand", "basic", "wb", "tone", "curve", "mix", "master", "grade", "lut",
          "crop", "retouch", "denoise", "lens", "snap", "compare", "side")
ICONS = tuple(ICON_DIR + "/" + key + ".svg" for key in GLYPHS)
MANAGED = ("luarc", THEME, *ICONS)
VISIBLE = "plugins/darkroom/0/studio_blue_visible"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def plain(path):
    require(path.is_absolute() and path == path.resolve() and not path.is_junction()
            and not path.is_symlink(), "路径包含链接，已停止操作。" + str(path))
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def idle(conf):
    tasklist = Path(os.environ["SystemRoot"]) / "System32/tasklist.exe"
    listing = subprocess.check_output([str(tasklist), "/FO", "CSV", "/NH"], timeout=12)
    names = [row[0].lower() for row in csv.reader(listing.decode("latin1").splitlines()) if row]
    require(not any(n.startswith("darktable") and n.endswith(".exe") for n in names),
            "请先正常退出 darktable 及其命令行工具。")
    require(not any(conf.glob("*.db.lock")), "检测到数据库锁，请先由 darktable 正常关闭数据库。")


def write(path, data):
    plain(path)
    if data is None:
        path.unlink(missing_ok=True)
        return
    plain(path.parent).mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, dir=path.parent, prefix=".studio-") as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def read(path):
    return plain(path).read_bytes() if path.exists() else None


def settings(raw):
    result = {}
    for line in raw.decode("utf8").splitlines():
        k, sep, v = line.partition("=")
        if sep:
            require(k not in result, "偏好中有重复项，请检查 " + k)
            result[k] = v
    return result


def change(raw, values):
    lines = raw.decode("utf8").splitlines()
    new = dict(values)
    out = []
    for line in lines:
        key = line.partition("=")[0]
        if key in new:
            val = new.pop(key)
            if val is not None:
                out.append(key + "=" + val)
        else:
            out.append(line)
    out.extend(k + "=" + v for k, v in new.items() if v is not None)
    return ("\n".join(out) + "\n").encode("utf8")


def current_files(conf):
    return {plain(conf / key): read(conf / key) for key in (*PREFS, *MANAGED)}


def stock_css():
    custom = os.environ.get("DARKTABLE_HOME")
    root = Path(custom) if custom else Path(os.environ["ProgramFiles"]) / "darktable"
    require(root.is_absolute(), "DARKTABLE_HOME 须为含 bin 子目录的 darktable 安装目录绝对路径。")
    exe = root / "bin/darktable.exe"
    sheet = root / "share/darktable/themes/darktable.css"
    require(exe.is_file() and sheet.is_file(),
            "未找到 darktable。若安装在其他位置，请将 DARKTABLE_HOME 指向安装目录。")
    require(digest(exe.read_bytes()) == EXE_SHA,
            "仅支持已验证的 darktable 5.8.0 Windows x64 构建。未修改配置。")
    return sheet.resolve(strict=True)


def theme_files(conf, sheet):
    files = {conf / "luarc": plain(ASSETS / "studio.lua").read_bytes(),
             conf / THEME: plain(ASSETS / "Studio-Blue.css").read_bytes()}
    token = b'@import url("darktable.css");'
    template = files[conf / THEME]
    require(template.count(token) == 1, "未找到唯一的原生主题导入声明。")
    link = ('@import url("' + sheet.as_uri() + '");').encode("ascii")
    files[conf / THEME] = template.replace(token, link)
    for n in ICONS:
        files[conf / n] = plain(ASSETS / "StudioBlue" / Path(n).name).read_bytes()
    require(all(files.values()), "主题文件不完整。")
    return files


def new_prefs(conf, files, spec):
    updates = {}
    for name, key in zip(PREFS[:2], ("rc", "common")):
        path = conf / name
        settings(files[path])
        updates[path] = change(files[path], spec[key])
    keys = conf / PREFS[2]
    old = files[keys].decode("utf8").splitlines()
    used = {s.partition("=")[0].lower() for s in old}
    for shortcut in spec["shortcuts"]:
        key = shortcut.partition("=")[0].lower()
        require(key not in used, "按键已使用，保留原设定。" + key)
        used.add(key)
    updates[keys] = ("\n".join(old + spec["shortcuts"]) + "\n").encode("utf8")
    return updates


def old_prefs(conf, files, original, spec):
    updates = {}
    for name, key in zip(PREFS[:2], ("rc", "common")):
        path = conf / name
        earlier = settings(original[name])
        settings(files[path])
        touched = set(spec[key])
        if key == "rc":
            touched.add(VISIBLE)
        reset = {k: earlier.get(k) for k in touched}
        restored = change(files[path], reset)
        updates[path] = original[name] if settings(restored) == earlier else restored
    path = conf / PREFS[2]
    now = files[path].decode("utf8").splitlines()
    for line in spec["shortcuts"]:
        if line in now:
            now.remove(line)
    before = original[PREFS[2]]
    def bindings(lines):
        # The native writer sometimes coalesces its duplicate None fallback rows.
        return (Counter(s for s in lines if not s.startswith("None;")),
                {s for s in lines if s.startswith("None;")})
    updates[path] = before if bindings(now) == bindings(before.decode("utf8").splitlines()) else (
        "\n".join(now) + "\n").encode("utf8")
    return updates


def row_params(db, name):
    return db.execute("SELECT op_params FROM presets WHERE operation='modulegroups' AND name=?",
                      (name,)).fetchall()


def insert(db, spec):
    db.execute("""INSERT INTO presets (
        name,description,operation,op_version,op_params,enabled,blendop_version,model,maker,lens,
        iso_min,iso_max,exposure_min,exposure_max,aperture_min,aperture_max,focal_length_min,
        focal_length_max,writeprotect,autoapply,filter,def,format
        ) VALUES (?,?,'modulegroups',1,?,1,0,'%','%','%',0,3.4028234663852886e+38,0,10000000,
        0,100000000,0,1000,0,0,0,0,0)""",
        (spec["preset"], "暗房 · 基本调整、曲线、混色与分级", spec["layout"].encode("utf8")))


def transaction(db, old, new, update):
    db.execute("BEGIN IMMEDIATE")
    changed = []
    created = []
    try:
        update()
        require(db.execute("PRAGMA quick_check").fetchall() == [("ok",)], "预设库检查失败。")
        for path, data in new.items():
            if old[path] == data:
                continue
            require(read(path) == old[path], "配置刚刚被修改，已停止。")
            if data is not None and not path.parent.exists():
                created.append(plain(path.parent))
            write(path, data)
            changed.append(path)
            require(read(path) == data, "写入后校验失败。" + path.name)
        db.commit()
    except BaseException:
        db.rollback()
        for path in reversed(changed):
            write(path, old[path])
        for folder in reversed(created):
            if folder.is_dir() and not any(plain(folder).iterdir()):
                folder.rmdir()
        raise


def connect(conf):
    path = plain(conf / "data.db")
    require(path.is_file(), "尚未找到 darktable 预设库。")
    return sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=2)


def check_db(db):
    require(db.execute("SELECT value FROM db_info WHERE key='version'").fetchone() == ("13",),
            "预设库版本发生变化。请勿跨版本写入。")
    require(db.execute("PRAGMA quick_check").fetchall() == [("ok",)], "原预设库检查失败。")


def dump(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf8")

def check_paths(conf, vault):
    require(plain(conf).is_dir(), "尚未找到 darktable 配置目录。")
    require(conf != plain(vault) and not vault.is_relative_to(conf), "备份位置需要独立于配置目录。")
    plain(conf / "themes")
    plain(conf / ICON_DIR)
    idle(conf)
    return plain(vault / "active.json")


def install(conf, vault):
    marker = check_paths(conf, vault)
    if marker.exists():
        return "Studio Blue 已启用。未重复写入。"
    sheet = stock_css()
    old = current_files(conf)
    require(all(old[conf / n] for n in PREFS), "需要原有的 darktable 设置和快捷键文件。")
    require(all(old[conf / n] is None for n in MANAGED),
            "已有启动脚本、同名主题或图标，为保留你的文件已中止。")
    spec = json.loads((ASSETS / "layout.json").read_bytes())
    new = new_prefs(conf, old, spec)
    new.update(theme_files(conf, sheet))
    require(spec["preset"] == "Studio Blue" and spec["common"]["ui_last/theme"] == "Studio-Blue",
            "主题与布局包不一致。")
    with closing(connect(conf)) as db:
        check_db(db)
        require(not row_params(db, spec["preset"]), "已有同名布局，保留原布局。")
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        dest = plain(vault / stamp)
        dest.mkdir(parents=True, exist_ok=False)
        with closing(sqlite3.connect(dest / "data.db")) as safe:
            db.backup(safe)
            check_db(safe)
        for name in PREFS:
            write(dest / name, old[conf / name])
            require(read(dest / name) == old[conf / name], "无法核对备份。" + name)
        info = dict(stamp=stamp, spec=spec,
                    original={n: digest(old[conf / n]) for n in PREFS},
                    additions={n: digest(new[conf / n]) for n in MANAGED},
                    icons_existed=(conf / ICON_DIR).exists(),
                    themes_existed=(conf / "themes").exists())
        write(dest / "install.json", dump(info))
        old[marker] = None
        new[marker] = dump({"stamp": stamp, "checksum": digest(dump(info))})
        idle(conf)
        transaction(db, old, new, lambda: insert(db, spec))
    return "已启用 Studio Blue。正常打开 darktable，进入暗房即可。备份 " + stamp


def restore(conf, vault):
    marker = check_paths(conf, vault)
    if not marker.exists():
        return "未找到已启用的 Studio Blue。未修改任何设置。"
    state = read(marker)
    state_obj = json.loads(state)
    stamp = state_obj["stamp"]
    require(re.fullmatch(r"\d{8}-\d{6}-\d{6}", stamp), "备份编号不正确。")
    dest = plain(vault / stamp)
    saved = read(dest / "install.json")
    require(digest(saved) == state_obj["checksum"], "恢复清单校验失败。")
    info = json.loads(saved)
    original = {n: read(dest / n) for n in PREFS}
    for n, data in original.items():
        require(digest(data) == info["original"][n], "备份校验失败。" + n)
    old = current_files(conf)
    old[marker] = state
    spec = info["spec"]
    new = old_prefs(conf, old, original, spec)
    additions = info["additions"]
    require(set(additions) in ({"luarc", THEME}, set(MANAGED)), "主题资源清单不匹配。")
    for n in MANAGED:
        if n not in additions:
            continue
        path = conf / n
        if old[path] is not None:
            require(digest(old[path]) == additions[n],
                    "文件已被另外修改，已保留现场。请先检查 " + n)
            new[path] = None
    new[marker] = None
    with closing(connect(conf)) as db:
        check_db(db)
        def undo():
            params = row_params(db, spec["preset"])
            if params:
                layout = spec["layout"].encode("utf8")
                require(params == [(layout,)], "Studio Blue 布局已被编辑，请将自定义布局另存为其他名称。")
                count = db.execute("""DELETE FROM presets WHERE operation='modulegroups' AND
                    name=? AND op_version=1 AND writeprotect=0 AND op_params=?""",
                    (spec["preset"], layout)).rowcount
                require(count == 1, "找不到对应的布局记录，已中止。")
        idle(conf)
        transaction(db, old, new, undo)
    icons = plain(conf / ICON_DIR)
    if not info.get("icons_existed", True) and icons.is_dir() and not any(icons.iterdir()):
        icons.rmdir()
    themes = plain(conf / "themes")
    if not info["themes_existed"] and themes.is_dir() and not any(themes.iterdir()):
        themes.rmdir()
    return "已恢复原界面。保留了照片库、其他预设与备份 " + stamp


if __name__ == "__main__":
    try:
        require(sys.version_info >= (3, 12), "需要 Python 3.12 或更新版本。")
        require(os.name == "nt", "此安装器仅面向 Windows。")
        base = Path(os.environ["LOCALAPPDATA"])
        cmd = {"apply": install, "restore": restore}
        require(len(sys.argv) == 2 and sys.argv[1] in cmd, "请选择 apply 或 restore。")
        print(cmd[sys.argv[1]](base / "darktable", base / "DT-Studio/backups"))
    except Exception as exc:
        print("操作中止。", exc, file=sys.stderr)
        sys.exit(1)
