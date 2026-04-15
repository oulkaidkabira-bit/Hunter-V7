import subprocess
import os
from config import PATHS, DATA_DIR

def run_recon(target_domain):
    """
    محرك الاستطلاع: يجمع الدومينات ويحدد الجديد منها فقط بعد بناء القاعدة المرجعية.
    """
    print(f"\n[*] Recon Engines Engaged for: {target_domain}")
    
    domain_dir = os.path.join(DATA_DIR, target_domain)
    if not os.path.exists(domain_dir):
        os.makedirs(domain_dir)

    current_subs_file = os.path.join(domain_dir, "current_subs.txt")
    old_subs_file = os.path.join(DATA_DIR, "old_subs.txt")
    new_subs_file = os.path.join(domain_dir, "new_subs.txt")

    # 1. جمع الدومينات الحالية
    print("[+] Gathering subdomains with Subfinder...")
    try:
        subprocess.run(
            [PATHS["SUBFINDER"], "-d", target_domain, "-silent", "-o", current_subs_file],
            check=True
        )
    except Exception as e:
        print(f"[-] Error: {e}")
        return []

    # 2. فحص هل هناك قاعدة بيانات قديمة (Baseline)
    is_first_scan = not os.path.exists(old_subs_file) or os.path.getsize(old_subs_file) == 0

    if is_first_scan:
        # الحالة الأولى: بناء المرجع فقط دون هجوم
        print("[!] This is the FIRST scan (Baseline Phase).")
        print("[!] Storing data and waiting for the next cycle (4-6 hours) to detect NEW assets.")
        
        # تخزين النتائج الحالية كمرجع قديم فوراً
        subprocess.run(f"sort -u {current_subs_file} -o {old_subs_file}", shell=True)
        
        # نترك ملف الجديد فارغاً لأنه لا يوجد "جديد" تقنياً بالنسبة للنظام حالياً
        open(new_subs_file, 'w').close()
        return []

    # 3. الحالة الثانية: إذا وُجد مرجع، نستخرج الجديد فقط (Delta Mode)
    print("[+] Detecting Delta: Searching for NEW subdomains only...")
    cmd = f"comm -13 <(sort {old_subs_file}) <(sort {current_subs_file})"
    
    try:
        output = subprocess.check_output(cmd, shell=True, executable='/bin/bash').decode()
        new_found = [line.strip() for line in output.splitlines() if line.strip()]
    except Exception as e:
        print(f"[-] Comparison Error: {e}")
        new_found = []

    if new_found:
        print(f"[🔥] SUCCESS: {len(new_found)} NEW subdomains detected!")
        with open(new_subs_file, "w") as f:
            f.write("\n".join(new_found))
        
        # تحديث الأرشيف بالدومينات الجديدة
        subprocess.run(f"cat {new_subs_file} >> {old_subs_file} && sort -u {old_subs_file} -o {old_subs_file}", shell=True)
    else:
        print("[~] Passive check complete: No changes detected.")

    return new_found
