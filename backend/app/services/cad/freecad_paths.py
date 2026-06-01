from pathlib import Path


WINDOWS_FREECAD_CANDIDATES = [
    Path("C:/Program Files/FreeCAD 1.0/bin/FreeCADCmd.exe"),
    Path("C:/Program Files/FreeCAD 0.21/bin/FreeCADCmd.exe"),
    Path("C:/Program Files/FreeCAD 0.20/bin/FreeCADCmd.exe"),
]

MACOS_FREECAD_CANDIDATES = [
    Path("/Applications/FreeCAD.app/Contents/MacOS/FreeCADCmd"),
]

LINUX_FREECAD_CANDIDATES = [
    Path("/usr/bin/freecadcmd"),
    Path("/usr/local/bin/freecadcmd"),
    Path("/snap/bin/freecad"),
]
