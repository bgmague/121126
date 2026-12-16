import dataiku, sys, os, importlib.metadata as md

TARGET_ENV = "INTERNAL_retrieval_augmented_generation_v1"

c = dataiku.api_client()
print("Python:", sys.version.split()[0])

for e in c.list_code_envs():
    print(e.get("envLang"), e.get("envName"), e.get("deploymentMode"))

try:
    d = c.get_code_env("PYTHON", TARGET_ENV).get_definition()
    pkgs = [
        ln.strip() for ln in d.get("specPackageList", "").splitlines()
        if ln.strip() and "://" not in ln and not ln.strip().startswith("-")
    ]
    print("Requested pkgs:", pkgs)
    interp = d.get("desc", {}).get("pythonInterpreter")
    print("Interpreter:", os.path.basename(interp) if interp else None)
except Exception as ex:
    print("Definition not readable:", type(ex).__name__)

print(sorted(f"{x.metadata['Name']}=={x.version}" for x in md.distributions()))
