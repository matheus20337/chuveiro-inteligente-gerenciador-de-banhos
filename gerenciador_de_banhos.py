#!/usr/bin/python
import RPi.GPIO as GPIO
from time import sleep, time
from math import floor
import json
import sqlite3

global cfg_file
global config
global pulsos
global tempo_ultimo_pulso

pulsos = 0
cooldown = 5 # segundos

sensor_fluxo = 12
buzzer = 26
relay = 19

banco = sqlite3.connect("/var/www/api_banho/banco.db")
cursor = banco.cursor()

def atualizar_config():
    global cfg_file
    global config
    cfg_file = open("/var/www/api_banho/config.json", "r")
    config = json.loads(cfg_file.read())

def contaPulsos(channel):
    global pulsos
    global tempo_ultimo_pulso
    tempo_ultimo_pulso = time()
    pulsos = pulsos + 1
    #print("Pulsos: ", pulsos)

atualizar_config()

tempo = config["tempo"]

GPIO.setmode(GPIO.BCM)
GPIO.setup(buzzer, GPIO.OUT)
GPIO.setup(relay, GPIO.OUT)
GPIO.setup(sensor_fluxo, GPIO.IN, pull_up_down=GPIO.PUD_UP)

GPIO.add_event_detect(sensor_fluxo, GPIO.FALLING, callback=contaPulsos)

while True:
    if(pulsos > 1):
        inicio_banho = int(floor(time()))
        GPIO.output(relay, GPIO.HIGH)
        print("começou o banho!!!!")
        while (pulsos > 1):
            tempo_agora = time()
            # Se faltar 10% do tempo
            if (tempo_agora - inicio_banho > tempo * 0.9 and tempo_agora - inicio_banho < tempo):
                GPIO.output(buzzer, GPIO.HIGH)
            # Se acabar o tempo ou a entrada de água
            elif (tempo_agora - inicio_banho > tempo or tempo_agora - tempo_ultimo_pulso > 20):
                GPIO.output(buzzer, GPIO.LOW)
                GPIO.output(relay, GPIO.LOW)

                fim_banho = int(floor(time()))

                print("Início_banho: ", inicio_banho)
                print("fim_banho: ", fim_banho)

                cursor.execute("INSERT INTO banhos (inicio_banho, fim_banho, pulsos) VALUES ({}, {}, {});".format(inicio_banho, fim_banho, pulsos))
                banco.commit()

                print("Terminou banho")
                sleep(cooldown)
                print("Terminou cooldown")
                pulsos = 0
                tempo_ultimo_pulso = 0

    atualizar_config()
    tempo = config["tempo"]

    sleep(0.5)
