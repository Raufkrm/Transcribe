import argostranslate.package as pkg
import argostranslate.translate as tr

print("Updating index…")
pkg.update_package_index()

print("Finding EN→NL package…")
available = pkg.get_available_packages()
to_install = next((p for p in available if p.from_code=="en" and p.to_code=="nl"), None)
if not to_install:
    raise SystemExit("EN→NL package not found in index.")

print(f"Downloading {to_install} …")
path = to_install.download()

print("Installing…")
pkg.install_from_path(path)

print("Installed languages:", [l.name for l in tr.get_installed_languages()])
print("✅ Done")
