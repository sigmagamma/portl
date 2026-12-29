::This should be run from the main project folder

FOR /F "usebackq tokens=3*" %%A IN (`REG QUERY "HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam" /v InstallPath`) DO (
    set modpath=%%A %%B\steamapps\common\Black Mesa\bms\custom\portl
    set binpath=%%A %%B\steamapps\common\Black Mesa\bin
    )

::Clearing the old mod folder, so that leftovers do not get packed
del /s /q "%modpath%"
rd /s /q "%modpath%"

venv\Scripts\python.exe -c "from src.blackmesa.install_unattended import hebrew_rtl_install;hebrew_rtl_install()"
if errorlevel 1 (
    echo ERROR: the installation failed, the mod folder is incomplete
    exit /b 1
)

::Files the installation does not handle. The folder mirrors the mod folder, so anything added there is copied as well
robocopy "gamefiles\blackmesa\extra_files" "%modpath%" /e /r:2 /w:2
::robocopy returns 8 or more only when something failed
if errorlevel 8 (
    echo ERROR: could not copy the extra files to "%modpath%"
    exit /b 1
)

::Packing. The game only loads vpk files from the workshop, but the video has to stay outside of the vpk to be playable
set packpath=gamefiles\blackmesa\dist\pack
set uploadpath=gamefiles\blackmesa\dist\workshop
if exist "%packpath%" rd /s /q "%packpath%"
if exist "%uploadpath%" rd /s /q "%uploadpath%"
mkdir "%uploadpath%"
robocopy "%modpath%" "%packpath%\portl" /s /r:2 /w:2 /xf *.wmv *.off *.bak *.cache
if errorlevel 8 (
    echo ERROR: could not prepare the files for packing
    exit /b 1
)
"%binpath%\vpk.exe" "%packpath%\portl"
if not exist "%packpath%\portl.vpk" (
    echo ERROR: portl.vpk was not created
    exit /b 1
)
move "%packpath%\portl.vpk" "%uploadpath%"
copy "gamefiles\blackmesa\media\hebrewadventure.wmv" "%uploadpath%"
if errorlevel 1 (
    echo ERROR: could not copy the video
    exit /b 1
)
rd /s /q "%packpath%"
findstr /c:"362890/1111111111/" "%modpath%\ui\themes\default\routeview-index.qml" >nul
if not errorlevel 1 echo WARNING: routeview-index still has the test item number 1111111111, subscribers will not see the video
echo Ready to upload: %uploadpath%
exit /b 0
