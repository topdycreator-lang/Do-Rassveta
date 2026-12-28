"""Restore Godot 4.7's secondary themed launcher resource and sign an ARM64 export.
Use only for an APK you built. Signing material is read from the environment, never the project.
PATH must include zipalign, aapt2 and apksigner from the Android build tools.
"""
import os, subprocess as sp, sys, shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
apk=Path(sys.argv[1]).absolute()
assert apk.is_file()
idx='res/mipmap-anydpi-v26/'
def run(*a,**kw):return sp.run(list(map(str,a)),check=True,**kw)
def verify(path):
    run("zipalign","-c","-P","16","4",path)
    run("apksigner","verify","--verbose",path)
    meta=run("aapt2","dump","badging",path,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
    if meta.stderr.strip():print(meta.stderr)
    assert "no such path exists" not in meta.stderr
    assert "native-code: 'arm64-v8a'" in meta.stdout
    manifest=run("aapt2","dump","xmltree",path,"--file","AndroidManifest.xml",stdout=sp.PIPE,text=True).stdout
    assert 'android.intent.action.MAIN' in manifest and 'android.intent.category.LAUNCHER' in manifest
    assert 'android.permission.INTERNET' not in manifest
    with ZipFile(path) as a:
        assert not a.testzip()
        for item in ["assets/project.binary","lib/arm64-v8a/libgodot_android.so","assets/assets/dialogue.json","assets/assets/layout.json","assets/assets/voice_motion.json","assets/assets/signs.json"]:
            assert item in a.namelist(),item
        print('Archive, launch intent, ABI, permissions, script data and assets verified')
with ZipFile(apk) as original:
    m=original.read(idx+'icon.xml')
    needs_alias=idx+'themed_icon.xml' not in original.namelist()
if needs_alias:
    new=apk.with_suffix('.prealign')
    ready=apk.with_suffix('.signed')
    signed_tmp=Path(str(ready)+'.idsig')
    try:
        # zipalign rewrites the central directory and drops superseded signature data.
        shutil.copyfile(apk,new)
        with ZipFile(new,'a') as z:z.writestr(idx+'themed_icon.xml',m,ZIP_DEFLATED)
        run('zipalign','-f','-P','16','4',new,ready)
        new.unlink()
        run('apksigner','sign','--ks',os.environ['GODOT_ANDROID_KEYSTORE_RELEASE_PATH'],
            '--ks-key-alias',os.environ['GODOT_ANDROID_KEYSTORE_RELEASE_USER'],
            '--ks-pass','env:GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD','--v4-signing-enabled','false',ready)
        verify(ready)
        ready.replace(apk)
        Path(str(apk)+'.idsig').unlink(missing_ok=True)
    finally:
        for path in (ready,signed_tmp,new):path.unlink(missing_ok=True)
else:verify(apk)

