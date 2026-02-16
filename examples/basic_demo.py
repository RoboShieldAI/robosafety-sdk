import time
from robosafety.core import RoboSafety, SafetyViolation
from robosafety.limits import VelocityLimits


def on_stop(reason: str) -> None:
    print(f"[STOP] {reason}")


# إنشاء طبقة الأمان
s = RoboSafety(heartbeat_timeout_s=0.5, on_stop=on_stop)

# إنشاء محدد السرعة
limits = VelocityLimits(max_linear=0.5, max_angular=0.3)

print("Running...")

while True:
    try:
        # محاكاة أمر حركة من الروبوت
        linear, angular = 1.2, 0.8  # أمر خطير يتجاوز الحدود

        # تمرير الأمر عبر طبقة الحماية
        safe_linear, safe_angular = limits.clamp(linear, angular)

        print(f"Cmd: {(linear, angular)} -> Safe: {(safe_linear, safe_angular)}")

        # لا نرسل heartbeat لكي نرى الـ watchdog يعمل
        # s.heartbeat()  # جربي إزالة التعليق لتمنعي الإيقاف

        s.check()

        print("OK")
        time.sleep(0.1)

    except SafetyViolation as e:
        print("VIOLATION:", e)
        break
