#!/usr/bin/python
import RPi.GPIO as GPIO
from time import sleep, time
from math import floor
import json
import sqlite3

global cfg_file
global config

banco = sqlite3.connect("/var/www/api_banho/banco.db")
cursor = banco.cursor()

def atualizar_config():
    global cfg_file
    global config
    cfg_file = open("/var/www/api_banho/config.json", "r")
    config = json.loads(cfg_file.read())


sensor_fluxo = 12
buzzer = 26

atualizar_config()

tempo = config["tempo"]
cooldown = 5

GPIO.setmode(GPIO.BCM)
GPIO.setup(buzzer, GPIO.OUT)
GPIO.setup(sensor_fluxo, GPIO.IN, pull_up_down=GPIO.PUD_UP)

global pulsos
global tempo_ultimo_pulso

pulsos = 0
def contaPulsos(channel):
    global pulsos
    global tempo_ultimo_pulso
    tempo_ultimo_pulso = time()
    pulsos = pulsos + 1
    #print("Pulsos: ", pulsos)

GPIO.add_event_detect(sensor_fluxo, GPIO.FALLING, callback=contaPulsos)

while True:
    if(pulsos > 1):
        inicio_banho = int(floor(time()))
        print("começou o banho!!!!")
        while (pulsos > 1):
            print(time() - inicio_banho)
            tempo_agora = time()
            if (tempo_agora - inicio_banho > tempo * 0.9 and tempo_agora - inicio_banho < tempo):
                GPIO.output(buzzer, GPIO.HIGH)
            elif (tempo_agora - inicio_banho > tempo or tempo_agora - tempo_ultimo_pulso > 5):
                GPIO.output(buzzer, GPIO.LOW)
                fim_banho = int(floor(time()))

                print("Início_banho: ", inicio_banho)
                print("fim_banho: ", fim_banho)

                cursor.execute("INSERT INTO banhos (inicio_banho, fim_banho, pulsos) VALUES ({}, {}, {});".format(inicio_banho, fim_banho, pulsos))
                banco.commit()
                pulsos = 0
                tempo_ultimo_pulso = 0
                print("Terminou banho")
                sleep(cooldown)
                print("terminout espera")
    atualizar_config()
    tempo = config["tempo"]

    sleep(0.5)

GPIO.cleanup()
