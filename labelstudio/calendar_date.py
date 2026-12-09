import atexit
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
_lock=threading.Lock()
_directory=None
_exe=None
def validate_persian(year,month,day):
    if not 1<=year<=9377 or not 1<=month<=12 or not 1<=day<=31:raise ValueError('INVALID_PERSIAN_DATE')
    global _exe,_directory
    with _lock:
        if _exe is None:
            if getattr(sys,'frozen',False):_exe=Path(sys.executable).parent/'CableLabelStudio-Calendar.exe'
            else:
                _directory=tempfile.TemporaryDirectory(prefix='LabelStudio-calendar-');atexit.register(_directory.cleanup)
                _exe=Path(_directory.name)/'Calendar.exe'
                compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
                subprocess.run([str(compiler),'/nologo','/out:'+str(_exe),str(Path(__file__).resolve().parents[1]/'installer/CalendarWorker.cs')],check=True,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=20)
        exe=_exe
    if subprocess.run([str(exe),str(year),str(month),str(day)],creationflags=subprocess.CREATE_NO_WINDOW,timeout=5).returncode:raise ValueError('INVALID_PERSIAN_DATE')
