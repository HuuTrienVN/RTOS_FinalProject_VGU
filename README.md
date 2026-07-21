# RTOS Smart Climate Control System

[![Download Source Code](https://img.shields.io/badge/Download-Project_ZIP-blue?style=for-the-badge&logo=github)](https://github.com/HuuTrienVN/RTOS_FinalProject_VGU/archive/refs/heads/main.zip)

**Course:** Real-Time Systems (RTOS)  
**University:** Vietnamese-German University (VGU)  
**Student:** Nguyen Huu Trien (ID: 17813)  
**Lecturer:** Le Trong Nhan  

## 📖 Project Overview
This repository contains the final course project for the RTOS module. It demonstrates a multi-tasking Smart Climate Control System built using MicroPython and `asyncio`. The system continuously monitors environmental temperature and humidity, safely sharing data across concurrently running actuator tasks using a Mutex-protected communication queue.

##  Repository Contents
There are two primary files required to run and test this system:

*   **`main.py`**: The core source code for the RTOS system. This file contains the initialization of the hardware components, the implementation of the inter-task synchronization (Semaphore/Mutex), and the state machine logic for all five independent system tasks (Blinky, Sensor, Heater, Cooler, and Humidifier).
*   **`Json`**: The system design configuration file. This file contains the hardware layout and wiring mappings required to correctly launch the physical setup or simulation environment.

##  How to Run
1. Click the **"Download Project ZIP"** button at the top of this page to download both files.
2. Extract the files and load them into your microcontroller environment or OhStemApp simulator.
3. Flash/Run the `main.py` script.
4. The system will immediately begin executing tasks, and you will see timestamped environmental data printing in the Serial Monitor.
