#!/bin/bash

# run_project.sh
# Automation script for Tiki ETL Data Pipeline Project

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Tiki Project Setup & Runner ===${NC}"

# 1. Environment Check
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo -e "${BLUE}Creating .env from .env.example...${NC}"
        cp .env.example .env
        echo -e "${RED}PLEASE EDIT .env WITH YOUR ACTUAL CREDENTIALS BEFORE RUNNING AGAIN${NC}"
        exit 1
    else
        echo -e "${RED}Error: .env and .env.example not found!${NC}"
        exit 1
    fi
fi

# 2. Virtual Environment Setup
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ] && [ -d "venv" ]; then
    VENV_DIR="venv"
fi

if [ ! -d "$VENV_DIR" ]; then
    echo -e "${BLUE}Creating virtual environment ($VENV_DIR)...${NC}"
    python3 -m venv "$VENV_DIR"
fi

echo -e "${BLUE}Installing dependencies from requirements.txt...${NC}"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt

# Export PYTHONPATH so modules can find each other
export PYTHONPATH=$(pwd)

# 3. Running the project
echo -e "${BLUE}Starting Project (main.py)...${NC}"
python main.py

echo -e "\n${GREEN}=== Execution Finished ===${NC}"
