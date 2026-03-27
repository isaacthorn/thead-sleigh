#!/bin/bash

FOLDER_NAME="ghidra_12.0.4_FLATPAK_20260320_RISCV-XuanTie"

mkdir -p ./RISCV-XuanTie/data/languages
cp ./extension.properties ./RISCV-XuanTie/
cp ./data/languages/* ./RISCV-XuanTie/data/languages/

cd ./RISCV-XuanTie
zip -r ../${FOLDER_NAME}.zip .
cd ..
rm -rf ./RISCV-XuanTie
