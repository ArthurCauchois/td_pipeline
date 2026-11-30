from usd_deps.model import Severity, Kind, Flag, Dependency

missingFile = Dependency(Severity.ERROR, "MISSING_FILE", "missing file")

print(missingFile)