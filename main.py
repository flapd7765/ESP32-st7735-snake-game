import machine
import st7735
import time
import random

# 1. 하드웨어 설정
spi = machine.SPI(2, baudrate=27000000, polarity=0, phase=0, sck=machine.Pin(18), mosi=machine.Pin(23))
display = st7735.ST7735(spi, rst=machine.Pin(4), dc=machine.Pin(2), cs=machine.Pin(5))

vrx = machine.ADC(machine.Pin(34))
vry = machine.ADC(machine.Pin(35))
vrx.atten(machine.ADC.ATTN_11DB)
vry.atten(machine.ADC.ATTN_11DB)

WIDTH, HEIGHT = 128, 128
SIZE = 4 
THRESHOLD = 1500 # 노이즈 차단을 위해 임계값을 더 높임

def reset_game():
    display.fill(0)
    # 초기 위치 (가운데)
    s = [(64, 64), (60, 64), (56, 64)]
    d = (SIZE, 0)
    # 음식 위치를 SIZE 배수로 정확히 고정
    f = (random.randrange(0, WIDTH//SIZE) * SIZE, random.randrange(0, HEIGHT//SIZE) * SIZE)
    display.fill_rect(f[0], f[1], SIZE, SIZE, st7735.color565(255, 0, 0))
    return s, d, f

snake, direction, food = reset_game()

def get_valid_direction(current_dir):
    dx = vrx.read() - 2048
    dy = vry.read() - 2048
    
    # 1. 어떤 축으로 더 많이 기울였는지 판정
    if abs(dx) > abs(dy):
        if abs(dx) > THRESHOLD:
            if dx > 0: # 오른쪽 입력
                # 현재 왼쪽으로 가고 있다면 오른쪽 입력 무시 (역주행 방지)
                if current_dir != (-SIZE, 0): return (SIZE, 0)
            else: # 왼쪽 입력
                if current_dir != (SIZE, 0): return (-SIZE, 0)
    else:
        if abs(dy) > THRESHOLD:
            if dy > 0: # 아래쪽 입력
                # 현재 위쪽으로 가고 있다면 아래쪽 입력 무시
                if current_dir != (0, -SIZE): return (0, SIZE)
            else: # 위쪽 입력
                if current_dir != (0, SIZE): return (0, -SIZE)
                
    return current_dir

while True:
    # 2. 이동 전 입력 확인
    direction = get_valid_direction(direction)

    # 3. 새로운 머리 좌표 계산
    new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

    # 4. 충돌 체크 (벽 및 자기 몸통)
    # 자기 머리와 겹치는 것을 방지하기 위해 snake[1:] (목 아랫부분)과 비교
    if (new_head[0] < 0 or new_head[0] >= WIDTH or 
        new_head[1] < 0 or new_head[1] >= HEIGHT or 
        new_head in snake):
        
        # 사망 시 머리색을 노란색으로 표시하여 충돌 확인
        display.fill_rect(snake[0][0], snake[0][1], SIZE, SIZE, st7735.color565(255, 255, 0))
        time.sleep(1.0)
        snake, direction, food = reset_game()
        continue

    # 5. 움직임 처리
    snake.insert(0, new_head)
    display.fill_rect(new_head[0], new_head[1], SIZE, SIZE, st7735.color565(0, 255, 0))

    if new_head == food:
        while True: # 뱀 몸 위에 음식이 생기지 않도록 방지
            food = (random.randrange(0, WIDTH//SIZE) * SIZE, random.randrange(0, HEIGHT//SIZE) * SIZE)
            if food not in snake: break
        display.fill_rect(food[0], food[1], SIZE, SIZE, st7735.color565(255, 0, 0))
    else:
        tail = snake.pop()
        display.fill_rect(tail[0], tail[1], SIZE, SIZE, 0)

    # 6. 반응성을 위한 미세 조절
    # 한 프레임 이동하는 동안 조이스틱을 5번 검사하여 입력을 놓치지 않음
    for _ in range(5):
        direction = get_valid_direction(direction)
        time.sleep(0.01)
