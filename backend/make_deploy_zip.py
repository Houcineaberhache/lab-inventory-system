"""Build the Elastic Beanstalk upload:  python make_deploy_zip.py  ->  ../lab-inventory-deploy.zip
Includes the frontend (../frontend) as static/ so the website and the API share one address.
Uses forward slashes in the zip (Windows Compress-Archive can break Linux paths)."""
import os
import zipfile

OUT = os.path.join("..", "lab-inventory-deploy.zip")
INCLUDE = [("main.py", "main.py"), ("Procfile", "Procfile"),
           ("requirements.txt", "requirements.txt"), ("app", "app"),
           (os.path.join("..", "frontend"), "static")]

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for src, dest in INCLUDE:
        if os.path.isdir(src):
            for root, _, files in os.walk(src):
                if "__pycache__" in root:
                    continue
                for f in files:
                    if f == ".gitkeep":
                        continue
                    path = os.path.join(root, f)
                    arc = os.path.join(dest, os.path.relpath(path, src)).replace(os.sep, "/")
                    z.write(path, arc)
        else:
            z.write(src, dest)
print("Created", os.path.abspath(OUT))
