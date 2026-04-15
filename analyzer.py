import os
import re
import requests

# أنماط البحث عن ثغرات DOM XSS (Sources & Sinks)
DOM_SOURCES = r"(location\.(search|hash|href)|document\.(referrer|cookie|URL)|window\.name|localStorage|sessionStorage)"
DOM_SINKS = r"(\.innerHTML|\.outerHTML|eval\(|setTimeout\(|setInterval\(|document\.write\(|\.insertAdjacentHTML|window\.location\.assign\()"

def run_analyzer(domain_name):
    """
    محرك التحليل والفرز المطور: ينظف، يصنف، وينقب داخل ملفات JS عن الثغرات الديناميكية.
    """
    print(f"\n[🔍] PHASE 3: Deep Analysis & JS Mining for {domain_name}...")
    
    domain_dir = os.path.join("data", domain_name)
    raw_urls = os.path.join(domain_dir, "raw_urls.txt")
    filtered_dir = os.path.join(domain_dir, "filtered")
    js_report_file = os.path.join(filtered_dir, "js_dom_xss_signals.txt")
    
    if not os.path.exists(filtered_dir):
        os.makedirs(filtered_dir)

    if not os.path.exists(raw_urls) or os.path.getsize(raw_urls) == 0:
        print("[!] No URLs found to analyze. Skipping...")
        return

    # 1. تنظيف النفايات (Junk Cleaning)
    junk_extensions = r"\.(jpg|jpeg|png|gif|css|woff|woff2|ttf|svg|pdf|ico|mp4|avi|exe|zip|rar|iso)$"
    
    valid_urls = []
    js_files = [] # قائمة خاصة لملفات الجافا سكريبت
    
    with open(raw_urls, "r") as f:
        for line in f:
            url = line.strip()
            if not re.search(junk_extensions, url, re.IGNORECASE):
                valid_urls.append(url)
                if ".js" in url.lower():
                    js_files.append(url)

    # 2. فرز الروابط التقليدي (Category Routing)
    categories = {
        "xss": [], "ssrf": [], "lfi_rce": [], "idor_sqli": [], "open_redirect": []
    }

    patterns = {
        "ssrf": r"(url|u|dest|link|uri|path|api|source|redirect|proxy|file|document|folder|root|data|php_path|template|view|feed|host|port|domain|callback|checkout|return|request|val|validate|website|site|wp-content|media|load|input|img|external)",
        "lfi_rce": r"(file|document|folder|root|path|config|include|require|template|view|php_path|cmd|exec|query|run|id|bin|bash|shell|ping)",
        "open_redirect": r"(url|redirect|next|dest|destination|link|goto|out|view|return|r|u|link|uri|path|site|val|validate|website|source)",
        "idor_sqli": r"(id|uid|uuid|user|user_id|account|order|post|comment|report|file|doc|profile|edit|update|delete|search|query|sort|limit|offset|page)"
    }

    for url in valid_urls:
        url_lower = url.lower()
        if "?" in url:
            categories["xss"].append(url)
            for cat, pattern in patterns.items():
                if re.search(pattern, url_lower):
                    categories[cat].append(url)

    # 3. ميزة JS-Variable Mining (التنقيب عن DOM XSS)
    print(f"[*] Mining {len(js_files)} JS files for potential DOM XSS...")
    dom_signals = []
    
    # تحليل عينة ذكية (أول 50 ملف JS) لتجنب البطء الشديد
    for js_url in js_files[:50]:
        try:
            # استخدام verify=False لتجنب مشاكل SSL على السيرفر
            response = requests.get(js_url, timeout=5, verify=False)
            if response.status_code == 200:
                content = response.text
                # التحقق من وجود Source و Sink في نفس الملف
                if re.search(DOM_SOURCES, content, re.IGNORECASE) and re.search(DOM_SINKS, content, re.IGNORECASE):
                    dom_signals.append(f"[!] Vulnerable Pattern in: {js_url}")
        except:
            continue

    # 4. حفظ النتائج وحذف التكرار
    total_important = 0
    for cat, urls in categories.items():
        if urls:
            unique_urls = list(set(urls))
            total_important += len(unique_urls)
            with open(os.path.join(filtered_dir, f"{cat}.txt"), "w") as f:
                f.write("\n".join(unique_urls))

    if dom_signals:
        with open(js_report_file, "w") as f:
            f.write("\n".join(dom_signals))
        print(f"[🚨] Found {len(dom_signals)} suspicious JS files for DOM XSS!")

    print(f"[✔] Analysis Complete! {total_important} strategic URLs sorted.")
    print(f"[💡] Junk removed. System is now focused on high-impact targets.")
