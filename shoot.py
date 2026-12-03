import time;
import random;
from colorsys import hsv_to_rgb;
import board;
from digitalio import DigitalInOut, Direction;
from PIL import Image, ImageDraw, ImageFont;
from adafruit_rgb_display.st7789 import ST7789;
from joystick import Joystick;
from entities import *;

joystick = Joystick()
my_image = Image.new("RGB", (joystick.width, joystick.height)) #도화지!
my_draw = ImageDraw.Draw(my_image) #그리는 도구!

# 잔상이 남지 않는 코드 & 대각선 이동 가능
my_circle = Character(joystick.width, joystick.height, joystick.width);
my_draw.rectangle((0, 0, joystick.width, joystick.height), fill = (255, 255, 255, 100))
fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24);

state = 'standby';

enemys_list = []
items = [];
bullets = []
tick = 0;
bulletspeedtimer = 0;
bulletdamagetimer = 0;
backpos = (0, 0, joystick.width, joystick.height);
pos = [];  # 풀링된 리스트(매번 새로 생성 방지)
hpbarpos = (10, 10, 230, 20);
while True:
    if state == 'playing':
        tick += 1;
        if bulletspeedtimer > 0:
            bulletspeedtimer -= 1;
        if bulletdamagetimer > 0:
            bulletdamagetimer -= 1;
        if tick % 15 == 0:
            if random.randint(0, 5) == 0:
                items.append(Item((random.randint(0, 250), 0), random.randint(1, 3)));
            else:
                enemys_list.append(Enemy((random.randint(0, 250), 0)));
        command = {'move': False, 'up_pressed': False , 'down_pressed': False, 'left_pressed': False, 'right_pressed': False}
        
        if not joystick.button_U.value:  # up pressed
            command['up_pressed'] = True
            command['move'] = True
    
        if not joystick.button_D.value:  # down pressed
            command['down_pressed'] = True
            command['move'] = True
    
        if not joystick.button_L.value:  # left pressed
            command['left_pressed'] = True
            command['move'] = True
    
        if not joystick.button_R.value:  # right pressed
            command['right_pressed'] = True
            command['move'] = True
    
        if not joystick.button_A.value: # A pressed
            if bulletspeedtimer > 0:
                bs = 30;
            else:
                bs = 10;
            if bulletdamagetimer > 0:
                bd = 6;
            else:
                bd = 2;
            bullet = Bullet(my_circle.center, bs, bd);
            bullets.append(bullet)
    
        my_circle.move(command)
        for bullet in bullets:
            bullet.collision_check(enemys_list);
            bullet.move();
            
        #그리는 순서가 중요합니다. 배경을 먼저 깔고 위에 그림을 그리고 싶었는데 그림을 그려놓고 배경으로 덮는 결과로 될 수 있습니다.
        my_draw.rectangle(backpos, fill = (64, 128, 64, 100))
        if not my_circle.isdead:
            my_draw.ellipse(my_circle.position, outline = my_circle.outline, fill = (255, 255, 0))
            pos.clear();
            pos.append(my_circle.position[0] + 10)
            pos.append(my_circle.position[1] + 10)
            pos.append(my_circle.position[0] + 15)
            pos.append(my_circle.position[1] + 15);
            my_draw.ellipse(pos, outline = my_circle.outline, fill = (0, 0, 0));
            pos.clear();
            pos.append(my_circle.position[2] - 15);
            pos.append(my_circle.position[1] + 10);
            pos.append(my_circle.position[2] - 10);
            pos.append(my_circle.position[1] + 15);
            my_draw.ellipse(pos, outline = my_circle.outline, fill = (0, 0, 0))
        
        for enemy in enemys_list:
            if enemy.state != 'die':
                enemy.move();
                my_draw.ellipse(enemy.position, outline = enemy.outline, fill = (255, 128, 64))
                lefteyex = int(enemy.position[0] + (enemy.position[2] - enemy.position[0]) / 4);
                righteyex = int(enemy.position[2] - (enemy.position[2] - enemy.position[0]) / 4 - 6);
                eyey = int(enemy.position[1] + (enemy.position[2] - enemy.position[0]) / 4);
                pos.clear();
                pos.append(lefteyex);
                pos.append(eyey);
                pos.append(lefteyex + 5);
                pos.append(eyey + 5);
                my_draw.ellipse(pos, outline = '#000000', fill = (0, 0, 0));
                pos.clear();
                pos.append(righteyex);
                pos.append(eyey);
                pos.append(righteyex + 5);
                pos.append(eyey + 5);
                my_draw.ellipse(pos, outline = '#000000', fill = (0, 0, 0));
                pos.clear();
                pos.append(enemy.position[0] + 12);
                pos.append(enemy.position[3] - 18);
                pos.append(enemy.position[2] - 12);
                pos.append(enemy.position[3] - 8);
                my_draw.ellipse(pos, outline = '#000000', fill = (128, 64, 64));
                pos.clear();
                pos.append(enemy.position[0]);
                pos.append(enemy.position[1] - 10);
                pos.append(enemy.position[2]);
                pos.append(enemy.position[1] - 2);
                my_draw.rectangle(pos, outline = '#000000', fill = (255, 255, 255));
                pos.clear();
                pos.append(enemy.position[0]);
                pos.append(enemy.position[1] - 10);
                pos.append(enemy.position[0] + int((enemy.position[2] - enemy.position[0]) * (enemy.hp / enemy.maxhp)));
                pos.append(enemy.position[1] - 2);
                my_draw.rectangle(pos, outline = '#000000', fill = (255, 0, 0));
                enemy.collision_check(my_circle);
            else:
                enemys_list.remove(enemy);
        for item in items:
            if item.state == 'taken':
                if item.type == 1:
                    bulletspeedtimer = 450;
                elif item.type == 2:
                    bulletdamagetimer = 450;
                else:
                    my_circle.hp = min(my_circle.maxhp, my_circle.hp + 20);
                items.remove(item);
            elif item.state == 'disappeared':
                items.remove(item);
            else:
                item.move();
                if item.type == 1:
                    itemfill = 0, 255, 255, 100;
                elif item.type == 2:
                    itemfill = 255, 255, 0, 100;
                else:
                    itemfill = 0, 0, 255, 100;
                my_draw.ellipse(item.position, outline = '#000000', fill = itemfill);
                item.collision_check(my_circle);
    
        for bullet in bullets:
            if bullet.state != 'hit' and bullet.position[3] >= 0:
                my_draw.ellipse(bullet.position, outline = bullet.outline, fill = (255, 255, 255))
            else:
                bullets.remove(bullet);
    
        if not my_circle.isdead:
            my_draw.rectangle(hpbarpos, outline = '#000000', fill = (255, 255, 255));
            pos.clear();
            pos.append(10);
            pos.append(10);
            pos.append(int(230 * (my_circle.hp / my_circle.maxhp)));
            pos.append(20);
            my_draw.rectangle(pos, outline = '#000000', fill = (0, 255, 0));
        else:
            state = 'gameover';
        #좌표는 동그라미의 왼쪽 위, 오른쪽 아래 점 (x1, y1, x2, y2)
        joystick.disp.image(my_image);
    elif state == 'gameover':
        my_draw.rectangle(backpos, fill = (160, 88, 88, 100));
        my_draw.text((50, 60), "Game over", font=fnt, fill=(255, 224, 224, 100));
        my_draw.text((10, 150), "Press [B] to restart", font=fnt, fill=(255, 255, 255, 100));
        if not joystick.button_B.value: # B pressed
            my_circle.hp = my_circle.maxhp;
            my_circle.isdead = False;
            enemys_list.clear();
            bullets.clear();
            items.clear();
            bulletspeedtimer = 0;
            bulletdamagetimer = 0;
            state = 'playing';
        joystick.disp.image(my_image);
    else:
        my_draw.rectangle(backpos, fill = (84, 194, 75, 100));
        my_draw.text((70, 60), "Shoot", font=fnt, fill=(224, 255, 224, 100));
        my_draw.text((20, 150), "Press [A] to start", font=fnt, fill=(255, 255, 255, 100));
        if not joystick.button_A.value: # A pressed
            state = 'playing';
        joystick.disp.image(my_image);
