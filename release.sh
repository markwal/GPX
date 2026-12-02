#!/bin/bash

# This is the script to build most of the release archives that we publish to
# github releases.  It is intended to run on a linux system. It uses mingw to
# cross compile for Windows, so the only build that has to be done elsewhere
# is the Mac

# In order to use this script you need to install MingW64 for command line use
# Under WSL (Windows Subsystem for Linux) Ubuntu (Can be installed from the MS Store)
# install the cross-compilers, archive tool, and Autotools macros:
# sudo apt install mingw-w64 zip gettext

# The Linux build's machines utility is used to generate configuration files
# for all three distributions; it does not need to be installed.

set -e
shopt -s nullglob

move_archive() {
    local archives=( $1 )
    if [[ ${#archives[@]} -ne 1 ]]; then
        echo "Expected exactly one archive matching $1, found ${#archives[@]}" >&2
        return 1
    fi
    mv -- "${archives[0]}" ..
}

echo "------------------------------------------------------------------"
echo "Linux build first"
mkdir -p build
cd build
mkdir -p linux
cd linux
../../configure --enable-maintainer-mode
make clean
make 
make test
export PATH="$(pwd)/src/utils:$PATH"
make bdist
move_archive 'gpx*.tar.gz'
cd ..

for plat in "win32" "win64"; do
    echo "------------------------------------------------------------------"
    echo "Building $plat"
    mkdir -p $plat
    cd $plat
    pwd
    case $plat in
        win32)
            args="-host=i686-w64-mingw32"
            ;;
        win64)
            args="-host=x86_64-w64-mingw32"
            ;;
    esac
    echo "Calling configure"
    ../../configure --enable-maintainer-mode $args
    make clean
    make
    make bdist
    move_archive 'gpx*.zip'
    cd ..
done
