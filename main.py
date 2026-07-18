import cv2
import numpy as np
import pyautogui
import pydirectinput
import time
import random
import threading
import keyboard

# 圖片路徑
ROD_ICON = 'image/rod_icon.png'                     # 釣竿圖示
EXCLAMATION_IMG = 'image/exclamation.png'           # 上鉤圖示
CAUGHT_IMG = 'image/caught.png'                     # 捕獲圖示
FIRST_CAUGHT_IMG = 'image/first_caught.png'         # 首次捕獲圖示
YOU_INDICATOR = 'image/you_indicator.png'           # 判斷遊戲畫面
F_FISHING_UI = 'image/F_fishing_ui.png'             # 判斷是否持竿
FISHING_ACTIVE_UI = 'image/fishing_active_ui.png'   # 判斷是否釣魚中

THRESHOLD = 0.8  # 辨識圖片的相似度閾值

IS_PAUSED = False  # 全域暫停狀態標記


def is_caught():
    """
    檢查是否出現任何一種結算畫面
    只要偵測到「你釣到了」或「首次捕獲」其一，即回傳 True
    """
    return locate_image(CAUGHT_IMG) or locate_image(FIRST_CAUGHT_IMG)


def toggle_pause():
    """切換暫停狀態，並在進入暫停前自動按一次 F 鍵(收竿)"""
    global IS_PAUSED
    if not IS_PAUSED:
        pydirectinput.press('f')
        time.sleep(0.1)

        IS_PAUSED = True
        print("\n====================================")
        print("【暫停】腳本已暫停。再次按下 = 鍵可恢復執行。")
        print("====================================")
    else:
        IS_PAUSED = False
        print("\n====================================")
        print("【恢復】腳本已恢復。")
        print("====================================")


def check_pause():
    """檢查暫停狀態，若處於暫停則卡住流程直到恢復"""
    global IS_PAUSED
    while IS_PAUSED:
        time.sleep(0.1)


def random_sleep(min_s, max_s):
    """產生隨機延遲，並在延遲期間定時檢查暫停狀態"""
    start_time = time.time()
    target_sleep = random.uniform(min_s, max_s)
    while time.time() - start_time < target_sleep:
        check_pause()
        time.sleep(0.05)


def click_left(duration=0.01):
    """模擬滑鼠左鍵點擊"""
    pydirectinput.mouseDown()
    time.sleep(duration)
    pydirectinput.mouseUp()


def locate_image(template_path, confidence=THRESHOLD):
    """判斷圖片是否存在"""
    try:
        screenshot = pyautogui.screenshot()
        screen_np = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        template = cv2.imread(template_path)
        if template is None:
            return False

        result = cv2.matchTemplate(screen_np, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(result)
        return max_val >= confidence
    except Exception as e:
        print(f"辨識錯誤: {e}")
        return False


def locate_image_center(template_path, confidence=THRESHOLD):
    """尋找圖片並回傳其中心的 (x, y) 座標"""
    try:
        screenshot = pyautogui.screenshot()
        screen_np = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        template = cv2.imread(template_path)
        if template is None:
            print(f"無法讀取範本圖：{template_path}")
            return None

        result = cv2.matchTemplate(screen_np, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:
            h, w, _ = template.shape
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            return (center_x, center_y)
        return None
    except Exception as e:
        print(f"尋找座標時發生錯誤: {e}")
        return None


def check_and_equip_rod():
    """檢查是否持竿，若無則自動按 C 切換"""
    print("【持竿檢查】正在確認角色是否手持魚竿")
    check_pause()

    if locate_image(F_FISHING_UI):
        print("【持竿中】確認已手持魚竿，準備拋竿")
        return True

    print("【未持竿】偵測到未手持魚竿，自動切換持竿")
    check_pause()

    pydirectinput.keyDown('c')
    time.sleep(0.5)

    rod_pos = locate_image_center(ROD_ICON, confidence=0.75)

    if rod_pos:
        x, y = rod_pos
        print(f"【自動持竿】找到釣竿圖示，座標為: ({x}, {y})，正在移動滑鼠")
        pyautogui.moveTo(x, y, duration=0.2)
        time.sleep(0.2)
        check_pause()
        pydirectinput.keyUp('c')
        print("【自動持竿】已選取釣竿")
        random_sleep(1.5, 2.0)
        return True
    else:
        print("【警告】未在輪盤上找到釣竿圖示，請確認釣竿在您的身上")
        pydirectinput.keyUp('c')
        return False


def main():
    keyboard.add_hotkey('=', toggle_pause)

    print("【系統】腳本準備就緒，請在 5 秒內切換至遊戲視窗")
    print("【系統】提示：按下鍵盤【= 鍵】即可暫停腳本。")
    time.sleep(5)

    while True:
        check_pause()

        if not locate_image(YOU_INDICATOR, confidence=0.75):
            print("【系統】未偵測到遊戲視窗，暫停操作")
            time.sleep(2.0)
            continue

        rod_ready = check_and_equip_rod()
        if not rod_ready:
            print("【系統】無法裝備魚竿，5秒後重試")
            time.sleep(5)
            continue

        check_pause()

        # === 階段一：拋竿 ===
        print("【拋竿】")
        click_left(duration=0.8)

        print("【確認拋竿】")
        cast_success = False
        start_cast_check = time.time()

        while time.time() - start_cast_check < 4.0:
            check_pause()
            if locate_image(FISHING_ACTIVE_UI, confidence=0.8):
                print("【拋竿成功】")
                cast_success = True
                break
            time.sleep(0.1)

        if not cast_success:
            print("【異常】拋竿失敗，重試中")
            random_sleep(1.0, 1.5)
            continue

        # === 階段二：等待咬鉤 ===
        print("【等待咬鉤中】")
        bite_detected = False
        start_wait_time = time.time()

        while not bite_detected:
            check_pause()

            if not locate_image(FISHING_ACTIVE_UI, confidence=0.8):
                if locate_image(EXCLAMATION_IMG):
                    bite_detected = True
                    break
                print("【異常】等魚期間「釣魚中UI」意外消失，中斷等待")
                break

            if time.time() - start_wait_time > 40:
                print("【異常】等待超時，嘗試重新拋竿")
                break

            if locate_image(EXCLAMATION_IMG):
                print("【魚上鉤】")
                bite_detected = True
                random_sleep(0.1, 0.2)
            else:
                time.sleep(0.05)

        if not bite_detected:
            continue

        check_pause()

        # === 階段三：收線 ===
        print("【收線中】")

        stop_reeling_event = threading.Event()

        def fast_click_worker():
            """獨立的滑鼠連點執行緒"""
            while not stop_reeling_event.is_set():
                if IS_PAUSED:
                    time.sleep(0.1)
                    continue
                click_left(duration=0.005)
                time.sleep(0.01)

        click_thread = threading.Thread(target=fast_click_worker)
        click_thread.start()

        reel_start_time = time.time()
        while True:
            check_pause()

            if is_caught() or not locate_image(FISHING_ACTIVE_UI, confidence=0.8):
                print("【收魚確認】")
                stop_reeling_event.set()
                break

            if time.time() - reel_start_time > 30:
                print("【異常】收線超時")
                stop_reeling_event.set()
                break

            time.sleep(0.05)

        click_thread.join()

        check_pause()

        # === 階段四：收魚確認 ===
        random_sleep(1.0, 1.2)

        check_pause()

        if is_caught():
            click_left(duration=0.08)

        print("【本輪結束】")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Script terminated by user.")
