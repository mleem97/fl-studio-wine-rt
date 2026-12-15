from sys import argv
from pathlib import Path
import os, subprocess
source=Path(argv[1] if len(argv) > 1 else "bin/flstudio-2026").read_text(encoding="utf-8")
dx=source[source.index('if [[ "${FL_DXVK:-1}"'):source.index('# 3. WEBVIEW2')].rsplit('# ----',1)[0].strip()
web=source[source.index('FL_WEBVIEW_MODE=1\n'):source.index('# 4. WINE-LOGGING')].rsplit('# ----',1)[0].strip()
log=next(i.strip() for i in source.splitlines() if 'echo "FL_WEBVIEW_NATIVE:' in i)
assert dx.startswith("if ") and dx.endswith("fi") and web.startswith("FL_WEBVIEW_MODE=1") and web.endswith("fi")
script=dx+'\n'+web+'\n'+log+'\nprintf "%s\\n" "${WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS-<unset>}" "$WINEDLLOVERRIDES"\n'
key='WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'
rows=[
    ({},1,'<unset>','dxgi,d3d11=n,b;'),
    ({'FL_WEBVIEW_NATIVE':''},1,'<unset>','dxgi,d3d11=n,b;'),
    ({'FL_WEBVIEW_NATIVE':'1'},1,'<unset>','dxgi,d3d11=n,b;'),
    ({key:'--test-harmless'},1,'--test-harmless','dxgi,d3d11=n,b;'),
    ({key:''},1,'','dxgi,d3d11=n,b;'),
    ({'FL_WEBVIEW_NATIVE':'0'},0,'--disable-gpu','dxgi,d3d11=n,b;'),
    ({'FL_WEBVIEW_NATIVE':'0',key:'--test-harmless','FL_DXVK':'0','WINEDLLOVERRIDES':'winhttp=n'},0,'--disable-gpu --test-harmless','dxgi,d3d11=b;winhttp=n'),
    ({'FL_WEBVIEW_NATIVE':'typo'},1,'<unset>','dxgi,d3d11=n,b;'),
]
for env,mode,flags,dll in rows:
    run=subprocess.run(['/bin/bash','--noprofile','--norc','-eu','-c',script],env=env,check=True,capture_output=True,text=True)
    assert run.stdout.splitlines()==[f'FL_WEBVIEW_NATIVE: {mode}',flags,dll],(env,run.stdout)
assert not any(f in source for f in ('--no-sandbox','--disable-gpu-sandbox','--enable-unsafe-swiftshader'))
print(f'{len(rows)} exact extracted launcher branch/log cases passed; Wine and system helpers not executed.')
