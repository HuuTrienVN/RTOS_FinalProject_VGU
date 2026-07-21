from yolo_uno import *
from pins import *
from lcd1602 import *
from dht20 import *
import asyncio
import time

# ==========================================
# 1. Custom Communication Classes
# ==========================================
class Semaphore:
    def __init__(self, value=1):
        if value < 0:
            raise ValueError("ValueError")
        self.value = value
        self.waiting = []

    async def acquire(self):
        if self.value > 0:
            self.value -= 1
            return True
        
        curr_task = asyncio.current_task() if hasattr(asyncio, 'current_task') else None
        self.waiting.append(curr_task)
        
        ev = asyncio.Event()
        async def wait_placeholder():
            await ev.wait()
            
        while self.value <= 0:
            await asleep_ms(10)
            if curr_task not in self.waiting: 
                break
                
        self.value -= 1
        return True

    def release(self):
        self.value += 1
        if self.waiting:
            task = self.waiting.pop(0)

class SensorData:
    def __init__(self, temperature=0.0, humidity=0.0):
        self.temperature = temperature
        self.humidity = humidity

# ==========================================
# 2. Hardware Initialization (Reverted to Match Sample)
# ==========================================
led_D13 = Pins(D13_PIN)

rgb_led_D3 = RGBLed(D3_PIN, 4)
rgb_led_D5 = RGBLed(D5_PIN, 4)
rgb_led_D7 = RGBLed(D7_PIN, 4)

# Restored back to default constructor syntax to prevent hardware lockup
dht20 = DHT20()
lcd1602 = LCD1602()

# ==========================================
# 3. RTOS Tasks
# ==========================================
async def task_Read_Sensor(sensor_queue, sensor_lock):
    start_ms = time.ticks_ms()
    while True:
        temp = await dht20.atemperature()
        hum = await dht20.ahumidity()
        
        elapsed_secs = time.ticks_diff(time.ticks_ms(), start_ms) // 1000
        hours = elapsed_secs // 3600
        minutes = (elapsed_secs % 3600) // 60
        seconds = elapsed_secs % 60
        timestamp = "{:02d}:{:02d}:{:02d}".format(hours, minutes, seconds)
        
        print("[{}] Sensor Update -> Temp: {:.1f}°C | Humidity: {:.1f}%".format(timestamp, temp, hum))
        
        lcd1602.clear()
        lcd1602.show("Temp: {:.1f} C".format(temp), 0, 0)
        lcd1602.show("Humid: {:.1f} %".format(hum), 1, 0)
        
        await sensor_lock.acquire()
        sensor_queue.clear()
        sensor_queue.append(SensorData(temp, hum))
        sensor_lock.release()
        
        await asleep_ms(5000)
        
async def task_Heater(sensor_queue, sensor_lock):
    while True:
        temp = None
        
        await sensor_lock.acquire()
        if len(sensor_queue) > 0:
            temp = sensor_queue[0].temperature
        sensor_lock.release()
        
        if temp is not None:
            if temp >= 20.0:
                rgb_led_D3.show(0, hex_to_rgb('#00ff00'))
            elif 15.0 <= temp < 20.0:
                rgb_led_D3.show(0, hex_to_rgb('#ffa500'))
            else:
                rgb_led_D3.show(0, hex_to_rgb('#ff0000'))
        
        await asleep_ms(1000)

async def task_Cooler(sensor_queue, sensor_lock):
    state = 0
    while True:
        temp = None
        
        await sensor_lock.acquire()
        if len(sensor_queue) > 0:
            temp = sensor_queue[0].temperature
        sensor_lock.release()
        
        if temp is not None:
            if state == 0:
                if temp > 28.0:
                    state = 1
                    rgb_led_D5.show(0, hex_to_rgb('#00ff00'))
                else:
                    rgb_led_D5.show(0, hex_to_rgb('#000000'))
            
            if state == 1:
                await asleep_ms(5000)
                
                await sensor_lock.acquire()
                if len(sensor_queue) > 0:
                    temp = sensor_queue[0].temperature
                sensor_lock.release()
                
                if temp is not None and temp <= 28.0:
                    state = 0 
                    rgb_led_D5.show(0, hex_to_rgb('#000000'))
        
        if state == 0:
            await asleep_ms(1000)

async def task_Humidifier(sensor_queue, sensor_lock):
    state = 0
    while True:
        hum = None
        
        await sensor_lock.acquire()
        if len(sensor_queue) > 0:
            hum = sensor_queue[0].humidity
        sensor_lock.release()
        
        if hum is not None:
            if state == 0:
                if hum < 40.0:
                    state = 1
                else:
                    rgb_led_D7.show(0, hex_to_rgb('#000000'))
            
            if state == 1:
                rgb_led_D7.show(0, hex_to_rgb('#00ff00'))
                await asleep_ms(5000)
                
                rgb_led_D7.show(0, hex_to_rgb('#ffff00'))
                await asleep_ms(3000)
                
                rgb_led_D7.show(0, hex_to_rgb('#ff0000'))
                await asleep_ms(2000)
                
                await sensor_lock.acquire()
                if len(sensor_queue) > 0:
                    hum = sensor_queue[0].humidity
                sensor_lock.release()
                
                if hum is not None and hum >= 40.0:
                    state = 0 
                    rgb_led_D7.show(0, hex_to_rgb('#000000'))
        
        if state == 0:
            await asleep_ms(1000)

# ==========================================
# 4. Main RTOS Boot Execution
# ==========================================
async def setup():
    print('App started')
    
    sensor_queue = []
    sensor_lock = Semaphore(1)
    
    create_task(task_LED_Blinky())
    create_task(task_Read_Sensor(sensor_queue, sensor_lock))
    create_task(task_Heater(sensor_queue, sensor_lock))
    create_task(task_Cooler(sensor_queue, sensor_lock))
    create_task(task_Humidifier(sensor_queue, sensor_lock))

async def main():
    await setup()
    while True:
        await asleep_ms(100)

# Start the RTOS kernel loop
run_loop(main())# No code generated yet.
# Switch to Blocks mode and add some blocks.