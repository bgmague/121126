import dataiku, sys, importlib.metadata as md
c = dataiku.api_client()
print("Python:", sys.version.split()[0])
for e in c.list_code_envs():
    print(e.get("envLang"), e.get("envName"), e.get("deploymentMode"), e.get("owner"))
try:
    d = c.get_code_env("PYTHON", "INTERNAL_retrieval_augmented_generation_v1").get_definition()
    print("Requested pkgs:\n", d.get("specPackageList", ""))
    print("Interpreter:", d.get("desc", {}).get("pythonInterpreter"))
except Exception as ex:
    print("Definition not readable:", type(ex).__name__)
print(sorted(f"{x.metadata['Name']}=={x.version}" for x in md.distributions()))
