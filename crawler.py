import subprocess
import os
from config import PATHS, CONCURRENCY

def run_crawler(target_list, domain_name):
    """
    محرك الزحف الاحترافي (V7 Turbo): 
    يستخدم المتصفح الخفي (Headless) بذكاء مع إدارة موارد المعالج والذاكرة.
    """
    if not target_list:
        print("[!] No new targets to crawl. Skipping...")
        return

    print(f"\n🚀 [PHASE 2] High-Efficiency Headless Crawling for {domain_name}...")
    
    domain_dir = os.path.join("data", domain_name)
    raw_urls = os.path.join(domain_dir, "raw_urls.txt")
    
    if not os.path.exists(domain_dir):
        os.makedirs(domain_dir)

    for sub in target_list:
        print(f"[*] Analyzing Asset: {sub}")

        # ضبط إعدادات Katana للسرعة والكفاءة:
        # -hl: تفعيل المتصفح الخفي (Chrome)
        # -concurrency (c): ضبط عدد النوافذ (نوصي بـ 5-10 بناءً على الرام)
        # -timeout: إغلاق الصفحة بعد 10 ثوانٍ كحد أقصى
        # -no-sandbox: ضروري للعمل بسلاسة على سيرفرات Linux (root)
        # -headless-options: لمنع تحميل الصور والإعلانات لتسريع الزحف
        katana_cmd = (
            f"{PATHS['KATANA']} -u {sub} -silent "
            f"-hl -system-chrome -no-sandbox "
            f"-c 7 -timeout 10 "
            f"-headless-options '--blink-settings=imagesEnabled=false,--disable-gpu' "
            f"-jc -d 3 -kf all -o {raw_urls}.tmp"
        )
        
        try:
            subprocess.run(katana_cmd, shell=True)

            # التصفية الفورية باستخدام HTTPX و Anew لضمان "نقاء" البيانات
            if os.path.exists(f"{raw_urls}.tmp"):
                print(f"[*] Filtering & Deduplicating results for {sub}...")
                # -mc 200,301,302: نريد فقط الروابط التي تستجيب
                # -t 50: تسريع فحص الروابط عبر HTTPX
                filter_cmd = (
                    f"cat {raw_urls}.tmp | {PATHS['HTTPX']} -silent -mc 200,301,302 -t 50 "
                    f"| {PATHS['ANEW']} {raw_urls}"
                )
                subprocess.run(filter_cmd, shell=True)
                
                # إزالة الملف المؤقت فوراً لتوفير مساحة الـ NVMe
                os.remove(f"{raw_urls}.tmp")
        except Exception as e:
            print(f"[❌] Error crawling {sub}: {e}")
            continue

    # إضافة الزحف السلبي (Passive) لجمع الروابط التاريخية (أرشيف الإنترنت)
    print(f"[*] Pulling historical data from GAU for {domain_name}...")
    gau_cmd = f"{PATHS['GAU']} {domain_name} | {PATHS['ANEW']} {raw_urls}"
    subprocess.run(gau_cmd, shell=True)

    if os.path.exists(raw_urls):
        with open(raw_urls, "r") as f:
            count = sum(1 for _ in f)
            print(f"[✔] Total Unique Live URLs found: {count}")
