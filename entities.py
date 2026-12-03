import time;
import random;
from colorsys import hsv_to_rgb;
import board;
from digitalio import DigitalInOut, Direction;
from PIL import Image, ImageDraw, ImageFont;
from adafruit_rgb_display.st7789 import ST7789

def overlap(p1, p2):
    return abs(p1[0] - p2[0]) < ((p1[2] - p1[0]) + (p2[2] - p2[0])) / 2 and abs(p1[1] - p2[1]) < ((p1[3] - p1[1]) + (p2[3] - p2[1])) / 2;

class Character:
    def __init__(self, width, height, boundary):
        self.appearance = 'circle'
        self.state = None
        self.position = [width/2 - 20, height/2 + 70, width/2 + 20, height/2 + 100]
        # 총알 발사를 위한 캐릭터 중앙 점 추가
        self.center = [(self.position[0] + self.position[2]) / 2, (self.position[1] + self.position[3]) / 2]
        self.outline = "#000000"
        self.speed = 10;
        self.maxhp = 50;
        self.hp = self.maxhp;
        self.isdead = False;
        self.boundary = boundary;

    def move(self, command = None):
        if command['move'] == False:
            self.state = None
        else:
            self.state = 'move'

            if command['left_pressed'] and self.position[0] >= -0:
                self.position[0] -= self.speed;
                self.position[2] -= self.speed;
                
            if command['right_pressed'] and self.position[2] <= self.boundary + 0:
                self.position[0] += self.speed;
                self.position[2] += self.speed;
                
        #center update
        self.center[0] = (self.position[0] + self.position[2]) / 2;
        self.center[1] = (self.position[1] + self.position[3]) / 2;

class Enemy:
    def __init__(self, spawn_position):
        self.appearance = 'circle'
        self.state = 'alive'
        self.position = [spawn_position[0] - 20, spawn_position[1] - 20, spawn_position[0] + 20, spawn_position[1] + 20]
        self.center = [(self.position[0] + self.position[2]) / 2, (self.position[1] + self.position[3]) / 2]
        self.outline = "#000000"
        self.maxhp = 10;
        self.hp = self.maxhp;
        self.speed = 5;

    def move(self):
        self.position[1] += self.speed;
        self.position[3] += self.speed;
        if self.position[1] >= 250:
            self.state = 'die';
            
    def collision_check(self, circle):
        if overlap(self.position, circle.position):
            circle.hp -= 5;
            if circle.hp <= 0:
                circle.isdead = True;
            self.state = 'die';

class Item:
    def __init__(self, spawn_position, type):
        self.appearance = 'circle'
        self.state = 'falling'
        self.position = [spawn_position[0] - 10, spawn_position[1] - 10, spawn_position[0] + 10, spawn_position[1] + 10];
        self.outline = "#000000"
        self.type = type
        self.speed = 5;

    def move(self):
        self.position[1] += self.speed;
        self.position[3] += self.speed;
        if self.position[1] >= 250:
            self.state = 'disappeared';
            
    def collision_check(self, circle):
        if overlap(self.position, circle.position):
            self.state = 'taken';

class Bullet:
    def __init__(self, position, speed = 10, damage = 2):
        self.appearance = 'rectangle'
        self.speed = speed;
        self.damage = damage;
        self.position = [position[0]-3, position[1]-3, position[0]+3, position[1]+3];
        self.state = None
        self.outline = "#404040"

    def move(self):
        self.position[1] -= self.speed;
        self.position[3] -= self.speed;
            
    def collision_check(self, enemys):
        for enemy in enemys:
            collision = overlap(self.position, enemy.position)
            
            if collision:
                enemy.hp -= self.damage;
                if enemy.hp <= 0:
                    enemy.state = 'die';
                self.state = 'hit'